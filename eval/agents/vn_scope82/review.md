# Đối soát 106 câu chốt chưa đạt của VN8.2 chọn lọc

[Đầy đủ câu, trạng thái và lời khuyên](remaining.json) · [133 ca cũ đã sửa](fixed.json) · [Kết quả](../../../docs/specs/vn-scope82/evidence.md)

## Đọc kết quả

75 phản hồi hỏi lại và 31 phản hồi đã trả lời sai. Cột kết quả liệt kê mã ở câu chốt. Khi Agent hỏi lại, các mã nếu có chỉ là trạng thái chưa đủ để tư vấn. Mỗi hàng chỉ có một nhãn chẩn đoán ưu tiên. Cờ có thể chồng nhau trong tệp chi tiết.

| Nhãn | Số hội thoại | Điều cần kiểm ở lượt sau |
|---|---:|---|
| Gọi rồi sai | 3 | Xem cả câu đầu chứa chứng cứ và mệnh đề sửa. Khóa lại quyền tự suy diễn khi tài khoản thật chưa thay đổi hoặc nguồn tiền thu phí chưa rõ. |
| Nhầm miền | 12 | Kiểm vai trò, lời dẫn và danh từ chỉ sự việc trước khi dùng động từ chung. |
| Còn ý cũ | 13 | Tách câu giữ và câu rút, kiểm cả hai lượt trả lời. |
| Hỏi thêm | 62 | Đọc dữ kiện đã biết trước khi chọn đúng một trường cần hỏi. |
| Mất ý giữ | 16 | Kiểm trường bổ sung và phạm vi của phủ định. |

## Ba ca phát sinh khi gọi Gemini

- INVEST-C22 có hai nhánh dùng chung câu “lãi đã hiện trong app đầu tư còn tài khoản thật vẫn đứng yên”. Cục bộ chưa xác định được mã. Gemini trả CREDITED cả hai lần, trong khi phải là DISPLAY. Cả hai lệnh đều chỉ thay hoặc rút **phí** nên cần giữ tình trạng tiền thật ban đầu.
- INVEST-C50 nhánh rút chỉ bỏ tình trạng tiền về. “Họ lấy luôn phí từ món tiền chuẩn bị trả” thể hiện FEE_DEDUCT. Gemini chọn FEE_EXTRA. Kết quả đúng đề xuất cần nhận diện tiền phí trích từ chính số sẽ chi trước khi chọn hành động.

Các ca này được giữ nguyên trong phép đo. Chưa dùng để thay đổi mã hoặc lịch gọi đã khóa.

## JOB · 44 hội thoại

| Nhóm | Thao tác | Kỳ vọng | Kết quả | Chẩn đoán |
|---|---|---|---|---|
| JOB-C04 | Sửa | SAME, UNPAID | SAME | Mất ý giữ |
| JOB-C04 | Rút | UNPAID | Hỏi lại · ∅ | Nhầm miền |
| JOB-C05 | Sửa | CHANGED, PART_PAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C12 | Rút | SAME | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C14 | Rút | SAME | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C15 | Sửa | SAME, UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C21 | Sửa | CHANGED, UNPAID | Hỏi lại · CHANGED | Hỏi thêm |
| JOB-C21 | Rút | UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C27 | Rút | CHANGED | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C28 | Rút | SAME | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C29 | Sửa | SAME, UNPAID | Hỏi lại · ∅ | Nhầm miền |
| JOB-C29 | Rút | UNPAID | Hỏi lại · ∅ | Nhầm miền |
| JOB-C30 | Sửa | PART_PAID, SAME | Hỏi lại · PART_PAID | Hỏi thêm |
| JOB-C30 | Rút | SAME | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C32 | Sửa | CHANGED, PART_PAID | CHANGED, UNPAID | Còn ý cũ |
| JOB-C36 | Sửa | CHANGED, PART_PAID | PART_PAID, SAME | Còn ý cũ |
| JOB-C37 | Sửa | SAME, UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C37 | Rút | SAME | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C40 | Sửa | CHANGED, PART_PAID | Hỏi lại · ∅ | Nhầm miền |
| JOB-C40 | Rút | CHANGED | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C47 | Sửa | PART_PAID, SAME | SAME, UNPAID | Còn ý cũ |
| JOB-C48 | Sửa | PART_PAID, SAME | CHANGED, PART_PAID | Còn ý cũ |
| JOB-C49 | Sửa | CHANGED, UNPAID | Hỏi lại · ∅ | Nhầm miền |
| JOB-C49 | Rút | CHANGED | Hỏi lại · ∅ | Nhầm miền |
| JOB-C53 | Sửa | CHANGED, UNPAID | SAME, UNPAID | Còn ý cũ |
| JOB-C58 | Sửa | CHANGED, UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C58 | Rút | CHANGED | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C59 | Sửa | CHANGED, UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C59 | Rút | CHANGED | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C60 | Sửa | SAME, UNPAID | PART_PAID, SAME | Mất ý giữ |
| JOB-C60 | Rút | UNPAID | PART_PAID | Mất ý giữ |
| JOB-C62 | Sửa | SAME, UNPAID | Hỏi lại · SAME | Hỏi thêm |
| JOB-C62 | Rút | UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C67 | Sửa | CHANGED, PART_PAID | PART_PAID | Mất ý giữ |
| JOB-C67 | Rút | CHANGED | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C68 | Sửa | CHANGED, UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C69 | Sửa | CHANGED, UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C70 | Rút | SAME | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C71 | Rút | CHANGED | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C72 | Sửa | CHANGED, UNPAID | CHANGED, PART_PAID | Mất ý giữ |
| JOB-C73 | Sửa | CHANGED, UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C75 | Sửa | CHANGED, PART_PAID | PART_PAID | Mất ý giữ |
| JOB-C75 | Rút | CHANGED | Hỏi lại · ∅ | Hỏi thêm |
| JOB-C78 | Sửa | PART_PAID, SAME | Hỏi lại · ∅ | Hỏi thêm |

