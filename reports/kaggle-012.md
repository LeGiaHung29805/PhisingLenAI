# Phase 5 · B1 Việt Nam · 012

[Job Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-vn-transfer-012) · [CSV](kaggle-012.csv) · [Manifest](vn-012.json) · [Tiếp nối](../docs/next_turn/2026-12-20-012-vn-transfer.md)

Nhánh experiment/ml-b1-vn-transfer-012, mã 781c8bf. Kernel 153604453 v1 COMPLETE, private, offline, CPU theo lựa chọn của người dùng. scikit-learn 1.6.1, seed 42. Giới hạn 900 giây, hàm run mất 7,57 giây gồm đọc dữ liệu, chấm 011, fit và lưu 012. Chưa có số liệu chi phí. SHA-256 script tải lại từ Kaggle khớp bản gửi lên 0fab96483422d59d3362a17e655340d86e58a706fd0de3e30720306722d4aef5. Artifact research012.joblib giữ trên Kaggle, hash trong CSV. Cần mã xử lý đặc trưng và bundle 011 để tái tạo điểm kết hợp.

## Dữ liệu

[PhishVN v4](https://doi.org/10.17632/b97hxbxtpd.4), Thai Nguyen Vu, CC BY 4.0. Chỉ dùng train và val gold/silver, loại LLM. Khôi phục tệp từ các khoảng byte sau khi tải trực tiếp quá hạn, xác minh SHA-256 trước xử lý. Giữ phân nhóm 005 trước khi lọc. Sau 789 dòng trùng miền ban đầu, loại thêm 370 dòng qua chỉ mục miền của 56 shard train PhreshPhish và chỉ mục chống trùng sẵn có. Không chấm test hay dùng nhãn test. Còn 13.506 URL, 9.226 miền. Đã xóa bản tải và ma trận tạm trên máy sau khi [dataset riêng tư](https://www.kaggle.com/datasets/thomastedison/phisinglenai-vn-012) sẵn sàng.

## Thiết kế và kết quả

Fit LinearSVC và 400 Extra Trees trên 7.269 mẫu, dùng n-gram ký tự 2–5 của host và path cùng 27 đặc trưng trung hòa giao thức. Logistic regression hiệu chuẩn trên 2.417 mẫu, có hoặc không thêm trung bình hai điểm 011. Giữ nguyên giao thức đã biết. Chọn ngưỡng riêng tối đa recall với FPR dưới 1,5% trên operating rồi cố định trước khi chấm val tác giả.

| Mẫu đo | Mô hình | TP | FP | TN | FN | Recall | FPR |
|---|---|---:|---:|---:|---:|---:|---:|
| Operating | VN | 341 | 30 | 1999 | 69 | 83,17% | 1,48% |
| Operating | VN + 011 | 342 | 30 | 1999 | 68 | 83,41% | 1,48% |
| Val | VN | 17 | 37 | 1320 | 7 | 70,83% | 2,73% |
| Val | VN + 011 | 17 | 38 | 1319 | 7 | 70,83% | 2,80% |
| Val | 011 giả định HTTP | 24 | 1354 | 3 | 0 | 100% | 99,78% |
| Val | 011 giả định HTTPS | 24 | 1219 | 138 | 0 | 100% | 89,83% |
| Val có giao thức | 011 | 0 | 9 | 0 | 0 | Không xác định | 100% |

011 giữ nguyên bundle và ngưỡng 0,5929289009159101. Đối chiếu mã cho thấy cùng cách băm host/path và 28 đặc trưng URL. Chưa xác định nguyên nhân báo nhầm cao. Val thiếu giao thức ở 24/24 dương và 1.348/1.357 âm. Chỉ có 9 âm ghi HTTPS. Không suy rộng sang lưu lượng thực tế.

[Lượt 009](kaggle-009.csv) có 17/24 TP và 40/1.430 FP. Lượt này ít hơn 73 âm, không suy ra cải thiện từ chênh lệch FP. Val đã dùng nhiều lần, chỉ phục vụ nghiên cứu. Chưa đạt mục tiêu 20 TP trở lên và tối đa 27 FP. T019 và G2 còn mở.
