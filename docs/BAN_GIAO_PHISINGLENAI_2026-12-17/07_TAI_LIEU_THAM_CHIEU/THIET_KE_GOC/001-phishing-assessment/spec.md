> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Đánh giá website và xác minh bằng chứng

PhisingLenAI · Đặc tả làm việc ngày 15/12/2026 · Phạm vi v4.1. [Bộ tài liệu gốc và hợp đồng OpenAPI](../../README.md#tài-liệu-thiết-kế)

## Người dùng và tình huống nghiệm thu

| Story | Mục tiêu | Tình huống kiểm tra độc lập |
|---|---|---|
| US1 · Ưu tiên 1 | Người dùng gửi URL, tùy chọn bản HTML để xem đánh giá ban đầu, phạm vi và bằng chứng | Với URL hợp lệ, không có HTML và có bundle B1 đã duyệt, hệ thống ghi một P1 và hiển thị nguồn URL_ONLY. Gửi lại cùng khóa, cùng nội dung và chủ thể trả về kết quả đã ghi. |
| US2 · Ưu tiên 2 | Người dùng trả lời câu hỏi theo ngữ cảnh và nhận hướng dẫn có căn cứ | Với assessment đã có P1, xác nhận câu trả lời lưu SELF_DECLARED. Đọc lại assessment cho thấy P1 ban đầu giữ nguyên. |
| US3 · Ưu tiên 2 | Nhóm ML huấn luyện, đánh giá và tái lập kết quả từ manifest | Với bộ mẫu có hai bản thuộc cùng nhóm miền nhưng bị xếp vào hai tập, bước kiểm trước train dừng và chỉ ra nhóm xung đột. |
| US4 · Ưu tiên 3 | Quản trị viên duyệt tri thức, quản lý phiên bản mô hình, tra trace và phản hồi | Bản nháp chưa xuất hiện khi truy xuất. Sau khi xuất bản, lượt mới có thể dùng phiên bản đó. Thu hồi giữ lịch sử của các lượt đã hoàn tất. |

## Yêu cầu chức năng

- **FR01–04 (US1)**. Chấp nhận URL HTTP(S) và tối đa một nguồn bổ sung là HTML hoặc snapshot tham chiếu có quyền truy cập. Đọc nội dung tĩnh và ghi phạm vi URL, DOM, text cùng lý do thiếu. HTML vượt 2 MiB được bỏ qua và xét nhánh B1 với trạng thái hạ cấp.
- **FR05–06 (US1, US3)**. Luật B0 và mô hình đọc cùng snapshot. B1 dùng URL, B3 kết hợp theo phạm vi hỗ trợ. Đầu ra gồm điểm đã hiệu chuẩn, nhãn và bằng chứng có thể truy lại. Khi hết bundle hợp lệ, trả lỗi dịch vụ. B4 thuộc nhánh thực nghiệm shadow.
- **FR07–09 (US2)**. Chọn route bằng điểm P1 trước làm tròn. Hiển thị cảnh báo ban đầu trước khi mời xác minh. Cho phép sửa trước xác nhận hoặc kết thúc phiên. Giữ nguồn của dữ kiện người dùng khai.
- **FR10–11 (US2)**. Tạo lời khuyên từ dữ kiện, phiên bản tri thức và căn cứ đã ghim. P2 chỉ dùng để đối chiếu shadow. Mỗi assessment online dùng tối đa một lần gọi LLM cho diễn giải; khi có mẫu phù hợp hoặc timeout, dùng lời khuyên theo mẫu.
- **FR12–14 (US4)**. Lưu trace đã che, phản hồi, lịch sử duyệt, xuất bản và thu hồi. Thao tác quản trị có kiểm quyền. Ghim phiên bản đang dùng cho từng lượt.
- **ML01 (US3)**. Tách bài toán nhị phân và đa nhãn. Lưu manifest, nhóm miền/cụm nội dung, seed, split, phiên bản schema, bundle và calibration. Loại đặc trưng phát sinh sau P1 trước khi fit.

## Ca biên và thước đo chấp nhận

1. Cùng khóa nhưng payload thay đổi trả 409. Trong mọi ca retry thành công, số P1 đã ghi cho assessment bằng một.
2. HTML quá giới hạn bộ đọc có thể hạ cấp nếu URL dùng được. Body bị từ chối ở lớp vận chuyển trả 413. Thiếu mô hình hợp lệ trả 503.
3. Với mọi evidence được công bố, người kiểm thử tra được snapshot, nguồn và locator. Khi thiếu bằng chứng, UI thể hiện dữ liệu thiếu.
4. Trong trace của mỗi assessment online, số lần gọi LLM từ 0 đến 1. Dữ kiện của hai người dùng cùng URL vẫn thuộc hai phiên riêng.
5. Giao nhóm giữa train, calibration, validation và test bằng rỗng. Báo riêng số ca hạ cấp và tỷ lệ đủ dữ liệu khi đọc chỉ số mô hình.

## Thực thể và phạm vi

Snapshot, assessment, evidence, phiên xác minh, phiên bản tri thức và lần huấn luyện là các thực thể chính. Các con số chất lượng ML cần được đo bằng dữ liệu thực nghiệm. Bản Workbench là dữ liệu minh họa cho luồng giao diện.
