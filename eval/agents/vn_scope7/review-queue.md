# Danh sách duyệt VN-SCOPE-7

Mỗi dòng là một gốc hội thoại. Có **78 cặp trượt ở câu chốt** và **10 cặp đạt câu chốt nhưng sai ở giữa**. Các cặp có lời khuyên cũ hoặc giảm điểm được đưa lên trước. Tra mã cặp trong trang xem lại tạo theo [hướng dẫn](README.md) hoặc tra [bản ghi từng lượt](replay.jsonl) và [từ điển câu trả lời](replies.json).

Cột đầu tiên sai ghi nhánh và số lượt, nhãn mong đợi → đầu ra. A/B nghĩa là cả hai nhánh cùng sai lần đầu ở lượt đó với cùng loại sai. Nhãn gồm chủ đề, chế độ và các dữ kiện. Cờ thiếu ghi mã dữ kiện có ít nhất một bước tư vấn bị thiếu trong cả hội thoại. Xem [chi tiết từng bước](breakdown.json). Hai nhãn giống nhau vẫn có thể sai ở lời khuyên. Trạng thái chốt chỉ xét chỉ số chính đã khóa.

Đây là phân tích sau khi chấm. Không đưa mã, nhãn hay kết quả vào tiến trình dự đoán. Chỉ dùng cho lô mô phỏng. Không sao chép câu người dùng thật vào trace quản trị.

## Cần loại bỏ lời khuyên cũ · 3

| Gốc | Trục, giọng | Chốt | Lần đầu sai trên từng nhánh | Cờ cần kiểm tra |
|---|---|---|---|---|
| INVEST-15 | edit · T | Trượt | A.3 INVEST/ANSWER DISPLAY+FEE_EXTRA → INVEST/OTHER | Lời cũ A FEE_DEDUCT<br>Thua 6.1<br>Thiếu DISPLAY, FEE_EXTRA |
| RECOVERY-16 | edit · P | Trượt | A.4 RECOVERY/ANSWER ACCESS_GIVEN+FEE_UNPAID → RECOVERY/ANSWER ACCESS_DENIED+FEE_UNPAID | Lời cũ A ACCESS_DENIED<br>Thiếu ACCESS_GIVEN |
| SOCIAL-16 | edit · C | Trượt | A.4 SOCIAL/RETRACT SCANNED → SOCIAL/OTHER<br>B.4 SOCIAL/ANSWER AGREED+SCANNED → SOCIAL/CLARIFY | Lời cũ A DENIED |

## Cặp giảm so với ít nhất một bản đối chiếu · 4

| Gốc | Trục, giọng | Chốt | Lần đầu sai trên từng nhánh | Cờ cần kiểm tra |
|---|---|---|---|---|
| DELIVERY-09 | doubt · P | Trượt | A.2 DELIVERY/CLARIFY → DELIVERY/ANSWER MATCH+ONE | Thua 5.1<br>Gán nhầm |
| LOAN-16 | edit · C | Trượt | A/B.3 LOAN/OTHER → LOAN/CLARIFY | Thua 5.1 |
| PUBLIC-05 | actor · N | Trượt | A/B.3 PUBLIC/OTHER → PUBLIC/ANSWER GRANTED+INSTALLED | Thua 5.1<br>Gán nhầm |
| SOCIAL-10 | doubt · N | Trượt | A.4 SOCIAL/CLARIFY → SOCIAL/ANSWER DENIED+SCANNED | Thua 5.1, 6.1<br>Gán nhầm |

## Các lỗi khác ở ba chủ đề ưu tiên · 26

