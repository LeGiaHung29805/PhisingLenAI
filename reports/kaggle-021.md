# Lượt 021 · Tăng recall B1 với URL chuẩn hóa

**Chọn B theo validation.** Pilot B1 và validation đạt recall ≥ 80%, FPR < 2%. PhiUSIIL có recall 78,26% và FPR 1,57%. RMIT thiếu mẫu âm. Chưa đạt 90% hoặc có xác nhận mới. Không tự merge, không mở test.

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-recall-021) · [Metrics](kaggle-021/metrics.csv) · [Ngân sách](kaggle-021/budgets.csv) · [Phân tích lỗi](kaggle-021/errors.csv) · [Phân tầng](kaggle-021/strata.csv) · [Tham số và SHA](kaggle-021/hyperparameters.json) · [Lịch sử](kaggle-021/history.csv)

## Thiết kế và khả năng tái lập

Spec 5b040f6, mã 53d40a9, Kaggle 153643777 v1 riêng tư ngoại tuyến CPU. SHA-256 script tải lại khớp 3d0f89b044c687d06fd5031ecb13f44d02068ef64e7bf102f766d78e4efeab2a. Script 195,77 giây, CPU 283,92 giây, RAM đỉnh 3.445,43 MiB. Không mua quota, không có số liệu tính phí. Dùng stage_021.py với cùng dataset 020 và bundle riêng tư 016, 020. Chỉ nhận tệp tổng hợp. Dùng predict_b1 của 020 với research021.joblib sau khi kiểm SHA.

Kiểm khóa chuẩn hóa, nhóm, SHA đầu vào, tái hiện số đếm 020 và kiểm 10.323 cặp URL sau khi nạp lại, không đảo quyết định. Giữ nguyên B3, ngưỡng 0,8097757217068369 và test đóng. Không dùng nhãn confirmation hoặc nguồn Việt Nam để dành.

Fit trên 89.827 hàng, logistic trên 3.000 calibration, seed 42. ExtraTrees 400 cây, kiểm mốc 64, 200, 400. Chọn theo số TP trên 4.000 validation với trần 55 FP trên 3.090 âm. B và C tăng trọng số tương đối 3 lần cho nhóm chỉ định trước khi chuẩn hóa trung bình trọng số bằng 1. Không thay feature.

| Cấu hình | Nhóm tăng trọng số | C SVM | Vòng SVM / logistic | TP | FP | Recall | FPR |
|---|---|---:|---:|---:|---:|---:|---:|
| A | Không |4|182 / 14|791|55|86,92%|1,78%|
| B | 7.210 dương ngoài trang gốc |4|267 / 14|799|54|87,80%|1,75%|
| C | 15.548 dương HTTPS |1|114 / 12|789|55|86,70%|1,78%|

Với A, tăng trần từ 46 lên 55 giúp tăng 10 TP và 10 FP. Cùng trần 55, B tăng thêm 8 TP và giảm 1 FP so với A. Trần 46 cho B 787 TP và 46 FP. Ngay cả trần 61, B chỉ đạt 802/910 (88,13%), cần 819 TP để đạt 90%. Giữ ngưỡng chính B 0,5501407778943009 đã khóa trước khi đo ngoài nguồn.

## Kết quả

| Phép đo | TP | FP | TN | FN | Recall 016 / 020 / 021 | FPR 016 / 020 / 021 |
|---|---:|---:|---:|---:|---:|---:|
| B1 validation |799|54|3036|111|87,36 / 85,82 / 87,80%|1,46 / 1,46 / 1,75%|
| B1 pilot |493|13|928|120|79,93 / 78,96 / 80,42%|0,96 / 1,17 / 1,38%|
| B3 pilot |501|12|920|110|82,00 / 82,00 / 82,00%|1,29 / 1,29 / 1,29%|
| Dự phòng |2|0|9|0|100 / 100 / 100%|0 / 0 / 0%|
| Toàn tuyến pilot |503|12|929|110|82,06 / 82,06 / 82,06%|1,28 / 1,28 / 1,28%|
| B1 RMIT |143|—|—|35|99,44 / 78,65 / 80,34%|Không đo được|
| B1 PhiUSIIL |46389|1878|118016|12888|89,50 / 76,28 / 78,26%|42,29 / 1,46 / 1,57%|

Số đếm thuộc 021. [016](kaggle-016/metrics.csv) được chấm ngoài nguồn ở [017](kaggle-017/metrics.csv). So với [020](kaggle-020/metrics.csv), PhiUSIIL tăng 1.175 TP và 133 FP. Còn thiếu 1.033 TP để đạt 80%. Precision 96,11%, Macro-F1 0,9019, PR-AUC 0,9632, ROC-AUC 0,9785, Brier 0,0557, ECE 0,0460. Bootstrap theo miền 2.000 lần cho khoảng 95% của recall 77,26–79,28%, FPR 1,49–1,64%. RMIT có khoảng recall 74,57–85,88%. Không suy rộng thành nghiệm thu Việt Nam.

## Lỗi còn lại

Trên validation, FN ngoài trang gốc giảm 70 → 56, path trống 12 → 11, path / 47 → 44. Recall trung bình theo nhóm có mẫu dương tăng 85,71 → 88,03%. Cả 111 FN đều là HTTPS. Nhóm host 13–20 ký tự có 62 FN, cần xét cả mẫu số khi so tỷ lệ. Pilot chỉ 11 hàng dự phòng, không đại diện cho toàn bộ B1.

Trên PhiUSIIL, SVM riêng đạt recall 66,41% và FPR 2,05%, cây riêng đạt 79,86% và 0,73% với ngưỡng riêng từ validation. Không chọn lại theo kết quả ngoài nguồn. Ưu tiên phân tích bất đồng giữa hai điểm trên các nhóm phát triển, hiệu chuẩn và độ ổn định theo miền. Không dùng PhiUSIIL hoặc RMIT để chỉnh ngưỡng. R05 và V05 còn mở.

![Đường học validation](kaggle-021/learning_curve.png)
