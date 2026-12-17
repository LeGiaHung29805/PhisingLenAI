> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Feature Specification: Bàn giao HAX và hệ thống đánh giá có truy vết

**Feature Branch**: Giữ checkout hiện tại; không tạo/chuyển nhánh trong đợt này.

**Created**: 2026-12-17

**Status**: Đặc tả sẵn sàng triển khai; không phải hệ thống đã hoàn thành.

**Input**: Rà prototype theo 18 HAX, chỉnh thiếu sót, bàn giao từng chức năng user/admin, lưu trữ và dataset, chia ưu tiên P1/P2.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Kiểm tra và hiểu cảnh báo (Priority: P1)

Người dùng gửi URL/bản sao để biết dấu hiệu, phạm vi và bước kiểm tra độc lập.

**Why this priority**: Giá trị cốt lõi; phải có cảnh báo trước mọi hội thoại.

**Independent Test**: Chạy ca URL_ONLY và HTML hợp lệ bằng bản mô hình đã nghiệm thu, xem căn cứ và giới hạn.

**Acceptance Scenarios**:

1. Given đầu vào có quyền và mô hình khả dụng, When kiểm tra, Then ghi đúng một đánh giá ban đầu, mỗi căn cứ trỏ đúng bản chụp.
2. Given hai yêu cầu cùng chủ/khóa/nội dung, When xử lý đồng thời, Then nhận cùng kết quả; khác nội dung phải báo xung đột.
3. Given không còn mô hình hợp lệ, When kiểm tra, Then báo chưa đánh giá được; không tự hiện rủi ro thấp.

### User Story 2 - Xác minh có kiểm soát và quản lý dữ liệu riêng (Priority: P1)

Người dùng được bỏ qua, sửa lời khai, xem hướng dẫn, tiếp tục lịch sử, xóa và tùy chọn phạm vi hỗ trợ.

**Why this priority**: Tránh khuyến nghị sai nguồn, ép tương tác và tiết lộ dữ liệu.

**Independent Test**: Dùng một đánh giá có sẵn, xác nhận/sửa câu, tải lại/tiếp tục và bỏ qua; kết quả ban đầu giữ nguyên.

**Acceptance Scenarios**:

1. Given sự kiện mới YES rồi sửa NO, When xác nhận, Then thay facts hiệu lực, loại lời khuyên phụ thuộc, giữ điểm ban đầu.
2. Given lượt đã dùng quyền diễn giải rồi timeout, When mở lại hoặc hai tab gửi cùng lúc, Then không gửi lần hai.
3. Given người dùng khác, When đọc/xóa/trả lời lượt, Then không lộ sự tồn tại/nội dung.
4. Given tắt đóng góp hoặc mời xác minh, When tạo lượt mới, Then tôn trọng lựa chọn và vẫn có cảnh báo/hướng dẫn.

### User Story 3 - Quản trị an toàn tối thiểu (Priority: P1)

Người có quyền kiểm nguồn, duyệt/phát hành/thu hồi, điều tra lỗi và quay lui bản không đạt.

**Why this priority**: Pilot cần khả năng chặn lời khuyên và mô hình lỗi ngay.

**Independent Test**: Soạn bản nháp từ nguồn được duyệt; người khác duyệt; phát hành; thu hồi; xem lại kết quả cũ.

**Acceptance Scenarios**:

1. Given tác giả bản nháp, When tự duyệt, Then bị chặn; nội dung đổi sau duyệt phải duyệt lại.
2. Given nguồn đã thu hồi, When đọc hướng dẫn mới hoặc cũ, Then không dẫn nguồn đó, có hướng dẫn chung và lý do.
3. Given hai người phát hành trên cùng phiên bản, When đồng thời xác nhận, Then chỉ một người thắng, người kia nhận xung đột.

### User Story 4 - Dữ liệu và thí nghiệm tái lập (Priority: P1)

Nhóm nghiên cứu tiếp nhận nguồn có quyền, gán nhãn, chia tập chống trùng và đánh giá trên cùng bản chụp.

**Why this priority**: Hệ thống không có độ tin cậy thực nếu chỉ dùng điểm minh họa.

**Independent Test**: Kiểm manifest/split trước train, phát hiện miền hoặc cụm nối bắc cầu giao tập.

**Acceptance Scenarios**:

1. Given nhóm/hash giao giữa các tập, When chuẩn bị fit, Then dừng và chỉ ra mẫu vi phạm.
2. Given nhãn chưa biết hoặc mẫu tổng hợp, When chọn train, Then không coi chưa biết là âm và không đưa fixture vào train.
3. Given hai lịch sử chat khác nhau trên cùng snapshot, When trích đặc trưng ban đầu, Then feature và dự đoán ban đầu giống nhau.

### User Story 5 - Cải tiến có kiểm chứng (Priority: P2)

Nhóm vận hành tổng hợp mẫu đủ ngưỡng, lên lịch nguồn và đánh giá trải nghiệm/HAX theo người tham gia.

**Why this priority**: Phụ thuộc dữ liệu, quyền và hệ thống nền đã ổn định.

