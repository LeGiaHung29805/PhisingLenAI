# V1 · Kiểm thử nhãn tiếng Việt

[Bảng đối chiếu](trang-thai.md) · [CSV](trang-thai.csv) · [Đặc tả](spec.md) · [Cách chạy V1](README.md)

**Đạt các kiểm tra cho thay đổi giao diện** trên `feature/integration-v1` từ `8d5daf85c40d`, đích dự kiến `develop`. Chưa merge. Bản ghép có 597 tệp. Hai lượt trình duyệt dùng cùng SHA-256 danh sách tệp `2f642d34505c301c22219306fc564f8fd2efe6be2b3d6d4c67ee2acc9eabf5dc`.

## Kết quả cuối

| Phạm vi | Kết quả quan sát |
|---|---|
| TypeScript, OpenAPI, Vite và bản dựng | Đạt `typecheck`, `build` và `check-build.mjs`, gồm kiểm tra tách chế độ trình diễn. |
| Kiểm thử giao diện và hợp đồng API | 41/41 đạt, gồm 34 bài có sẵn và 7 bài mới về từ điển, mã lạ, quyền riêng tư, phiên bản và ngữ cảnh. |
| Ghép mã | 2/2 đạt. Cùng đầu vào tạo cùng danh sách tệp. Vẫn từ chối ghi đè chỉnh sửa bên ngoài và đầu vào xung đột. |
| Trình duyệt trên PostgreSQL 16 | 2/2 đạt trên Chromium và Firefox. Thử luồng đánh giá, xác minh, quản trị, mã lỗi 503, dữ liệu trống, từ chối quyền, chọn trạng thái, thay đổi quyền, xét duyệt và lọc nhật ký. Có kiểm tra tràn ngang, gồm màn hình 360 px. |
| Giải thích điểm trên PostgreSQL 18 | 1/1 đạt với gói replay nghiên cứu B1 và B3 ở 390 px và 1.440 px. Trước khi mở chi tiết chỉ thấy lời giải thích, khi mở thấy cả mã và nội dung bằng tiếng Việt. |
| Cụm HTTPS cục bộ | Kiểm tra toàn luồng đạt trên 7 tài khoản thử, 22 yêu cầu bị từ chối theo kịch bản, 0 kết nối ngoài phạm vi được phép. Đã kiểm tra 1 lần truy vết có nhật ký truy cập và thu hồi phiếu sau thử nghiệm. |
| Đối chiếu nguồn | 29 tệp lưu, 12 mục, 24 bước có nguồn trực tiếp ở mức bản nháp. Mở một ví dụ mỗi nhóm JOB, INVEST, RECOVERY để so nhãn, mã và liên kết nguồn. Không thay đổi quyền công bố. |
| Tình trạng sau kiểm thử | Bản giao diện khớp bản dựng. Hàng đợi nhật ký có 0 mục chờ, 0 mục bị cách ly, 0 lần thử lại tại thời điểm kiểm tra. |
| Bảng đối chiếu | 399 cặp phạm vi và mã, không trùng cặp. Markdown và CSV khớp với từ điển. CSV dùng UTF-8 có dấu nhận dạng để mở trong Excel. |

## Hai lỗi phát hiện khi chạy thử

- Trên Firefox, danh sách gợi ý nằm trong nhãn làm tên ô **Thao tác** dài thêm. Đã đưa danh sách ra ngoài nhãn và giữ liên kết bằng `list`. Kiểm tra lại tên ô và yêu cầu HTTP đã gửi `action=TRACE_READ`.
- Lúc đầu, mã nguyên nhân đầu vào biến mất cả trong chi tiết kỹ thuật. Đã khôi phục mã ở khu vực này và bổ sung kiểm tra lời giải thích tiếng Việt. Giữ nguyên yêu cầu ẩn mã trước khi mở chi tiết.

## Chạy lại

Theo [điều kiện môi trường](README.md), chạy từ thư mục gốc V1 sau khi cài các gói cần thiết. Biến `$pg16` và `$pg18` chỉ tới thư mục chương trình PostgreSQL tương ứng. Biến `$models` chỉ tới bộ replay nghiên cứu.

```powershell
uv run --no-project --python 3.12 python v1/assemble.py
$python = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
& $python v1/test_assembly.py
npm --prefix artifacts/runs/app/frontend run typecheck
npm --prefix artifacts/runs/app/frontend run test:api
npm --prefix artifacts/runs/app/frontend run build
Push-Location -LiteralPath artifacts/runs/app/frontend
try { node tests/check-build.mjs } finally { Pop-Location }
node --experimental-strip-types v1/status_report.mjs --check
& $python v1/verify.py browser --pg-bin $pg16
& $python v1/verify.py xai --pg-bin $pg18 --replay $models
```

Với [cụm thử riêng đã cấu hình](runtime/README.md), đặt `$env:PLA_V1_JOB_STACK = '1'`. Chạy `status`, `probe` và `journal` bằng `v1/runtime/stack.py`. Dùng đúng cụm thử, tài khoản và dữ liệu kiểm thử. Lượt này dùng mã bản dựng cụm `5543ad965a42dba01b0a1e167547c9b0111e6eccf542bbb4adeec4e8d7b3d8fc`, tính thêm tệp phục vụ giao diện.

## Giới hạn

Bài kiểm tra từ điển bao phủ nhãn khai báo, không mô phỏng từng sự cố hiếm qua giao diện. Bài kiểm thử Python có cảnh báo tương thích Starlette và httpx. Không gọi Gemini, không chạy lại đo tải hay kiểm thử toàn bộ backend cho lượt đổi nhãn. [Kết quả tải P0](p0-queue-report.md) thuộc bản trước. Việc đổi cách diễn đạt không thay đổi điều kiện phát hành của V1.
