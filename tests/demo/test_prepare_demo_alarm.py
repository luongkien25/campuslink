"""Kiem offline env alarm; fake CLI, khong truy cap cloud hay secret."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('prepare_alarm', ROOT / 'ops/demo/prepare-demo-alarm.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


def policy(name='scale_out', prefix=''):
    return dict(resource_name=name, resource_type='OS::Heat::ScalingPolicy', attributes=dict(
        signal_url='http://heat.example.test:8004%s/v1/%s/stacks/campus-app/%s/resources/%s/signal'
        % (prefix, helper.PROJECT_ID, helper.CORE_ID, name)))


def alarm_params():
    return dict(parameters=dict(project_id=helper.PROJECT_ID, group='campuslink-app',
                               high_threshold='36000000000', low_threshold='15000000000'))


def plan():
    return dict(added=[], deleted=[], replaced=[], unchanged=[], updated=[
        dict(resource_name=name, resource_type=helper.ALARM_TYPE) for name in ('cpu_high', 'cpu_low')])


class PreparationTests(unittest.TestCase):
    def test_correct_policy_and_http_service_prefix(self):
        for prefix in ('', '/heat-api'):
            for name in ('scale_out', 'scale_in'):
                value = helper.action(policy(name, prefix), name)
                self.assertTrue(value.startswith('trust+http://'))
                self.assertTrue(value.endswith('/' + name + '/signal'))

    def test_wrong_project_stack_policy_and_signed_url_are_rejected(self):
        for old, new in ((helper.PROJECT_ID, 'f' * 32), (helper.CORE_ID, 'wrong-stack'),
                         ('/scale_out/', '/scale_in/'), ('/signal', '/signal?Signature=private')):
            data = policy()
            data['attributes']['signal_url'] = data['attributes']['signal_url'].replace(old, new)
            with self.subTest(old=old), self.assertRaises(helper.PreparationError):
                helper.action(data, 'scale_out')

    def test_userinfo_and_plain_action_not_accepted(self):
        data = policy()
        data['attributes']['signal_url'] = data['attributes']['signal_url'].replace('http://', 'http://secret@')
        with self.assertRaises(helper.PreparationError):
            helper.action(data, 'scale_out')
        data = policy()
        data['resource_type'] = 'OS::Nova::Server'
        with self.assertRaises(helper.PreparationError):
            helper.action(data, 'scale_out')

    def test_existing_parameter_contract(self):
        result = helper.parameters(alarm_params())
        self.assertEqual(result['high_threshold'], 36000000000)
        self.assertTrue(result['evaluation_enabled'] and result['actions_enabled'])
        for key, value in (('group', 'another-group'), ('project_id', 'f' * 32), ('high_threshold', '35000000000')):
            data = alarm_params()
            data['parameters'][key] = value
            with self.subTest(key=key), self.assertRaises(helper.PreparationError):
                helper.parameters(data)

    def test_require_disabled_and_all_actions_empty(self):
        good = dict(enabled=False, alarm_actions=[], ok_actions=[], insufficient_data_actions=[])
        helper.disabled(good)
        for key, value in (('enabled', True), ('alarm_actions', ['private']), ('ok_actions', ['private'])):
            data = dict(good, **{key: value})
            with self.subTest(key=key), self.assertRaises(helper.PreparationError):
                helper.disabled(data)
        with self.assertRaises(helper.PreparationError):
            helper.disabled({'enabled': False})

    def test_preview_only_two_updates(self):
        helper.preview(plan())
        helper.preview({k: json.dumps(v) for k, v in plan().items()})
        for key in ('added', 'deleted', 'replaced', 'unchanged'):
            data = plan()
            data[key] = [{'resource_name': 'unexpected'}]
            with self.subTest(key=key), self.assertRaises(helper.PreparationError):
                helper.preview(data)
        data = plan()
        data['updated'][0]['resource_name'] = 'database'
        with self.assertRaises(helper.PreparationError):
            helper.preview(data)
        with self.assertRaises(helper.PreparationError):
            helper.preview({})

    def test_cli_forces_member_identity_and_captures_output(self):
        result = subprocess.CompletedProcess([], 0, stdout='{"ok": true}', stderr='')
        with patch.object(helper.shutil, 'which', return_value='openstack'), \
                patch.object(helper.subprocess, 'run', return_value=result) as run, \
                patch.dict(helper.os.environ, {'OS_CLOUD': 'admin', 'OS_TOKEN': 'private'}):
            self.assertEqual(helper.cli('stack', 'show', 'id', '-f', 'json'), {'ok': True})
        args, kwargs = run.call_args
        self.assertEqual(args[0][:3], ['openstack', '--os-cloud', 'campus-tv2'])
        self.assertNotIn('OS_TOKEN', kwargs['env'])
        self.assertTrue(kwargs['capture_output'])

    def test_failure_does_not_print_api_or_secret(self):
        output = io.StringIO()
        error = subprocess.CompletedProcess([], 1, stdout='private', stderr='secret-action-url')
        with patch.object(helper.shutil, 'which', return_value='openstack'), \
                patch.object(helper.subprocess, 'run', return_value=error), \
                patch.object(helper, 'prepare', side_effect=lambda: helper.cli('stack', 'show', 'x')), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            self.assertEqual(helper.main(), 1)
        self.assertNotIn('secret-action-url', output.getvalue())
        self.assertNotIn('private', output.getvalue())

    def test_prepare_sends_only_reads_and_dry_run(self):
        calls = []
        def fake_cli(*args):
            calls.append(args)
            if args[:2] == ('stack', 'show'):
                ident = args[2]
                return dict(id=ident, stack_name='campus-app' if ident == helper.CORE_ID else 'campus-app-cpu-alarms',
                            stack_status='UPDATE_COMPLETE', **alarm_params())
            if args[:2] == ('alarm', 'show'):
                return dict(enabled=False, alarm_actions=[], ok_actions=[], insufficient_data_actions=[])
            if args[:3] == ('stack', 'resource', 'show'):
                return policy(args[4])
            self.fail('Unexpected cloud command')
        # Stop before writing any private file; inspect all collected CLI calls.
        fake_os = Mock(wraps=helper.os)
        fake_os.name = 'posix'
        with patch.object(helper, 'os', fake_os), patch.object(helper, 'actor_name', return_value='tv2'), \
                patch.object(helper, 'cli', side_effect=fake_cli), \
                patch.object(helper.tempfile, 'mkdtemp', side_effect=OSError('stop before file')), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(helper.main(), 1)
        self.assertEqual(len(calls), 6)
        for call in calls:
            self.assertNotIn('update', call)
            self.assertNotIn('signal', call)
            if call[:3] == ('stack', 'resource', 'show'):
                self.assertEqual(call[call.index('--with-attr') + 1], 'signal_url')
                self.assertNotIn('alarm_url', call)


if __name__ == '__main__':
    unittest.main()
