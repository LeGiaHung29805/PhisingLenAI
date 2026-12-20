# Phase 5 · 014 · Độ ổn định B1 Việt Nam

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-vn-stability-014) · [Spec](../docs/specs/training/001-ml-ablation-selection/spec.md) · [Kế hoạch](../docs/specs/training/001-ml-ablation-selection/plan.md) · [Nhật ký](../docs/next_turn/2026-12-20-014-vn-stability.md)

Kernel 153609590 v1 COMPLETE, riêng tư, offline, CPU theo lựa chọn của người dùng. Nhánh experiment/ml-b1-vn-stability-014 kế thừa f38d851. Chốt thiết kế tại 29bf5d2, mã chạy bb1bb22. SHA-256 của script trên Kaggle và bản gửi cùng là 69036ec409ddb599ccb01d41b8668caa214366b6eff3304e6012df684c409985. Chương trình chạy 53,01 giây trong giới hạn 900 giây, dùng 85,46 giây CPU, RAM đỉnh tiến trình 379,40 MiB. Không dùng GPU. Chưa có số liệu chi phí.

## Dữ liệu và kiểm soát

[PhishVN trên Zenodo](https://zenodo.org/records/22849019) và [bài mô tả nguồn](https://www.sciencedirect.com/science/article/pii/S2352340926007420) cùng thuộc PhishVN. Chưa xác minh được nguồn độc lập có cả hai lớp, giao thức gốc, mốc thu thập, giấy phép và miền mới. T019 còn mở. Dùng [manifest 012](vn-012.json) chỉ để lấy 7.269 dòng train, gồm 1.226 dương và 6.043 âm. Kiểm hash trước lọc và không chấm calibration, operating, challenge hay test.

Ba seed 42, 2026, 2027. Mỗi seed xoay năm lần, mỗi lần ba fold fit, một fold chọn ngưỡng FPR dưới 1,5%, một fold chấm ngưỡng cố định. Mỗi miền chỉ thuộc một fold trong từng seed. Giữ nguyên fold ngoài khi giảm số âm. Hai mô hình dùng chung SVM trong mỗi cách lấy mẫu. Không chạy Optuna vì đối chứng cố định theo trial 19. Không fit Platt hay xuất mô hình triển khai.

## Kết quả chấm trên miền giữ ra

Mỗi seed cộng số đếm năm fold trước khi tính chỉ số. Bảng ghi trung bình ba seed và độ lệch chuẩn mẫu theo điểm phần trăm. Khoảng cách recall là trung bình chênh lệch train trừ validation của 15 cặp fold.

| Cấu hình | Recall ± SD | FPR ± SD | Khoảng cách recall | Fold đạt | Seed đạt |
|---|---:|---:|---:|---:|---:|
| SVM gốc | 74,80 ± 1,55% | 1,39 ± 0,14% | 23,57 | 2/15 | 0/3 |
| SVM + cây gốc | 74,36 ± 1,18% | 1,46 ± 0,15% | 25,15 | 0/15 | 0/3 |
| SVM 1:1 | 66,72 ± 2,27% | 1,60 ± 0,23% | 18,65 | 0/15 | 0/3 |
| SVM + cây 1:1 | 65,82 ± 1,04% | 1,49 ± 0,06% | 21,37 | 0/15 | 0/3 |

| SVM gốc | TP | FP | TN | FN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 901 | 78 | 5965 | 325 | 73,49% | 1,29% |
| 2026 | 912 | 80 | 5963 | 314 | 74,39% | 1,32% |
| 2027 | 938 | 94 | 5949 | 288 | 76,51% | 1,56% |

Mỗi seed cần ít nhất 981 TP và tối đa 120 FP. SVM gốc thiếu lần lượt 80, 69 và 43 TP. Thêm cây giảm log loss nhưng recall trung bình thấp hơn 0,44 điểm và FPR cao hơn 0,07 điểm. Chênh lệch nhỏ qua ba lần chia lại cùng tập, chưa kết luận ưu thế thống kê. Lấy mẫu 1:1 thu hẹp khoảng cách train và validation song làm mất 8,08 điểm recall ở SVM. Không cấu hình nào qua SC-014b. Giữ test đóng, không tích hợp. Lượt 013 chọn ngưỡng ngay trên fold đo với bốn fold fit, vì vậy không suy ra suy giảm từ 76,98% của 013.

## Kiểm chứng

Chạy python -m phisingml.training.stage_vn_014 với thư mục mới rồi gửi script lên Kaggle. Đối chiếu CONFIG, FIT, SVM iterations, EXTRA, STEP và DONE trong Logs. SVM hội tụ sau 38–50 vòng. Có 120 mốc, mỗi mốc ba phần dữ liệu. Biểu đồ dùng trung bình không trọng số qua 15 fold nên có thể lệch nhẹ so với bảng gộp theo seed.

[Tham số](kaggle-014/hyperparameters.json) · [360 dòng lịch sử](kaggle-014/training_history.csv) · [180 dòng chỉ số](kaggle-014/metrics.csv) · [Theo seed](kaggle-014/by_seed.csv) · [Tổng hợp](kaggle-014/summary.csv) · [Biểu đồ](kaggle-014/learning_curve.png)
