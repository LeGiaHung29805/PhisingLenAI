# Lượt 020 · Chuẩn hóa URL gốc riêng B1

**FPR PhiUSIIL giảm xuống 1,46%, recall còn 76,28%.** Giữ kết quả nghiên cứu 020 và đối chứng 016. Chưa đủ điều kiện thay thế, merge hoặc mở test. B3 không đổi.

[Kaggle v2](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-root-020) · [Metrics](kaggle-020/metrics.csv) · [Nhóm và thành phần](kaggle-020/strata.csv) · [Tham số](kaggle-020/hyperparameters.json) · [Lịch sử](kaggle-020/history.csv) · [Manifest](root-020.json) · [Cách chạy](../phisingml/training/README.md)

## Phương pháp

Spec 405a65b, mã aaf3586 và bản sửa c95f07a. Kaggle 153641282 CPU riêng tư, offline, seed 42. V1 lỗi NameError do tham chiếu pg khi phát lại pilot, trước fit. Đã bỏ đối số dư và thêm kiểm thử. V2 hoàn tất, SHA-256 script tải lại 84e7bbea738861942cb823032d07a951b1d48e75490fce81c1ae6881e913f989. Script chạy 100,31 giây, CPU 134,84 giây, đỉnh RAM 2.829,61 MiB. Không mua quota, không có số liệu phí.

Dùng khóa nhóm sẵn có và URL từ 50 shard train, kiểm SHA từng URL được chọn. B1 đổi path rỗng thành / trước khi tính lại 28 cột A và n-gram host/path bằng cùng hàm encode dùng trong predict_b1. Không gọi website. Không sửa web.py hoặc đầu vào B3. Không dùng nhãn confirmation hay mở test. Bản dữ liệu tạm đã xóa sau khi upload riêng tư và kiểm checksum.

Đối chiếu chính xác biểu diễn ban đầu trước khi thay. Không thiếu hàng trên 3.206 mẫu phát triển 011, 70 pilot, 177 RMIT, 156.667 PhiUSIIL cần đổi. Sau khi nạp lại, 10.323 cặp 019 có A và ma trận n-gram giống nhau, chênh điểm tối đa theo dung sai 10⁻¹², không đảo quyết định. Kiểm nạp lại trên validation đạt cùng dung sai. Tập cặp nằm trong nguồn đã chẩn đoán.

Giữ nhóm và tham số 016, không dùng trọng số tăng 6 lần của 018. Train 89.827 hàng, hiệu chuẩn 3.000, validation 4.000. LinearSVC 182 vòng, ExtraTrees 400 cây, logistic 14 vòng. Ngưỡng B1 0,6104787566308758 khóa trên validation trước đo ngoài nguồn. Giữ CatBoost, Platt và ngưỡng B3 0,8097757217068369.

## Kết quả

| Phép đo | TP | FP | TN | FN | Recall 016 → 020 | FPR 016 → 020 |
|---|---:|---:|---:|---:|---:|---:|
| B1 validation |781|45|3045|129|87,36 → 85,82%|1,46 → 1,46%|
| B1 pilot |484|11|930|129|79,93 → 78,96%|0,96 → 1,17%|
| B3 pilot |501|12|920|110|82,00 → 82,00%|1,29 → 1,29%|
| Dự phòng |2|0|9|0|100 → 100%|0 → 0%|
| Toàn tuyến pilot |503|12|929|110|82,06 → 82,06%|1,28 → 1,28%|
| B1 RMIT |140|—|—|38|99,44 → 78,65%|Thiếu mẫu âm|
| B1 PhiUSIIL |45214|1745|118149|14063|89,50 → 76,28%|42,29 → 1,46%|

[Đối chứng 016](kaggle-016/metrics.csv) dùng kết quả ngoài nguồn đo ở [017](kaggle-017/metrics.csv). Trên PhiUSIIL so với 016 giảm 48.964 FP, mất 7.836 TP. So với [018](kaggle-018/metrics.csv) giảm 57.244 FP, mất 8.480 TP. Hiệu ứng bao gồm fit, hiệu chuẩn và chọn lại ngưỡng theo cùng quy tắc. Precision 96,28%, Macro-F1 0,8942, PR-AUC 0,9607, ROC-AUC 0,9764, ECE 0,0390, Brier 0,0552. Bootstrap theo miền 2.000 lần cho khoảng 95% của recall 75,15–77,42% và FPR 1,39–1,52%. RMIT có khoảng recall 72,72–84,36%, chưa đo FPR Việt Nam.

PhiUSIIL có recall B1 77,83% trên path trống gốc, 83,09% trên / và 69,80% trên path khác. Các nhóm khác nhau về mẫu. Khi đo riêng, SVM đạt recall 65,88% và FPR 1,91%, ExtraTrees 78,21% và 1,18%. Cả hai dùng ngưỡng chẩn đoán từ validation. Chưa có lý do để thay B1 bằng một thành phần.

Để đạt recall 80% trên cùng số mẫu cần thêm 2.208 TP PhiUSIIL, 7 TP pilot và 3 TP RMIT. Không dùng các con số này để chỉnh ngưỡng ngoài nguồn. Lượt sau ưu tiên phân tích FN trên train và validation theo path gốc, giao thức và điểm từng thành phần. Giữ nguồn xác nhận mới cách ly. V05, N05, G2 còn mở.

![Đường học theo số cây](kaggle-020/learning_curve.png)
