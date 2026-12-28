# M7 · Kiểm chứng phiên xác minh

Nhánh `feature/backend-verification-context` xuất phát từ `develop@fa8f044` và đề nghị tích hợp vào `develop`. [Hướng dẫn API và vận hành](../src/phisinglenai/verification/README.md) · [Kế hoạch](../docs/KE_HOACH_TICH_HOP.md) · [Hợp đồng](../docs/specs/002-hax-postgresql-handover/contracts/api.md)

## Điều đã kiểm tra

| Tình huống | Kết quả |
|---|---|
| Mở cùng lượt từ hai tab | Cùng ID phiên, cùng ID câu đang chờ, một lần tính lượt. Hai worker nhận hai câu trả lời khác nhau ở cùng phiên bản trả một 200 và một 409. React đọc lại đúng phiên sau xung đột |
| Trả lời và xác nhận P0 cùng lúc | Một bên ghi thành công. Bên kia đọc lại qua GET assessment. Gửi lặp cùng nội dung không thêm câu trả lời hoặc tăng lượt |
| Chỉnh sửa và rút | Sửa khi phiên đang mở tạo bản ghi mới, không tăng số câu và hủy lời khuyên cũ. Đề xuất chưa xác nhận không thành dữ kiện. Rút một ý không làm sống lại giá trị cũ |
| Điểm thử nghiệm | Ca tổng hợp P1 bằng 0,58 cho P2 bằng 0,88 với R03 và R01 độc lập, 0,76 nếu chỉ lặp thông tin thúc ép trên trang. Sửa cả hai về NO đưa P2 về 0,58. P2 trả cho người dùng luôn null |
| Nguồn và quyền | Khác chủ 404, khóa tài khoản 403, thiếu xác thực 401, vượt quota 429. Thu hồi nguồn chặn ghi và ẩn nội dung phụ khi đọc lại. Vẫn đọc được P1 và xóa được phiên |
| Xóa và khôi phục | Xóa lời khai, đề xuất, lời khuyên và dữ kiện dẫn xuất. Giữ P1 và ngân sách đã dùng. Lệnh PURGE độc lập còn sau khi xóa vật lý, khôi phục DB, ngắt trước commit và phát lại. Worker bỏ qua sự kiện cũ, giới hạn năm lần thử |
| Giám sát | Trace thao tác gắn trace gốc, không chứa câu trả lời, khóa lặp hay token. Có audit xóa và số liệu từng đợt dọn. Quyền worker tách khỏi API |

## Kết quả cục bộ

- [Python](../tests/integration/test_verification.py) đạt 344/344 trên từng phiên bản PostgreSQL 16 và 18, gồm 33 ca tích hợp M7 và [8 ca tính điểm](../tests/test_verification_policy.py). Chạy `uv run --locked --group ml pytest` với `CONTEXT_TEST_DSN` trên cụm thử được phép tạo DB và role.
- [Khôi phục](../tests/integration/test_assessment_persistence.py) có cả lượt cũ và lượt có XAI. Kiểm tra lệnh PURGE sau khôi phục và chạy dọn lần hai. Máy cục bộ dùng bản sao vật lý trên PostgreSQL 16 và 18. Bộ ba kiểm tra Logical Dump đạt trên PostgreSQL 15 với `PG_TEST_BIN`. [CI](../.github/workflows/checks.yml) dùng đúng công cụ PostgreSQL 16 và 18 trong container.
- Frontend đạt 27/27 ca qua `npm --prefix frontend run test:api`, kiểm kiểu, build, ba bộ Workbench và kiểm tra gói demo tách riêng. [Trình duyệt](../frontend/tests/test_assessment_browser.py) dùng HTTPS, OIDC thử nghiệm, Chromium, hai tiến trình Uvicorn và PostgreSQL. Kịch bản M7 gửi lệnh qua API từ hai tab và kiểm tra React đọc lại. Bộ hồi quy XAI chạy Chromium và Firefox.
- [Phát lại riêng](../tests/integration/test_model_replay.py) với trọng số nghiên cứu 016 đã kiểm tra hash trên từng bản PostgreSQL 16 và 18. Mỗi bản có 12 lượt B1 và 12 lượt B3. So sánh toàn bộ kết quả trước và sau khi mở phiên, trả lời UNKNOWN khi được hỏi và đọc lại. P1, phiên bản, XAI và E-ID giữ nguyên trên 24/24 lượt. CI không nhận các tệp riêng này.

## Giới hạn

Đây là kiểm tra tích hợp trên DB tạm và nguồn tri thức thử nghiệm. Chưa đưa vào môi trường phục vụ hoặc cài lịch dọn. Release tri thức thật cần quy trình M8. M7 dùng hướng dẫn chung tại chỗ, không gọi LLM, không nhập hai nhánh nghiên cứu Agent/RAG. Tư vấn M9, màn hình hỏi đáp, lịch sử và xóa toàn bộ lượt M10 còn riêng. Không huấn luyện, không mở tập kiểm thử cuối và không thay đổi quyết định phát hành mô hình.
