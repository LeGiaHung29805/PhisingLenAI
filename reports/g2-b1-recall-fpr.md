# Lượt 004 · Train và xác nhận B1

**Kết quả** · Tuyến CatBoost B3 + B1 mới đạt recall ≥ 80% và FPR < 2% trên 7.309 mẫu xác nhận PhreshPhish. B1 chạy riêng và B1 Việt Nam chưa đạt cặp mục tiêu. Test cuối vẫn khóa.

[Spec Training 001](../docs/specs/training/001-ml-ablation-selection/spec.md) · [Lượt trước](g2-vietnam.md)

## Chọn ứng viên và ngưỡng

So XGBoost, LightGBM, CatBoost và logistic regression kết hợp n-gram ký tự với biến số. N-gram lấy hostname và path, bỏ query. Tất cả được fit lại trong mỗi fold train theo nhóm. Recall CV tại FPR < 2% lần lượt là 68,26%, 67,63%, 67,44% và 78,66% trên PhreshPhish. Bản n-gram dẫn đầu và được fit trên toàn train, hiệu chuẩn Platt trên calibration. CatBoost B3 giữ bundle đã xác minh từ `tuning-001`.

Trên validation dùng chọn ngưỡng, B1 mới dùng 0,689657 và đạt recall 75,20%, FPR 1,81%, Brier 0,0665. B3 dùng 0,747387 theo ngân sách FP còn lại sau B1 và toàn tuyến đạt recall 85,15%, FPR 1,81%. Sau đó giữ nguyên hai ngưỡng trên tập xác nhận.

## PhreshPhish · Tập xác nhận mới

Tạo validation từ ba shard train chưa dùng, 007, 027 và 047. Loại 20.208/27.763 mẫu vì thành phần liên thông giao với các shard đã dùng, gồm khóa định danh test tác giả đã có trong cache. Tiếp đó loại 214 mẫu lỗi và 32 bản ghi trùng hoặc xung đột. Đã kiểm SHA, ID, miền, cụm nội dung và hash. Còn 2.089 ca dương và 5.220 ca âm, thuộc 7.095 nhóm. Có 61 ca phải dùng B1 do thiếu HTML. Tập này cùng nguồn với train, nên đo độ tổng quát sang nhóm mới trong nguồn.

| Tuyến và ngưỡng | TP / FP / TN / FN | Recall | FPR | Precision | Macro-F1 | PR-AUC | ROC-AUC | ECE | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 XGBoost gốc | 1.415 / 77 / 5.143 / 674 | 67,74% | 1,48% | 94,84% | 0,8611 | 0,9181 | 0,9527 | 0,0746 | 0,0785 |
| B1 XGBoost ở ngân sách mới | 1.505 / 132 / 5.088 / 584 | 72,04% | 2,53% | 91,94% | 0,8711 | 0,9181 | 0,9527 | 0,0746 | 0,0785 |
| B1 n-gram chạy riêng | 1.665 / 118 / 5.102 / 424 | 79,70% | 2,26% | 93,38% | 0,9048 | 0,9521 | 0,9752 | 0,0179 | 0,0515 |
| B3 + B1 XGBoost gốc | 1.750 / 44 / 5.176 / 339 | 83,77% | 0,84% | 97,55% | 0,9328 | 0,9728 | 0,9849 | 0,0498 | 0,0414 |
| B3 + B1 XGBoost ở ngân sách mới | 1.847 / 83 / 5.137 / 242 | 88,42% | 1,59% | 95,70% | 0,9442 | 0,9728 | 0,9849 | 0,0498 | 0,0414 |
| B3 + B1 n-gram ở ngân sách mới | 1.849 / 82 / 5.138 / 240 | **88,51%** | **1,57%** | 95,75% | 0,9448 | 0,9731 | 0,9851 | 0,0493 | 0,0410 |

CI 95% theo nhóm của tuyến mới là 87,02%–89,91% cho recall và 1,25%–1,91% cho FPR. B1 mới chỉ đổi 3 quyết định toàn tuyến so với giữ XGBoost và chọn cùng ngân sách. Phần tăng lớn của toàn tuyến đến từ đổi ngưỡng B3. Chỉ có 6 mẫu được gắn ngôn ngữ vi trong tập xác nhận.

## PhishVN và âm khó

Giữ URL ở dạng chung cho HTTP/HTTPS. Train trong phần train gold/silver của tác giả, tách miền giữa fit, calibration, chọn ngưỡng và val. Val này đã dùng trong nghiên cứu trước. Chỉ có 24 ca dương và 1.430 ca âm trong val sau lọc.

| B1 Việt Nam trên val | TP / FP / TN / FN | Recall | FPR | Precision | Macro-F1 | PR-AUC | ECE | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| XGBoost lượt 003 | 9 / 8 / 1.422 / 15 | 37,50% | 0,56% | 52,94% | 0,7155 | 0,3949 | 0,1339 | 0,0385 |
| N-gram và biến số lượt 004 | 17 / 51 / 1.379 / 7 | 70,83% | 3,57% | 25,00% | 0,6745 | 0,5098 | 0,0652 | 0,0288 |

Mở rộng lên 19 URL chính thức từ 11 miền, thêm hướng dẫn thanh toán và cảnh báo giả mạo. Sau khi kiểm giao với PhreshPhish gốc và cả hai phần phát triển PhishVN, còn ba URL ở hai miền độc lập. B1 quốc tế mới báo nhầm 0/3. B1 Việt Nam báo nhầm 2/3. Đây là kiểm tra từng ca trên mẫu nhỏ. Chưa có tập Việt Nam đủ hai lớp với giao thức gốc đã xác minh. [PhishVN v4](https://data.mendeley.com/datasets/b97hxbxtpd/4) · [Danh sách URL bổ sung](../phisingml/datasets/vietnam_hard_negatives_extra.json)

## Tái lập và trạng thái

- `artifacts/runs/b1-recall-fpr-001/run.json` ghi CV, ngưỡng, SHA của model. `independent.json` ghi số đếm và CI. `data/splits/g2-independent-002/manifest.json` ghi checksum và nguồn của tập xác nhận. Bản 001 của tập chỉ thiếu cột row_num, lượt đó dừng trước khi chấm.
- `artifacts/runs/b1-vietnam-002/run.json` và `official-negatives-expanded.json` ghi số liệu Việt Nam. Cập nhật tập âm khó sau khi chọn model, giữ nguyên ngưỡng.
- Chạy module `phisingml.datasets.independent_validation` trước, sau đó `phisingml.training.b1_recall_fpr` để fit và chạy lại với `--verify <cohort>`. Dùng `phisingml.training.b1_vietnam_comparison` cho PhishVN. Lưu vào thư mục mới khi tái lập.
- Tiêu chí recall/FPR mới đạt cho toàn tuyến trên PhreshPhish. G2 còn thiếu B1 chạy riêng, đánh giá Việt Nam độc lập và đo API tích hợp có lưu P1. Không dùng tập xác nhận này để chỉnh ngưỡng rồi báo lại như một đánh giá độc lập.
