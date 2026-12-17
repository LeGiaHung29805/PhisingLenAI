> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Giao diện assessment

Nhận URL và HTML tùy chọn, hiển thị coverage, P1 và E-ID. Hiển thị riêng lỗi 503 khi chưa có bundle hợp lệ.

Gọi backend qua `frontend/src/services/`. Kiểm cả trạng thái đang tải, thành công và lỗi theo [hợp đồng HTTP](../../../../THIET_KE_GOC/001-phishing-assessment/contracts/README.md).
