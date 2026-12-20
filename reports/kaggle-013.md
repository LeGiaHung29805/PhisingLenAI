# Phase 5 · B1 Việt Nam 013

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-vn-tuning-013) · [Tham số](kaggle-013/hyperparameters.json) · [20 trial](kaggle-013/trials.csv) · [Lịch sử](kaggle-013/training_history.csv) · [Chỉ số](kaggle-013/metrics.csv) · [Ảnh](kaggle-013/learning_curve.png)

Kernel 153606826, COMPLETE, mã 5e3655a, nhánh experiment/ml-b1-vn-tuning-013 kế thừa docs/ml-training-visibility tại 422e413. SHA-256 script tải từ Kaggle trùng bản gửi ea10509a44b23cc13fbcb617a5eb4cac2a4ed3df16d8dc8ee6d754c78b84ab8b. CPU theo lựa chọn của người dùng, private, offline, không GPU. Chương trình mất 154,82 giây trong ngân sách 900 giây, 261,45 giây CPU, RAM đỉnh tiến trình 422,57 MiB. Không có dữ liệu chi phí. Mô hình research013.joblib giữ trên Kaggle, checksum trong JSON.

## Tái lập

Chạy python -m phisingml.training.stage_vn_013 với đường dẫn thư mục mới rồi gửi script lên Kaggle CPU với timeout 900 giây. Dùng [ma trận PhishVN v4 đã lọc miền](vn-012.json) của lượt 012, kiểm tra ba hash và giao miền. Chỉ dùng train, calibration và operating. Các dòng challenge nằm trong tệp gộp được loại trước fit và không chấm. Test đóng.

Seed 42, Optuna TPE 20 trial gồm cấu hình đối chứng 0. Mỗi fold fit lại TF-IDF và scaler trong train, sau đó dùng chung điểm SVM cố định giữa các trial. Kết hợp sigmoid của biên SVM và xác suất Extra Trees. Mỗi mốc số cây chọn ngưỡng trên fold validation dưới ngân sách FPR 1,5%. Log loss trên đồ thị là chỉ số đánh giá trước hiệu chuẩn. Mở Logs tìm TRIAL, trial/fold/trees, END, BEST và FINAL. Output có 600 dòng lịch sử và 203 dòng chỉ số.

## Kết quả

Trial 19 đạt recall trung bình 76,98% so với 72,65% của trial 0. Năm fold lần lượt đạt 81,36%, 76,06%, 83,39%, 71,75% và 72,34%. FPR trung bình 1,46%. Extra Trees dùng 400 cây, lá tối thiểu 2, toàn bộ biến, cân bằng lớp. Trọng số cây 15%, SVM 85%. SVM qua 44, 42, 45, 49, 42 vòng ở năm fold và 44 khi fit lại. Platt qua 11 vòng.

| Phần | n | TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fit lại | 7269 | 1225 | 3 | 6040 | 1 | 99,92% | 0,05% | 99,76% | 99,90% |
| Hiệu chuẩn | 2417 | 323 | 36 | 1971 | 87 | 78,78% | 1,79% | 89,97% | 90,49% |
| Chọn ngưỡng | 2439 | 339 | 29 | 2000 | 71 | 82,68% | 1,43% | 92,12% | 92,35% |

Ngưỡng sau Platt 0,535306921651364. So với [VN local 012 trên cùng operating](https://github.com/LeGiaHung29805/PhisingLenAI/blob/ff96161/reports/kaggle-012.csv), giảm 2 TP và 1 FP. Không chứng minh cải thiện tổng thể. Chưa đánh giá toàn tuyến hoặc xác nhận độc lập. T019 và G2 còn mở.