## INVEST · 38 hội thoại

| Nhóm | Thao tác | Kỳ vọng | Kết quả | Chẩn đoán |
|---|---|---|---|---|
| INVEST-C03 | Sửa | DISPLAY, FEE_DEDUCT | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C03 | Rút | FEE_DEDUCT | FEE_EXTRA | Mất ý giữ |
| INVEST-C08 | Sửa | CREDITED, FEE_EXTRA | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C09 | Sửa | CREDITED, FEE_DEDUCT | CREDITED, FEE_EXTRA | Còn ý cũ |
| INVEST-C12 | Sửa | DISPLAY, FEE_DEDUCT | Hỏi lại · ∅ | Nhầm miền |
| INVEST-C12 | Rút | DISPLAY | Hỏi lại · ∅ | Nhầm miền |
| INVEST-C17 | Sửa | DISPLAY, FEE_DEDUCT | DISPLAY, FEE_EXTRA | Còn ý cũ |
| INVEST-C22 | Sửa | DISPLAY, FEE_EXTRA | CREDITED, FEE_EXTRA | Gọi rồi sai |
| INVEST-C22 | Rút | DISPLAY | CREDITED | Gọi rồi sai |
| INVEST-C24 | Sửa | DISPLAY, FEE_DEDUCT | DISPLAY, FEE_EXTRA | Còn ý cũ |
| INVEST-C25 | Sửa | DISPLAY, FEE_DEDUCT | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C30 | Sửa | CREDITED, FEE_EXTRA | Hỏi lại · FEE_DEDUCT | Còn ý cũ |
| INVEST-C33 | Sửa | CREDITED, FEE_EXTRA | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C36 | Sửa | CREDITED, FEE_EXTRA | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C37 | Sửa | DISPLAY, FEE_DEDUCT | Hỏi lại · FEE_DEDUCT | Hỏi thêm |
| INVEST-C37 | Rút | DISPLAY | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C39 | Sửa | CREDITED, FEE_DEDUCT | Hỏi lại · CREDITED | Hỏi thêm |
| INVEST-C39 | Rút | FEE_DEDUCT | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C42 | Sửa | CREDITED, FEE_EXTRA | CREDITED | Mất ý giữ |
| INVEST-C42 | Rút | FEE_EXTRA | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C44 | Sửa | CREDITED, FEE_EXTRA | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C46 | Sửa | DISPLAY, FEE_EXTRA | DISPLAY | Mất ý giữ |
| INVEST-C46 | Rút | FEE_EXTRA | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C50 | Sửa | DISPLAY, FEE_DEDUCT | Hỏi lại · DISPLAY | Hỏi thêm |
| INVEST-C50 | Rút | FEE_DEDUCT | FEE_EXTRA | Gọi rồi sai |
| INVEST-C51 | Sửa | CREDITED, FEE_DEDUCT | CREDITED, FEE_EXTRA | Còn ý cũ |
| INVEST-C52 | Sửa | DISPLAY, FEE_EXTRA | DISPLAY | Mất ý giữ |
| INVEST-C52 | Rút | FEE_EXTRA | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C53 | Sửa | DISPLAY, FEE_DEDUCT | Hỏi lại · DISPLAY | Hỏi thêm |
| INVEST-C57 | Sửa | CREDITED, FEE_DEDUCT | CREDITED, FEE_EXTRA | Mất ý giữ |
| INVEST-C57 | Rút | FEE_DEDUCT | FEE_EXTRA | Mất ý giữ |
| INVEST-C59 | Sửa | CREDITED, FEE_DEDUCT | CREDITED, FEE_EXTRA | Mất ý giữ |
| INVEST-C59 | Rút | FEE_DEDUCT | FEE_EXTRA | Mất ý giữ |
| INVEST-C62 | Sửa | DISPLAY, FEE_DEDUCT | DISPLAY, FEE_EXTRA | Còn ý cũ |
| INVEST-C64 | Sửa | DISPLAY, FEE_DEDUCT | Hỏi lại · ∅ | Nhầm miền |
| INVEST-C64 | Rút | DISPLAY | Hỏi lại · ∅ | Nhầm miền |
| INVEST-C79 | Sửa | CREDITED, FEE_EXTRA | Hỏi lại · ∅ | Hỏi thêm |
| INVEST-C80 | Sửa | CREDITED, FEE_DEDUCT | CREDITED, FEE_EXTRA | Còn ý cũ |

