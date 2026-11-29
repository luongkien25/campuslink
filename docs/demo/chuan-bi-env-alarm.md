# Tạo lại env alarm cho demo

Env ngày 21/11 là file tạm đã xóa. Helper `ops/demo/prepare-demo-alarm.py` tạo env mới từ hai ScalingPolicy hiện tại, không cần tìm lại file đó hoặc dùng mù file ngày 14/11. Chỉ tạo file private và preview; không bật alarm, gửi signal hoặc update stack thật.

Khi A/B đã bật và đã thống nhất lượt sử dụng cụm, TV2 SSH bằng user `tv2`, tải helper theo link commit TV1 gửi, rồi chạy:

```bash
whoami
python3 ~/prepare-demo-alarm-20261130.py
```

Helper đối chiếu UUID inventory và ngưỡng 60%/25%, yêu cầu hai alarm disabled/actions rỗng, lấy riêng `signal_url` của `scale_out`/`scale_in` và dùng transport `trust+http/https` đã chạy ngày 21/11. Không lấy `alarm_url` ký sẵn hoặc in action URL. File mode `600` trong thư mục mới mode `700` thuộc TV2.

Preview dùng `stack update --dry-run --existing` trên stack **alarm riêng**, chỉ chấp nhận `cpu_high`/`cpu_low` UPDATE, không thêm/xóa/thay thế. Kiểm lại alarm vẫn disabled/actions rỗng rồi mới công bố đường dẫn. Khi thành công có hai dòng PASS, **`ENV_FILE=.../alarm-on.json`** và SHA256. Copy nguyên dòng `ENV_FILE=...` thật từ output vào chính phiên SSH để đặt biến. Nếu FAIL, gửi thông báo của helper; không gửi nội dung env hoặc raw API/log.

Sau chuẩn bị, TV1/TV2 thống nhất lượt, kiểm baseline và dữ liệu metric theo quy trình đã chốt. Lệnh dưới là **bật alarm thật**, chỉ chạy trong lượt đã thống nhất sau khi helper PASS và biến ENV_FILE đã được đặt từ output thật:

```bash
alias d='bash /opt/campuslink-demo/demo-host-a.sh'
test -n "$ENV_FILE" && test -r "$ENV_FILE" && stat -c '%a %U %n' "$ENV_FILE"
d pre
d hm7
# Khi baseline va metric da duoc chu phan xac nhan:
d alarm-on "$ENV_FILE"
```

File có cờ true để sẵn dùng, nhưng tạo file không bật alarm. `hm7` là metric thô App A, không tự chứng minh đã kiểm đủ CPU nhóm/gate freshness. Sau bật phải thấy hai alarm enabled, mỗi alarm một action; lỗi hoặc chưa rõ thì dừng lượt. Cuối lượt `d load-stop`, `d alarm-off`, kiểm disabled/actions rỗng trước failover. `d cleanup` chỉ kiểm baseline.

Helper đã kiểm offline; chưa kiểm trên A. Tạo env/preview chưa thay phép thử trust/notifier runtime. Nếu lượt thật không hoàn tất trước mốc cắt, dùng clip 21/11 theo kịch bản.

Nguồn cú pháp: [CLI Heat 2026.1](https://docs.openstack.org/python-openstackclient/2026.1/cli/plugin-commands/heat.html); mã nguồn CLI stable/2026.1 đã đối chiếu `--with-attr signal_url`, `--no-resolve-outputs` và `--dry-run --existing`.
