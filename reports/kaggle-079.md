# 079 · Đặc trưng và báo nhầm trang gốc HTTPS

26/12/2026 · Phase 5 · experiment/ml-https-root-ablation-079 → develop · [Đăng ký 1ee4377](../docs/specs/training/003-b1-b3-lock/plan.md#sc-079--thiết-kế-chi-tiết) · [Kaggle 155209346 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-https-root-079/versions/1).

## Cách đọc

Đo ngoài fold trên pilot PhreshPhish, 10.787 trang đủ HTML. HTTPS gốc có 967 trang hợp lệ và 1.699 phishing. Path bằng / sau chuẩn hóa 020, có thể có query. Ghép 5 fold held của từng seed rồi lấy trung bình 5 seed. Số đếm thập phân là trung bình. Cùng một trang có thể được đo ở cả 5 seed. Không cộng mẫu số qua seed. So từng phương án với ROOT trên chính các hàng đó.

- B1 học trên 77.243 hàng ngoài pilot, x2 hợp lệ gốc, x3 phishing ngoài gốc, không đảo cờ. LinearSVC C=4 và ExtraTrees 400 cây, logistic interaction trên cal. B3 pilot đối chứng dùng trọng số từ replay train cũ. Khi bỏ biến B3, học lại CatBoost 180 vòng trên learn đủ HTML và Platt trên cal. W50 lấy trung bình hai xác suất. Ngưỡng 047 theo từng fold. Không dùng held để học.
- B1 hoặc B3 trước tên nhóm chỉ nơi bỏ biến. “Cả hai” bỏ cùng nhóm trên hai mô hình. Đặt các cột tương ứng bằng 0 ở mọi bước học, hiệu chuẩn và chấm. Phép bỏ n-gram bỏ toàn bộ ma trận băm hostname và path khỏi SVM, giữ phần số và ExtraTrees. Không thể tách riêng hostname khỏi path trên ma trận này.
- Nhóm URL gồm cờ HTTPS, cấu trúc và ký tự URL, hostname, rủi ro và từ khóa. Phần B3 bổ sung gồm DOM và độ đầy đủ, form, điều hướng và tài nguyên, từ khẩn cấp và dấu hiệu danh tính. Nhóm cuối gồm cả dấu hiệu kết hợp URL với HTML. [Chỉ số cột cụ thể](../phisingml/training/ablate_079.py). Không thay đổi cách xác định lát cắt hay trọng số khi bỏ biến.
- Revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split pilot `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. SHA pool và [100 phần chia](kaggle-073/splits.csv) được đối chiếu trước khi học. Không gắn CompPhish, kết quả chấm độc lập hay nguồn UCI. Giữ nguyên 022, 016, 047, 051, test và xác nhận đóng. Không có số đo mới cho B1 Việt Nam.

## Bằng chứng

[Log](kaggle-079/kaggle-log.json) · [Cấu hình](kaggle-079/config079.json) · [SHA mô hình](kaggle-079/history.csv) · [Số vòng và loss](kaggle-079/iterations.csv) · [Fold](kaggle-079/folds.csv) · [Lát cắt](kaggle-079/metrics.csv) · [Tổng hợp từ CSV Kaggle](kaggle-079/summary.csv) · [SHA](kaggle-079/sha256.json).

Dựng mã từ module phisingml.training.stage_079 và tổng hợp bằng phisingml.training.report_079. Khi tái tạo cần dùng đúng khối biến, calibrator, ngưỡng và cặp seed/fold. Đây là đo hiệu ứng khi học lại, có thể bao gồm cả tương tác giữa các biến và thay đổi hiệu chuẩn. Không diễn giải là nguyên nhân duy nhất trên từng trang hoặc bằng chứng chuyển nguồn.

## W50 khi bỏ từng nhóm

FP sửa, FP mới và thay đổi số phishing phát hiện được (ΔTP) đều tính riêng trên HTTPS gốc so với ROOT. Cột seed đếm số lần giảm FP HTTPS gốc trên 5 seed. Hai cột cuối tính trên toàn bộ trang đủ HTML.

| Nơi bỏ và nhóm | FP sửa | FP mới | FP còn lại | FPR gốc HTTPS % | ΔTP | Seed | Recall chung % | FPR chung % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B3 · Cấu trúc URL | 14,4 | 1,2 | 22,2 | 2,30 | -96,8 | 5 | 81,66 | 1,36 |
| Cả hai · Cấu trúc URL | 15,2 | 3,6 | 23,8 | 2,46 | -107,4 | 5 | 80,00 | 1,49 |
| Cả hai · Hostname | 14,2 | 4,4 | 25,6 | 2,65 | -12,8 | 5 | 83,41 | 1,20 |
| B3 · Hostname | 10,2 | 3,2 | 28,4 | 2,94 | -10,4 | 5 | 83,75 | 1,24 |
| B1 · Hostname | 6,6 | 4,2 | 33,0 | 3,41 | -2,8 | 3 | 84,31 | 1,32 |
| B3 · DOM và độ đầy đủ | 6,2 | 6,0 | 35,2 | 3,64 | -2,8 | 1 | 84,15 | 1,54 |
| ROOT | 0,0 | 0,0 | 35,4 | 3,66 | +0,0 | 0 | 84,92 | 1,43 |
| B3 · Biểu mẫu | 4,4 | 4,6 | 35,6 | 3,68 | -5,6 | 2 | 84,64 | 1,45 |
| B1 · Rủi ro và từ khóa | 2,4 | 3,0 | 36,0 | 3,72 | -3,0 | 2 | 84,85 | 1,44 |
| B3 · Rủi ro và từ khóa | 3,2 | 4,0 | 36,2 | 3,74 | -2,4 | 2 | 84,78 | 1,41 |
| B3 · Từ khẩn cấp và danh tính | 3,2 | 5,0 | 37,2 | 3,85 | -0,4 | 2 | 84,89 | 1,44 |
| B3 · Điều hướng và tài nguyên | 9,2 | 11,4 | 37,6 | 3,89 | -23,0 | 1 | 83,22 | 1,42 |
| Cả hai · Rủi ro và từ khóa | 3,8 | 6,2 | 37,8 | 3,91 | -3,2 | 1 | 84,71 | 1,46 |
| B1 · N-gram | 16,8 | 19,8 | 38,4 | 3,97 | -157,8 | 3 | 78,97 | 1,92 |
| B1 · Cấu trúc URL | 4,6 | 9,6 | 40,4 | 4,18 | -4,2 | 1 | 82,85 | 1,48 |
| B3 · Cờ HTTPS | 1,0 | 13,6 | 48,0 | 4,96 | +18,2 | 0 | 84,91 | 1,37 |
| B1 · Cờ HTTPS | 1,8 | 15,4 | 49,0 | 5,07 | +20,4 | 0 | 84,42 | 1,41 |
| Cả hai · Cờ HTTPS | 1,0 | 34,2 | 68,6 | 7,09 | +40,4 | 0 | 84,12 | 1,70 |

## Diễn giải và quyết định

Kaggle v1 COMPLETE, CPU 377,77 giây trong hàm chính, 6 lần huấn luyện B1, 200 lần học lại B3, 350 lần hiệu chuẩn. ROOT khớp ngưỡng và số đếm trước đó. Trên 10.787 trang, B1 ROOT có Recall 80,28% và FPR 1,26%, B3 pilot 80,51% và 1,97%, W50 84,92% và 1,43%. Riêng FPR HTTPS gốc tương ứng 2,83%, 6,54%, 3,66%.

1. Bỏ cấu trúc URL ở B3 tác động mạnh nhất, W50 giảm báo nhầm ở 5/5 seed và 20/25 fold. Từ 35,4 xuống 22,2 FP nhưng mất ròng 96,8 TP HTTPS gốc, Recall nhóm giảm từ 88,89% xuống 83,19%. Recall HTTPS ngoài gốc giảm từ 71,64% xuống 68,93%. Bỏ cùng khối chỉ ở B1 lại tăng 5 FP. Nhóm này chứa độ dài URL, path, query, số dấu gạch chéo, tham số, ký tự và entropy. Chưa tách được từng biến.
2. Bỏ nhóm hostname cả hai bên giảm 9,8 FP, mất 12,8 TP HTTPS gốc. Recall HTTPS ngoài gốc giảm còn 68,28%. Nhóm này gồm độ dài host và miền, số miền con, dấu chấm, gạch nối, chữ số, entropy host, IP và punycode. Đếm dấu chấm trên toàn URL, không riêng hostname.
3. Không phép bỏ nhóm HTML nào giảm nhất quán trên ít nhất 4 seed. Bỏ điều hướng và tài nguyên làm W50 tăng 2,2 FP và mất 23 TP HTTPS gốc. Bỏ HTTPS cả hai bên tăng FPR nhóm lên 7,09%. Bỏ n-gram chỉ xét B1 giảm FP từ 27,4 xuống 18 nhưng mất 492,4 TP nhóm. Khi ghép W50, bỏ n-gram làm tăng 3 FP.
4. Bốn phép bỏ giảm nhất quán đều mất Recall. Không phương án nào đạt tiêu chí kết hợp hoặc đưa FPR HTTPS gốc xuống dưới 2%. Giữ ROOT. Khi kiểm chuyển nguồn ở 080, ưu tiên kiểm độ phủ trang gốc theo query và hostname, cách biểu diễn dấu /, tính đồng nhất của biến URL giữa B1 và B3. Nếu cần xác định biến riêng, phải đăng ký thử tách trong nguồn phát triển trước. Không dùng lại CompPhish. G2 còn mở.