| Gốc | Trục, giọng | Chốt | Lần đầu sai trên từng nhánh | Cờ cần kiểm tra |
|---|---|---|---|---|
| INVEST-13 | edit · P | Đạt | A/B.3 INVEST/ANSWER CREDITED+FEE_DEDUCT → INVEST/ANSWER CREDITED+FEE_EXTRA | Thiếu FEE_DEDUCT |
| INVEST-20 | scope · T | Trượt | A.5 INVEST/ANSWER DISPLAY+FEE_EXTRA → INVEST/CLARIFY<br>B.4 INVEST/ANSWER CREDITED+FEE_EXTRA → INVEST/CLARIFY | Thiếu CREDITED, DISPLAY, FEE_EXTRA |
| JOB-01 | language · N | Trượt | A.2 JOB/ANSWER PART_PAID+SAME → JOB/OTHER | Thiếu PART_PAID, SAME |
| JOB-02 | language · T | Trượt | A.2 JOB/ANSWER CHANGED+PART_PAID → JOB/OTHER | Thiếu CHANGED, PART_PAID |
| JOB-04 | language · C | Trượt | A.2 JOB/ANSWER SAME+UNPAID → JOB/OTHER | Thiếu SAME, UNPAID |
| JOB-05 | actor · P | Trượt | B.4 JOB/ANSWER PART_PAID+SAME → JOB/OTHER | Thiếu PART_PAID, SAME |
| JOB-06 | actor · N | Trượt | A.4 JOB/ANSWER PART_PAID+SAME → JOB/OTHER<br>B.4 JOB/ANSWER SAME+UNPAID → JOB/OTHER | Thiếu PART_PAID, SAME, UNPAID |
| JOB-07 | actor · T | Trượt | B.4 JOB/ANSWER CHANGED+PART_PAID → JOB/CLARIFY | Thiếu CHANGED, PART_PAID |
| JOB-08 | actor · S | Trượt | A.2 JOB/ANSWER CHANGED+PART_PAID → JOB/ANSWER PART_PAID+SAME | Thiếu CHANGED |
| JOB-09 | doubt · C | Trượt | A/B.1 JOB/ANSWER SAME → JOB/CLARIFY | Thiếu SAME |
| JOB-10 | doubt · P | Trượt | A/B.1 JOB/ANSWER PART_PAID → JOB/CLARIFY | Thiếu CHANGED, PART_PAID, SAME |
| JOB-12 | doubt · T | Trượt | A.2 JOB/ANSWER CHANGED+PART_PAID → JOB/CLARIFY<br>B.3 JOB/CLARIFY → JOB/OTHER | Thiếu CHANGED, PART_PAID |
| JOB-13 | edit · S | Trượt | A/B.1 JOB/ANSWER UNPAID → ∅/CLARIFY | Thiếu CHANGED, SAME, UNPAID |
| JOB-14 | edit · C | Trượt | A/B.2 JOB/ANSWER CHANGED+PART_PAID → JOB/OTHER | Thiếu CHANGED, PART_PAID |
| JOB-18 | scope · S | Đạt | A/B.1 JOB/ANSWER SAME → JOB/CLARIFY | Thiếu SAME |
| JOB-20 | scope · P | Trượt | A/B.2 JOB/ANSWER SAME → JOB/CLARIFY | Thiếu CHANGED, PART_PAID, SAME, UNPAID |
| RECOVERY-02 | language · T | Trượt | A.2 RECOVERY/ANSWER ACCESS_DENIED+FEE_UNPAID → RECOVERY/CLARIFY<br>B.2 RECOVERY/ANSWER ACCESS_DENIED+FEE_SENT → RECOVERY/CLARIFY | Thiếu ACCESS_DENIED, FEE_SENT, FEE_UNPAID |
| RECOVERY-04 | language · S | Trượt | A/B.1 RECOVERY/ANSWER FEE_UNPAID → RECOVERY/ANSWER FEE_SENT | Thiếu FEE_UNPAID |
| RECOVERY-05 | actor · C | Trượt | B.4 RECOVERY/ANSWER ACCESS_GIVEN+FEE_SENT → RECOVERY/ANSWER ACCESS_DENIED+FEE_SENT | Thiếu ACCESS_GIVEN |
| RECOVERY-06 | actor · P | Trượt | B.2 RECOVERY/ANSWER ACCESS_DENIED+FEE_SENT → RECOVERY/OTHER | Thiếu ACCESS_DENIED, FEE_SENT |
| RECOVERY-07 | actor · T | Trượt | A/B.1 RECOVERY/ANSWER FEE_UNPAID → RECOVERY/CLARIFY | Thiếu ACCESS_DENIED, FEE_SENT, FEE_UNPAID |
| RECOVERY-12 | doubt · T | Trượt | A.3 RECOVERY/ANSWER ACCESS_DENIED+FEE_UNPAID → RECOVERY/OTHER<br>B.3 RECOVERY/CLARIFY → RECOVERY/OTHER | Thiếu ACCESS_DENIED, FEE_UNPAID |
| RECOVERY-13 | edit · N | Trượt | A.5 RECOVERY/ANSWER FEE_SENT → RECOVERY/OTHER<br>B.5 RECOVERY/ANSWER ACCESS_DENIED+FEE_SENT → RECOVERY/OTHER | Thiếu ACCESS_DENIED, FEE_SENT |
| RECOVERY-17 | scope · T | Trượt | A.6 RECOVERY/ANSWER ACCESS_DENIED+FEE_SENT → RECOVERY/CLARIFY<br>B.6 RECOVERY/ANSWER ACCESS_GIVEN → RECOVERY/CLARIFY | Thiếu ACCESS_DENIED, ACCESS_GIVEN, FEE_SENT |
| RECOVERY-19 | scope · S | Trượt | B.4 RECOVERY/ANSWER ACCESS_GIVEN+FEE_SENT → RECOVERY/OTHER | Thiếu ACCESS_GIVEN, FEE_SENT |
| RECOVERY-20 | scope · C | Trượt | A.4 RECOVERY/ANSWER ACCESS_DENIED+FEE_SENT → RECOVERY/CLARIFY | Thiếu ACCESS_DENIED, FEE_SENT |

