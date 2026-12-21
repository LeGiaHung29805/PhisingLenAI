# Lượt 023 · Mẫu phishing bị cả hai thành phần bỏ sót

**Giữ [022 làm baseline B1](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** H2 đứng đầu ba ứng viên mới nhưng chỉ ngang recall validation 022, thêm một FP và giảm recall trên pilot và PhiUSIIL. Còn thiếu 17 TP để đạt 90% validation. Giữ B3 và test đóng. Không merge hay triển khai.

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-hard-023) · [Chỉ số](kaggle-023/metrics.csv) · [Tham số và SHA](kaggle-023/hyperparameters.json) · [Lịch sử](kaggle-023/history.csv) · [So sánh ngưỡng](kaggle-023/budgets.csv) · [Từng fold](kaggle-023/folds.csv) · [Mẫu khó](kaggle-023/mining.csv) · [Lỗi theo nhóm](kaggle-023/errors.csv) · [Thành phần](kaggle-023/strata.csv)

## Tìm mẫu khó

Chỉ dùng 89.827 hàng train. GroupKFold chia 72.208 nhóm thành ba phần không giao nhau. Mỗi hàng nhận dự đoán từ mô hình chưa thấy nhóm đó. Mặt nạ n-gram, IDF, scaler, LinearSVC và ExtraTrees đều học lại trong từng fold. Mỗi thành phần dùng ngưỡng riêng dựa vào điểm âm trong phần được chấm, tối đa 1,8% FP. Tỷ lệ này là quy tắc khai thác mẫu trong train. Không dùng nó để ước lượng FPR khi triển khai.

Ba fold có 875, 969 và 918 mẫu dương dưới cả hai ngưỡng, tổng 2.762/22.707 mẫu dương thuộc 2.225 nhóm. Trong đó 2.742 dùng HTTPS, 302 có path gốc trống, 1.080 có / và 1.380 có path khác. Theo độ dài host ≤ 12, 13–20 và trên 20 ký tự, số lượng lần lượt là 439, 1.327 và 996. Có 2.071 âm bị ít nhất một thành phần báo nhầm. Trong mining.csv, FN là dương cả hai bỏ sót và FP là âm ít nhất một bên báo nhầm.

## Train và chọn ứng viên

Giữ trọng số nền của 021 B, gấp 3 cho dương ngoài trang gốc. H2 nhân thêm 2 cho dương khó, H4 nhân thêm 4, H2N nhân thêm 2 cho cả dương khó và âm khó. Chuẩn hóa trung bình trọng số 1. Giữ LinearSVC C=4, 400 cây, chuẩn hóa 020. Học lại tầng interaction 022 trên 3.000 calibration. Chỉ chọn theo 4.000 validation ở 400 cây với trần 61 FP, cùng ngân sách với [022](kaggle-022.md). Các cột TP/FP là số đếm.

| Bản | Trần 55 | Trần 61 | Recall ở trần 61 | FPR ở trần 61 |
|---|---:|---:|---:|---:|
| 021 |799/54|802/61|88,13%|1,97%|
| 022 |798/54|802/60|88,13%|1,94%|
| H2 |794/54|802/61|88,13%|1,97%|
| H4 |793/54|800/61|87,91%|1,97%|
| H2N |792/52|797/61|87,58%|1,97%|

Khóa H2 ở 0,5335222423577293. H2 phát hiện lại 1/97 FN chung cũ và 2/11 FN còn lại nhưng mất 3 TP cũ. Phát sinh 6 FP và loại được 5 FP. Cả 108 FN mới đều dùng HTTPS. Recall trung bình theo nhóm có mẫu dương từ 88,34% lên 88,43%. Bootstrap theo nhóm 2.000 lần tại ngưỡng cố định cho khoảng 95% recall 85,56–90,62%, FPR 1,48–2,48%. Chênh Macro-F1 so với 022 từ −0,00314 đến +0,00256. Validation đã được dùng để chọn ứng viên.

## Chấm sau khi khóa

| Phép đo | TP | FP | TN | FN | Recall 022 → 023 | FPR 022 → 023 |
|---|---:|---:|---:|---:|---:|---:|
| Pilot B1 |496|15|926|117|81,24 → 80,91%|1,59 → 1,59%|
| Pilot B3 |501|12|920|110|82,00 → 82,00%|1,29 → 1,29%|
| Pilot dự phòng |2|0|9|0|100 → 100%|0 → 0%|
| Pilot toàn tuyến |503|12|929|110|82,06 → 82,06%|1,28 → 1,28%|
| RMIT B1 |147|—|—|31|82,02 → 82,58%|Thiếu mẫu âm|
| PhiUSIIL B1 |47790|2183|117711|11487|81,22 → 80,62%|1,79 → 1,82%|

RMIT thêm một TP, khoảng recall 95% 76,97–87,92%. Chưa đo được FPR Việt Nam. PhiUSIIL giảm 355 TP và tăng 31 FP. Khoảng 95% recall 79,74–81,55%, FPR 1,74–1,90%. Precision 95,63%, Macro-F1 0,9100, PR-AUC 0,9624, ROC-AUC 0,9787, ECE 0,0431, Brier 0,0540. Các nguồn ngoài chỉ chẩn đoán. Không chọn lại theo các kết quả này.

## Bằng chứng và bước tiếp

Spec 15c7964, mã 9b3942b. Kaggle 153724116 v1 CPU riêng tư offline, seed 42, SHA-256 script tải lại c65f07837f3a5238e79302c4555a434c9515c64ab77bbc9ecb1743b6998b7c11. Script 285,78 giây, CPU 416,89 giây, tối đa 3.932,35 MiB RAM, không mua quota. H2 dùng 319 vòng SVM, 22 vòng logistic. Đã kiểm SHA, điểm sau nạp lại, không đảo quyết định trên 10.323 cặp. B3 giữ ngưỡng 0,8097757217068369. Artifact research023.joblib lưu riêng trên Kaggle. Không mở test hoặc nhãn confirmation.

Ưu tiên kiểm tra nhãn và khả năng phân biệt bằng URL trong nhóm khó ngoài fold. Đo mức trùng biểu diễn, đối chiếu theo miền, nguồn và độ phủ HTML trên dữ liệu được phép. Không tiếp tục tăng trọng số một cách mặc định. H05 và V05 còn mở.

![Đường học validation](kaggle-023/learning_curve.png)
