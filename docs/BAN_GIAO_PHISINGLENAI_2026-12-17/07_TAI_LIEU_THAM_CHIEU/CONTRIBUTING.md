> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Bắt đầu đóng góp

1. Chạy [hướng dẫn local](README.md#bắt-đầu-sau-khi-clone). Kiểm tra health và build trước khi sửa.
2. Chọn một task trong [backlog](THIET_KE_GOC/001-phishing-assessment/tasks.md), tra package tương ứng trong [bản đồ chức năng](docs/DEVELOPMENT.md) và đọc README ngay trong package đó.
3. Tạo nhánh cho thay đổi. Dùng fixture giả hoặc dữ liệu đã được phép chia sẻ khi minh họa lỗi. Bổ sung ca kiểm tra cho hành vi vừa thay đổi.
4. Trong PR, ghi task, hành vi trước/sau và lệnh kiểm chứng. Với thay đổi ML, ghi dataset revision, split và run_id; với thay đổi UI, đính kèm ảnh màn hình khi thích hợp.

## Dùng Spec Kit

Với tính năng mới, gọi `$speckit-specify` trong Codex, nêu người dùng, kết quả mong muốn và đường dẫn tài liệu v4.1 liên quan. Rà `spec.md`, dùng `$speckit-clarify` nếu cần chốt hành vi, sau đó chạy `$speckit-plan` và `$speckit-tasks`. Dùng `$speckit-analyze` để tìm điểm lệch trước khi triển khai. Các quyết định cần tái sử dụng nằm trong [nguyên tắc dự án](.specify/memory/constitution.md).

Để tiếp tục baseline hiện có sau khi clone, đặt biến môi trường PowerShell `$env:SPECIFY_FEATURE_DIRECTORY = 'docs/specs/001-phishing-assessment'` trong phiên chạy script Spec Kit, hoặc nêu rõ đường dẫn thư mục này khi gọi skill trong Codex.