**Independent Test**: Duyệt/publish một nhóm đủ điều kiện, kiểm truy xuất, thu hồi; báo đúng số đo và phần thiếu.

**Acceptance Scenarios**:

1. Given mẫu hiếm/chưa xuất bản/hết hạn, When truy xuất, Then không đưa vào hướng dẫn.
2. Given góp ý khó hiểu và cho phép ghi nhớ, When mở lượt sau, Then dùng cách trình bày ngắn; có thể tắt lại.
3. Given chỉ có replay tổng hợp, When viết báo cáo, Then không tuyên bố đã đạt 18/18 với người dùng thật.

### Edge Cases

HTML 2 MiB và 2 MiB+1; request quá trần; URL chứa secret/userinfo; HTML script/instruction độc hại; revoked khi đang xem kết quả; OTP phủ định; UNKNOWN; điểm ngay biên; khác chủ; session cũ; xóa rồi replay; mất kết nối sau giữ chỗ; worker chết sau gửi; thiếu số mẫu để báo chỉ số; nhóm liên thông quá lớn; source đổi quyền dùng.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001 (US1)**: Chỉ nhận URL hợp lệ và đầu vào bổ sung có quyền, mô tả phần thiếu, không mở trang đáng ngờ thay người dùng.
- **FR-002 (US1)**: Mỗi lượt thành công có một kết quả ban đầu bất biến, phiên bản và căn cứ truy được; retry cùng khóa không tạo thêm.
- **FR-003 (US2)**: Cho Có/Không/Không rõ, xác nhận tự do, sửa và bỏ qua; phân biệt tự khai với quan sát.
- **FR-004 (US2)**: Giới hạn câu theo mức ban đầu; chỉ số ngữ cảnh không thay điểm hoặc mức chính thức.
- **FR-005 (US2)**: Diễn giải tối đa một lần/lượt xuyên retry/resume/đồng thời; khi không đủ điều kiện dùng mẫu.
- **FR-006 (US2)**: Chỉ chủ lượt được xem/tiếp tục/xóa; tùy chọn và hậu quả rõ ràng; phản hồi xác định được đối tượng.
- **FR-007 (US3)**: Tách tác giả/người duyệt, phát hành cặp tri thức/câu hỏi, lưu quyết định và cho thu hồi ngay.
- **FR-008 (US3)**: Quản trị xem dữ liệu đã che, lỗi trước kết quả, phiên bản, số lượt diễn giải thực và độ mới số liệu.
- **FR-009 (US4)**: Nguồn/nhãn/nhóm/tập/lần chạy có xuất xứ; chặn rò rỉ, dữ liệu sau dự đoán và fixture vào train.
- **FR-010 (US5)**: Chỉ mẫu đã tổng hợp đủ điều kiện, duyệt, xuất bản, còn hạn mới được dùng lại; không chuyển lời khai giữa các ca.
- **FR-011 (US5)**: Mọi kết luận đáp ứng HAX có ca kiểm tra và bằng chứng đúng loại, nêu rõ phần chưa đo.

### Key Entities

Chủ thể/quyền/tùy chọn; snapshot; đánh giá/căn cứ/nhãn dự đoán; phiên/lời khai có phiên bản; quyền diễn giải; hướng dẫn; tri thức/câu hỏi/bản phát hành; phản hồi; kiểm toán; nguồn/mẫu/nhãn chuẩn/nhóm/tập/lần nghiên cứu; tình huống nghiệm thu.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% ca kiểm bất biến giữ nguyên điểm ban đầu, không lộ dữ liệu khác chủ, không dẫn căn cứ sai snapshot.
- **SC-002**: Không ca retry/đồng thời/timeout/resume nào vượt một lần gửi diễn giải; 100% skip/tắt diễn giải có 0 lần gửi mới.
- **SC-003**: 100% nguồn thu hồi bị chặn khi đọc mới/đọc lại trong bộ nghiệm thu.
- **SC-004**: Mọi chức năng user/admin có đầu vào, quyền, đầu ra, lỗi, ưu tiên và ca nghiệm thu trong tài liệu bàn giao.
- **SC-005**: Cả 18 HAX có ánh xạ hành vi/ca kiểm; mọi điểm chưa đủ bằng chứng được công khai.
- **SC-006**: Mọi lần chạy nghiên cứu truy được nguồn, nhóm/tập, phiên bản và seed; không có giao nhóm/hash trước fit.

## Assumptions

- P1/P2 ưu tiên độc lập với điểm cùng tên; admin an toàn tối thiểu là ưu tiên P1.
- Đích là website URL/HTML tĩnh VI/EN; DL và đa phương thức theo gate nghiên cứu v4.1.
- Tiếp tục hệ thống hiện có; không giả backend/mô hình đã triển khai. Thời hạn lưu trong plan là mặc định kỹ thuật có thể cấu hình.
- Phản hồi và mẫu tổng hợp không mặc nhiên cấp quyền huấn luyện; cần thẩm định nguồn và nhãn riêng.
