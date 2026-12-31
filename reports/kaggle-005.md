# Phase 5 · Kaggle 005 · XGBoost

[CSV](kaggle-005.csv) · [CPU v1](https://www.kaggle.com/code/thomastedison/phisinglenai-005-cpu) · [CUDA](https://www.kaggle.com/code/thomastedison/phisinglenai-005-cuda) · [Lượt 004](g2-b1-recall-fpr.md)

Hai bộ đặc trưng riêng tư theo CC BY 4.0, không chứa URL gốc, HTML hoặc hàng test. [PhreshPhish](https://www.kaggle.com/datasets/thomastedison/phisinglenai-phresh-dev) lấy lại split pilot đã xác minh, 10.889 train, 1.554 calibration và 1.554 validation. [PhishVN v4](https://www.kaggle.com/datasets/thomastedison/phisinglenai-vn-dev) của Thai Nguyen Vu dùng gold/silver, loại 789 hàng giao miền. Có 7.452 train, 2.485 calibration, 2.485 chọn ngưỡng và 1.454 val tác giả. CSV ghi revision, checksum và ngưỡng. Với PhishVN, split_hash là SHA-256 toàn tệp đặc trưng kèm phân hoạch.

| Tập | Mô hình | TP/FP/TN/FN | Recall | FPR | Macro-F1 |
|---|---|---|---:|---:|---:|
| Chọn ngưỡng quốc tế | B1 | 420/18/923/193 | 68,52% | 1,91% | 0,8483 |
| Đủ HTML | B3 | 512/17/915/99 | 83,80% | 1,82% | 0,9193 |
| Chọn ngưỡng quốc tế | B3 + B1 | 514/17/924/99 | 83,85% | 1,81% | 0,9198 |
| Val Việt Nam | B1-VN | 13/36/1394/11 | 54,17% | 2,52% | 0,6698 |

Ngưỡng B3 dùng ngân sách FP còn lại sau 11 mẫu chuyển sang B1. Cùng validation chọn ngưỡng, lượt 004 dùng CatBoost và n-gram đạt 522 TP, 17 FP. Lượt này giảm 8 TP. Việt Nam giảm từ 17 xuống 13 TP và từ 51 xuống 36 FP. Không so với tập xác nhận độc lập 004. PhishVN thiếu giao thức gốc. Giữ ứng viên 004, G2 chưa đạt, test đóng.

Kaggle nhận cấu hình T4 nhưng PyTorch báo thiếu CUDA. Phiên đối chứng riêng chạy XGBoost 3.4.1 trên CPU, seed 42, hiệu chuẩn Platt. Log dài khoảng 29 giây, chưa tính chờ. Không dùng credit HF. Model nghiên cứu nằm trong output riêng tư. Chưa chạy lại n-gram hay xác nhận GPU.

Để tái lập với hai dataset đã tạo, chạy từ gốc repo, thay OWNER bằng chủ dataset và chọn thư mục mới. Dùng cuda thay cpu khi kiểm GPU.

~~~powershell
python -m phisingml.training.stage_005 notebook005 OWNER cpu
kaggle kernels push -p notebook005 -t 900
~~~
