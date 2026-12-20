# Lượt 011 · Quy mô train B1 quốc tế

[Job Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-scale-b1-011) · [CSV](kaggle-011.csv) · [Manifest](scale-011.json) · [Training 002](../docs/specs/training/002-b1-scale-up/spec.md)

## Kết luận

B1 dùng URL đạt recall 86,45% và FPR 1,27% trên 8.000 mẫu xác nhận thuộc 6.683 nhóm độc lập với phần phát triển trong cùng nguồn. Ở ngưỡng cố định 0,5929289009159101, model phát hiện 1.614/1.867 mẫu dương, bỏ sót 253 và báo nhầm 78/6.133 mẫu âm. Có 6.055 TN. Khoảng tin cậy 95% theo 2.000 lần bootstrap nhóm với seed 42 là 84,46–88,31% cho recall và 0,99–1,57% cho FPR. Precision 95,39%, Macro-F1 94,02%, PR-AUC 0,9717, ROC-AUC 0,9884, Brier 0,0306, ECE 0,0046.

Đạt tiêu chí tích hợp nhánh B1 quốc tế. B1 Việt Nam, B3, API, XAI và G2 còn cần bằng chứng riêng. Giữ test đóng, chưa triển khai. Không dùng xác nhận 011 để chỉnh ngưỡng.

## So sánh trên cùng 4.000 mẫu validation

| Số mẫu fit | Dương / âm | Nhóm fit | Ngưỡng | TP / FP | Recall | FPR | Macro-F1 | Fit và hiệu chuẩn |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10.889 | 2.691 / 8.198 | 8.772 | 0,661740 | 727 / 44 | 79,89% | 1,42% | 91,45% | 3,11 s |
| 50.000 | 12.565 / 37.435 | 40.207 | 0,620527 | 776 / 46 | 85,27% | 1,49% | 93,37% | 13,72 s |
| 89.827 | 22.707 / 67.120 | 72.208 | 0,592929 | 791 / 46 | 86,92% | 1,49% | 93,96% | 28,59 s |

Mỗi mốc fit mới từ đầu với cùng cấu hình SVM và Extra Trees 400 cây. Chỉ fit TF-IDF và scaler trên train từng mốc. Logistic kết hợp hai điểm trên 3.000 mẫu hiệu chuẩn chung. Chọn ngưỡng theo recall với FPR < 1,5% trên validation. Bản toàn phần phát hiện thêm 15 mẫu dương so với 50.000 với cùng 46 báo nhầm. Chỉ chấm bản đứng đầu trên xác nhận sau khi lưu và khóa checksum. Mốc 10.889 tái lập quy mô pilot trên bộ chia mới. Không quy chênh lệch so với lượt 010 hoàn toàn cho quy mô dữ liệu vì tập đo và ngân sách FPR đều thay đổi.

## Kiểm kê và cách ly

[PhreshPhish](https://huggingface.co/datasets/phreshphish/phreshphish/tree/eca603e0ecd4f698f8d4d226c088659e72681239), nhóm tác giả PhreshPhish, CC BY 4.0. Kiểm kê 56 shard train với 498.255 hàng. Chỉ sử dụng 168.060 khóa chống trùng đã có từ test tác giả. Không tải lại shard test. Trong 12 shard cũ chỉ xét phần pilot train cho fit. 44 shard mới được kiểm checksum và trích đặc trưng tĩnh. Không truy cập URL mẫu.

| Khoản | Số hàng |
|---|---:|
| Dành riêng từ các lượt cũ, kể cả hàng đã loại | 89.982 |
| Giao thành phần liên thông với phần bảo vệ | 298.155 |
| Không hợp lệ | 3.141 |
| Trùng hoặc mâu thuẫn | 2.150 |
| Đủ điều kiện | 104.827 |
| Trong đó hiệu chuẩn / validation / xác nhận | 3.000 / 4.000 / 8.000 |
| Còn lại để fit, gồm 7.841 mẫu pilot train | 89.827 |

Thiếu 10.173 mẫu cho mốc 100.000. Không lặp mẫu hoặc lấy từ phần giữ lại. Phép loại theo nhóm có thể làm thay đổi phân bố. Cần kiểm tra thêm nguồn và miền mới trước khi phát hành.

## Tái lập

Mã train tại fa7484c, CPU Kaggle riêng tư, scikit-learn 1.6.1, seed 42. Script SHA-256 0f4a075c4122daea97c462764e593d8dc63278ca378a09322405862416ca4810. Chạy 58,16 giây trong vòng thực nghiệm, log Kaggle khoảng 73 giây, chưa tính chuẩn bị dữ liệu và xếp hàng. RAM đỉnh tiến trình khoảng 1.477 MiB. Không dùng GPU hoặc credit Hugging Face.

Model nghiên cứu candidate011.joblib nặng 388.166.141 byte, checksum trong CSV, lưu tại Output của job. Đầu vào là hai dataset riêng tư phisinglenai-scale-011 và phisinglenai-lexical-006. Từ repo dùng lệnh sau để dựng mã và metadata cho việc kiểm toán. Tránh ghi đè phiên đã chấm.

~~~powershell
python -m phisingml.training.stage_scale job011-review
~~~

Để tái tạo dữ liệu cần cache định danh của pilot, 004, 010, chỉ mục chống trùng và bản chia pilot đã khóa. Dùng phisingml.datasets.scale_extract rồi phisingml.datasets.scale_freeze với thư mục đích mới trong môi trường đã khóa. Bản tạm chứa URL được xóa sau xử lý. Chỉ giữ chỉ mục chống trùng và báo cáo trên máy.
