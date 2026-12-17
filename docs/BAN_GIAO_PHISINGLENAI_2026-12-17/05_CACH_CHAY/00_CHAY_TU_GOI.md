# Cách chạy từ thư mục bàn giao

Các lệnh dưới đây giả định bạn đang đứng trong thư mục `BAN_GIAO_PHISINGLENAI_2026-12-17`. Thư mục này có thể được chép sang máy khác; không dùng đường dẫn cố định trên máy người bàn giao.

## 1. Xem prototype

Mở trực tiếp [ENG02_Workbench_Demo_2026-12-17.html](../01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html) bằng trình duyệt. File này không cần cài thư viện, không cần khóa dịch vụ và không cần PostgreSQL để xem thử.

Nếu muốn mở bằng địa chỉ web trên máy, cài Python rồi chạy:

```powershell
python -m http.server 8766 --bind 127.0.0.1 --directory ./01_PROTOTYPE
```

Sau đó mở `http://127.0.0.1:8766/ENG02_Workbench_Demo_2026-12-17.html`. Chỉ phục vụ trên máy đang dùng. Dừng bằng Ctrl+C ở cửa sổ chạy lệnh. Nếu cổng đã được dùng, chọn cổng khác và đổi địa chỉ tương ứng.

## 2. Xem chức năng theo người sử dụng

1. Bấm **Các phần mới** để xem những thay đổi.
2. Thử sáu mẫu có sẵn, không dùng dữ liệu riêng.
3. Thử sửa câu cuối trước xác nhận, bỏ qua, góp ý và lịch sử.
4. Sang quản trị, làm theo [cách thử quy trình duyệt](../02_CHUC_NANG/CHUC_NANG_QUAN_TRI.md#cách-thử-quy-trình-duyệt).
5. Đối chiếu [biên bản kiểm tra](../06_KIEM_TRA/KET_QUA_KIEM_TRA_BAN_MOI.md). Không coi chức năng mô phỏng là đăng nhập, lưu dữ liệu hay đánh giá thật.

## 3. Kiểm tra bộ bàn giao

Python đủ để kiểm file trong gói:

```powershell
python KIEM_TRA_GOI_BAN_GIAO.py
```

Nếu có Node.js 22 trở lên, chạy thêm các phép kiểm hành vi:

```powershell
node ./06_KIEM_TRA/scripts/check_workbench.cjs
node ./06_KIEM_TRA/scripts/check_workbench.cjs ./01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html
node ./06_KIEM_TRA/scripts/check_workbench_demo.cjs
```

Kết quả mong đợi là các dòng báo kiểm tra thành công, không có lỗi. Các phép kiểm chương trình không thay thế việc xem giao diện hoặc thử hệ thống thật.

## 4. Chạy PostgreSQL

Đọc [hướng dẫn riêng](../04_POSTGRESQL/00_HUONG_DAN_POSTGRESQL.md); chạy 001 → 002 → 003 trên database thử mới. Không cần tạo người dùng quản trị mặc định hoặc đặt mật khẩu chung trong SQL. Phần đăng nhập thật là một việc của P1.

## 5. Chạy mã nguồn ứng dụng

Cần repository gốc; gói này không chứa toàn bộ mã nguồn. Đọc [README dự án được lưu kèm](../07_TAI_LIEU_THAM_CHIEU/README.md) và [hướng dẫn kỹ thuật gốc](quickstart.md). Lệnh trong hai tài liệu đó thực hiện tại **gốc repository**, không chạy từ thư mục bàn giao. Hiện ứng dụng chỉ có trang mở tài liệu và kiểm tra trạng thái; các chức năng thật còn phải viết theo lộ trình P1/P2.
