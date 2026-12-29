# Chạy V1 trên máy Windows

[Đặc tả kết nối](../spec.md) · [Báo cáo P0](../p0-report.md) · [Kết quả hệ thống](../p0-evidence.json) · [Kết quả HTTPS](../runtime-evidence.json)

## Mở bản đã cài

Chạy từ gốc worktree `feature/integration-v1`. Bản trên máy này dùng `%LOCALAPPDATA%\PhisingLenAI\v1-stack`. Chỉ dùng dữ liệu tổng hợp. Hai mô hình B1, B3 chỉ được phép chạy replay. Không nhập thông tin cá nhân, khóa, mật khẩu thật hoặc HTML của người dùng.

```powershell
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry status
& $py $entry open
```

- Nếu máy vừa khởi động lại, dùng `& $py $entry start` rồi kiểm tra `status`. Muốn mở quản trị, dùng `& $py $entry admin`. Hai lệnh mở trình duyệt kết thúc khi đóng cửa sổ.
- Tài khoản thử được tạo riêng trên từng máy. Xem `logins.json` trong thư mục riêng nói trên. `member` và `second` có quyền người dùng. `support` xem giám sát. `audit` xem kiểm toán. `editor`, `review`, `release` đảm nhiệm ba bước quản lý KB. Cùng chủ máy quản lý các tài khoản thử này, nên chưa có phê duyệt độc lập của con người.
- Dùng `open` hoặc `admin` để Chromium tin đúng khóa chứng thư của máy thử trong một hồ sơ tạm. Không cài CA vào Windows. Trình duyệt thông thường có thể báo chứng thư tự ký khi truy cập trực tiếp. Thời hạn chứng thư là 60 ngày.
- Dừng bằng `& $py $entry stop`. Lệnh dừng các tiến trình đã lưu đúng PID và thời điểm tạo, sau đó đóng cụm PostgreSQL riêng. Dữ liệu và tài khoản vẫn ở trên đĩa. Không đưa thư mục riêng, log, tệp sao lưu hoặc ảnh phiên thật vào Git.
- Thử giao diện theo đường `probe` trong [bài HTTPS](probe.mjs). Mở một URL trong `models/reference.json` có tuyến VERIFY. Chọn **Bắt đầu xác minh**, **Bổ sung hoặc rút dữ kiện**, **Tuyển dụng**. Thử “Tôi ứng tuyển, tôi đã ứng một nửa tiền cọc.”, “Đính chính, tôi chưa chuyển tiền cọc.”, “Xin xóa phần tiền đặt cọc đã chuyển.”. Xem kỹ mã và xác nhận từng lượt. Quyền xem trace chi tiết cần phiếu từ bàn cấp quyền riêng. `probe` tự cấp phiếu thử ngắn hạn và thu hồi khi kết thúc.

## Cài mới trên máy thử trống

Đọc [bản ghim và cách tạo ứng dụng](../README.md) để lắp mã nguồn, cài Python, frontend và đúng Chromium trước. Cần PostgreSQL 15 trong `%ProgramFiles%\PostgreSQL\15\bin`, Node 22.19 và Python 3.12. Dùng `$models` trỏ đến thư mục replay 016 có đủ hai gói nghiên cứu cùng `calibration.json`, `reference.json`. Không chạy `init` vào thư mục đã có dữ liệu.

```powershell
Push-Location -LiteralPath v1/runtime
npm ci --ignore-scripts
Pop-Location
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry init --models $models
uv pip install --target artifacts/runs/p0/compiler ziglang==0.13.0
& $py $entry compile
& $py $entry bootstrap
& $py $entry status
```

Hai dòng cài Zig và biên dịch là tùy chọn. Nếu chưa biên dịch, đường NumPy được giữ nguyên. Khi đã bật, bản chạy kiểm SHA-256 của tệp C và thư viện. Dừng trước khi biên dịch lại. `bootstrap` dùng trình duyệt đăng nhập qua OIDC, tạo bản KB thử khi môi trường chưa có phiên bản hiện hành và làm nóng cả hai tiến trình API. Khi chạy lại, yêu cầu khớp bản đã cấp. Nếu đã có một bản khác, công cụ dừng. Không thay đổi con trỏ phát hành hiện hữu. Khi thay mã, dừng, lắp lại, chạy `build` rồi `start`.

| Cổng trên 127.0.0.1 | Vai trò | Cách kiểm |
|---|---|---|
| 18443 | React đã build, TLS, proxy cùng nguồn, luân phiên hai API | `open`, `admin` và `probe` |
| 18444 | Issuer OIDC nội bộ, code và PKCE, ký RS256, lưu phiên trong SQLite | Đăng nhập qua trang của issuer, kiểm issuer, audience, client và API từ chối sai quyền |
| 18445, 18446 và tùy chọn 18448–18451 | Hai đến sáu tiến trình Uvicorn, HTTP nội bộ, cùng DB và kho snapshot | `status` đọc readiness riêng, `probe` đọc lại từ gateway |
| 18447 | PostgreSQL riêng, SCRAM, schema 0012 | Kiểm thư mục dữ liệu, revision và heartbeat |

