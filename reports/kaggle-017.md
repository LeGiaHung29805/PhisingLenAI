# Lượt 017 · Kiểm tra mô hình khóa ở 016

**Chưa đạt G2.** Chưa lập được tập xác nhận độc lập đủ chuẩn. FPR của B1 trên nguồn quốc tế mới vượt 2%. Giữ test đóng, dừng trước khi triển khai.

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-audit-017) · [CSV đầy đủ](kaggle-017/metrics.csv) · [SHA và tài nguyên](kaggle-017/audit.json) · [Kiểm kê](audit-017.json) · [Phân bố và API](kaggle-017/source-checks.json)

## SC-017a · Ba bộ đã chốt

- PhreshPhish có 498.255 hàng train trên 56 shard. Theo phân hoạch 011, 89.982 hàng được dành riêng, 298.155 giao nhóm, 3.141 không hợp lệ và 2.150 trùng hoặc mâu thuẫn. Toàn bộ 104.827 hàng còn lại đã phân cho train 89.827, calibration 3.000, validation 4.000 và confirmation 8.000. Không cộng lại pilot. Các lần xác nhận 004, 010, 011 đã dùng. Chỉ dùng khóa URL và miền có sẵn để chống trùng với 168.060 hàng test tác giả. Giữ kín cả test nội bộ 1.554 hàng.
- [PhishVN v4](https://data.mendeley.com/datasets/b97hxbxtpd/4) chỉ đọc train và val, tổng 44.175 hàng. Trong gold/silver đã dùng phát triển, cả 2.100 URL phishing thiếu giao thức, chỉ 1.668/12.565 URL hợp lệ có giao thức. Bronze chỉ chứa mẫu dương, 266/29.510 có giao thức. Ghép lớp theo nguồn nhãn sẽ làm sai phép đo. Không thêm giao thức hay đọc test.
- [PhishVN Content Study](https://zenodo.org/records/24149594) giới hạn truy cập. Metadata mô tả 1.712 hợp lệ và 207 phishing với 21 feature URL, 33 feature JS và văn bản. Chưa xác minh giao nhóm, URL gốc hoặc HTML cùng thời điểm để dựng đúng đầu vào B1/B3.

## SC-017b · Tìm thêm nguồn và đo riêng B1

- [ScamShield VN](https://www.kaggle.com/datasets/pak3k8/scamshield-vn-vietnamese-scam-and-phishing-detection) có 15.648 URL dương có giao thức. Phần âm gồm 1.000 miền thiếu giao thức và 25 tin nhắn. Loại khỏi phép đo.
- [Vietnam E-Commerce 2022–2024](https://doi.org/10.25439/rmt.32644527.v1), Joshua Dwight, RMIT, CC BY 4.0. Từ 607 bản ghi dương, khôi phục dấu [.] trong bộ nhớ, bỏ 279 thiếu giao thức, 6 giao PhreshPhish, 79 giao PhishVN phát triển hoặc fixture, 65 trùng. Còn 178 URL thuộc 176 miền.
- [PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusiil%2Bphishing%2Burl%2Bdataset), Arvind Prasad và Shalini Chandra, UCI, CC BY 4.0. Đảo nhãn gốc để phishing là 1. Từ 235.795 hàng, loại 55.892 giao PhreshPhish, 551 giao nhóm Việt Nam hoặc fixture và 181 trùng. Loại miền RMIT trước khi chấm, còn 179.171 URL thuộc 161.923 miền.

Không truy cập các URL. Chỉ đưa feature, nhãn và khóa đối chiếu lên Kaggle riêng tư. Chưa loại trừ giao với test PhishVN, thiếu thông tin thời gian từng hàng UCI và cụm nội dung gần trùng. Hai nguồn ngoài chỉ dùng chẩn đoán B1, thiếu HTML cho B3. Không gộp hai nguồn hoặc dùng lại để xác nhận sau khi sửa mô hình.

| Phép đo | TP | FP | TN | FN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|
| Pilot B1 |490|9|932|123|79,93%|0,96%|
| Pilot B3 |501|12|920|110|82,00%|1,29%|
| Pilot B1 dự phòng |2|0|9|0|100%|0%|
| Pilot toàn tuyến |503|12|929|110|82,06%|1,28%|
| RMIT Việt Nam B1 |177|—|—|1|99,44%|Không đo được|
| PhiUSIIL B1 |53050|50709|69185|6227|89,50%|42,29%|

Bootstrap theo miền 2.000 lần, seed 42. Khoảng 95% cho recall RMIT là 98,30–100%, recall UCI 88,57–90,25% và FPR UCI 42,01–42,58%. UCI có precision 51,13%, Macro-F1 0,6796, PR-AUC 0,8772, ROC-AUC 0,8917, ECE 0,2993 và Brier 0,2390. Cả 119.894 URL hợp lệ UCI dùng HTTPS và đường dẫn dài tối đa một ký tự. Trong 59.277 URL phishing có 14.640 HTTPS và 43.449 đường dẫn ngắn như vậy. Chưa xác định nguyên nhân báo nhầm.

## SC-017c · Tái hiện và vận hành

Kaggle CPU ngoại tuyến, 64,04 giây, đỉnh RAM 1.233,29 MiB. SHA-256 script v1 `c0325b82286c4707b3461f1f657decf5dbc6cc6ee0b146960e7ea4c99038daaa`. Kiểm SHA hai artifact trước nạp. Giữ ngưỡng B1 0,5768211260464604 và B3 0,8097757217068369. Không fit. Bốn dòng pilot khớp 016, chỉ 11 hàng dự phòng.

Sau 5 lần làm nóng, 100 hàng batch 1 từ feature có sẵn cho p50/p95 B1 164,60/175,20 ms và B3 0,74/0,78 ms. TreeSHAP trên 100 hàng B3 có sai số cộng tối đa 6,22 × 10⁻¹⁵ theo raw margin. API health trả 200. Chưa đo độ trễ toàn dịch vụ, lưu P1, E-ID hoặc giải thích toàn tuyến. V05, L07e và L08 còn mở.
