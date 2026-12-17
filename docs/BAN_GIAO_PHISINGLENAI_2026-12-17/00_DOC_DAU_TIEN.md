# Bắt đầu từ đây — Bàn giao PhisingLenAI

Ngày chốt: 17/12/2026. Đây là bộ tài liệu và bản thử dành cho người tiếp nhận dự án.

## Mở theo thứ tự này

1. **Xem sản phẩm:** mở [bản thử mới](01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html), bấm **Các phần mới**. Có cả phần người dùng và quản trị.
2. **Hiểu từng việc:** đọc riêng [chức năng người dùng](02_CHUC_NANG/CHUC_NANG_NGUOI_DUNG.md) và [chức năng quản trị](02_CHUC_NANG/CHUC_NANG_QUAN_TRI.md).
3. **Biết việc nào làm trước:** đọc [thứ tự P1/P2](01_THU_TU_LAM_P1_P2.md). Đi theo thứ tự của tài liệu này; không làm theo số thứ tự các nhóm việc cũ một cách máy móc.
4. **Bắt đầu viết phần xử lý:** đọc [hướng dẫn backend](03_BACKEND/00_HUONG_DAN_BACKEND.md), rồi tra [bản thiết kế đầy đủ](03_BACKEND/HANDOVER.md) và [danh sách 40 việc](03_BACKEND/tasks.md).
5. **Tạo chỗ lưu dữ liệu:** đọc [hướng dẫn PostgreSQL](04_POSTGRESQL/00_HUONG_DAN_POSTGRESQL.md). Các file tạo bảng, thêm mẫu và kiểm tra nằm cùng thư mục đó.
6. **Chạy và kiểm:** làm theo [hướng dẫn chạy từ thư mục bàn giao](05_CACH_CHAY/00_CHAY_TU_GOI.md), đối chiếu [kết quả đã kiểm trên trình duyệt](06_KIEM_TRA/KET_QUA_KIEM_TRA_BAN_MOI.md).

## Trong gói có gì?

| Thư mục | Nội dung |
|---|---|
| `01_PROTOTYPE/` | Bản thử mới, Workbench gốc để đối chiếu; mở được mà không phải tải thư viện |
| `02_CHUC_NANG/` | Hai tài liệu riêng: người dùng và quản trị |
| `03_BACKEND/` | Cách viết phần xử lý, quy định trao đổi dữ liệu, yêu cầu, kế hoạch và 40 việc cần làm |
| `04_POSTGRESQL/` | Thiết kế dữ liệu, 32 bảng, dữ liệu mẫu và các câu kiểm tra |
| `05_CACH_CHAY/` | Lệnh chạy rõ nơi thực hiện, kết quả mong đợi và cách kiểm tra |
| `06_KIEM_TRA/` | Những bước đã thử, đối chiếu 18 hướng dẫn trải nghiệm và chương trình kiểm tra |
| `07_TAI_LIEU_THAM_CHIEU/` | Tài liệu gốc về sản phẩm, cách đánh giá, dữ liệu và kiến trúc để tra sâu hơn |

## Đã có và chưa có

**Đã có:** bản thử hoạt động bằng dữ liệu giả; mô tả chức năng; kế hoạch xây dựng; thiết kế PostgreSQL; 6 mẫu trang, 42 ô nhãn và 26 tình huống kiểm tra. Các luồng chính đã được thử trên trình duyệt, xem biên bản để biết từng bước cụ thể.

**Chưa có:** phần xử lý nghiệp vụ thật nối với PostgreSQL, đăng nhập và kiểm tra quyền thật, công cụ đánh giá đã được huấn luyện và kiểm chứng trên dữ liệu nghiên cứu. Không dùng sáu mẫu giả để tuyên bố độ chính xác của sản phẩm.

P1/P2 trong lộ trình có nghĩa là **ưu tiên làm trước/làm sau**. Trong tài liệu kỹ thuật còn có hai điểm cùng tên: **điểm P1** là đánh giá ban đầu, **điểm P2** là điểm tham khảo sau khi hỏi thêm. Hai cách gọi này không phải một.

## Mã nguồn nằm ở đâu?

Gói này chứa tài liệu, bản thử và SQL; **không phải bản sao toàn bộ mã nguồn dự án**. Khi viết ứng dụng thật, dùng repository PhisingLenAI gốc. Nếu đang đọc gói ngay trong dự án, mã nguồn nằm ở gốc dự án, phía trên hai cấp: `../../src/`, `../../frontend/`, `../../phisingml/`.

Các đường dẫn mã như `src/phisinglenai/...` trong tài liệu đều tính từ **gốc dự án**, không tính từ thư mục tài liệu. Nếu gửi riêng gói này cho người kế nhiệm, cần gửi kèm repository hoặc quyền truy cập repository; không gửi `.env`, mật khẩu hay dữ liệu riêng.

## Cách giữ bộ bàn giao không bị lệch

Bộ này là bản chốt tại ngày bàn giao. Khi sửa dự án, sửa tài liệu gốc trước rồi tạo lại gói bằng `python scripts/build_handover_package.py` từ gốc dự án. Công cụ sẽ dừng nếu phát hiện bản bàn giao đã bị sửa riêng, để tránh ghi đè mất ghi chú của người tiếp nhận.

Từ thư mục gói, chạy `python KIEM_TRA_GOI_BAN_GIAO.py` để kiểm file có đủ và nội dung có bị thay đổi so với bản chốt hay không. Danh sách nguồn và mã kiểm tra nằm trong [DANH_MUC_TEP.json](DANH_MUC_TEP.json).

Đặc tả chính được gom tại [mục lục đặc tả nguồn](07_TAI_LIEU_THAM_CHIEU/THIET_KE_GOC/README.md) của dự án. Các tài liệu trong gói này là bản chép để đọc và chạy độc lập; tra hướng dẫn chung khi cần sửa bản nguồn.
