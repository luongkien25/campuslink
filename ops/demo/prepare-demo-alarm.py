#!/usr/bin/env python3
"""Tao env private va preview hai alarm; khong ap update hoac gui signal."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

CORE_ID = '816bd58d-ca22-47b8-abe5-9729719d894e'
ALARM_ID = 'f5b0c4cf-558b-46b2-a4e2-c28d835fc275'
PROJECT_ID = '07af3a3dd4c24d1ba028efcb6d28ef84'
HIGH_ID = '37680d7a-7c46-4cf8-a789-035c7d990219'
LOW_ID = '90f9060e-af83-4bba-834c-52753144421c'
ALARM_TYPE = 'OS::Aodh::GnocchiAggregationByResourcesAlarm'


class PreparationError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise PreparationError(message)


def actor_name():
    import pwd
    return pwd.getpwuid(os.geteuid()).pw_name


def cli(*args):
    binary = shutil.which('openstack')
    if not binary and Path('/opt/stack/data/venv/bin/openstack').is_file():
        binary = '/opt/stack/data/venv/bin/openstack'
    require(binary, 'Khong tim thay OpenStack CLI.')
    env = dict(os.environ, OS_CLOUD='campus-tv2')
    # Chan OS_* ngoai OS_CLOUD ghi de identity da chon.
    for key in list(env):
        if key.startswith('OS_') and key != 'OS_CLOUD':
            del env[key]
    try:
        result = subprocess.run([binary, '--os-cloud', 'campus-tv2', *args],
                                env=env, capture_output=True, text=True, timeout=90)
    except (OSError, subprocess.TimeoutExpired):
        raise PreparationError('CLI khong chay duoc hoac qua 90 giay; chua doi cloud.') from None
    # Khong in stderr/exception vi co the chua action URL.
    require(result.returncode == 0, 'CLI tra loi; kiem truy cap, quyen hoac cu phap tren A. Khong gui raw log.')
    try:
        return json.loads(result.stdout)
    except (ValueError, TypeError):
        raise PreparationError('CLI khong tra JSON nhu du kien; dung lai, chua doi cloud.') from None


def stack(stack_id, name):
    data = cli('stack', 'show', stack_id, '--no-resolve-outputs', '-f', 'json',
               '-c', 'id', '-c', 'stack_name', '-c', 'stack_status', '-c', 'parameters')
    require(isinstance(data, dict) and data.get('id') == stack_id
            and data.get('stack_name') == name, 'Stack khong khop inventory.')
    require(data.get('stack_status') in ('CREATE_COMPLETE', 'UPDATE_COMPLETE'),
            'Stack chua o trang thai on dinh.')
    return data


def disabled(data):
    require(isinstance(data, dict) and data.get('enabled') in (False, 'False', 'false'),
            'Alarm dang bat hoac trang thai chua ro. Chu phan phai xu ly truoc.')
    for key in ('alarm_actions', 'ok_actions', 'insufficient_data_actions'):
        require(data.get(key) in ([], '[]'), 'Action chua rong hoac chua ro. Dung lai.')


def parameters(data):
    values = data.get('parameters')
    require(isinstance(values, dict), 'Parameters cua stack khong phai JSON object.')
    require(values.get('project_id') == PROJECT_ID and values.get('group') == 'campuslink-app',
            'Project/group khong khop inventory.')
    require(str(values.get('high_threshold')) in ('36000000000', '36000000000.0')
            and str(values.get('low_threshold')) in ('15000000000', '15000000000.0'),
            'Nguong hien tai khong phai 60%/25% da kiem; khong tu doi.')
    return dict(project_id=PROJECT_ID, group='campuslink-app',
                high_threshold=36000000000, low_threshold=15000000000,
                evaluation_enabled=True, actions_enabled=True)


def action(data, policy):
    require(isinstance(data, dict) and data.get('resource_type') == 'OS::Heat::ScalingPolicy'
            and data.get('resource_name') == policy, 'Sai resource scaling policy.')
    attrs = data.get('attributes')
    require(isinstance(attrs, dict), 'Khong doc duoc attributes cua policy.')
    value = attrs.get('signal_url')
    require(isinstance(value, str) and value.isascii() and not any(ord(c) <= 32 for c in value),
            'Native signal URL khong hop le.')
    parsed = urlsplit(value)
    expected = '/v1/%s/stacks/campus-app/%s/resources/%s/signal' % (PROJECT_ID, CORE_ID, policy)
    require(parsed.scheme in ('http', 'https') and parsed.hostname and not parsed.username
            and not parsed.password and not parsed.query and not parsed.fragment
            and unquote(parsed.path).endswith(expected), 'Native URL khong tro dung project/stack/policy.')
    return 'trust+' + value


def sequence(value):
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            raise PreparationError('Dinh dang preview khong hop le.') from None
    require(isinstance(value, list), 'Preview khong phai danh sach thay doi.')
    return value


def preview(data):
    require(isinstance(data, dict) and set(data) == {'added', 'deleted', 'replaced', 'unchanged', 'updated'},
            'Thieu truong hoac preview co schema khac; dung lai.')
    for key in ('added', 'deleted', 'replaced', 'unchanged'):
        require(sequence(data[key]) == [], 'Preview co them/xoa/thay the/ngoai hai alarm; dung lai.')
    rows = sequence(data['updated'])
    require(len(rows) == 2 and {r.get('resource_name') for r in rows} == {'cpu_high', 'cpu_low'}
            and all(r.get('resource_type') == ALARM_TYPE for r in rows),
            'Preview phai chi UPDATE cpu_high va cpu_low.')


def prepare():
    require(os.name == 'posix' and actor_name() == 'tv2', 'Chay tren Host A bang user tv2.')
    print('CHECK: doc dung hai stack va xac nhan alarm dang tat.')
    stack(CORE_ID, 'campus-app')
    alarms = stack(ALARM_ID, 'campus-app-cpu-alarms')
    for alarm_id in (HIGH_ID, LOW_ID):
        disabled(cli('alarm', 'show', alarm_id, '-f', 'json'))
    params = parameters(alarms)
    print('CHECK: doc rieng native signal_url cua hai policy, khong doc alarm_url.')
    for policy, key in (('scale_out', 'high_action'), ('scale_in', 'low_action')):
        data = cli('stack', 'resource', 'show', CORE_ID, policy, '--with-attr', 'signal_url', '-f', 'json')
        params[key] = action(data, policy)
    require(urlsplit(params['high_action']).netloc == urlsplit(params['low_action']).netloc,
            'Hai policy khong cung endpoint Heat.')
    folder = Path(tempfile.mkdtemp(prefix='campus-demo-alarm-', dir=str(Path.home())))
    candidate = folder / 'candidate.json'
    target = folder / 'alarm-on.json'
    try:
        payload = (json.dumps({'parameters': params}, indent=2) + '\n').encode('utf-8')
        fd = os.open(str(candidate), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(payload)
        print('CHECK: preview stack alarm; khong ap update.')
        plan = cli('stack', 'update', '--dry-run', '--existing', '-e', str(candidate), ALARM_ID, '-f', 'json')
        preview(plan)
        for alarm_id in (HIGH_ID, LOW_ID):
            disabled(cli('alarm', 'show', alarm_id, '-f', 'json'))
        os.rename(str(candidate), str(target))
        require(stat.S_IMODE(target.stat().st_mode) == 0o600
                and stat.S_IMODE(folder.stat().st_mode) == 0o700, 'Sai quyen file hoac thu muc private.')
    except Exception:
        for path in (candidate, target):
            if path.is_file():
                path.unlink()
        folder.rmdir()
        raise
    print('PASS: dung project/stack, nguong 60%/25%, native trust actions dung policy.')
    print('PASS: preview chi UPDATE cpu_high va cpu_low; khong ap update.')
    print('ENV_FILE=' + str(target))
    print('SHA256=' + hashlib.sha256(payload).hexdigest())
    print('Da kiem lai alarm disabled/actions rong. Chi bat trong luot da thong nhat va du metric.')


def main():
    try:
        prepare()
        return 0
    except PreparationError as error:
        print('FAIL: ' + str(error), file=sys.stderr)
        return 1
    except (ValueError, KeyError, TypeError, OSError):
        # Chi in thong bao do helper tu tao, khong in raw API/URL/exception.
        print('FAIL: chuan bi chua xong; khong chay alarm-on. Kiem tra baseline, CLI va preview.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
