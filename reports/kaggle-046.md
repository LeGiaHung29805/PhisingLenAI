# 046 · Kết hợp xác suất B1 và B3 ngoài fold

**50/50 có Recall cao nhất trong các tuyến có FPR gộp dưới 2%.** Tuy nhiên 131/6.592 báo nhầm đã chạm giới hạn. Nếu ưu tiên kiểm soát FPR, nên kiểm tra tiếp 25/75. Chưa có phương án đạt đồng thời 90% và dưới 2%.

[Kaggle 154069560 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-score-fusion-046/versions/1) · [Log](kaggle-046/kaggle-log.json) · [Cấu hình](kaggle-046/hyperparameters.json) · [SHA-256](kaggle-046/sha256.json) · [Lịch sử fit](kaggle-046/history.csv) · [Phân nhóm](kaggle-046/splits.csv) · [Hệ số](kaggle-046/fusion.csv)

## Kết quả trên 4.297 phishing và 6.592 hàng hợp pháp

| B1/B3 | TP | FN | FP | Recall | FPR | Fold có FPR <2% |
|---|---:|---:|---:|---:|---:|---:|
| B1 | 3344 | 953 | 151 | 77,82% | 2,291% | 2/5 |
| Ưu tiên B3 | 3549 | 748 | 122 | 82,59% | 1,851% | 3/5 |
| 25/75 | 3621 | 676 | 109 | 84,27% | 1,654% | 3/5 |
| 50/50 | 3657 | 640 | 131 | 85,11% | 1,987% | 2/5 |
| 75/25 | 3546 | 751 | 152 | 82,52% | 2,306% | 2/5 |
| Logistic | 3691 | 606 | 135 | 85,90% | 2,048% | 1/5 |
| OR | 3816 | 481 | 235 | 88,81% | 3,565% | 1/5 |
| AND | 3077 | 1220 | 38 | 71,61% | 0,576% | 5/5 |

[Chỉ số và khoảng 95%](kaggle-046/metrics.csv) · [Ngưỡng và từng fold](kaggle-046/folds.csv) · [Thay đổi lỗi](kaggle-046/changes.csv) · [Chất lượng xác suất](kaggle-046/scores.csv)

- So với ưu tiên B3, 25/75 cứu 102 mẫu, mất 30, sửa 27 báo nhầm và thêm 14. Kết quả ròng là thêm 72 TP và giảm 13 FP. So với B1, 50/50 cứu 406 mẫu, mất 93, sửa 75 FP và thêm 55.
- Bootstrap ghép cặp 2.000 lần theo nhóm trên dự đoán cố định cho khoảng FPR 95% của 25/75 là 1,333–1,977%, 50/50 là 1,654–2,346%, Logistic là 1,715–2,406%. Khoảng này chưa tính biến động khi học lại. Ngay cả 25/75 cũng vượt 2% ở fold 2 và 5.
- Logistic học hệ số dương cho cả hai điểm, hệ số B3 lớn hơn B1 ở cả năm fold. So với 50/50, Logistic tăng ròng 34 TP và 4 FP. Không nâng ngưỡng dựa trên kết quả chấm.
- Với 10.787 hàng đủ HTML, Recall/FPR của 25/75 đạt 84,29%/1,657%, 50/50 đạt 85,13%/1,995% và Logistic đạt 85,93%/2,056%. Cả 102 hàng thiếu HTML dùng quyết định B1, bắt 22/27 phishing và báo nhầm 1/75. Mẫu nhỏ nên chưa kết luận về độ ổn định khi thiếu HTML.

## Phạm vi và cách tái lập

Đăng ký tại 88f16b3, mã a3454e0. Dùng `uv run --locked --group ml python -m phisingml.training.stage_046 DIR` với thư mục mới, gửi script lên Kaggle CPU riêng tư offline. Mã tải ngược khớp SHA-256. Script chạy 71,77 giây, chưa tính khởi tạo Kaggle. Dùng PhreshPhish pilot train, 9.169 nhóm, chuẩn 020 sửa 386 URL cho B1. B3 dùng 62 biến gốc.

Mỗi fold ngoài giữ riêng nhóm chấm, hiệu chuẩn và chọn ngưỡng theo [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md). Ba lần fit bên trong tạo điểm ngoài nhóm cho Logistic, lần thứ tư học lại cặp nền để chọn ngưỡng và chấm. Tổng cộng 20 cặp, mỗi cặp gồm LinearSVC, 400 ExtraTrees và 180 vòng CatBoost. Ngưỡng cho từng tuyến điểm trừ trước FP thiếu HTML và tuân thủ 50 × FP < số âm trên phần chọn ngưỡng. OR và AND dùng trực tiếp hai quyết định đơn. Không có một ngưỡng triển khai chung.

Đây là đối chứng học lại trên tập nhỏ hơn. Không so chênh lệch trực tiếp với pilot validation 045, không suy rộng sang Việt Nam. Giữ B1 022, B3 016, test và confirmation đóng. Chưa đủ xác nhận độc lập G2 để merge.
