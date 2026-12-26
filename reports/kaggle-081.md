# 081 · Kiểm toán rò rỉ và độ tin cậy của đánh giá

26/12/2026 · Phase 5 · experiment/ml-leakage-audit-081 → develop · [Đăng ký 8d99635](../docs/specs/training/003-b1-b3-lock/plan.md#sc-081--kế-hoạch-đăng-ký-trước) · [Kaggle 155213635 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-audit-081/versions/1) COMPLETE, CPU 14,77 giây trong hàm chính. Không fit hoặc đổi ngưỡng. Giữ ROOT, 022, 016, 047, 051. Không gắn CompPhish hoặc kết quả chấm nguồn đó. Test và xác nhận vẫn đóng.

**Có giao mẫu giữa phần chọn ngưỡng lịch sử và phần đánh giá hiện tại.** Các số đo ROOT ở ngưỡng 047 chỉ là kết quả phát triển. Chưa thể dùng để nghiệm thu G2 hoặc ước lượng hiệu quả ngoài nguồn. Việc giao mẫu không cho biết độ lớn hay chiều sai lệch.

## 1. Rò rỉ dữ liệu

[047](../phisingml/training/stability_047.py) dùng nhãn tune để đặt ngưỡng theo ngân sách FPR 1,5%. Ở [hàm cut](../phisingml/training/fusion_046.py), cả hai lớp tham gia xác định điểm cắt. W50 còn phụ thuộc ngân sách sau dự phòng B1. ROOT giữ giá trị ngưỡng theo seed và số fold nhưng đổi nhóm gốc thành nhóm gộp thêm template và bridge. Do đó cùng số fold không còn đồng nghĩa cùng tập held.

Kiểm tra SHA của 100 phần chia cũ và 100 phần chia hiện tại, kiểm ngưỡng B1 và W50 từng fold với CSV 047. [Giao theo fold](kaggle-081/splits.csv) · [Giao trên phần đủ HTML](kaggle-081/exposure.csv).

| Phạm vi | Lượt held | Từng thuộc tune 047 cùng seed/fold | Cùng nhóm hiện tại với tune 047, kể cả chính mẫu |
|---|---:|---:|---:|
| Toàn pilot | 54.445 | 5.457 (10,02%) | 10.143 (18,63%) |
| Đủ HTML | 53.935 | 5.404 (10,02%) | 10.086 (18,70%) |

- Cả 25 fold có giao trực tiếp, từ 162 đến 434 hàng mỗi fold. Ví dụ seed 47, fold 1 có 176/1.918 hàng. Các số đếm cộng qua 5 seed, một trang có thể xuất hiện nhiều lần. Không cộng cột trực tiếp và cột theo nhóm.
- Trên phần đủ HTML, 32.600 lượt từng thuộc learn, 5.330 thuộc cal, 5.404 thuộc tune và 10.601 thuộc held của 047 tương ứng. Chỉ 9.078 lượt từng thuộc held và không liên kết theo nhóm mới với learn, cal hoặc tune 047 tương ứng. W50 trên lát này đạt 2.022/2.570 TP (78,68% Recall) và 107/6.508 FP (1,64% FPR). Đây là lát chẩn đoán có thành phần lớp và miền khác, đã được dùng trong phát triển. Không xem chênh lệch với 84,92% là mức thổi phồng do leakage.
- Trong từng fold ROOT, không phát hiện giao giữa learn, cal, tune, held theo ID nhóm gốc, bridge, nhóm gộp, HTML, cụm văn bản và DOM 065. DOM chỉ so khi đủ 20 thẻ. Pool B1 gồm 77.243 hàng không giao bridge pilot, không trùng dấu vân tay kết hợp ma trận băm và biến URL. Tái tính trên pool khớp mặt nạ từ vựng, 425.605 IDF và trung bình, phương sai 28 biến số. Không tái kiểm từng URL thô, template ngoài pilot, mọi phiên bản mô hình hoặc nguồn nhãn.
- Phát hiện áp dụng cho việc dùng lại ngưỡng ở cách chia mới. Chưa có bằng chứng test cuối bị mở hoặc trọng số B1 022 bị rò rỉ. Không suy rộng kết luận sang mọi lượt trước.

## 2. Thiên lệch dữ liệu

[CSV theo nhóm](kaggle-081/bias.csv). Ghép held mỗi seed rồi lấy trung bình 5 seed trên 10.787 trang đủ HTML. W50 ROOT có 84,92% Recall, 1,43% FPR. B1 ROOT có 80,28% và 1,26%, B3 pilot có 80,51% và 1,97%. Không đo lại B1 Việt Nam.

| W50 | Phishing | Hợp lệ | Recall | FPR |
|---|---:|---:|---:|---:|
| HTTP gốc | 722 | 26 | 99,36% | 64,62% |
| HTTP ngoài gốc | 279 | 56 | 98,06% | 17,50% |
| HTTPS gốc | 1.699 | 967 | 88,89% | 3,66% |
| HTTPS ngoài gốc | 1.570 | 5.468 | 71,64% | 0,57% |

Tỷ lệ phishing trong HTTP là 1.001/1.083 (92,43%), trong HTTPS là 3.269/9.704 (33,69%). Đó là phân phối của pilot. Trong HTTPS gốc không query, FPR 7,83% khi không miền con và 1,70% khi có miền con. HTTPS gốc có query chỉ có 142 dương, 0 âm nên không đo được FPR. Recall trước và từ 01/06/2025 là 89,09% và 76,03%. FPR tiếng Anh 1,37%, ngôn ngữ khác đã biết 1,58%. Chưa đủ cơ sở tách tác động của thời gian, cách thu thập và nội dung.

## 3. Dấu hiệu học tắt

[Tỷ lệ đổi quyết định](kaggle-081/sensitivity.csv) khi chỉ đổi một cột số trên bản sao đầu vào. Cờ HTTPS đổi 0 ↔ 1. Số miền con đổi 0 thành 1 và mọi giá trị dương thành 0. Ở W50 thay cùng lúc tại cả hai thành phần, khác 078 chỉ tác động B1.

| Tuyến | Đảo HTTPS | Đổi trạng thái miền con |
|---|---:|---:|
| B1 ROOT | 22,60% | 4,06% |
| B3 pilot | 14,10% | 7,25% |
| W50 ROOT | 19,03% | 5,43% |

Độ nhạy cao đi kèm phân phối lệch là dấu hiệu cần kiểm tra. Các biến khác như chiều dài, n-gram và HTML không đổi nên có thể tạo tổ hợp phi thực tế. Không diễn giải thành xác suất sai ngoài đời hoặc lý do bỏ cờ.

## 4. Quá khớp validation

- [Lịch sử 047](kaggle-081/historical.csv) gộp 25 fold cùng ngân sách. W50 tune đạt Recall 82,85%, FPR 1,41%. Held gốc đạt 83,83% và 1,62%. FPR tăng 0,21 điểm phần trăm, Recall cũng tăng. Các con số thuộc mô hình 047.
- Các lượt 077, 078, 079 lần lượt so 4, 3, 18 cấu hình W50 trên cùng pilot, gồm đối chứng lặp. 080 phát lại ROOT. Đây là nguy cơ lựa chọn thích nghi trên dữ liệu đã xem. Không có xác nhận độc lập mới để đo độ quá khớp.
- [Bỏ lần lượt một seed ở 079](kaggle-081/ranking.csv), tương quan thứ hạng trung bình 0,816. Bỏ khối cấu trúc URL ở B3 đứng đầu theo FPR HTTPS gốc trong cả 5 lần. FPR trung bình 2,30% ở cả phần 4 seed và seed bỏ ra vì cùng một cấu hình luôn đứng đầu. Các seed lặp lại trang. Không dùng kết quả này để duyệt hoặc chọn cấu hình, nhất là khi [079](kaggle-079.md) đã ghi nhận mất Recall.

## Kết luận và tái lập

Giữ 047 làm đối chứng lịch sử. Đề xuất đăng ký riêng phép đánh giá lồng nhau trên nhóm hiện tại với phần chọn ngưỡng nằm hoàn toàn bên trong phần phát triển từng fold. Không đổi ngưỡng đang khóa trong 081. Quy trình mới cần kiểm SHA của nhóm và vai trò mẫu trước khi tái dùng bất kỳ ngưỡng nào. Chỉ xác nhận 081B sau khi khóa cấu hình và có nguồn mới đủ hai lớp. Giữ G2 mở.

[Log](kaggle-081/kaggle-log.json) · [Cấu hình](kaggle-081/config081.json) · [SHA](kaggle-081/sha256.json) · [Mã đóng gói](../phisingml/training/stage_081.py) · [Mã kiểm toán](../phisingml/training/audit_081.py). PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split pilot `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Kiểm SHA trọng số và đối chiếu số đếm ROOT mỗi seed với 079.
