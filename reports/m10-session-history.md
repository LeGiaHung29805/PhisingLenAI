# M10 · Xác minh, lịch sử và dữ liệu riêng

Nhánh `feature/frontend-session-history` từ `develop@3427da2`, đích `develop`. [Kế hoạch](../docs/KE_HOACH_TICH_HOP.md) · [T018–T022](../docs/specs/002-hax-postgresql-handover/tasks.md) · [API](../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [React](../frontend/src/features/verification/README.md)

## Bằng chứng theo tính năng

| Chức năng | Kiểm chứng |
|---|---|
| T018 · Tùy chọn | Ghim lời mời khi tạo lượt. Tách đồng ý diễn giải khỏi yêu cầu từng lượt, ghi nhớ, hiển thị ngắn gọn và đóng góp. Xung đột tải lại tùy chọn trước khi sửa tiếp. Tắt diễn giải hủy quyền chưa dùng |
| T019 · Lịch sử | Phân trang theo thời điểm và UUID, gồm các dòng cùng thời điểm. Kiểm khác chủ, quá 30 ngày, 410 khi phát lại và từ chối tạo lại UUID đã xóa |
| T019 · Xóa | Xóa phần xác minh giữ P1. Xóa lượt dọn nội dung và tách thông tin góp ý. Hai worker, hai yêu cầu xóa hàng loạt chồng nhau, thử lại cùng khóa, tạo mới sau cutoff, lỗi tệp, khôi phục tác vụ và PURGE |
| T020 · Góp ý | Kiểm chủ, mã bằng chứng của lượt, câu đã hỏi và hướng dẫn sau khi kết thúc. Chặn loại sai, trường thừa và gửi trùng. HTTP 202 chỉ xác nhận vào hàng chờ |
| T021 · Xác minh | Kiểm câu ngắn, phủ định, Không rõ, sửa và bỏ qua có xác nhận. Mất phản hồi sau commit, phát lại cùng khóa, tải lại đúng câu, thay đổi đồng thời nhận 409 rồi đọc bản mới. Chỉ gửi lựa chọn. Không lộ điểm thử nghiệm |
| T022 · Giao diện | Tài khoản trống, bật tắt quyền, rút gọn chi tiết, góp ý E01, hủy xóa, xóa riêng phiên, không mời lại sau khi tải lại, xóa một lượt và theo dõi xóa toàn bộ |

[Kiểm thử API và PostgreSQL](../tests/integration/test_history.py) · [Xóa lúc chờ đầu nhận mô phỏng](../tests/integration/test_advice.py) · [Kịch bản trình duyệt](../frontend/tests/browser.mjs) · [Máy chủ thử](../frontend/tests/test_assessment_browser.py)

## Kiểm thử cục bộ

- `uv run --locked --group ml pytest` đạt **460/460 trên từng bản PostgreSQL 16 và 18**, không bỏ qua ca nào. M10 thêm 28 ca lịch sử, góp ý, nâng cấp, xóa và một ca xóa cả lượt trong khi đang chờ đầu nhận Agent.
- [Frontend](../frontend/tests/assessment.test.mjs) đạt 31/31 ca với `npm --prefix frontend run test:api`. Đã cài theo lockfile, kiểm tra kiểu và client sinh từ OpenAPI, build, chạy ba bộ Workbench và kiểm tra tách demo.
- Dùng cụm PostgreSQL riêng trên 16 và 18, chạy `uv run --locked --group ml pytest -q frontend/tests/test_assessment_browser.py`. Mỗi lượt thử có 25 ảnh được kiểm tự động bằng axe, gồm 12 ảnh M10 từ Chromium 1440 px và Firefox 360 px. Dùng HTTPS, OIDC thử nghiệm, hai tiến trình API và dữ liệu tổng hợp. Phần gửi lại sau mất phản hồi dùng đúng khóa ban đầu. Trình duyệt không lưu token, URL hay câu trả lời vào kho ứng dụng.
- Kiểm nâng cấp có dữ liệu từ 0009 lên 0010 và chạy lại. Kiểm khôi phục bằng cơ sở dữ liệu mẫu trên PostgreSQL 16 và 18. Sáu ca sao lưu và khôi phục logic trên PostgreSQL 15 đạt. [CI](../.github/workflows/checks.yml) dùng công cụ sao lưu cùng phiên bản container 16 và 18.
- [Phát lại B1/B3](../tests/integration/test_model_replay.py) trên từng bản 16 và 18 dùng 12 lượt B1 và 12 lượt B3 của run 016, giữ nguyên P1, E-ID và XAI khi thu hồi nguồn. Không đưa tệp riêng hoặc trọng số vào Git. Kiểm thử hồi quy XAI trên trình duyệt chạy riêng.

## Vận hành và giới hạn

Cần nâng cấp [0010](../migrations/versions/0010_history.py), cấp lại quyền API và worker rồi cấu hình lịch [dọn dữ liệu](../src/phisinglenai/persistence/README.md). Xóa hàng loạt xử lý bất đồng bộ. Nếu không có worker, yêu cầu còn chờ. Tệp lỗi vẫn nằm trong hàng đợi để thử lại. Trước khi phục hồi cần đối chiếu sổ xóa và quyền đã dùng sau mốc sao lưu. Không thử trực tiếp với dữ liệu người dùng.

Giữ đầu nối LLM thật tắt. Chưa triển khai dịch vụ, chưa mở test ML cuối hoặc đánh giá với người tham gia. Phần duyệt góp ý và dashboard thuộc M11. Tự điều chỉnh cách trình bày theo góp ý và tổng hợp thẻ chỉ thực hiện ở các task sau. Bộ kiểm thử Python còn cảnh báo tương thích TestClient với httpx.
