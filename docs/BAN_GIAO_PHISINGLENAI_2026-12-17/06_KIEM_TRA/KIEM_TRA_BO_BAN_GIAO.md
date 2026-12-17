# Kiểm tra bộ bàn giao

Ngày 17/12/2026. Phạm vi: kiểm gói tài liệu, prototype và SQL sau khi gom lại; không phải kiểm backend mới.

| Việc kiểm tra | Kết quả |
|---|---|
| Đường dẫn trong Markdown | Các link nội bộ đều trỏ đến file/thư mục có trong gói |
| Nội dung các file theo danh mục | Có danh sách mã kiểm tra để nhận biết file thiếu hoặc bị thay đổi |
| File prototype và SQL được chép | Giữ nguyên nội dung file nguồn tại thời điểm chốt |
| SQL nhúng trong tài liệu | Đã đồng bộ với schema/seed đi kèm, gồm quyền ghi nhớ trình bày tách khỏi đóng góp mẫu |
| Dữ liệu mẫu | Mã kiểm tra của seed khớp danh mục dữ liệu mẫu |
| Chép riêng sang thư mục khác | Đã chạy lại công cụ kiểm gói và ba lệnh Node từ bản chép riêng; không cần dựa vào đường dẫn dự án cũ |
| Luồng prototype gốc và mới | Các phép kiểm tự động trong gói chạy thành công với cả hai bản |
| Câu chữ bản mới | Kiểm được việc giữ nguyên nội dung trích dẫn, chữ HTML và giá trị bộ lọc |
| Tệp riêng tư | Không đưa `.env`, mật khẩu, thư viện đã cài hoặc dữ liệu người dùng vào gói |

Thực hiện lại từ gốc gói theo [hướng dẫn chạy](../05_CACH_CHAY/00_CHAY_TU_GOI.md). Công cụ chỉ đọc/kiểm file, không kết nối mạng và không xóa database.

Đã thử luồng trên trình duyệt trước khi đóng gói; xem [biên bản bản mới](KET_QUA_KIEM_TRA_BAN_MOI.md). File HTML trong gói là bản chép nguyên nội dung từ bản đó. Gói này chưa được dùng để kiểm PostgreSQL server hoặc nhiều người dùng cùng thao tác; đó vẫn là điều kiện trước khi sử dụng sản phẩm thật.