`webapp` phục vụ HTTP. `observer` thu số liệu mỗi 30 giây. `cleaner` xử lý hết hạn, xóa lịch sử và hàng đợi. `archiver` chỉ có quyền trên các cột cần cho việc dọn snapshot. `editorial` chạy tạo đề xuất thẻ và kiểm lịch nguồn. Vòng bảo trì chạy khi khởi động và mỗi 15 phút, thử lại sau 60 giây nếu lỗi. Danh sách cho phép thu thập công khai đang rỗng. `status` kiểm phiên bản build, trạng thái API, issuer, DB, heartbeat dưới 90 giây và kết quả bảo trì gần nhất. Khi lập cụm mới, cần chờ vòng bảo trì đầu hoàn thành.

## Kiểm thử vận hành

```powershell
& $py $entry probe
& $py $entry capacity
& $py $entry restore
```

1. `probe` tạo dữ liệu kiểm thử mới qua HTTPS. Có kiểm quyền chéo, xem trước, ghi lại, nguồn khớp mã, tình huống không chắc, trace, audit, thu hồi phiếu và kiểm dấu thử trong bốn bảng. Tệp `probe.json` chỉ chứa số đếm và mã.
2. `capacity` ghi kết quả theo số tiến trình vào `capacity-N.json`. Lệnh `& $py $entry scale --workers 4` chuyển cụm đang chạy sang bốn tiến trình. Có thể chọn 2, 4, 6 trên cùng máy. Gateway tạm dừng trong lúc đổi số tiến trình. Tránh đổi khi đang có phiên thao tác. Phép đo dùng tài khoản thử, mỗi mô hình làm nóng 12 lượt, sau đó chạy lần lượt 60 yêu cầu ở mức 1, 10 và 30 đồng thời. Đo từ client tới hết phản hồi qua HTTPS. Mỗi yêu cầu có khóa mới. Kiểm đủ 60 assessment khác nhau và sai số P1 tối đa 0,000001 ở từng mức. Không dùng lúc người khác đang thử nghiệm trên cùng máy.
3. `restore` chạy bảo trì, dùng `pg_dump` và `pg_restore` trên database tạm có tên ngẫu nhiên cùng cụm. Chạy lúc không có người thao tác. So hai DB, đọc lại từng đối tượng qua hàm kiểm digest, nạp hai bundle, kiểm nguồn KB và số dòng trace, audit, ngữ cảnh, tư vấn. Sau khi so khớp, bản sao nhận hai tín hiệu P0 trùng, kiểm còn một incident. Thêm sai lệch trong bản sao và yêu cầu cổng phục hồi chặn. Kết thúc sẽ xóa riêng DB cùng thư mục tạm của lần thử. Không có bản sao dự phòng lưu ngoài máy. SQLite của issuer, khóa ký và bí mật không nằm trong bài phục hồi.
4. `maintain` chạy ngay một vòng bảo trì theo chính sách thời hạn. `work.json` ghi số bản đã áp dụng, sự kiện cũ bị bỏ qua, lỗi và số chờ. Xem `observer.log` trong thư mục riêng để chẩn đoán. Khi thiếu mẫu hoặc không có chi phí thực, giữ trạng thái `INSUFFICIENT`.

Các lệnh trên chỉ dành cho cụm thử được tạo bởi [stack.py](stack.py). Chúng không đọc DSN hay khóa Gemini từ phiên làm việc. Cần cấu hình môi trường đích riêng, quy trình duyệt nguồn và mô hình phù hợp trước khi triển khai bên ngoài máy.

## Lưu bằng chứng

Dùng [trình tổng hợp kiểm thử](../receipts.py) với bốn thư mục `api` PG16, `api` PG18, `browser` và `xai`, thêm `--out v1/p0-evidence.json` để giữ bằng chứng cũ. [Trình tổng hợp hạ tầng](proof.py) đọc các kết quả `probe`, `restore`, `capacity` của ba cấu hình trong hồ sơ máy. Chạy thêm `v1/verify.py burst` với cùng các tham số như `api` ở [hướng dẫn ghép](../README.md). Thu lần lượt ba thư mục của đường NumPy PG18, native PG18, native PG16, rồi truyền theo đúng thứ tự cho `v1/runtime/proof.py`. Mỗi lượt phải có `suite.json` báo đạt và đủ sáu tải phân tích cộng một tải SUPPORT.

Để bật thử native cho `verify.py`, đặt `PLA_REPLAY_TREES` thành đường dẫn tuyệt đối tới `trees.dll` đã biên dịch trong hồ sơ máy, `PLA_REPLAY_SHA256` bằng trường `module` của `native.json` cùng hồ sơ. Chỉ dùng thư viện do chính máy biên dịch từ [trees.c](trees.c). Mở PowerShell mới không có hai biến này khi đo đường NumPy. `stack.py` đọc hai giá trị từ cấu hình riêng, không cần đặt biến thủ công khi mở ứng dụng.
