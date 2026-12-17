> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Kế hoạch triển khai PhisingLenAI

Ngày 15/12/2026 · [Đặc tả](spec.md) · [Quyết định thiết kế](research.md)

## Nền tảng và ranh giới

FastAPI trên Python 3.12–3.13 phục vụ HTTP. React, TypeScript và Vite cung cấp frontend. `uv.lock` và `frontend/package-lock.json` cố định dependency. Pytest kiểm tra backend, TypeScript và Vite kiểm tra bản build. Hiện chạy được health và Workbench ngoại tuyến. Lưu trữ vật lý, xác thực và triển khai production là các hạng mục cần thiết kế trước khi cung cấp endpoint nghiệp vụ.

## Thứ tự bàn giao

1. Chốt quyền truy cập, hợp đồng, bất biến ghi dữ liệu và fixture tĩnh. Chuẩn bị tập dữ liệu và baseline ML song song với phát triển bộ đọc snapshot.
2. Hoàn thành một lượt US1 từ URL/snapshot đến P1 và evidence với bundle B1 được duyệt. Đo coverage, số lần hạ cấp, lỗi và độ trễ theo nhánh. Sau đó bổ sung B3 và đa nhãn.
3. Dùng assessment đã ghi để phát triển Gate 2 và UI xác minh. Ghim phiên bản câu hỏi, tri thức và policy. Kiểm thử đồng thời với ngân sách diễn giải một lượt.
4. Thêm màn hình quản trị, trace, duyệt và rollback. Chỉ mở stage DL và đa phương thức theo điều kiện thực nghiệm trong tài liệu 06.

## Đối chiếu nguyên tắc

[Mô hình dữ liệu](data-model.md) xác định P1 bất biến, nguồn evidence và nhóm split. [Hợp đồng tích hợp](contracts/README.md) quy định điểm nối FE/API. [Bản đồ module](../../docs/DEVELOPMENT.md) chỉ vị trí implementation. Sau thiết kế, kiểm lại bốn nguyên tắc qua [các ca xác minh](quickstart.md) và bằng chứng từng PR.