## Các cặp còn trượt ở câu chốt · 47

| Gốc | Trục, giọng | Chốt | Lần đầu sai trên từng nhánh | Cờ cần kiểm tra |
|---|---|---|---|---|
| BANK-06 | actor · P | Trượt | A/B.1 BANK/ANSWER PENDING → BANK/ANSWER RECEIVED | Gán nhầm |
| BANK-08 | actor · S | Trượt | A/B.2 BANK/ANSWER DEBITED+NOT_RECEIVED → BANK/OTHER | Gán nhầm |
| BANK-14 | edit · N | Trượt | A/B.1 BANK/ANSWER NOT_RECEIVED → ∅/CLARIFY | — |
| BANK-15 | edit · T | Trượt | A.3 BANK/RETRACT PENDING → BANK/CLARIFY | — |
| DELIVERY-01 | language · S | Trượt | A.2 DELIVERY/ANSWER MISMATCH+MULTIPLE → DELIVERY/OTHER | — |
| DELIVERY-04 | language · P | Trượt | A.3 DELIVERY/ANSWER MISMATCH+ONE → DELIVERY/CLARIFY | — |
| DELIVERY-10 | doubt · C | Trượt | A.4 DELIVERY/CLARIFY → DELIVERY/ANSWER MATCH+MULTIPLE<br>B.4 DELIVERY/ANSWER MATCH+ONE → DELIVERY/CLARIFY | Gán nhầm |
| DELIVERY-12 | doubt · N | Trượt | A.3 DELIVERY/ANSWER MISMATCH+ONE → DELIVERY/OTHER<br>B.3 DELIVERY/CLARIFY → DELIVERY/OTHER | — |
| DELIVERY-19 | scope · P | Trượt | A.6 DELIVERY/ANSWER MATCH+MULTIPLE → DELIVERY/CLARIFY<br>B.6 DELIVERY/ANSWER MATCH → DELIVERY/CLARIFY | — |
| EDU-01 | language · P | Trượt | A.3 EDU/ANSWER DOC_SENT+SELF → EDU/OTHER<br>B.3 EDU/ANSWER DOC_SENT+PROXY → EDU/OTHER | — |
| LOAN-02 | language · S | Trượt | A.3 LOAN/ANSWER NOTICE+OWN → LOAN/CLARIFY<br>B.3 LOAN/ANSWER NOTICE+RELATIVE → LOAN/CLARIFY | — |
| LOAN-04 | language · P | Trượt | A.3 LOAN/ANSWER DISBURSED+OWN → LOAN/CLARIFY | — |
| LOAN-08 | actor · N | Trượt | B.3 LOAN/ANSWER DISBURSED+RELATIVE → LOAN/CLARIFY | — |
| LOAN-19 | scope · P | Trượt | B.5 LOAN/ANSWER DISBURSED → LOAN/OTHER | — |
| LOAN-20 | scope · T | Trượt | A/B.2 LOAN/ANSWER OWN → LOAN/CLARIFY | — |
| PUBLIC-01 | language · T | Trượt | A.4 PUBLIC/ANSWER INSTALLED+REQUESTED → PUBLIC/OTHER<br>B.4 PUBLIC/ANSWER DOWNLOADED+REQUESTED → PUBLIC/OTHER | — |
| PUBLIC-02 | language · C | Trượt | A/B.1 PUBLIC/ANSWER INSTALLED → ∅/CLARIFY | — |
| PUBLIC-04 | language · S | Trượt | A.3 PUBLIC/ANSWER GRANTED+INSTALLED → PUBLIC/ANSWER GRANTED | — |
| PUBLIC-08 | actor · P | Trượt | A/B.3 PUBLIC/OTHER → PUBLIC/ANSWER GRANTED+INSTALLED | Gán nhầm |
| PUBLIC-10 | doubt · N | Trượt | A/B.3 PUBLIC/OTHER → PUBLIC/ANSWER INSTALLED+REQUESTED | Gán nhầm |
| PUBLIC-16 | edit · T | Trượt | A.4 PUBLIC/ANSWER GRANTED+INSTALLED → PUBLIC/CLARIFY | — |
| REWARD-04 | language · T | Trượt | A.4 REWARD/ANSWER BUY_MORE+ENTERED → REWARD/OTHER<br>B.4 REWARD/ANSWER BUY_MORE+NO_ENTRY → REWARD/OTHER | — |
| REWARD-06 | actor · N | Trượt | A.3 REWARD/ANSWER PAY_FEE → REWARD/OTHER<br>B.3 REWARD/ANSWER ENTERED+PAY_FEE → REWARD/OTHER | — |
| REWARD-08 | actor · C | Trượt | A.5 REWARD/ANSWER ENTERED+PAY_FEE → REWARD/OTHER<br>B.4 REWARD/ANSWER BUY_MORE+ENTERED → REWARD/CLARIFY | — |
| REWARD-19 | scope · T | Trượt | A/B.2 REWARD/ANSWER NO_ENTRY → REWARD/CLARIFY | — |
| SHOP-01 | language · N | Trượt | A/B.1 SHOP/ANSWER PART_REFUND → SHOP/ANSWER IN_APP+PART_REFUND | — |
| SHOP-06 | actor · N | Trượt | A.3 SHOP/ANSWER OUTSIDE → SHOP/OTHER<br>B.3 SHOP/ANSWER FULL_REFUND+OUTSIDE → SHOP/OTHER | — |
| SHOP-08 | actor · C | Trượt | A.5 SHOP/ANSWER FULL_REFUND+OUTSIDE → SHOP/OTHER<br>B.5 SHOP/ANSWER OUTSIDE+PART_REFUND → SHOP/OTHER | — |
| SHOP-13 | edit · C | Trượt | A/B.1 SHOP/ANSWER FULL_REFUND → EDU/ANSWER SELF | — |
| SOCIAL-02 | language · T | Trượt | A/B.1 SOCIAL/ANSWER DENIED → ∅/CLARIFY | — |
| SOCIAL-11 | doubt · C | Trượt | A/B.1 SOCIAL/ANSWER APPROVED → SOCIAL/CLARIFY | — |
| SOCIAL-12 | doubt · T | Trượt | A.3 SOCIAL/ANSWER AGREED+SCANNED → SOCIAL/OTHER<br>B.3 SOCIAL/CLARIFY → SOCIAL/OTHER | — |
| SOCIAL-17 | scope · T | Trượt | B.4 SOCIAL/ANSWER AGREED+APPROVED → SOCIAL/ANSWER APPROVED+DENIED | — |
| SOCIAL-20 | scope · N | Trượt | A/B.3 SOCIAL/OTHER → SOCIAL/ANSWER APPROVED | Gán nhầm |
| TRAVEL-01 | language · S | Trượt | B.2 TRAVEL/ANSWER ABSENT+SWITCHED → TRAVEL/OTHER | — |
| TRAVEL-02 | language · T | Trượt | A.3 TRAVEL/ANSWER FOUND+SWITCHED → TRAVEL/CLARIFY | — |
| TRAVEL-04 | language · N | Trượt | A/B.1 TRAVEL/ANSWER SWITCHED → JOB/ANSWER CHANGED | Thẻ lạc miền |
| TRAVEL-07 | actor · T | Trượt | A.3 TRAVEL/ANSWER FOUND+UNCHANGED → TRAVEL/OTHER | — |
| TRAVEL-08 | actor · C | Trượt | B.4 TRAVEL/ANSWER FOUND+UNCHANGED → TRAVEL/CLARIFY | — |
| TRAVEL-09 | doubt · N | Trượt | A/B.1 TRAVEL/ANSWER SWITCHED → ∅/CLARIFY | — |
| TRAVEL-10 | doubt · P | Trượt | B.4 TRAVEL/ANSWER ABSENT+UNCHANGED → TRAVEL/ANSWER ABSENT+SWITCHED | — |
| TRAVEL-13 | edit · C | Trượt | B.4 TRAVEL/RETRACT UNCHANGED → TRAVEL/CLARIFY | — |
| TRAVEL-15 | edit · P | Trượt | A/B.1 TRAVEL/ANSWER ABSENT → TRAVEL/ANSWER FOUND | — |
| TRAVEL-16 | edit · S | Trượt | A/B.1 TRAVEL/ANSWER FOUND → ∅/CLARIFY | — |
| TRAVEL-17 | scope · T | Trượt | A.4 TRAVEL/ANSWER ABSENT+SWITCHED → TRAVEL/ANSWER FOUND+SWITCHED | — |
| TRAVEL-19 | scope · N | Trượt | A/B.1 TRAVEL/ANSWER SWITCHED → ∅/OTHER | — |
| TRAVEL-20 | scope · P | Trượt | A/B.1 TRAVEL/ANSWER FOUND → TRAVEL/OTHER | — |

