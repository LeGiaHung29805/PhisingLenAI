# Phase 5 · 015 · Sàng lọc B1 theo Training 003

[Kaggle 015 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-tuning-015) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) · [Hợp đồng đặc trưng](../docs/specs/training/003-b1-b3-lock/features.json)

## Dữ liệu và phạm vi

- Dùng [PhreshPhish v1.0.1](p01-data.md) theo [manifest 011](scale-011.json), CC BY 4.0. Giữ toàn bộ 22.707 dương và 67.120 âm của phần fit 011, tổng 89.827 mẫu thuộc 72.208 nhóm. Số lượng không thay đổi trong 015. Không gộp thêm nguồn. Dữ liệu đóng gói không có mốc thu thập từng trang để xác nhận theo thời gian.
- Trong [manifest VN 012](https://github.com/LeGiaHung29805/PhisingLenAI/blob/cfadf49ed29695345553fde3a5fa8f9b6e9dd5af/reports/vn-012.json), 1.226 dương và 4.976/6.043 âm của train thiếu giao thức. Lọc theo giao thức gốc còn 0 dương và 1.067 âm. Loại toàn bộ nguồn này khỏi 015 vì thiếu lớp dương và chưa có nhóm xác nhận mới. T019 còn mở. Không gán điểm quốc tế cho Việt Nam.
- Dùng 28 cột A, TF-IDF n-gram của host và path theo 011. LinearSVC nối chữ với A chuẩn hóa. Extra Trees nhận A gốc. Logistic nhận biên SVM rồi xác suất lớp dương của cây. Không nạp bundle 011. Không thay B3, không chạy PhoBERT, XLM-R hay B4.
- Chỉ truyền train vào tuning sau khi kiểm hash và giao nhóm. Không đọc tệp nhãn xác nhận 011. Giữ nguyên calibration, validation, confirmation bên ngoài 5 fold và test. Chia năm fold theo nhóm với seed 42. Mỗi lần quay có ba fold fit, một fold hiệu chuẩn và một fold để sàng lọc. Giữ các fold này khi đổi seed mô hình. Tái sử dụng điểm Extra Trees trong cùng fold và seed. Có đối chiếu điểm đầu vào logistic với hàm suy luận 011.
- Chọn ngưỡng trên chính fold sàng lọc để tối đa recall khi FPR < 1,5%. Xếp hạng theo recall trung bình năm fold rồi FPR thấp hơn, ưu tiên cấu hình gốc nếu hòa. Không dùng các ngưỡng này cho hệ thống. Mỗi hàng được chấm một lần cho từng cấu hình và seed. Đếm tổng và trung bình tỷ lệ theo fold có thể khác nhau.

## Bằng chứng thực thi

Kernel 153622300 v1 COMPLETE, nhánh experiment/ml-b1-tuning-015, mã 19a415a dựa trên fb51ff5. Mã tải lại từ Kaggle và mã gửi có cùng SHA-256 4bfcd2603b9ca2d0318af34fb5b62f2199f6de073714c8429107aa1f8ce03cac. CPU riêng tư, offline, không GPU. Thời gian chương trình 475,42 giây trong ngân sách 10.800 giây. Tiêu thụ 727,22 giây CPU, RAM đỉnh tiến trình 1.777,18 MiB. Không có số liệu chi phí.

Chạy python -m phisingml.training.stage_015 với đường dẫn mới, gửi script bằng Kaggle CPU. Xem CONFIG, FOLD, BEGIN, SVM, TREES, STEP, END, TRIAL, SELECTED và DONE trong Logs. scikit-learn 1.6.1, Optuna 5.1.0. Hoàn tất 6 trial, 4 lần lặp kiểm tra seed, 50 lần fit SVM (22–346 vòng), 15 rừng với 45 mốc cây và 150 lần hiệu chuẩn (12–14 vòng). Log loss đánh giá trên điểm đã hiệu chuẩn. Không lưu trọng số triển khai trong lượt sàng lọc.

[Tham số](kaggle-015/hyperparameters.json) · [Trials](kaggle-015/trials.csv) · [450 dòng lịch sử](kaggle-015/training_history.csv) · [150 dòng chỉ số](kaggle-015/metrics.csv) · [Tổng hợp](kaggle-015/summary.csv) · [Biểu đồ](kaggle-015/learning_curve.png)

## Kết quả sàng lọc quốc tế

| Trial | C | Trọng số lớp | Recall | FPR | TP | FP | TN | FN |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | 0,25 | Không | 83,816% | 1,494% | 19034 | 1003 | 66117 | 3673 |
| 1 | 0,25 | Cân bằng | 84,095% | 1,493% | 19097 | 1002 | 66118 | 3610 |
| 2 | 4 | Cân bằng | 85,077% | 1,496% | 19320 | 1004 | 66116 | 3387 |
| 3 | 1 | Không | 85,041% | 1,494% | 19312 | 1003 | 66117 | 3395 |
| 4 | 4 | Không | 85,112% | 1,491% | 19328 | 1001 | 66119 | 3379 |
| 5 | 1 | Cân bằng | 85,052% | 1,488% | 19314 | 999 | 66121 | 3393 |

Bảng trên dùng seed 42, mốc 400 cây. Trial 4 có precision 95,07%, Macro-F1 0,9330, PR-AUC 0,9668, ROC-AUC 0,9846, ECE 0,0061 và Brier 0,0357.

| Seed mô hình | Recall mốc 3 | Recall trial 4 | FPR mốc 3 | FPR trial 4 | ΔTP | ΔFP |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 85,041% | 85,112% | 1,494% | 1,491% | +16 | −2 |
| 2026 | 85,041% | 85,063% | 1,491% | 1,481% | +5 | −7 |
| 2027 | 85,006% | 85,068% | 1,490% | 1,487% | +14 | −2 |

**Quyết định**. Giữ trial 4, C=4, class_weight=None cho bước fit và hiệu chuẩn riêng. Mức tăng nhỏ so với độ lệch chuẩn recall 1,13 điểm phần trăm giữa fold của trial 4 ở seed 42. Ba seed dùng cùng các nhóm nên không phải ba tập xác nhận độc lập. Recall train gần 100% cần kiểm tra trên miền mới. Không so trực tiếp với 86,45% xác nhận 011. Chưa xác nhận độc lập B1 mới, Việt Nam, B3 hoặc toàn tuyến. G2 còn mở, test đóng, không merge theo điểm này.

[Tiếp nối](../docs/next_turn/2026-12-20-015-b1-tuning.md) · [Bài học](../docs/rut_kinh_nghiem/2026-12-20-015-b1-tuning.md)
