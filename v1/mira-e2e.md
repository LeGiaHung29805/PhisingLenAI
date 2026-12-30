# Kiểm thử Mira và V1 trên máy Windows

Đã kiểm tra bản ghép cục bộ của `feature/frontend-vee-hax` và `fix/backend-b3-html-coverage@38d6c0c` trên nền `develop@57fe68b`. [Cách khởi động và chạy lại](runtime/README.md). Chỉ dùng dữ liệu tổng hợp với PostgreSQL 15, OIDC cục bộ và mô hình replay. Không sử dụng tập test cuối.

| Phạm vi | Kết quả |
|---|---|
| [API và quyền](runtime/probe.mjs) | Bảy tài khoản đăng nhập thành công, chặn 22 yêu cầu sai quyền. Không ghi nhận yêu cầu mạng ngoài. Trace có 11 bước đã che dữ liệu. Lượt đọc được kiểm toán và phiếu thử đã thu hồi. |
| Mô hình | So sánh 12 lượt URL và 12 lượt có HTML với tham chiếu theo tuyến, sai số không quá 0,000001. Sáu lượt có HTML dùng lại B1. Trang 129 byte có liên kết nhận HTML_INSUFFICIENT, chỉ dùng URL với điểm khoảng 9,52% trên mẫu thử. Mẫu có ô mật khẩu vẫn đi B3. |
| [Mira và lịch sử](runtime/mira-check.mjs) | Khôi phục phiên, thêm, sửa, rút dữ kiện tiếng Việt. Xóa từ thẻ cũ nhận 409 và tải lại phiên. Xóa phần xác minh giữ nguyên điểm và căn cứ. Xóa riêng lượt thử rồi kiểm tra 404. Kiểm tra danh sách và đăng xuất trên điện thoại. |
| Góp ý và quản trị | Góp ý theo E-ID nhận 202. Hỗ trợ tìm đúng mã và duyệt. Kiểm tra thẻ, lịch nguồn và hồ sơ duyệt qua API. Đối chiếu trạng thái và mã băm báo cáo trước khi tải một lần trong môi trường tách biệt. |
| Kho nguồn | Đã khắc phục lỗi 503 do API trỏ sang worktree thiếu kho riêng. Xác minh 29 tệp, 27 tệp có trích dẫn, 12 mục và 24 bước DIRECT_DRAFT. Đây là hồ sơ chờ duyệt. |
| Hồi quy | 35 kiểm thử API frontend, typecheck, build và kiểm tra tách demo đạt. Hai bài trình duyệt với mô hình giả lập và một bài replay mô hình thật đạt trên cụm HTTPS hai worker riêng, gồm Chromium và Firefox. |

## Giới hạn

- Chưa kiểm tra nhà cung cấp bên ngoài, thu thập nguồn Internet, danh tính sản xuất và CI PostgreSQL 16/18 của hai nhánh. Lệnh E2E chặn chế độ Gemini. Số lượt gửi LLM trong phép kiểm bằng 0.
- Ba cảnh báo cũ P95_B1, OUTBOX_AGE và COLLECTOR_STALE vẫn mở. P95_B1 từng ghi nhận 276 ms trên 382 mẫu. Sau khởi động lại, OUTBOX_AGE và COLLECTOR_STALE về NORMAL, hàng đợi không có mục chờ, P95_B1 còn INSUFFICIENT. Các bài chức năng trên không chứng minh đã đạt ngưỡng độ trễ. Giữ lịch sử cảnh báo để người vận hành đối chiếu.
- Không đưa tệp nguồn riêng, tài khoản, khóa, gói mô hình, nhật ký hay ảnh phiên vào Git.
