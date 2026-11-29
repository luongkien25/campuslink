# Sổ tay kịch bản Demo Bảo vệ 10 phút — TV4 (Cao Song Toàn)

> **Mốc bảo vệ:** `30/11/2026` · **Cách trình bày:** Dùng **1 laptop chung**, đến phần ai thì người đó **tự ngồi vào bấm và tự nói**.
> **Vai trò của TV4 (`@toancst`):**
> 1. **Giữ đồng hồ 10 phút** cho cả nhóm (nhắc 2 mốc cắt cứng **`5:45`** và **`9:40`**).
> 2. **Hỗ trợ TV3 (`0:35–2:35`):** Dùng điện thoại quét thẻ QR chưa quét + mở link có luật theo thiết bị; bấm clip dự phòng Portal nếu mạng trễ.
> 3. **Trực tiếp bấm & nói 4 đoạn liên tiếp cuối bài (`6:25–9:40`, tổng ~3 phút 15 giây kết hợp với TV2):**
>    - `6:25–7:50`: Chạy probe HTTPS `failover` từ laptop ngoài + chuyển lời cho TV2 tắt/bật App VM A.
>    - `7:50–8:35`: Bấm phát video **Scale-in `3 → 2`** (từ mốc `1:05`) và thuyết minh.
>    - `8:35–9:10`: Mở và thuyết minh **3 bằng chứng vận hành nâng cao** (`Restore DR`, `Chaos`, `CI bảo mật`).
>    - `9:10–9:40`: Chạy `hm8` + thuyết minh **Bảng chi phí có nguồn/ngày** (Dự toán 730h, AWS Managed, Actual, Forecast, Credits) và chuyển cho TV1 chốt bài.

---

## 1. Checklist chuẩn bị trước giờ G (5 phút trước khi gọi tên nhóm)

> [!IMPORTANT]
> Toàn bộ file video và ảnh phải mở sẵn từ **ổ cứng máy trình chiếu**, không phụ thuộc tải mạng và tuyệt đối không mở trang AWS Console sống chưa che Account ID.

### 1.1. Trên Điện thoại của TV4
- [ ] Bật sẵn **4G/5G** (hoặc Wi-Fi ổn định), tắt thông báo nổi (Do Not Disturb).
- [ ] Mở sẵn ứng dụng **Camera / Quét QR** và trình duyệt (Safari / Chrome) ở tab trống để quét thẻ QR trong phần TV3 (`0:35–2:35`).

### 1.2. Trên Laptop trình chiếu chung — Cửa sổ 1: Windows PowerShell (của TV4)
Mở sẵn Windows PowerShell tại thư mục repo (`D:\trg\cloud\prj\campuslink` hoặc thư mục `campuslink-demo`):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass
Set-Location D:\trg\cloud\prj\campuslink
```

Chạy kiểm tra trước giờ bấm đồng hồ:

```powershell
.\ops\demo\demo-laptop.ps1 pre
```

- **Kết quả phải thấy trước khi bắt đầu:**
  - `PASS https://s.44-198-215-187.sslip.io/rest/health HTTP=200 expected=200 curl_exit=0`
  - `PASS https://admin.44-198-215-187.sslip.io/ HTTP=200 expected=200 curl_exit=0`
  - `PASS https://app.44-198-215-187.sslip.io/healthz HTTP=200 expected=200 curl_exit=0`
- **Gõ sẵn vào dòng lệnh (nhưng CHƯA bấm Enter):**
  ```powershell
  .\ops\demo\demo-laptop.ps1 failover <slug-moi> 75
  ```
  *(Ngay ở giây `0:00–0:25` khi TV3 tạo link mới xong, dán `<slug-moi>` thật vào dòng lệnh này để tới `6:25` chỉ việc bấm **Enter**).*

### 1.3. Trên Laptop trình chiếu chung — Cửa sổ 2: Trình phát Video (VLC / Media Player)
Mở sẵn 2 video chính và kéo thanh tua đến đúng giây dưới đây rồi bấm **Pause**:

