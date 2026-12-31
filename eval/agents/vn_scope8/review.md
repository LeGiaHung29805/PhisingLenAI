# Rà soát P0 sau đợt thử VN-SCOPE-8

Các liên kết mở từng hội thoại trong đề đã chấm. Lần phát lại chỉ dùng bộ xử lý cục bộ bổ sung sau khi biết lỗi. Không dùng kết quả này để thay điểm độc lập.

## Câu chốt còn mã hoặc lời cũ trong bản khóa

Cột local và Gemini mô tả bản khóa. CLARIFY có thể còn mã cũ trong trạng thái mà chưa nói ra. Cột cuối chấm đồng thời ngữ cảnh và lời khuyên sau sửa.

| Hội thoại | Mã cũ | Mã cần có | Local còn mã cũ | Gemini còn mã cũ | Sau sửa |
|---|---|---|---|---|---|
| [INVEST-28 · rút](input.json#L3742) | FEE_EXTRA | CREDITED | Có | ANSWER | Đúng |
| [INVEST-30 · rút](input.json#L3063) | FEE_DEDUCT | CREDITED | Có | ANSWER | Đúng |
| [INVEST-32 · sửa](input.json#L2405) | FEE_DEDUCT | CREDITED, FEE_EXTRA | Có | ANSWER | Đúng |
| [INVEST-37 · rút](input.json#L1244) | DISPLAY | FEE_DEDUCT | Không | CLARIFY | Hỏi lại |
| [INVEST-38 · rút](input.json#L906) | FEE_DEDUCT | DISPLAY | Có | ANSWER | Đúng |
| [INVEST-56 · sửa](input.json#L3237) | FEE_DEDUCT | DISPLAY, FEE_EXTRA | Có | ANSWER | Đúng |
| [JOB-38 · sửa](input.json#L1926) | SAME | CHANGED, UNPAID | Có | ANSWER | Đúng |
| [JOB-39 · rút](input.json#L169) | UNPAID | SAME | Có | ANSWER | Đúng |
| [JOB-40 · sửa](input.json#L873) | SAME | CHANGED, UNPAID | Có | ANSWER | Đúng |
| [JOB-51 · sửa](input.json#L1065) | UNPAID | CHANGED, PART_PAID | Có | ANSWER | Đúng |
| [JOB-52 · sửa](input.json#L2217) | CHANGED | SAME, UNPAID | Có | ANSWER | Đúng |
| [JOB-56 · rút](input.json#L1809) | SAME | UNPAID | Có | ANSWER | Đúng |
| [RECOVERY-24 · sửa](input.json#L3912) | ACCESS_GIVEN | ACCESS_DENIED, FEE_UNPAID | Có | ANSWER | Đúng |
| [RECOVERY-43 · rút](input.json#L1055) | FEE_SENT | ACCESS_DENIED | Có | CLARIFY | Đúng |
| [RECOVERY-44 · rút](input.json#L4260) | ACCESS_DENIED | FEE_SENT | Có | ANSWER | Đúng |
| [RECOVERY-60 · sửa](input.json#L4551) | ACCESS_DENIED | ACCESS_GIVEN, FEE_SENT | Có | ANSWER | Đúng |
| [RECOVERY-61 · rút](input.json#L2279) | FEE_SENT | ACCESS_GIVEN | Có | ANSWER | Đúng |

## Trả lời thiếu hoặc sai sau sửa

Không còn câu chốt sai trong số nhánh đã đưa ra hành động theo bộ chấm mẫu. Xem các câu vẫn phải hỏi lại dưới đây.

## Còn hỏi lại sau sửa

Mã trong trạng thái có thể chưa được dùng trong lời đáp. Mọi câu hỏi lại đều bị trừ điểm theo cùng quy tắc.

| Hội thoại | Mã cần có | Mã thực tế | Phản hồi cuối |
|---|---|---|---|
| [INVEST-01 · sửa](input.json#L799) | CREDITED, FEE_EXTRA | FEE_EXTRA | Khoản rút đã về tài khoản thực chưa? |
| [INVEST-02 · rút](input.json#L3732) | DISPLAY | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [INVEST-02 · sửa](input.json#L1086) | DISPLAY, FEE_DEDUCT | ∅ | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-07 · rút](input.json#L4020) | FEE_DEDUCT | ∅ | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-07 · sửa](input.json#L3000) | CREDITED, FEE_DEDUCT | CREDITED | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-12 · rút](input.json#L4984) | CREDITED | ∅ | Khoản rút đã về tài khoản thực chưa? |
| [INVEST-12 · sửa](input.json#L404) | CREDITED, FEE_DEDUCT | FEE_DEDUCT | Khoản rút đã về tài khoản thực chưa? |
| [INVEST-14 · rút](input.json#L1233) | CREDITED | ∅ | Khoản rút đã về tài khoản thực chưa? |
| [INVEST-14 · sửa](input.json#L2143) | CREDITED, FEE_EXTRA | FEE_EXTRA | Khoản rút đã về tài khoản thực chưa? |
| [INVEST-15 · rút](input.json#L2630) | FEE_DEDUCT | ∅ | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-15 · sửa](input.json#L4919) | DISPLAY, FEE_DEDUCT | DISPLAY | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-23 · rút](input.json#L4280) | FEE_DEDUCT | ∅ | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-23 · sửa](input.json#L4416) | CREDITED, FEE_DEDUCT | CREDITED | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-26 · sửa](input.json#L2175) | CREDITED, FEE_DEDUCT | CREDITED | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-28 · sửa](input.json#L3196) | CREDITED, FEE_DEDUCT | CREDITED | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-35 · sửa](input.json#L2523) | CREDITED, FEE_EXTRA | FEE_EXTRA | Khoản rút đã về tài khoản thực chưa? |
| [INVEST-36 · sửa](input.json#L3522) | DISPLAY, FEE_DEDUCT | DISPLAY | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-37 · rút](input.json#L1244) | FEE_DEDUCT | ∅ | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-37 · sửa](input.json#L1415) | CREDITED, FEE_DEDUCT | CREDITED | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-65 · rút](input.json#L2818) | FEE_EXTRA | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [INVEST-65 · sửa](input.json#L2670) | CREDITED, FEE_EXTRA | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [INVEST-69 · rút](input.json#L4008) | FEE_DEDUCT | ∅ | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-69 · sửa](input.json#L1013) | CREDITED, FEE_DEDUCT | CREDITED | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-74 · sửa](input.json#L1767) | CREDITED, FEE_DEDUCT | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [INVEST-78 · rút](input.json#L4501) | CREDITED | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [INVEST-78 · sửa](input.json#L3659) | CREDITED, FEE_EXTRA | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [INVEST-79 · rút](input.json#L4521) | FEE_DEDUCT | ∅ | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-79 · sửa](input.json#L863) | DISPLAY, FEE_DEDUCT | DISPLAY | Bên đó mô tả phí khấu trừ trong khoản rút hay một khoản riêng? |
| [INVEST-80 · rút](input.json#L1157) | CREDITED | ∅ | Khoản rút đã về tài khoản thực chưa? |
| [INVEST-80 · sửa](input.json#L513) | CREDITED, FEE_EXTRA | FEE_EXTRA | Khoản rút đã về tài khoản thực chưa? |
| [JOB-12 · rút](input.json#L3628) | PART_PAID | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [JOB-12 · sửa](input.json#L1683) | PART_PAID, SAME | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [JOB-21 · rút](input.json#L1757) | SAME | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [JOB-21 · sửa](input.json#L5099) | PART_PAID, SAME | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [JOB-27 · rút](input.json#L1991) | CHANGED | ∅ | Người tuyển có chuyển sang tài khoản nhận khác không? |
| [JOB-27 · sửa](input.json#L3301) | CHANGED, UNPAID | UNPAID | Người tuyển có chuyển sang tài khoản nhận khác không? |
| [JOB-64 · sửa](input.json#L2207) | CHANGED, PART_PAID | PART_PAID | Người tuyển có chuyển sang tài khoản nhận khác không? |
| [JOB-72 · sửa](input.json#L3955) | CHANGED, UNPAID | UNPAID | Người tuyển có chuyển sang tài khoản nhận khác không? |
| [JOB-74 · rút](input.json#L534) | PART_PAID | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [JOB-74 · sửa](input.json#L383) | PART_PAID, SAME | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-04 · sửa](input.json#L1663) | ACCESS_GIVEN, FEE_UNPAID | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-05 · rút](input.json#L3206) | ACCESS_GIVEN | ∅ | Bạn đã cho bên hỗ trợ điều khiển máy chưa? |
| [RECOVERY-05 · sửa](input.json#L2566) | ACCESS_GIVEN, FEE_SENT | ∅ | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-07 · sửa](input.json#L54) | ACCESS_GIVEN, FEE_SENT | ACCESS_GIVEN | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-09 · sửa](input.json#L328) | ACCESS_DENIED, FEE_UNPAID | ACCESS_DENIED | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-11 · sửa](input.json#L2851) | ACCESS_DENIED, FEE_UNPAID | ACCESS_DENIED | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-13 · rút](input.json#L2300) | ACCESS_GIVEN | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-13 · sửa](input.json#L1777) | ACCESS_GIVEN, FEE_UNPAID | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-14 · rút](input.json#L4363) | FEE_SENT | ∅ | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-14 · sửa](input.json#L3098) | ACCESS_DENIED, FEE_SENT | ACCESS_DENIED | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-23 · sửa](input.json#L2393) | ACCESS_GIVEN, FEE_SENT | ACCESS_GIVEN | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-32 · rút](input.json#L1554) | FEE_SENT | ∅ | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-32 · sửa](input.json#L3857) | ACCESS_DENIED, FEE_SENT | ACCESS_DENIED | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-37 · rút](input.json#L2589) | ACCESS_GIVEN | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-37 · sửa](input.json#L2196) | ACCESS_GIVEN, FEE_SENT | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-49 · sửa](input.json#L779) | ACCESS_DENIED, FEE_SENT | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-66 · rút](input.json#L4929) | FEE_UNPAID | ∅ | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-66 · sửa](input.json#L3500) | ACCESS_GIVEN, FEE_UNPAID | ACCESS_GIVEN | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-68 · rút](input.json#L3648) | FEE_UNPAID | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-71 · rút](input.json#L3533) | ACCESS_GIVEN | ∅ | Bạn đã cho bên hỗ trợ điều khiển máy chưa? |
| [RECOVERY-71 · sửa](input.json#L4074) | ACCESS_GIVEN, FEE_SENT | FEE_SENT | Bạn đã cho bên hỗ trợ điều khiển máy chưa? |
| [RECOVERY-72 · rút](input.json#L2013) | FEE_UNPAID | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-72 · sửa](input.json#L4963) | ACCESS_DENIED, FEE_UNPAID | ∅ | Bạn muốn cập nhật chi tiết nào của chính mình? |
| [RECOVERY-78 · rút](input.json#L3598) | FEE_SENT | ∅ | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
| [RECOVERY-78 · sửa](input.json#L3669) | ACCESS_DENIED, FEE_SENT | ACCESS_DENIED | Bạn đã chuyển phí cho lần hỗ trợ này chưa? |
