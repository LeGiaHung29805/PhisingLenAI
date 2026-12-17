> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Chạy và đối chiếu

1. Khởi động hai terminal theo [README](../../README.md#bắt-đầu-sau-khi-clone). Mở trang Vite, kiểm tra dòng “API đã kết nối”.
2. Gọi `curl http://127.0.0.1:8000/api/v1/phishing/health`. Mong đợi HTTP 200 và `{"status":"ok"}`.
3. Mở Workbench, chọn mẫu “Link rút gọn”, hoàn tất xác minh và xem lịch sử ở khu vực quản trị. Dùng [hướng dẫn của prototype](../../docs/specs/v4.1/README.md) để thử nhánh MATCH và timeout trên dữ liệu giả.
4. Khi triển khai từng story, kiểm lại ca độc lập trong [spec](spec.md) bằng backend và UI thực. Ghi bundle, snapshot, phiên bản và trace tương ứng vào bằng chứng PR. Kết quả Workbench chỉ kiểm tra hành vi mô phỏng.
