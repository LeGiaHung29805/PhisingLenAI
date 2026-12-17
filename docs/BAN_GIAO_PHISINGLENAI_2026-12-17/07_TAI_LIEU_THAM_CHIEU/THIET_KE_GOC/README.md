> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Đặc tả PhisingLenAI

Đây là **thư mục đặc tả chính duy nhất của dự án**. Các bộ tài liệu nằm cạnh nhau để thuận tiện tìm kiếm và tiếp tục công việc.

| Thư mục | Nội dung | Nên đọc khi nào? |
|---|---|---|
| [001-phishing-assessment](001-phishing-assessment/spec.md) | Yêu cầu ban đầu, kế hoạch và công việc nền tảng | Khi cần hiểu phạm vi ban đầu và các quyết định cốt lõi |
| [002-hax-postgresql-handover](../../03_BACKEND/HANDOVER.md) | Rà 18 HAX, chức năng user/admin, hướng dẫn backend, PostgreSQL và công việc triển khai | Khi tiếp nhận phần prototype và xây ứng dụng thật |
| [v4.1](v4.1/README.md) | Bộ thiết kế gốc, kiến trúc, prototype, dữ liệu và quy trình nghiệm thu | Khi muốn xem bản thử hoặc tra tài liệu thiết kế chi tiết |

Người tiếp nhận dự án nên bắt đầu từ [file đọc đầu tiên của bộ bàn giao](../../00_DOC_DAU_TIEN.md), rồi theo [thứ tự làm P1/P2](../../01_THU_TU_LAM_P1_P2.md).

## Quy ước lưu tài liệu

- Đặc tả mới tạo tại `docs/specs/003-ten-tinh-nang/`, tiếp tục đánh số từ các bộ đang có.
- Không tạo lại thư mục `specs/` ở gốc repository.
- Các bản nằm trong bộ bàn giao là bản chép để mở độc lập; phần tham chiếu được đặt tên `THIET_KE_GOC`, không phải một thư mục đặc tả đang phát triển khác.
- Khi chỉnh cách hoạt động, cập nhật bộ đặc tả chính trước, kiểm lại prototype/SQL rồi tạo lại bộ bàn giao bằng `python scripts/build_handover_package.py` từ gốc dự án.
- Công cụ Spec Kit dùng `docs/specs/`; file `.specify/feature.json` xác định bộ đang làm. Không sửa nhầm bản chép trong gói bàn giao.
