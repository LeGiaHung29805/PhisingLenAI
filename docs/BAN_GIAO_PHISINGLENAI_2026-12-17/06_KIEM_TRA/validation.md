> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Biên bản kiểm tra bàn giao

Ngày 17/12/2026. Đây là kết quả của đợt chỉnh prototype/tài liệu/schema, không phải nghiệm thu toàn bộ backend đích.

| Kiểm tra | Kết quả thực tế |
|---|---|
| `node scripts/check_workbench.cjs` | PASS: compile JavaScript thực; dialog đổi nội dung; inline handlers Tùy chọn; route; opt-out; một ngân sách mô phỏng; MATCH/publish/revoke; feedback target/concise; E-ID; skip/critical không diễn giải |
| `uv run --locked pytest` | PASS, 1 test health đang có; chưa có nghiệp vụ backend để test |
| `npm run build` ở frontend | PASS, TypeScript + Vite build; HTML Workbench được copy theo publicDir |
| DDL `001_schema.sql` | PASS thực thi trên PostgreSQL nhúng PGlite, 32 bảng app+research |
| Seed `002_seed.sql` | PASS, 6 mẫu synthetic, 42 annotation, 26 scenario |
| `003_assertions.sql` | PASS: p1 immutable/range, evidence FK snapshot, reservation unique, claim gửi một lần, delete giữ budget, chặn self-review |
| Link Markdown/file, ID task, manifest checksum | PASS: link nội bộ tồn tại, 40 ID task liên tục, checksum seed đúng; schema và seed nhúng khớp file thực thi |
| Review OpenAPI | Đã sửa ví dụ giữ `p1.score/level` và Error `code/message_vi/trace_id/retryable`; các endpoint mới có nhãn đề xuất |

PGlite được cài tạm ngoài repository tại thư mục TEMP để kiểm SQL; không thêm dependency vào app hoặc đổi lockfile. Đây là engine PostgreSQL nhúng, không phải chỉ kiểm cú pháp. Docker CLI hiện có nhưng daemon không chạy; máy không có `psql` trên PATH. Chưa chạy PostgreSQL 18 server, concurrent nhiều connection, backup/restore, role grants hay API auth/integration.

Chưa thực hiện browser click/screenshot hoặc đánh giá bàn phím/screen-reader/mobile. Kiểm Workbench là thực thi hàm JavaScript thật với DOM tối thiểu giả lập, không thay thế kiểm UI trực quan. Chưa tải nguồn dữ liệu nghiên cứu, train/evaluate mô hình, gọi LLM thật hoặc làm HAX user study. 26 scenario là dataset nghiệm thu để implementation thực thi; regression script chỉ kiểm phần hành vi prototype đã sửa, không thực thi đầy đủ 26 ca backend.

Các gate còn lại nằm trong [quickstart.md](../05_CACH_CHAY/quickstart.md) và [tasks.md](../03_BACKEND/tasks.md). Kết luận HAX: có ma trận đủ 18 hướng dẫn, đã xử lý khoảng trống cụ thể ở thiết kế/prototype; chưa đủ bằng chứng nói đạt 18/18.

## Kết quả rà thứ hai — 17/12/2026

- PASS regression đủ 6 luồng: review/sửa câu cuối, khóa ended, q<=limit, free-text chứa bí mật/chưa rõ không tự ghi facts; feedback không gửi trùng; nhớ trình bày độc lập đóng góp; mode diễn giải ghim theo lượt; role/state/reason của quy trình tri thức; render mọi menu/submenu admin.
- PASS `node scripts/sync_workbench_dataset.cjs`: 6 URL/HTML/coverage/content hash trùng Workbench, UNKNOWN evidence rỗng, locator fixture đúng phần tử; manifest và SQL nhúng đồng bộ.
- PASS SQL schema/seed/assertions trên PGlite, vẫn 32 bảng/6 mẫu/42 annotation/26 scenario; thêm nhớ trình bày mặc định false và độc lập đóng góp mẫu.
- PASS `npm run build`, `uv run --locked pytest` (1 test health). Không phát sinh dependency app mới.
- Browser đã từ chối mở file:// theo chính sách giao thức. Không dùng cách khác để vượt chặn. Chưa có kiểm screenshot/click/accessibility thực; kết quả VM không thay thế các phép kiểm đó.

Chi tiết mọi vấn đề, U01–U11/A01–A12 và đủ 18 HAX: [prototype-audit.md](prototype-audit.md). Các task P1/P2 vẫn để chưa hoàn thành vì backend production chưa được code; không tăng mức kết luận HAX từ việc có thêm regression.

## Đợt mở trình duyệt — 17/12/2026

Đã phục vụ bản demo mới qua Vite tại `http://127.0.0.1:5173/ENG02_Workbench_Demo_2026-12-17.html` và mở được trên trình duyệt trong ứng dụng. Hạn chế file:// của lần trước không còn là tình trạng kiểm tra hiện tại của bản chạy web. Đã bấm thử sáu luồng mẫu, sửa/xác nhận/feedback, resume, duyệt/publish/revoke/MATCH, các menu/submenu admin, bộ lọc, scheduler mô phỏng, KB publish/rollback và các gate mô hình; không ghi nhận console error. Xem [biên bản dễ đọc](KET_QUA_KIEM_TRA_BAN_MOI.md) để biết đúng bước đã thử và giới hạn. Chưa thực hiện đánh giá người dùng/accessibility đầy đủ, backend thật hoặc concurrent workers.

Bản demo giữ nguyên hành vi gốc, chỉ thêm phần giới thiệu và đổi chữ hiển thị. Bộ lọc giữ original value dù label đổi; excerpt gắn data-verbatim để không bị thay nội dung trích dẫn. Regression bản gốc/bản demo và bài kiểm tra presentation đều qua. Xóa thật chỉ chạy trên dữ liệu trong VM, trên browser đã thử confirmation và cancel.

Bổ sung cuối đợt: đã quan sát screenshot trang người dùng và trang quản trị; đã mở bản mới nhất sau khi tạo lại file demo. Chưa thay thế user study hoặc đánh giá accessibility đầy đủ.