| Thứ tự dùng | Đường dẫn file trên máy bạn | Đặt sẵn thanh tua tại | Khi nào bấm Play |
| :--- | :--- | :--- | :--- |
| **Video 1 (Bắt buộc)** | [seg05_tv2_6b7b.mp4](file:///D:/trg/cloud/prj/campuslink/video/edited/seg05_tv2_6b7b.mp4) | **`01:05`** *(bắt đầu đoạn Scale-in `3 → 2`)* | Đúng mốc **`7:50`** (hoặc tua về `00:00` nếu ở `6:00` scale-out live chưa xong) |
| **Video 2 (Dự phòng Portal)** | [seg03b_tv3_portal.mp4](file:///D:/trg/cloud/prj/campuslink/video/edited/seg03b_tv3_portal.mp4) *(hoặc bản gốc [08-tv3-portal-1651Z-recordByPC.mp4](file:///D:/trg/cloud/prj/campuslink/video/08-tv3-portal-1651Z-recordByPC.mp4))* | **`00:42`** *(PDF thẻ QR)* hoặc **`01:12`** *(Check-in trực tiếp)* | Chỉ bấm nếu ở `0:35–2:35` mạng/portal live bị chậm quá 15 giây |

### 1.4. Trên Laptop trình chiếu chung — Cửa sổ 3: VS Code / Trình duyệt mở sẵn 2 nhóm Tab
 Xếp sẵn các tab theo đúng thứ tự từ trái sang phải để tới `8:35` chỉ cần bấm `Ctrl + Tab`:

- **Nhóm Tab A — Vận hành nâng cao (`8:35–9:10`):**
  1. **Tab A1 (Restore DR):** [20261116-FR-INF-16-H5-fixture-restore-cum.txt](file:///D:/trg/cloud/prj/campuslink/evidence/G3/20261116-FR-INF-16-H5-fixture-restore-cum.txt) và [20261113-FR-INF-25-tang-2-dump-swift-restore-cum-tam.txt](file:///D:/trg/cloud/prj/campuslink/evidence/G3/20261113-FR-INF-25-tang-2-dump-swift-restore-cum-tam.txt)
  2. **Tab A2 (Chaos Lab):** [20261113-FR-INF-24-campus-chaos-chay-tren-cum.txt](file:///D:/trg/cloud/prj/campuslink/evidence/G3/20261113-FR-INF-24-campus-chaos-chay-tren-cum.txt) (cuộn tới đoạn JSON báo cáo `errors: 0`, `detect_s`, `recover_s`)
  3. **Tab A3 (CI Bảo mật):** [supply-chain.yml](file:///D:/trg/cloud/prj/campuslink/.github/workflows/supply-chain.yml) (`gitleaks` + `Trivy` quét image khóa digest)
- **Nhóm Tab B — Chi phí (`9:10–9:40`):**
  4. **Tab B1 (Ảnh AWS Budgets 19/11 đã che Account ID):** [20261119-FR-INF-21-aws-budgets.png](file:///D:/trg/cloud/prj/campuslink/evidence/G0/20261119-FR-INF-21-aws-budgets.png)
  5. **Tab B2 (Ảnh AWS Credits 18/11 đã che Account ID):** [20261118-FR-INF-21-aws-credits.png](file:///D:/trg/cloud/prj/campuslink/evidence/G0/20261118-FR-INF-21-aws-credits.png)
  6. **Tab B3 (Bảng Calculator 730h & AWS Managed 21/11):** [20261121-FR-INF-21-NFR-16-aws-pricing-calculator.txt](file:///D:/trg/cloud/prj/campuslink/evidence/G5/20261121-FR-INF-21-NFR-16-aws-pricing-calculator.txt) (cuộn sẵn tới Mục 2 & Mục 3)
- **Nhóm Tab C — Chốt bài cho TV1 (`9:40–10:00`):**
  7. **Tab C1 (Ma trận 8 hạng mục):** [acceptance.md](file:///D:/trg/cloud/prj/campuslink/docs/acceptance.md#L11-L32) (Mục 1: Bảng 8 hạng mục bắt buộc)

---

## 2. Kịch bản tập luyện từng giây của TV4 trong 10 phút

```mermaid
flowchart LR
    T0["0:00 - 2:35<br/>Bấm giờ, ghi slug mới,<br/>Quét QR hỗ trợ TV3"] --> T1["2:35 - 5:45<br/>Canh đồng hồ<br/>(TV1, TV3, TV2 nói)"]
    T1 --> T2["5:45 & 6:00<br/>Nhắc mốc cắt 1<br/>cho TV2"]
    T2 --> T3["6:25 - 7:50<br/>Chạy failover 75s<br/>+ nói câu dẫn 10s"]
    T3 --> T4["7:50 - 8:35<br/>Phát video Scale-in<br/>+ thuyết minh 20s"]
    T4 --> T5["8:35 - 9:10<br/>3 Tab Vận hành<br/>(DR, Chaos, CI - 35s)"]
    T5 --> T6["9:10 - 9:40<br/>Chạy hm8 + Chi phí<br/>5 con số có ngày (30s)"]
    T6 --> T7["9:40 - 10:00<br/>Nhắc mốc 9:40, mở<br/>acceptance.md cho TV1"]
```

---

### ĐOẠN 1 (`0:00 – 2:35`) — Bấm giờ, ghi `<slug-moi>` và hỗ trợ TV3 quét QR

1. **`0:00`:** Ngay khi TV3 bắt đầu nói câu đầu tiên, bạn **bấm Start đồng hồ bấm giờ**.
2. **`0:15 – 0:25`:** Khi TV3 bấm **Thêm** link mới trên Portal và màn hình hiện mã `<slug-moi>`:
   - Ghi nhanh mã `<slug-moi>` đó vào cửa sổ PowerShell của bạn:
     ```powershell
     .\ops\demo\demo-laptop.ps1 failover <slug-moi> 75
     ```
     *(Chưa bấm Enter).*
3. **`0:50 – 1:30` (Bước 2 & 3 của TV3 trên Portal):**
   - Khi TV3 mở file PDF thẻ QR và phóng to **1 thẻ chưa quét**: bạn đưa điện thoại lên quét mã QR đó (lưu ý: **không** quét link đang dùng phát tải `ab`), chờ trang đích mở ra trên điện thoại rồi giơ nhẹ màn hình điện thoại về phía hội đồng / gật đầu báo hiệu cho TV3.
   - Khi TV3 minh họa **Luật chuyển hướng theo thiết bị**: bạn mở link mẫu có luật trên điện thoại (ví dụ iOS ra `shlink.io` hoặc Android ra `openstack.org`) để đối chiếu với màn hình máy tính của TV3.
   - **Không nói xen vào lời của TV3.** Nếu cần báo chỉ nói 1 câu thật ngắn (3 giây):
     > *"Trên điện thoại đã nhận redirect 302 và mở đúng trang đích theo thiết bị."*
4. **Phương án dự phòng nếu Portal/mạng chậm quá 15 giây:**
   - Nếu quá `1:50` mà PDF hoặc bảng Check-in chưa tải xong, bạn bật ngay cửa sổ Video 2 ([seg03b_tv3_portal.mp4](file:///D:/trg/cloud/prj/campuslink/video/edited/seg03b_tv3_portal.mp4)) ở mốc tương ứng (`0:42` cho PDF, `1:12` cho Check-in, `1:40` cho CSV) để TV3 nói tiếp trên video.

---

### ĐOẠN 2 (`2:35 – 6:25`) — Canh giờ & Báo mốc cắt `5:45` / `6:00`

- Trong lúc TV1 (`2:35–3:20`, `4:00–4:40`), TV3 (`3:20–4:00`) và TV2 (`4:40–6:25`) thao tác:
  - *(Tùy chọn ở `2:55`)*: Nếu TV1 muốn chỉ nhanh kết quả HTTPS từ laptop sau `d hm2`, bạn bấm chạy:
    ```powershell
    .\ops\demo\demo-laptop.ps1 app <slug-moi>
    ```
  - **Đúng mốc `5:45`:** Bạn nhìn màn hình `d watch 10` của TV2 và nhắc nhỏ:
    > *"5 phút 45 — chuẩn bị chốt phần scale-out để sang dừng tải và failover."*
  - **Đúng mốc `6:00`:** Nếu member thứ 3 chưa `ONLINE`, bạn mở sẵn cửa sổ Video 1 ([seg05_tv2_6b7b.mp4](file:///D:/trg/cloud/prj/campuslink/video/edited/seg05_tv2_6b7b.mp4)) để TV2 chuyển sang phương án video và tiến hành `d load-stop`, `d hm7`, `d alarm-off` trong khung `6:00–6:25`.

---

### ĐOẠN 3 (`6:25 – 7:50`, 85 giây) — TV4 bấm Probe Failover & Chuyển lời cho TV2

- **Điều kiện trước khi bấm:** TV2 đã chạy xong `d alarm-off` và thấy dòng `PASS: both alarms disabled and actions empty.`
- **Thao tác của TV4 tại `6:25`:**
  1. Đưa cửa sổ **PowerShell** của bạn ra **nửa trái màn hình** (để nửa phải màn hình là cửa sổ SSH `tv2` của Hoàng).
  2. Bấm **Enter** chạy lệnh đã gõ sẵn:
     ```powershell
     .\ops\demo\demo-laptop.ps1 failover <slug-moi> 75
     ```
  3. Ngay khi dòng mẫu `#1 PASS HTTP=302` hiện lên (`~6:27`), bạn nói **câu dẫn 10 giây** dưới đây rồi nhường bàn phím cho TV2 gõ `d fail-stop` và `d fail-start` ở nửa phải màn hình.

- **Lời thoại của TV4 (`~10 giây`, nói rõ và gọn):**
  > *"Tiếp theo là kiểm thử chịu lỗi khi mất một App VM. Từ máy ngoài Internet, em chạy script gửi probe HTTPS mỗi giây vào short link trong 75 giây; đồng thời Hoàng sẽ dừng nóng App VM A để quan sát Octavia OVN chuyển lưu lượng sang App VM B."*

- **Output sẽ chạy tự động trên cửa sổ PowerShell của bạn trong 75 giây:**
  ```text
  Monitoring https://s.44-198-215-187.sslip.io/<slug-moi> for up to 75 seconds.
  [2026-11-30T...] #1 PASS HTTP=302 time=0.412s redirect=... curl_exit=0
  [2026-11-30T...] #2 PASS HTTP=302 time=0.398s redirect=... curl_exit=0
  ...
  Samples: 75
  ```
  > [!NOTE]
  > Nếu trong khoảng 6–10 giây trước khi OVN health monitor chuyển member A sang `ERROR` có xuất hiện 1–2 dòng `FAIL` / timeout (`curl_exit=28`), **giữ nguyên màn hình và giải thích đúng thực tế**: đó là cửa sổ phát hiện lỗi của TCP health monitor (~9,5 giây trong biên bản đo 18/11), ngay sau khi member A sang `ERROR` thì các request tiếp theo đều trả `PASS HTTP=302` qua member ở AZ-B.

---

### ĐOẠN 4 (`7:50 – 8:35`, 45 giây) — TV4 phát Video Scale-in `3 → 2`

- **Thao tác của TV4 tại `7:50`:**
  1. Bấm chuyển sang **Cửa sổ Video 1** ([seg05_tv2_6b7b.mp4](file:///D:/trg/cloud/prj/campuslink/video/edited/seg05_tv2_6b7b.mp4) đã đặt sẵn con trỏ ở **`01:05`**).
  2. Bấm **Play** (Spacebar).
  3. Chỉ chuột vào 3 vị trí trên video khi nói:
     - Góc đồng hồ UTC ngày `2026-11-21` (`15:58Z → 16:04Z`).
     - Bảng Alarm: `cpu_low` chuyển sang `alarm` lúc `16:04:22Z`.
     - Bảng Heat events (`scale_in SIGNAL_COMPLETE` lúc `16:04:38Z`) và Octavia LB thu từ 3 member về 2 member `ONLINE` (`10.20.0.195`, `10.20.0.102`).

- **Lời thoại của TV4 (`~22 giây`, khoảng 60 chữ):**
  > *"Trong lúc chờ App A hoàn tất khôi phục, em xin chiếu bản ghi ngày 21/11 của chiều tự động thu hẹp từ 3 về 2 App VM. Sau khi dừng tải khoảng 5 phút 43 giây, lúc 16:04:22 UTC, `cpu_low` dưới 25% trong 3 bucket liên tiếp đã tự chuyển sang `ALARM`, gọi Heat `scale_in` xóa 1 VM ở AZ-B và đưa Octavia LB về lại đúng 2 member `ONLINE` lúc 16:04:57 UTC. Nhóm dùng bản ghi có ngày cho chiều thu hẹp để không phải chờ 6 phút cooldown trong 10 phút bảo vệ."*

---

### ĐOẠN 5 (`8:35 – 9:10`, 35 giây) — TV4 trình bày 3 Bằng chứng Vận hành nâng cao

- **Thao tác của TV4 tại `8:35`:**
  1. Chuyển sang **Cửa sổ 3 (VS Code / Trình duyệt)** — mở lần lượt **Tab A1 (Restore DR)** → **Tab A2 (Chaos)** → **Tab A3 (CI)**. Mỗi tab dừng khoảng 10 giây, chỉ đúng dòng kết luận.

- **Lời thoại của TV4 (`~32 giây`, khoảng 85 chữ):**
  > *"Về vận hành nâng cao, nhóm chuẩn bị 3 bằng chứng thực nghiệm đã chạy trên cụm:*
  > *Thứ nhất là khôi phục thảm họa 3 tầng: khôi phục từ snapshot Cinder mất 124 đến 158 giây, và khôi phục bản dump từ Swift vào cơ sở dữ liệu tách biệt chỉ mất 5,8 giây, khớp toàn bộ 5 link fixture cùng số lượt truy cập.*
  > *Thứ hai là thí nghiệm gây lỗi có kiểm soát `campus-chaos` trên stack lab riêng dưới tải 30 request/giây, tự động phát hiện lỗi sau 1,4 đến 3,6 giây, hồi phục với 0 request lỗi và lưu báo cáo JSON lên Swift.*
  > *Thứ ba là pipeline CI GitHub Actions tự động quét secret bằng `gitleaks` và quét lỗ hổng cộng SBOM bằng `Trivy` cho image Shlink khóa digest."*

---

### ĐOẠN 6 (`9:10 – 9:40`, 30 giây) — TV4 trình bày Hạng mục 8: Chi phí (Dự toán / Actual / Forecast / Credits)

- **Thao tác của TV4 tại `9:10`:**
  1. Trên cửa sổ PowerShell, bấm chạy nhanh:
     ```powershell
     .\ops\demo\demo-laptop.ps1 hm8
     ```
     *(Lệnh chạy dưới 1 giây, in ra 5 dòng cuối của `evidence/cost.csv` và đường dẫn 2 ảnh `budgets`/`credits`).*
  2. Chuyển ngay sang **Tab B1 (`20261119-FR-INF-21-aws-budgets.png`)**, **Tab B2 (`20261118-FR-INF-21-aws-credits.png`)** và **Tab B3 (`20261121-FR-INF-21-NFR-16-aws-pricing-calculator.txt`)**.

- **Lời thoại của TV4 (`~28 giây`, khoảng 80 chữ — đọc đủ 4 nhóm số có ngày):**
  > *"Cuối cùng là hạng mục 8 về chi phí, mọi con số đều gắn với nguồn và ngày đo:*
  > *Nếu vận hành liên tục 730 giờ mỗi tháng, dự toán trên AWS Pricing Calculator ngày 21/11 là **561,01 đô la/tháng** đã gồm 20% dự phòng, đặt cạnh kiến trúc AWS Managed tương đương từ **162 đến 193 đô la/tháng**.*
  > *Trong thực tế học kỳ, nhờ bật tắt 2 EC2 theo phiên ghi ở `cost.csv` và 3 lớp tự động tắt máy, tính đến ngày 18–19/11 chi phí tháng 11 mới dùng **27,34 đô la**, dự báo AWS Budgets cả tháng là **53,65 đô la** — dưới trần 70 đô la — và số dư AWS Credit ngày 18/11 còn **93,96 trên 140 đô la**.*
  > *Đã tới mốc 9 phút 40, em xin chuyển lại cho Kiên tổng kết."*

---

### ĐOẠN 7 (`9:40 – 10:00`, 20 giây) — Giao màn hình cho TV1 chốt bài

- **Thao tác của TV4 tại `9:40`:**
  - Bấm sang **Tab C1** ([acceptance.md](file:///D:/trg/cloud/prj/campuslink/docs/acceptance.md#L11-L32) — Bảng 8 hạng mục bắt buộc) và nhường ghế/mic cho TV1 nói 20 giây kết.

---

## 3. Bảng tra nhanh số liệu của TV4 (In ra giấy hoặc để cạnh bàn phím khi vấn đáp)

### 3.1. Bảng số liệu Chi phí (`FR-INF-21`, `NFR-16`)

| Nhóm số liệu | Con số chính xác | Ngày chốt | File bằng chứng trong repo | Điểm nhấn giải thích khi giảng viên hỏi |
| :--- | :--- | :--- | :--- | :--- |
| **Dự toán 24/7 (`730h/tháng`) — CampusLink 2 EC2** | **`561,01 USD/tháng`** *(công thức SRS)*<br>**`552,08 USD/tháng`** *(Calculator `0,6048$/h`)* | **21/11/2026** | `evidence/G5/20261121-FR-INF-21-NFR-16-aws-pricing-calculator.txt` | $((0{,}410 + 0{,}205) \times 730 + 18{,}56) \times 1{,}2 = 561{,}01\text{ USD}$ (`m7i.2xlarge` `$0,41/h` + `m7i.xlarge` `$0,205/h` + `150 GiB gp3` `$12` + `1 EIP` `$3,65` + `30 GiB snapshot` `$2,91` + `20%` dự phòng). |
| **Dự toán 24/7 (`730h/tháng`) — AWS Managed tương đương** | **`162,44 USD/tháng`** *(Single-AZ DB)*<br>**`193,24 USD/tháng`** *(Multi-AZ DB)* | **21/11/2026** | `evidence/G5/20261121-FR-INF-21-NFR-16-aws-pricing-calculator.txt` (Mục 3) | Gồm `ALB` + 2–3 `t3.small` + `RDS db.t4g.small` + `ElastiCache cache.t4g.small` + `S3` + `NAT Gateway` (`+20%`). Chạy 24/7 thì 2 EC2 đắt hơn ~2,9–3,5 lần vì nuôi control plane OpenStack; chạy theo phiên lab thì 2 EC2 dễ đóng băng nguyên trạng bằng `Stop/Start`. |
| **Actual theo phiên (`cost.csv`)** | **`~20,51 USD`** tiền máy EC2 (`A: 36,66h`, `B: 26,64h`, 61 dòng phiên đến 21/11) | **21/11/2026** *(cộng các phiên 22–23/11 ở #4)* | `cost.csv`, `evidence/cost.csv`, Issue `#4` | 3 lớp chống quên tắt máy: Shutdown behavior `Stop`, `campus-idle-shutdown.timer` (60 phút rảnh), `EventBridge Scheduler` (`02:00` giờ VN). |
| **Actual & Forecast trên AWS Budgets** | • Actual tháng 11: **`27,34 USD`**<br>• Forecast tháng 11: **`53,65 USD ≤ 70 USD`**<br>• 3 ngưỡng cảnh báo: **`30 / 50 / 65 USD`** (`OK`) | **19/11/2026** | `evidence/G0/20261119-FR-INF-21-aws-budgets.png` | Chênh lệch giữa tiền máy EC2 (`~20,51 USD`) và hóa đơn AWS là chi phí nền khi máy tắt (`~0,52–0,62 USD/ngày` cho 150 GiB EBS `gp3`, 1 EIP và Snapshot DLM). |
| **AWS Credits** | • Tổng cấp: **`140,00 USD`** (`100 + 20 + 20`)<br>• Số dư 22/10: **`131,38 USD`**<br>• Số dư 18/11: **`93,96 USD`** *(dự án dùng `37,42 USD` từ 22/10 đến 18/11)* | **18/11/2026** | `evidence/G0/20261118-FR-INF-21-aws-credits.png`, `docs/checklists/g0-checklist.md` | `SRS O-05` ghi 200 USD lúc lập đề cương, thực tế tài khoản được cấp 140 USD và chi trả 100% chi phí dự án (`0 USD` tiền mặt). |

---

### 3.2. Bảng số liệu Hiệu năng, Chịu lỗi & Co giãn (`NFR-01..07`, `NFR-22`)

| Hạng mục / Mã yêu cầu | Số đo thực nghiệm chính xác | Trạng thái nghiệm thu & Giải thích trung thực |
| :--- | :--- | :--- |
| **Độ trễ `p95` redirect (`NFR-01` ≤ 500 ms)** | • Qua Internet (VN → `us-east-1`, kết nối HTTPS mới): **`1.081 – 1.200 ms`** (16–17/11), **`2.635 – 2.674 ms`** (18/11)<br>• Chẩn đoán phía server (Nginx `$request_time` trên Host A): **`74 – 117 ms`** (ở 10 RPS), **`238 – 256 ms`** (ở 30 RPS ngày 16–17/11), **`596 ms`** (18/11) | **Không đạt** theo định nghĩa đo từ máy phát qua Internet `≤ 500 ms` (do RTT xuyên lục địa VN ↔ Virginia + bắt tay TCP/TLS mỗi request). Khi scale `2 → 3` app VM ngày 17/11 (`W3 → W4`), `p95` phía server giảm từ **`313 ms` xuống `189 ms`** (-39,6%). |
| **Tỷ lệ lỗi (`NFR-02` < 1%) & Error Budget (`NFR-22`)** | • Các lượt không gây lỗi: **`0% – 0,154%`** (`0` HTTP `5xx`)<br>• Lượt failover tắt nóng App A (10 RPS, 10.200 req): **`0` HTTP `5xx`**, **`2/3.015` timeout (`0,066%`)** khi A tắt → tiêu thụ **`6,63%` quỹ lỗi 1%** | **Đạt** ở mọi lượt đo. |
| **Thông lượng (`NFR-03` 10 / 30 / 60 RPS)** | • Đạt ổn định ở mức đặt **10 RPS** và **30 RPS** (thực đạt `23,7 – 28,8 RPS` qua Internet; ramp `ab` nội bộ từ Host A đạt **`32,5 – 39,54 RPS`**) | **Đạt một phần** (thiếu mức 60 RPS ổn định vì `campus-db` 1 vCPU chạm `96–98%` CPU ở ~32–39 RPS do Shlink mở ~2 kết nối PostgreSQL TLS+SCRAM mới và chạy 4 lệnh `COUNT(*)` cho mỗi visit). |
| **Failover tắt nóng App VM A (`FR-INF-20`, `NFR-07`)** | • Nova `SHUTOFF`: **`4,20 s`**<br>• Octavia OVN chuyển member A sang `ERROR`: **`9,47 s`** (chỉ 1 timeout trong cửa sổ 9,5s)<br>• Bật lại A → cả 2 member `ONLINE`: **`51,00 s`** (`0` lỗi) | **Đạt** (`evidence/G5/20261118-FR-INF-20-NFR-07-tv2-app-a-failover.txt`). |
| **Tự động co giãn `Aodh → Heat` 2 chiều `2 → 3 → 2` (`FR-INF-11`, `NFR-05`, `NFR-06`)** | Lượt 2 tối **21/11/2026** trên slug mới `tv3dc-20261121` (`ab -k -c 64`, `39,54 RPS`, CPU nhóm app đỉnh **`62,48%`**, ngưỡng giữ nguyên `60%/25%`):<br>• Tải bắt đầu `15:48:39Z` → `cpu_high` `ALARM` `15:53:22.7Z` (`+4p43s`) → VM mới `CREATE_COMPLETE` `15:53:40Z` / readiness `15:54:08Z` → `scale_out SIGNAL_COMPLETE` `15:54:12Z` → **3 member `ONLINE` `15:54:19.5Z` (`+56,8s` sau ALARM)**.<br>• Dừng tải `15:58:39Z` → `cpu_low` `ALARM` `16:04:22.6Z` (`+5p43s`) → `scale_in SIGNAL_COMPLETE` `16:04:38Z` → **2 member `ONLINE` `16:04:57.8Z` (`+35,2s` sau ALARM)**. | **Đạt một phần**: Đã chứng minh tự động cả 2 chiều `2 → 3 → 2` trên cụm thật, nhưng giữ ghi chú trung thực: (1) lượt tự động 21/11 còn thiếu mốc *"request đầu tiên tới VM mới"* (mốc này đã đo ở lượt scale tay 16/11 là `44,84 s`); (2) trên slug cũ đã tích lũy `~124k` visit (`tv4fix1`), DB 1 vCPU bão hòa trước nên CPU app chỉ lên `27,35%`. |

---

## 4. Ba bước tự tập nhanh cho bạn tối nay (chỉ mất 10 phút)

1. **Tập bấm chuỗi 3 phút cuối (`6:25 → 9:40`) với đồng hồ bấm giờ:**
   - Mở đồng hồ đếm từ `6:25`:
     - `6:25`: Gõ lệnh `hm8` / giả lập bấm `failover` + đọc to lời thoại **Đoạn 3 (10 giây)**.
     - `7:50`: Bấm `Alt + Tab` sang video `seg05_tv2_6b7b.mp4` đang dừng ở `01:05`, bấm `Space` phát video + đọc to lời thoại **Đoạn 4 (22 giây)**.
     - `8:35`: Bấm `Alt + Tab` sang VS Code/Trình duyệt, lướt 3 tab `Restore` → `Chaos` → `CI` + đọc to lời thoại **Đoạn 5 (32 giây)**.
     - `9:10`: Bấm chạy `.\ops\demo\demo-laptop.ps1 hm8`, chuyển sang 2 ảnh `Budgets` / `Credits` + đọc to lời thoại **Đoạn 6 (28 giây)**.
     - `9:40`: Mở tab `docs/acceptance.md` Mục 1 và hô *"9 phút 40, xin mời Kiên tổng kết"*.
2. **Làm quen 4 mốc tua trong `video/edited/`:**
   - `seg05_tv2_6b7b.mp4`: `00:00` (scale-out `2→3`) và **`01:05`** (scale-in `3→2`).
   - `seg03b_tv3_portal.mp4`: `00:00` (luật thiết bị), `00:42` (PDF QR), `01:12` (Check-in trực tiếp), `01:40` (Xuất CSV).
3. **Đọc 1 lượt Bảng 3.1 & 3.2 ở trên** (hoặc file [tv4-loi-thoai-video-8-va-cau-hoi-bao-ve.md](file:///D:/trg/cloud/prj/campuslink/docs/bao-cao/tv4-loi-thoai-video-8-va-cau-hoi-bao-ve.md)) để phản xạ ngay khi giảng viên hỏi về `p95 NFR-01`, `Failover NFR-07 / Error Budget`, hoặc `561,01 USD vs AWS Managed`.