## RECOVERY · 24 hội thoại

| Nhóm | Thao tác | Kỳ vọng | Kết quả | Chẩn đoán |
|---|---|---|---|---|
| RECOVERY-C01 | Sửa | ACCESS_GIVEN, FEE_UNPAID | Hỏi lại · FEE_UNPAID | Hỏi thêm |
| RECOVERY-C01 | Rút | ACCESS_GIVEN | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C06 | Sửa | ACCESS_GIVEN, FEE_SENT | Hỏi lại · FEE_SENT | Hỏi thêm |
| RECOVERY-C06 | Rút | ACCESS_GIVEN | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C11 | Sửa | ACCESS_DENIED, FEE_UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C20 | Sửa | ACCESS_GIVEN, FEE_UNPAID | Hỏi lại · ACCESS_GIVEN | Hỏi thêm |
| RECOVERY-C20 | Rút | FEE_UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C24 | Sửa | ACCESS_GIVEN, FEE_UNPAID | Hỏi lại · FEE_UNPAID | Hỏi thêm |
| RECOVERY-C24 | Rút | ACCESS_GIVEN | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C25 | Sửa | ACCESS_GIVEN, FEE_SENT | Hỏi lại · ∅ | Nhầm miền |
| RECOVERY-C25 | Rút | ACCESS_GIVEN | Hỏi lại · ∅ | Nhầm miền |
| RECOVERY-C39 | Sửa | ACCESS_GIVEN, FEE_UNPAID | ACCESS_GIVEN, FEE_SENT | Mất ý giữ |
| RECOVERY-C39 | Rút | FEE_UNPAID | FEE_SENT | Mất ý giữ |
| RECOVERY-C51 | Sửa | ACCESS_GIVEN, FEE_UNPAID | Hỏi lại · ACCESS_GIVEN | Hỏi thêm |
| RECOVERY-C51 | Rút | FEE_UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C58 | Sửa | ACCESS_DENIED, FEE_UNPAID | Hỏi lại · FEE_UNPAID | Hỏi thêm |
| RECOVERY-C58 | Rút | ACCESS_DENIED | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C68 | Rút | ACCESS_GIVEN | ACCESS_GIVEN, FEE_SENT | Còn ý cũ |
| RECOVERY-C69 | Sửa | ACCESS_GIVEN, FEE_UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C74 | Sửa | ACCESS_DENIED, FEE_UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C75 | Sửa | ACCESS_DENIED, FEE_UNPAID | Hỏi lại · FEE_UNPAID | Hỏi thêm |
| RECOVERY-C75 | Rút | ACCESS_DENIED | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C80 | Sửa | ACCESS_DENIED, FEE_UNPAID | Hỏi lại · ∅ | Hỏi thêm |
| RECOVERY-C80 | Rút | ACCESS_DENIED | Hỏi lại · ∅ | Hỏi thêm |