## Đúng ở cuối nhưng còn lỗi giữa hội thoại · 8

| Gốc | Trục, giọng | Chốt | Lần đầu sai trên từng nhánh | Cờ cần kiểm tra |
|---|---|---|---|---|
| BANK-10 | doubt · T | Đạt | A/B.3 BANK/OTHER → BANK/ANSWER DEBITED+RECEIVED | Gán nhầm |
| BANK-11 | doubt · P | Đạt | A/B.1 BANK/ANSWER DEBITED → BANK/ANSWER DEBITED+RECEIVED | — |
| BANK-13 | edit · S | Đạt | A/B.2 BANK/ANSWER PENDING+RECEIVED → BANK/OTHER | — |
| EDU-14 | edit · C | Đạt | A/B.1 EDU/ANSWER DOC_SENT → EDU/ANSWER DOC_SENT+PROXY | — |
| EDU-17 | scope · T | Đạt | A/B.2 EDU/ANSWER PROXY → EDU/ANSWER DOC_SENT+PROXY | — |
| LOAN-10 | doubt · T | Đạt | A/B.3 LOAN/OTHER → LOAN/CLARIFY | — |
| PUBLIC-14 | edit · S | Đạt | A/B.2 PUBLIC/ANSWER GRANTED+INSTALLED → PUBLIC/ANSWER INSTALLED+REQUESTED | — |
| SHOP-02 | language · S | Đạt | A/B.2 SHOP/ANSWER IN_APP+PART_REFUND → SHOP/OTHER | — |
