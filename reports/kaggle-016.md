# Phase 5 · 016 · Hiệu chuẩn B1 và ghép B3

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-calibration-016) · [Giao thức](../docs/specs/training/003-b1-b3-lock/plan.md) · [Tham số](kaggle-016/hyperparameters.json) · [CSV](kaggle-016/metrics.csv) · [Lịch sử](kaggle-016/training_history.csv) · [Biểu đồ](kaggle-016/learning_curve.png)

**Kết luận**. Đã khóa hai ngưỡng nghiên cứu, kiểm tra quyết định sau nạp lại và đo tuyến dự phòng trên validation. Toàn tuyến vượt mục tiêu 80% và dưới 2% tại pilot. B1 riêng trên cùng pilot thiếu 1 TP. Chưa có xác nhận độc lập cho cặp này, chưa có kết quả VN. G2 còn mở, test đóng.

## Bằng chứng chạy

Kernel 153626778 v1 COMPLETE, experiment/ml-b1-b3-calibration-016, giao thức 822f2e1, mã 9c28529. SHA-256 của script gửi đi và bản kéo từ Kaggle cùng là 15d2306cf3863bb60dec2fee0f3a6fd121b4e4ec8e4b8f5d97c900a441a7daad. Kaggle CPU riêng tư, offline. scikit-learn 1.6.1, CatBoost 1.2.10, NumPy 2.1.3, seed 42. Chương trình mất 48,24 giây trong giới hạn 1.800 giây, CPU 73,20 giây, RAM đỉnh 1.887,66 MiB. Không có số liệu chi phí. Chưa đo độ trễ API.

- Dùng PhreshPhish v1.0.1 theo [manifest 011](scale-011.json) và [pilot](p01-data.md). Kiểm checksum 011, 006 và 005, số hàng, phân nhóm, nhãn phát triển và thứ tự. Pilot validation đã bị cách ly khỏi fit 011 theo thành phần liên thông của [scale_freeze](../phisingml/datasets/scale_freeze.py). Không đọc nhãn confirmation 011 hoặc test. Các lần đo đều là dữ liệu phát triển đã dùng.
- [015](https://github.com/LeGiaHung29805/PhisingLenAI/blob/c4012fc136cff43d5164f76ed411b6f43ff1d5f8/reports/kaggle-015.md) sàng lọc theo fold đạt 85,11% / 1,49%. Lượt này thay đổi tập đo và cách fit nên không kết luận tăng 2,25 điểm. Fit 89.827 hàng, 22.707 dương, 67.120 âm. Hiệu chuẩn riêng 3.000 hàng. Không tuning lại. LinearSVC C=4, không trọng số lớp, 183 vòng. Extra Trees 400 cây. Hồi quy logistic C=10000 hội tụ sau 14 vòng. Ghi mốc 64, 200 và 400 cây. Log loss là chỉ số đánh giá.
- Dùng đúng CatBoost F07 và hai hệ số Platt từ tuning-001. Kiểm SHA joblib trước khi đóng gói. Ngưỡng cũ tái hiện 485 TP, 9 FP, 923 TN, 126 FN và Brier 0,04515. Không fit lại B3. Hai tệp research016.joblib và frozen016.cbm giữ trên Kaggle. SHA-256 trong JSON, kiểm tra lại điểm và quyết định sau khi nạp. Script tạm có chứa CBM, chỉ gửi vào job riêng tư, không commit.
- Để tái lập, chạy module phisingml.training.stage_016 bằng uv với nhóm ml và đường dẫn thư mục tạm ngoài repo. Cần bundle gốc ở artifacts/runs/tuning-001. Kiểm metadata riêng tư, timeout 1800 khi gửi. Đọc B3 REPLAY, CONFIG, SVM, STEP, METRIC và DONE trong Logs.

## Kết quả tại ngưỡng chính

B1 ≥ 0,5768211260464604 và B3 ≥ 0,8097757217068369. Điều kiện áp dụng riêng trên tuyến được chọn. Dưới đây là số đếm theo từng phép đo.

| Tập và tuyến | n | TP | FP | TN | FN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|
| Validation 011, chọn ngưỡng B1 | 4000 | 795 | 45 | 3045 | 115 | 87,36% | 1,46% |
| Pilot, thử B1 trên tất cả | 1554 | 490 | 9 | 932 | 123 | 79,93% | 0,96% |
| Pilot, B3 đủ HTML | 1543 | 501 | 12 | 920 | 110 | 82,00% | 1,29% |
| Pilot, B1 thiếu HTML | 11 | 2 | 0 | 9 | 0 | 100,00% | 0,00% |
| Pilot, toàn tuyến | 1554 | 503 | 12 | 929 | 110 | 82,06% | 1,28% |

Độ phủ B3 đạt 99,29%, B1 dự phòng 0,71%, 0 mẫu không chấm được trong pilot. Chỉ 2 ca dương ở phần dự phòng. Trên 941 âm, ngân sách dưới 1,5% cho phép 14 FP. B1 dự phòng dùng 0 FP, B3 có 12 FP. Precision toàn tuyến 97,67%, Macro-F1 0,9151, ROC-AUC 0,9853, ECE 0,0319, Brier 0,0448. AUC dùng xác suất ghép. Quyết định dùng ngưỡng từng tuyến.

## Đối chiếu ≤ 1% và giới hạn

Ngưỡng B1 0,7270489759489495, B3 0,8492289332888017 cho toàn tuyến 487 TP, 9 FP, 932 TN và 126 FN, recall 79,45%, FPR 0,96%. Cặp chính phát hiện thêm 16 ca với 3 báo nhầm bổ sung. Chưa đạt đồng thời recall ≥ 80% và mốc ≤ 1% trên toàn tuyến trong hai phương án.

Chưa có nhóm xác nhận mới được xác minh sau khi rà manifest 56 shard train. [PhishVN 012](https://github.com/LeGiaHung29805/PhisingLenAI/blob/cfadf49ed29695345553fde3a5fa8f9b6e9dd5af/reports/vn-012.json) còn 0 dương train có giao thức gốc. Để trống kết quả xác nhận độc lập, Việt Nam và tổng hợp đa nguồn. Không đổi ngưỡng theo pilot để cứu điểm B1. [Bàn giao](../docs/next_turn/2026-12-20-016-calibration.md) · [Bài học](../docs/rut_kinh_nghiem/2026-12-20-016-calibration.md)
