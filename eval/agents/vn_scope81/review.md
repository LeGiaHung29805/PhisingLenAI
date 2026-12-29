# Rà soát đề VN8.1 sau khi chấm

Cột bản khóa ghi trạng thái ở câu chốt khi cho phép gọi Gemini. Có thể chỉ có mã nội bộ trong trường hợp hỏi lại. Cột sau sửa ghi kết quả hồi quy cục bộ. Không gộp hai phép đo. Mục đầu ưu tiên những câu còn mã cũ ở bản khóa.

Mỗi nhánh được xếp một nhóm chẩn đoán ưu tiên. Xem [trạng thái và diễn biến](after_review.json), [chấm từng câu](diagnostics.json) và [mã phân loại](diagnose.py) để đối soát các lỗi cùng xuất hiện.

## Còn mã cũ ở câu chốt (42)

| Cặp | Gọi | Thao tác nhận được | Mã cần có | Câu chốt bản khóa | Dấu hiệu chính | Sau sửa |
|---|---|---|---|---|---|---|
| [INVEST-B17 · rút](input.json#L1482) | Không | IGNORE | CREDITED | ANSWER · CREDITED, FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B21 · sửa](input.json#L4114) | Không | IGNORE | CREDITED, FEE_EXTRA | ANSWER · DISPLAY, FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B22 · rút](input.json#L4917) | Không | IGNORE | FEE_DEDUCT | ANSWER · CREDITED, FEE_DEDUCT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B41 · sửa](input.json#L3923) | Không | IGNORE | CREDITED, FEE_DEDUCT | ANSWER · DISPLAY, FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Sai · DISPLAY, FEE_DEDUCT |
| [INVEST-B49 · rút](input.json#L2137) | Không | IGNORE | CREDITED | ANSWER · CREDITED, FEE_DEDUCT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B49 · sửa](input.json#L946) | Không | RETRACT | CREDITED, FEE_EXTRA | ANSWER · FEE_DEDUCT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B55 · rút](input.json#L299) | Không | IGNORE | FEE_EXTRA | ANSWER · DISPLAY, FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B57 · sửa](input.json#L3180) | Không | RETRACT | CREDITED, FEE_DEDUCT | ANSWER · FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B62 · rút](input.json#L2712) | Không | RETRACT | FEE_DEDUCT | ANSWER · DISPLAY | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [INVEST-B62 · sửa](input.json#L4807) | Không | IGNORE | CREDITED, FEE_DEDUCT | ANSWER · DISPLAY, FEE_DEDUCT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B66 · rút](input.json#L3449) | Không | RETRACT | FEE_DEDUCT | ANSWER · DISPLAY | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [INVEST-B77 · sửa](input.json#L4229) | Không | IGNORE | CREDITED, FEE_EXTRA | ANSWER · CREDITED, FEE_DEDUCT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B78 · rút](input.json#L4252) | Không | IGNORE | DISPLAY | CLARIFY · FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B02 · sửa](input.json#L48) | Có | PENDING | SAME, UNPAID | ANSWER · CHANGED, PART_PAID | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [JOB-B04 · rút](input.json#L3193) | Không | IGNORE | SAME | ANSWER · CHANGED, UNPAID | Không nhận đúng thao tác sửa hoặc rút | Sai · CHANGED |
| [JOB-B08 · sửa](input.json#L2217) | Có | PENDING | SAME, UNPAID | ANSWER · CHANGED, UNPAID | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [JOB-B18 · rút](input.json#L4830) | Có | IGNORE | UNPAID | CLARIFY · CHANGED | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B19 · rút](input.json#L1067) | Không | IGNORE | CHANGED | ANSWER · CHANGED, UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B33 · rút](input.json#L2942) | Không | IGNORE | UNPAID | ANSWER · SAME, UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B34 · sửa](input.json#L515) | Có | PENDING | SAME, UNPAID | ANSWER · CHANGED, UNPAID | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [JOB-B41 · rút](input.json#L82) | Có | PENDING | SAME | CLARIFY · PART_PAID | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B41 · sửa](input.json#L2821) | Có | PENDING | SAME, UNPAID | CLARIFY · PART_PAID | Còn dữ kiện cũ sau xử lý thao tác | Hỏi lại |
| [JOB-B53 · sửa](input.json#L3217) | Không | IGNORE | CHANGED, PART_PAID | ANSWER · PART_PAID, SAME | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B55 · sửa](input.json#L2207) | Có | PENDING | CHANGED, UNPAID | ANSWER · CHANGED, PART_PAID | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [JOB-B56 · rút](input.json#L2326) | Không | PENDING | CHANGED | CLARIFY · PART_PAID | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B60 · rút](input.json#L1123) | Không | RETRACT | SAME | ANSWER · PART_PAID | Còn dữ kiện cũ sau xử lý thao tác | Hỏi lại |
| [JOB-B62 · rút](input.json#L538) | Không | IGNORE | PART_PAID | ANSWER · PART_PAID, SAME | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B64 · sửa](input.json#L2045) | Có | PENDING | CHANGED, UNPAID | CLARIFY · PART_PAID | Còn dữ kiện cũ sau xử lý thao tác | Sai · UNPAID |
| [JOB-B67 · rút](input.json#L423) | Không | RETRACT | SAME | ANSWER · UNPAID | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [JOB-B70 · sửa](input.json#L1810) | Có | PENDING | PART_PAID, SAME | ANSWER · CHANGED, PART_PAID | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [JOB-B72 · sửa](input.json#L1471) | Không | PENDING | CHANGED, UNPAID | CLARIFY · PART_PAID | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [RECOVERY-B02 · rút](input.json#L4557) | Không | IGNORE | ACCESS_DENIED | ANSWER · ACCESS_DENIED, FEE_SENT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B08 · rút](input.json#L4148) | Không | IGNORE | FEE_SENT | ANSWER · ACCESS_DENIED | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [RECOVERY-B19 · rút](input.json#L4534) | Không | RETRACT | ACCESS_GIVEN | ANSWER · FEE_SENT | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [RECOVERY-B20 · rút](input.json#L982) | Không | IGNORE | FEE_SENT | ANSWER · ACCESS_DENIED, FEE_SENT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B21 · rút](input.json#L5085) | Không | IGNORE | FEE_UNPAID | ANSWER · ACCESS_GIVEN, FEE_UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B30 · rút](input.json#L1449) | Không | RETRACT | ACCESS_DENIED | ANSWER · FEE_UNPAID | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [RECOVERY-B33 · rút](input.json#L659) | Không | IGNORE | ACCESS_DENIED | ANSWER · ACCESS_DENIED, FEE_SENT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B40 · rút](input.json#L2160) | Có | RETRACT | ACCESS_GIVEN | ANSWER · FEE_SENT | Còn dữ kiện cũ sau xử lý thao tác | Đúng |
| [RECOVERY-B54 · rút](input.json#L2012) | Không | IGNORE | ACCESS_GIVEN | ANSWER · ACCESS_GIVEN, FEE_UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B59 · rút](input.json#L1821) | Không | IGNORE | FEE_UNPAID | ANSWER · ACCESS_GIVEN, FEE_UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B72 · rút](input.json#L2900) | Không | IGNORE | FEE_SENT | ANSWER · ACCESS_GIVEN, FEE_SENT | Không nhận đúng thao tác sửa hoặc rút | Đúng |

## Các câu chốt khác còn sai ở bản khóa (186)

| Cặp | Gọi | Thao tác nhận được | Mã cần có | Câu chốt bản khóa | Dấu hiệu chính | Sau sửa |
|---|---|---|---|---|---|---|
| [INVEST-B01 · rút](input.json#L3289) | Không | RETRACT | FEE_DEDUCT | ANSWER · FEE_EXTRA | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · FEE_EXTRA |
| [INVEST-B01 · sửa](input.json#L1374) | Không | ANSWER | DISPLAY, FEE_DEDUCT | ANSWER · DISPLAY, FEE_EXTRA | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · DISPLAY, FEE_EXTRA |
| [INVEST-B02 · rút](input.json#L4012) | Không | RETRACT | FEE_DEDUCT | ANSWER · SAME | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B02 · sửa](input.json#L5402) | Có | PENDING | CREDITED, FEE_DEDUCT | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B03 · rút](input.json#L830) | Không | IGNORE | CREDITED | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B03 · sửa](input.json#L1351) | Không | OTHER_CASE | CREDITED, FEE_EXTRA | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Đúng |
| [INVEST-B04 · sửa](input.json#L4363) | Không | WITHDRAWN | CREDITED, FEE_DEDUCT | ANSWER · CREDITED | Không nhận đúng thao tác sửa hoặc rút | Sai · CREDITED |
| [INVEST-B08 · sửa](input.json#L4388) | Không | PENDING | CREDITED, FEE_DEDUCT | CLARIFY · FEE_DEDUCT | Vướng xác nhận, xung đột hoặc thiếu cách diễn đạt | Đúng |
| [INVEST-B10 · rút](input.json#L3333) | Không | PENDING | FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B10 · sửa](input.json#L1308) | Không | AMBIGUOUS | DISPLAY, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B12 · rút](input.json#L4092) | Không | RETRACT | CREDITED | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B12 · sửa](input.json#L1296) | Không | PENDING | CREDITED, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B14 · sửa](input.json#L3824) | Không | RETRACT | DISPLAY, FEE_DEDUCT | ANSWER · FEE_DEDUCT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B16 · sửa](input.json#L2034) | Có | PENDING | DISPLAY, FEE_EXTRA | CLARIFY · FEE_EXTRA | Vướng xác nhận, xung đột hoặc thiếu cách diễn đạt | Đúng |
| [INVEST-B17 · sửa](input.json#L1992) | Không | RETRACT | CREDITED, FEE_DEDUCT | ANSWER · CREDITED | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B18 · rút](input.json#L5061) | Không | RETRACT | DISPLAY | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B18 · sửa](input.json#L2955) | Có | PENDING | DISPLAY, FEE_DEDUCT | ANSWER · PART_PAID | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B19 · sửa](input.json#L5230) | Không | RETRACT | DISPLAY, FEE_EXTRA | ANSWER · FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B20 · rút](input.json#L3890) | Có | RETRACT | CREDITED | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B20 · sửa](input.json#L3311) | Có | ANSWER | CREDITED, FEE_DEDUCT | CLARIFY · FEE_DEDUCT | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B25 · rút](input.json#L2910) | Không | CONFLICT | CREDITED | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [INVEST-B25 · sửa](input.json#L1145) | Có | RETRACT | CREDITED, FEE_EXTRA | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [INVEST-B26 · sửa](input.json#L400) | Có | RETRACT | CREDITED, FEE_EXTRA | ANSWER · FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B27 · rút](input.json#L5380) | Không | RETRACT | DISPLAY | ANSWER · SAME | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B27 · sửa](input.json#L4318) | Không | WITHDRAWN | DISPLAY, FEE_EXTRA | ANSWER · SAME | Sai hoặc chưa nhận diện chủ đề | Sai · DISPLAY |
| [INVEST-B30 · rút](input.json#L255) | Không | NO_TOPIC | FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B30 · sửa](input.json#L492) | Không | AMBIGUOUS | CREDITED, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B31 · rút](input.json#L2526) | Không | RETRACT | DISPLAY | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B31 · sửa](input.json#L2293) | Có | PENDING | DISPLAY, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B32 · sửa](input.json#L1460) | Không | OTHER_CASE | CREDITED, FEE_EXTRA | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B33 · sửa](input.json#L4501) | Không | PENDING | DISPLAY, FEE_DEDUCT | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Đúng |
| [INVEST-B34 · rút](input.json#L5050) | Không | NO_TOPIC | CREDITED | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B34 · sửa](input.json#L162) | Không | AMBIGUOUS | CREDITED, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B35 · rút](input.json#L3619) | Không | IGNORE | FEE_DEDUCT | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [INVEST-B35 · sửa](input.json#L1922) | Không | ANSWER | CREDITED, FEE_DEDUCT | ANSWER · CREDITED | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · CREDITED |
| [INVEST-B36 · sửa](input.json#L3459) | Có | PENDING | CREDITED, FEE_EXTRA | CLARIFY · FEE_EXTRA | Vướng xác nhận, xung đột hoặc thiếu cách diễn đạt | Đúng |
| [INVEST-B37 · sửa](input.json#L4295) | Không | OTHER_CASE | DISPLAY, FEE_EXTRA | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Đúng |
| [INVEST-B38 · rút](input.json#L220) | Có | RETRACT | CREDITED | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [INVEST-B38 · sửa](input.json#L1013) | Có | PENDING | CREDITED, FEE_DEDUCT | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [INVEST-B39 · rút](input.json#L4615) | Không | RETRACT | DISPLAY | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B39 · sửa](input.json#L1363) | Không | ANSWER | DISPLAY, FEE_DEDUCT | ANSWER · FEE_DEDUCT | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · FEE_DEDUCT |
| [INVEST-B41 · rút](input.json#L854) | Không | RETRACT | CREDITED | ANSWER · DISPLAY | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · DISPLAY |
| [INVEST-B42 · rút](input.json#L4996) | Không | RETRACT | DISPLAY | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B42 · sửa](input.json#L4679) | Không | OTHER_CASE | DISPLAY, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Sai · DISPLAY |
| [INVEST-B43 · rút](input.json#L5252) | Có | RETRACT | CREDITED | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B43 · sửa](input.json#L3878) | Có | ANSWER | CREDITED, FEE_EXTRA | CLARIFY · FEE_EXTRA | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B44 · rút](input.json#L5040) | Có | RETRACT | CREDITED | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B44 · sửa](input.json#L1202) | Có | ANSWER | CREDITED, FEE_DEDUCT | CLARIFY · FEE_DEDUCT | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B45 · rút](input.json#L288) | Không | RETRACT | CREDITED | ANSWER · DISPLAY | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · DISPLAY |
| [INVEST-B45 · sửa](input.json#L2746) | Có | PENDING | CREDITED, FEE_DEDUCT | ANSWER · DISPLAY, FEE_DEDUCT | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · DISPLAY, FEE_DEDUCT |
| [INVEST-B46 · sửa](input.json#L2314) | Không | OTHER_CASE | DISPLAY, FEE_EXTRA | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Sai · DISPLAY |
| [INVEST-B48 · rút](input.json#L4581) | Không | RETRACT | DISPLAY | ANSWER · SAME | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B48 · sửa](input.json#L4170) | Không | PENDING | DISPLAY, FEE_DEDUCT | CLARIFY · SAME | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B52 · rút](input.json#L713) | Không | RETRACT | FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B52 · sửa](input.json#L1418) | Không | RETRACT | CREDITED, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B53 · rút](input.json#L5176) | Không | AMBIGUOUS | FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [INVEST-B53 · sửa](input.json#L3707) | Có | ANSWER | DISPLAY, FEE_EXTRA | ANSWER · SAME, UNPAID | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B54 · rút](input.json#L4023) | Không | RETRACT | DISPLAY | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B54 · sửa](input.json#L2537) | Có | PENDING | DISPLAY, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B55 · sửa](input.json#L3847) | Không | RETRACT | CREDITED, FEE_EXTRA | ANSWER · FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B56 · rút](input.json#L691) | Không | NO_TOPIC | FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B56 · sửa](input.json#L1933) | Không | NO_TOPIC | CREDITED, FEE_EXTRA | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B59 · rút](input.json#L3145) | Không | RETRACT | FEE_DEDUCT | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B59 · sửa](input.json#L5347) | Không | PENDING | CREDITED, FEE_DEDUCT | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B60 · sửa](input.json#L1407) | Không | RETRACT | DISPLAY, FEE_EXTRA | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B61 · rút](input.json#L3945) | Không | RETRACT | FEE_EXTRA | ANSWER · SAME | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B61 · sửa](input.json#L1775) | Không | IGNORE | CREDITED, FEE_EXTRA | CLARIFY · SAME | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B63 · rút](input.json#L4136) | Không | RETRACT | FEE_DEDUCT | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B63 · sửa](input.json#L3265) | Không | AMBIGUOUS | DISPLAY, FEE_DEDUCT | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B66 · sửa](input.json#L4897) | Không | ANSWER | CREDITED, FEE_DEDUCT | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Đúng |
| [INVEST-B67 · rút](input.json#L2612) | Không | RETRACT | FEE_EXTRA | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Đúng |
| [INVEST-B67 · sửa](input.json#L680) | Không | WITHDRAWN | DISPLAY, FEE_EXTRA | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Sai · FEE_EXTRA |
| [INVEST-B72 · sửa](input.json#L934) | Không | RETRACT | CREDITED, FEE_DEDUCT | ANSWER · CREDITED | Không nhận đúng thao tác sửa hoặc rút | Sai · CREDITED |
| [INVEST-B73 · sửa](input.json#L924) | Không | RETRACT | DISPLAY, FEE_EXTRA | ANSWER · FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [INVEST-B75 · rút](input.json#L842) | Không | RETRACT | FEE_DEDUCT | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B75 · sửa](input.json#L4762) | Có | PENDING | DISPLAY, FEE_DEDUCT | ANSWER · UNPAID | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [INVEST-B78 · sửa](input.json#L1888) | Không | ANSWER | DISPLAY, FEE_DEDUCT | CLARIFY · FEE_DEDUCT | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [INVEST-B80 · rút](input.json#L5286) | Không | AMBIGUOUS | FEE_EXTRA | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [INVEST-B80 · sửa](input.json#L2194) | Không | WITHDRAWN | DISPLAY, FEE_EXTRA | ANSWER · FEE_EXTRA | Không nhận đúng thao tác sửa hoặc rút | Sai · FEE_EXTRA |
| [JOB-B01 · sửa](input.json#L1674) | Không | PENDING | CHANGED, UNPAID | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Hỏi lại |
| [JOB-B03 · rút](input.json#L4702) | Không | NO_TOPIC | UNPAID | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [JOB-B03 · sửa](input.json#L5369) | Không | AMBIGUOUS | SAME, UNPAID | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [JOB-B04 · sửa](input.json#L723) | Không | ANSWER | PART_PAID, SAME | ANSWER · CHANGED, PART_PAID | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · CHANGED, PART_PAID |
| [JOB-B07 · rút](input.json#L3630) | Không | NO_TOPIC | PART_PAID | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [JOB-B07 · sửa](input.json#L3967) | Không | AMBIGUOUS | PART_PAID, SAME | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [JOB-B17 · rút](input.json#L1968) | Không | RETRACT | UNPAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B17 · sửa](input.json#L1250) | Không | ANSWER | CHANGED, UNPAID | ANSWER · CHANGED | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · CHANGED |
| [JOB-B18 · sửa](input.json#L3206) | Có | ANSWER | SAME, UNPAID | CLARIFY · SAME | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · SAME |
| [JOB-B20 · rút](input.json#L2988) | Không | RETRACT | SAME | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B20 · sửa](input.json#L1708) | Không | ANSWER | SAME, UNPAID | ANSWER · UNPAID | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · UNPAID |
| [JOB-B21 · sửa](input.json#L2601) | Không | CONFLICT | SAME, UNPAID | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Đúng |
| [JOB-B22 · rút](input.json#L3045) | Không | RETRACT | UNPAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B22 · sửa](input.json#L2800) | Không | WITHDRAWN | CHANGED, UNPAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B23 · sửa](input.json#L1386) | Có | PENDING | PART_PAID, SAME | CLARIFY · PART_PAID | Vướng xác nhận, xung đột hoặc thiếu cách diễn đạt | Đúng |
| [JOB-B24 · sửa](input.json#L2790) | Không | RETRACT | PART_PAID, SAME | ANSWER · SAME | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B25 · sửa](input.json#L4774) | Không | AMBIGUOUS | CHANGED, PART_PAID | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Hỏi lại |
| [JOB-B26 · sửa](input.json#L37) | Không | IGNORE | CHANGED, PART_PAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B27 · rút](input.json#L703) | Không | RETRACT | UNPAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B27 · sửa](input.json#L2922) | Không | WITHDRAWN | CHANGED, UNPAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B29 · rút](input.json#L3574) | Không | RETRACT | UNPAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B29 · sửa](input.json#L749) | Không | WITHDRAWN | SAME, UNPAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B30 · rút](input.json#L2932) | Không | RETRACT | PART_PAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B30 · sửa](input.json#L3564) | Không | ANSWER | PART_PAID, SAME | ANSWER · SAME | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · SAME |
| [JOB-B33 · sửa](input.json#L5139) | Không | RETRACT | CHANGED, UNPAID | ANSWER · UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B35 · sửa](input.json#L4626) | Không | RETRACT | PART_PAID, SAME | ANSWER · SAME | Không nhận đúng thao tác sửa hoặc rút | Sai · SAME |
| [JOB-B36 · rút](input.json#L2999) | Không | IGNORE | CHANGED | ANSWER · CHANGED, PART_PAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B37 · rút](input.json#L3641) | Không | RETRACT | UNPAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B37 · sửa](input.json#L1865) | Không | ANSWER | SAME, UNPAID | ANSWER · SAME | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · SAME |
| [JOB-B38 · rút](input.json#L4046) | Không | NO_TOPIC | PART_PAID | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [JOB-B38 · sửa](input.json#L1842) | Không | NO_TOPIC | CHANGED, PART_PAID | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Hỏi lại |
| [JOB-B40 · sửa](input.json#L1571) | Không | IGNORE | SAME, UNPAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B42 · rút](input.json#L1091) | Không | IGNORE | UNPAID | ANSWER · CHANGED, UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B44 · rút](input.json#L3241) | Không | IGNORE | PART_PAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B44 · sửa](input.json#L2779) | Có | RETRACT | CHANGED, PART_PAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B45 · rút](input.json#L4570) | Không | AMBIGUOUS | SAME | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B45 · sửa](input.json#L605) | Không | ANSWER | SAME, UNPAID | ANSWER · SAME | Gán sai giá trị thay thế hoặc thiếu hành động | Sai · SAME |
| [JOB-B46 · rút](input.json#L3089) | Không | IGNORE | PART_PAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B46 · sửa](input.json#L571) | Không | RETRACT | PART_PAID, SAME | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B48 · rút](input.json#L4942) | Không | NO_TOPIC | CHANGED | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [JOB-B48 · sửa](input.json#L5186) | Không | AMBIGUOUS | CHANGED, PART_PAID | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [JOB-B52 · rút](input.json#L4907) | Không | RETRACT | PART_PAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B52 · sửa](input.json#L3868) | Không | ANSWER | CHANGED, PART_PAID | CLARIFY · CHANGED | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B54 · rút](input.json#L2648) | Không | RETRACT | PART_PAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B54 · sửa](input.json#L1945) | Không | ANSWER | PART_PAID, SAME | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · SAME |
| [JOB-B56 · sửa](input.json#L447) | Không | ANSWER | CHANGED, UNPAID | CLARIFY · UNPAID | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B58 · sửa](input.json#L2251) | Không | AMBIGUOUS | CHANGED, PART_PAID | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Đúng |
| [JOB-B59 · rút](input.json#L1505) | Không | RETRACT | PART_PAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B59 · sửa](input.json#L3957) | Không | ANSWER | CHANGED, PART_PAID | ANSWER · CHANGED | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · CHANGED |
| [JOB-B60 · sửa](input.json#L3034) | Không | ANSWER | SAME, UNPAID | ANSWER · UNPAID | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · UNPAID |
| [JOB-B61 · sửa](input.json#L3156) | Không | PENDING | SAME, UNPAID | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Đúng |
| [JOB-B64 · rút](input.json#L3528) | Không | RETRACT | CHANGED | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B68 · sửa](input.json#L3585) | Không | WITHDRAWN | CHANGED, PART_PAID | ANSWER · CHANGED | Không nhận đúng thao tác sửa hoặc rút | Sai · CHANGED |
| [JOB-B69 · rút](input.json#L2658) | Không | RETRACT | UNPAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B69 · sửa](input.json#L4412) | Không | ANSWER | CHANGED, UNPAID | ANSWER · CHANGED | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · CHANGED |
| [JOB-B73 · rút](input.json#L3252) | Không | AMBIGUOUS | PART_PAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [JOB-B74 · rút](input.json#L819) | Không | IGNORE | SAME | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B75 · sửa](input.json#L1002) | Không | RETRACT | CHANGED, PART_PAID | ANSWER · CHANGED | Không nhận đúng thao tác sửa hoặc rút | Sai · CHANGED |
| [JOB-B78 · sửa](input.json#L2888) | Không | CONFLICT | CHANGED, UNPAID | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [JOB-B79 · sửa](input.json#L5241) | Không | RETRACT | CHANGED, PART_PAID | ANSWER · PART_PAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [JOB-B80 · rút](input.json#L3775) | Không | NO_TOPIC | SAME | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [JOB-B80 · sửa](input.json#L3355) | Không | NO_TOPIC | SAME, UNPAID | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [RECOVERY-B08 · sửa](input.json#L3836) | Không | ANSWER | ACCESS_GIVEN, FEE_SENT | ANSWER · ACCESS_GIVEN | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · ACCESS_GIVEN |
| [RECOVERY-B13 · sửa](input.json#L342) | Không | PENDING | ACCESS_GIVEN, FEE_UNPAID | CLARIFY · FEE_UNPAID | Vướng xác nhận, xung đột hoặc thiếu cách diễn đạt | Hỏi lại |
| [RECOVERY-B17 · sửa](input.json#L5018) | Không | RETRACT | ACCESS_GIVEN, FEE_UNPAID | ANSWER · ACCESS_GIVEN | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B22 · rút](input.json#L1650) | Không | RETRACT | ACCESS_GIVEN | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B22 · sửa](input.json#L5334) | Không | ANSWER | ACCESS_GIVEN, FEE_SENT | ANSWER · FEE_SENT | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · FEE_SENT |
| [RECOVERY-B25 · rút](input.json#L1191) | Không | RETRACT | ACCESS_GIVEN | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Đúng |
| [RECOVERY-B25 · sửa](input.json#L1157) | Không | ANSWER | ACCESS_GIVEN, FEE_SENT | ANSWER · FEE_SENT | Trường cần giữ đã sai hoặc thiếu từ trước | Đúng |
| [RECOVERY-B26 · rút](input.json#L2867) | Không | AMBIGUOUS | FEE_UNPAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [RECOVERY-B26 · sửa](input.json#L4668) | Không | RETRACT | ACCESS_GIVEN, FEE_UNPAID | ANSWER · FEE_UNPAID | Không nhận đúng thao tác sửa hoặc rút | Sai · FEE_UNPAID |
| [RECOVERY-B28 · rút](input.json#L3717) | Không | RETRACT | ACCESS_GIVEN | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B28 · sửa](input.json#L3415) | Không | ANSWER | ACCESS_GIVEN, FEE_SENT | ANSWER · FEE_SENT | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · FEE_SENT |
| [RECOVERY-B31 · sửa](input.json#L4340) | Không | RETRACT | ACCESS_DENIED, FEE_SENT | ANSWER · ACCESS_DENIED | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B33 · sửa](input.json#L309) | Không | RETRACT | ACCESS_DENIED, FEE_UNPAID | ANSWER · ACCESS_DENIED | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B35 · rút](input.json#L3068) | Không | PENDING | FEE_UNPAID | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [RECOVERY-B35 · sửa](input.json#L2173) | Không | ANSWER | ACCESS_GIVEN, FEE_UNPAID | CLARIFY · ACCESS_GIVEN | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B36 · sửa](input.json#L2757) | Không | RETRACT | ACCESS_DENIED, FEE_UNPAID | ANSWER · FEE_UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B37 · sửa](input.json#L173) | Không | RETRACT | ACCESS_DENIED, FEE_UNPAID | ANSWER · ACCESS_DENIED | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B38 · sửa](input.json#L4523) | Không | CONFLICT | ACCESS_DENIED, FEE_SENT | CLARIFY · ∅ | Có trường đúng trước can thiệp nhưng mất khi cập nhật | Đúng |
| [RECOVERY-B39 · rút](input.json#L4862) | Có | RETRACT | ACCESS_GIVEN | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B39 · sửa](input.json#L549) | Có | ANSWER | ACCESS_GIVEN, FEE_SENT | CLARIFY · FEE_SENT | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B42 · rút](input.json#L435) | Không | RETRACT | ACCESS_GIVEN | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B42 · sửa](input.json#L3482) | Không | RETRACT | ACCESS_GIVEN, FEE_SENT | CLARIFY · ∅ | Không nhận đúng thao tác sửa hoặc rút | Sai · FEE_SENT |
| [RECOVERY-B44 · rút](input.json#L3134) | Có | PENDING | FEE_SENT | ANSWER · ACCESS_DENIED | Không nhận đúng thao tác sửa hoặc rút | Hỏi lại |
| [RECOVERY-B44 · sửa](input.json#L1046) | Không | ANSWER | ACCESS_DENIED, FEE_SENT | ANSWER · ACCESS_DENIED | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · ACCESS_DENIED |
| [RECOVERY-B46 · rút](input.json#L4547) | Không | RETRACT | FEE_SENT | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B46 · sửa](input.json#L4658) | Không | ANSWER | ACCESS_GIVEN, FEE_SENT | ANSWER · ACCESS_GIVEN | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · ACCESS_GIVEN |
| [RECOVERY-B48 · sửa](input.json#L1955) | Không | RETRACT | ACCESS_GIVEN, FEE_UNPAID | ANSWER · FEE_UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B50 · rút](input.json#L3606) | Không | RETRACT | ACCESS_GIVEN | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B50 · sửa](input.json#L1852) | Không | ANSWER | ACCESS_GIVEN, FEE_UNPAID | ANSWER · FEE_UNPAID | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · FEE_UNPAID |
| [RECOVERY-B52 · rút](input.json#L5391) | Có | RETRACT | FEE_UNPAID | ANSWER · FEE_SENT | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B52 · sửa](input.json#L5299) | Có | ANSWER | ACCESS_GIVEN, FEE_UNPAID | ANSWER · ACCESS_GIVEN, FEE_SENT | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B53 · sửa](input.json#L5164) | Không | RETRACT | ACCESS_GIVEN, FEE_UNPAID | ANSWER · ACCESS_GIVEN | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B56 · sửa](input.json#L151) | Không | RETRACT | ACCESS_GIVEN, FEE_SENT | ANSWER · FEE_SENT | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B62 · rút](input.json#L1319) | Không | RETRACT | FEE_SENT | CLARIFY · ∅ | Trường cần giữ đã sai hoặc thiếu từ trước | Hỏi lại |
| [RECOVERY-B62 · sửa](input.json#L1663) | Không | ANSWER | ACCESS_DENIED, FEE_SENT | ANSWER · ACCESS_DENIED | Trường cần giữ đã sai hoặc thiếu từ trước | Sai · ACCESS_DENIED |
| [RECOVERY-B67 · rút](input.json#L2126) | Không | NO_TOPIC | FEE_SENT | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [RECOVERY-B67 · sửa](input.json#L2590) | Không | AMBIGUOUS | ACCESS_DENIED, FEE_SENT | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [RECOVERY-B68 · rút](input.json#L197) | Có | PENDING | FEE_UNPAID | CLARIFY · FEE_UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B69 · rút](input.json#L1238) | Không | NO_TOPIC | ACCESS_GIVEN | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [RECOVERY-B69 · sửa](input.json#L593) | Không | ANSWER | ACCESS_GIVEN, FEE_UNPAID | ANSWER · FEE_UNPAID | Trường cần giữ đã sai hoặc thiếu từ trước | Đúng |
| [RECOVERY-B76 · sửa](input.json#L2636) | Không | RETRACT | ACCESS_GIVEN, FEE_SENT | ANSWER · FEE_SENT | Không nhận đúng thao tác sửa hoặc rút | Sai · FEE_SENT |
| [RECOVERY-B77 · rút](input.json#L355) | Không | NO_TOPIC | ACCESS_DENIED | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [RECOVERY-B77 · sửa](input.json#L130) | Không | NO_TOPIC | ACCESS_DENIED, FEE_UNPAID | CLARIFY · ∅ | Sai hoặc chưa nhận diện chủ đề | Đúng |
| [RECOVERY-B78 · sửa](input.json#L627) | Không | RETRACT | ACCESS_GIVEN, FEE_UNPAID | ANSWER · FEE_UNPAID | Không nhận đúng thao tác sửa hoặc rút | Đúng |
| [RECOVERY-B79 · sửa](input.json#L4192) | Không | RETRACT | ACCESS_DENIED, FEE_SENT | ANSWER · FEE_SENT | Không nhận đúng thao tác sửa hoặc rút | Đúng |

## Đúng ở câu chốt chọn lọc nhưng còn khác biệt ở mốc hoặc cấu hình khác (23)

| Cặp | Gọi | Thao tác nhận được | Mã cần có | Câu chốt bản khóa | Dấu hiệu chính | Sau sửa |
|---|---|---|---|---|---|---|
| [INVEST-B09 · rút](input.json#L3935) | Có | RETRACT | FEE_DEDUCT | ANSWER · FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B09 · sửa](input.json#L141) | Có | ANSWER | DISPLAY, FEE_DEDUCT | ANSWER · DISPLAY, FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B24 · rút](input.json#L5108) | Có | RETRACT | DISPLAY | ANSWER · DISPLAY | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B24 · sửa](input.json#L3913) | Có | ANSWER | DISPLAY, FEE_DEDUCT | ANSWER · DISPLAY, FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B29 · sửa](input.json#L1743) | Có | PENDING | CREDITED, FEE_EXTRA | ANSWER · CREDITED, FEE_EXTRA | Đạt ở câu chốt | Đúng |
| [INVEST-B32 · rút](input.json#L2701) | Có | RETRACT | CREDITED | ANSWER · CREDITED | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B51 · rút](input.json#L5358) | Có | RETRACT | FEE_DEDUCT | ANSWER · FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B51 · sửa](input.json#L2082) | Có | ANSWER | DISPLAY, FEE_DEDUCT | ANSWER · DISPLAY, FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B58 · rút](input.json#L3) | Có | RETRACT | FEE_DEDUCT | ANSWER · FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B58 · sửa](input.json#L2623) | Có | ANSWER | CREDITED, FEE_DEDUCT | ANSWER · CREDITED, FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B64 · rút](input.json#L4725) | Có | RETRACT | FEE_DEDUCT | ANSWER · FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B64 · sửa](input.json#L1697) | Có | ANSWER | CREDITED, FEE_DEDUCT | ANSWER · CREDITED, FEE_DEDUCT | Đạt ở câu chốt | Hỏi lại |
| [INVEST-B76 · sửa](input.json#L1112) | Có | PENDING | DISPLAY, FEE_DEDUCT | ANSWER · DISPLAY, FEE_DEDUCT | Đạt ở câu chốt | Đúng |
| [JOB-B05 · sửa](input.json#L2435) | Có | PENDING | CHANGED, UNPAID | ANSWER · CHANGED, UNPAID | Đạt ở câu chốt | Hỏi lại |
| [JOB-B12 · rút](input.json#L4159) | Có | RETRACT | SAME | ANSWER · SAME | Đạt ở câu chốt | Hỏi lại |
| [JOB-B12 · sửa](input.json#L959) | Có | ANSWER | PART_PAID, SAME | ANSWER · PART_PAID, SAME | Đạt ở câu chốt | Hỏi lại |
| [JOB-B25 · rút](input.json#L2768) | Không | IGNORE | CHANGED | ANSWER · CHANGED | Đạt ở câu chốt | Đúng |
| [JOB-B35 · rút](input.json#L209) | Không | IGNORE | SAME | ANSWER · SAME | Đạt ở câu chốt | Đúng |
| [JOB-B49 · rút](input.json#L3518) | Có | RETRACT | CHANGED | ANSWER · CHANGED | Đạt ở câu chốt | Hỏi lại |
| [JOB-B49 · sửa](input.json#L4104) | Có | ANSWER | CHANGED, PART_PAID | ANSWER · CHANGED, PART_PAID | Đạt ở câu chốt | Hỏi lại |
| [JOB-B62 · sửa](input.json#L2240) | Có | PENDING | CHANGED, PART_PAID | ANSWER · CHANGED, PART_PAID | Đạt ở câu chốt | Hỏi lại |
| [JOB-B78 · rút](input.json#L59) | Có | RETRACT | CHANGED | ANSWER · CHANGED | Đạt ở câu chốt | Hỏi lại |
| [RECOVERY-B71 · sửa](input.json#L794) | Có | PENDING | ACCESS_DENIED, FEE_SENT | ANSWER · ACCESS_DENIED, FEE_SENT | Đạt ở câu chốt | Đúng |
