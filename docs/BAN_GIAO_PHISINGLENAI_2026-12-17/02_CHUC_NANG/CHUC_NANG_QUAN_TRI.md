> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Chức năng dành cho quản trị viên

Mở [bản thử mới](../01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html), bấm **Quản trị**. Trang quản trị có đường dẫn riêng, `ENG02_Admin_Dashboard_2026-12-17.html`. Lịch sử, phản hồi, trạng thái duyệt và phát hành được chia sẻ trong phiên trình duyệt. Các số liệu mẫu và vai trò phục vụ mô phỏng quy trình. Đăng nhập và kiểm tra quyền ở máy chủ là hạng mục backend.

| Khu vực | Quản trị viên làm gì? | Hiện bản thử làm được gì? |
|---|---|---|
| Tổng quan | Xem số lượt, lỗi, mức cảnh báo và việc chờ xử lý | Có số liệu mẫu, lọc theo thời gian và mở trang liên quan |
| Người dùng | Tìm các mã người dùng và xem lượt kiểm tra liên quan | Có danh sách mẫu và xem lịch sử; chưa khóa tài khoản hoặc cấp quyền thật |
| Giám sát hệ thống | Tìm lượt kiểm tra, xem từng bước và lý do lỗi | Có tìm kiếm, lọc, phân trang, nhật ký và các trường hợp lỗi mẫu |
| Nguồn cảnh báo | Xem tài liệu nào được dùng làm hướng dẫn | Có xem, duyệt hoặc trả lại nguồn mẫu; chưa đọc nguồn trên Internet |
| Quản lý hướng dẫn | Soạn nội dung, gửi duyệt, phát hành hoặc trở lại bản trước | Có đủ các bước minh họa; chọn đúng vai người soạn, người duyệt, người phát hành |
| Đề xuất từ các lượt thử | Xem nhóm thông tin đã được người dùng cho phép đóng góp | Có tạo mẫu chờ duyệt; chỉ lấy các lựa chọn đã xác nhận, không đưa địa chỉ website hay câu gõ tự do vào mẫu |
| Duyệt và phát hành mẫu | Kiểm tra nội dung, chọn Duyệt rồi Xuất bản | Phải đổi đúng vai và ghi lý do; mẫu mới chỉ được dùng sau khi phát hành |
| Thu hồi mẫu | Dừng dùng hướng dẫn có vấn đề | Phải ghi lý do; lời khuyên từ mẫu đó không được dùng tiếp khi mở lại kết quả cũ |
| Thu thập định kỳ | Bật hoặc dừng việc kiểm tra nguồn được phép | Lặp nguồn giả sau 30 giây khi trang quản trị đang mở, ghi nhận nội dung trùng và đồng bộ lịch sử thu thập |
| Phản hồi | Xem góp ý của người dùng và phần được góp ý | Nhận rà soát được từng góp ý; chưa có bước xử lý hồ sơ thật |
| Quản lý cách đánh giá | Kiểm tra các điều kiện trước khi thử cách đánh giá mới | Có các ô xác nhận và các bước mở thử; chưa huấn luyện hoặc đổi công cụ đánh giá thật |
| Theo dõi phần hỏi đáp | Xem câu trả lời, mẫu hướng dẫn đã dùng và lượt soạn lời khuyên | Có thử bình thường, chờ quá lâu và tắt soạn lời khuyên; không gọi dịch vụ bên ngoài |
| Kiểm tra 18 điều về trải nghiệm | Xem cách bản thử giải thích, hỏi thêm, cho sửa, cho dừng và báo thay đổi | Có danh sách đối chiếu; chưa phải bằng chứng đã đạt đủ 18 điều với người dùng thật |

## Cách thử quy trình duyệt

1. Vào người dùng → Tùy chọn → bật **Đóng góp mẫu đã lọc cho các lượt thử sau**.
2. Chọn **Link rút gọn**, trả lời ba câu và xác nhận xem lời khuyên.
3. Vào quản trị → Quản lý hướng dẫn → Đề xuất mới.
4. Chọn vai **Người duyệt** ở thanh trên, bấm Duyệt, nhập lý do và xác nhận.
5. Chọn vai **Người phát hành**, bấm Xuất bản, nhập lý do và xác nhận.
6. Tạo lượt mới với cùng tình huống và câu trả lời để xem mẫu phù hợp được dùng.
7. Về quản trị, thu hồi mẫu; mở lại kết quả để kiểm tra lời khuyên từ mẫu đã được thay bằng hướng dẫn chung.

## Thứ tự cần làm tiếp

**Ưu tiên 1:** đăng nhập và quyền thật; lưu dữ liệu; xử lý lỗi; duyệt, phát hành và thu hồi an toàn; trả lời đúng người; giữ nguyên đánh giá ban đầu.

**Ưu tiên 2:** làm báo cáo dễ đọc, kiểm tra nguồn theo lịch, tổng hợp mẫu có kiểm soát và đánh giá chất lượng với người sử dụng. Không tự dùng góp ý làm kết luận đúng/sai hoặc tự phát hành hướng dẫn mới.
