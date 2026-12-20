# PhisingLenAI · Kết quả baseline ngày 20/12/2026

**Quyết định nghiên cứu** — Giữ CatBoost F07 và XGBoost E03 để đánh giá tiếp. Chưa chốt G2, chưa mở test, chưa cấp phép triển khai. CatBoost phát hiện thêm 6 trang phishing ở cùng số cảnh báo sai. Khoảng tin cậy của chênh lệch Macro-F1 còn chứa 0.

[01 · Nguồn và split](p01-data.md) · [02 · Benchmark URL](p02-benchmark.md) · [03 · Nhóm feature](p03-groups.md) · [Kế hoạch](../phisingml/KE_HOACH_TRAIN.md)

## So cặp trên validation

10.787 mẫu train, 1.548 mẫu calibration, 1.543 mẫu validation cùng ID có đủ URL và HTML. Trong validation có 611 phish, 932 benign. Fit Platt trên calibration. Với mỗi cấu hình, chọn ngưỡng có recall cao nhất trên validation khi FPR ≤ 1%, ưu tiên FPR thấp hơn rồi ngưỡng cao hơn nếu đồng hạng. Đây là số đo trên tập chọn ngưỡng.

| Cấu hình | TP / FP / TN / FN | Recall | FPR | Precision | Macro-F1 | AP | ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|
| XGBoost B1 · URL | 391 / 9 / 923 / 220 | 63,99% | 0,966% | 97,75% | 0,8316 | 0,9291 | 0,9373 |
| XGBoost B2 · HTML | 282 / 9 / 923 / 329 | 46,15% | 0,966% | 96,91% | 0,7353 | 0,9104 | 0,9350 |
| XGBoost B3 bỏ C | 472 / 8 / 924 / 139 | 77,25% | 0,858% | 98,33% | 0,8958 | 0,9776 | 0,9833 |
| XGBoost E03 · 62 biến | 479 / 9 / 923 / 132 | 78,40% | 0,966% | 98,16% | 0,9004 | 0,9773 | 0,9828 |
| CatBoost S05-F07 · 62 biến | 485 / 9 / 923 / 126 | 79,38% | 0,966% | 98,18% | 0,9048 | 0,9801 | 0,9851 |

| Cấu hình | Ngưỡng | ECE | Brier | p95 model và hiệu chuẩn |
|---|---:|---:|---:|---:|
| B1 ghép cặp | 0,822237 | 0,0277 | 0,0898 | 0,539 ms |
| B2 | 0,926574 | 0,0324 | 0,1011 | 0,600 ms |
| B3 bỏ C | 0,888571 | 0,0257 | 0,0494 | 0,598 ms |
| E03 | 0,873883 | 0,0238 | 0,0500 | 0,634 ms |
| S05-F07 | 0,849229 | 0,0321 | 0,0451 | 0,955 ms |

ECE dùng 10 khoảng rộng 0,1. AP là average precision. p95 đo 200 lượt dự đoán từng vector trên CPU, chưa gồm đọc HTML, trích biến, ghi P1 hay thời gian API.

### Phân tích độ bất định

Lấy lại 2.000 mẫu bootstrap theo nhóm trên validation, seed 42, giữ nguyên ngưỡng và cặp dự đoán. Đây là khoảng tin cậy có điều kiện trên bộ validation đã dùng để chọn ngưỡng.

- E03 so với B1 trên cùng trang có Δ Macro-F1 = +0,0688, CI 95% từ +0,0498 đến +0,0884. Thêm HTML và tương tác giúp phát hiện thêm 88 ca ở cùng 9 FP.
- E03 so với bản bỏ C có Δ Macro-F1 = +0,0046, CI 95% từ −0,0021 đến +0,0114. Chưa khẳng định được lợi ích riêng của 10 tương tác.
- CatBoost so với E03 có Δ Macro-F1 = +0,0045, CI 95% từ −0,0047 đến +0,0141. Recall CatBoost có CI 95% từ 71,62% đến 85,98%. FPR có CI 95% từ 0,42% đến 1,64%, vẫn có khả năng vượt 1%.

## Trường hợp thiếu HTML và phạm vi áp dụng

Trên 1.554 URL hợp lệ trong validation, 613 phish và 941 benign, E01 Logistic Regression có recall 41,11%, FPR 0,850% và Macro-F1 0,7061. E02 XGBoost dùng URL đạt 65,25%, 0,956% và 0,8382. E02 còn thiếu mục tiêu Macro-F1 0,84, Brier 0,0894 cao hơn mức 0,08.

Mô phỏng E03 khi có HTML và E02 khi thiếu HTML cho 481 TP, 9 FP, 932 TN, 132 FN. Recall 78,47%, Macro-F1 0,9009. Có 11/1.554 ca hạ về URL, chỉ hai ca dương. Độ phủ 100% tính trong tập đã qua lọc. Chưa đủ bằng chứng cho dự phòng khi thiếu HTML ngoài thực tế.

| Lát của tuyến E03 + E02 | Mẫu | Recall | FPR |
|---|---:|---:|---:|
| Tiếng Anh | 1.176 | 75,60% | 0,88% |
| Tiếng Nhật | 194 | 93,75% | 0% |
| Tiếng Việt | 0 | Chưa đo | Chưa đo |
| 2024 | 890 | 82,01% | 1,14% |
| 2025 | 664 | 75,52% | 0,61% |

Không có cơ sở suy rộng sang người dùng Việt Nam. Cần bổ sung tập Việt Nam có nhãn phù hợp, tập hợp lệ khó và kiểm tra miền mới theo thời gian. Chưa gán nhãn T01–T07 hay thử học sâu. Giữ test nội bộ và benchmark tác giả riêng.

## Kiểm chứng và artifact

- Run `baseline-20261220T104943Z`, code baseline `0d2e8c2`, kiểm tra `2bd7a34`, so nhóm và CatBoost `b863bc5`. Tham số cố định trong [baselines.json](../phisingml/experiments/baselines.json). Không tuning theo test.
- Lưu cục bộ ở `artifacts/runs/baseline-20261220T104943Z/`. Xem `run.json`, `audit.json`, `feature-groups.json` và `challenger/run.json`. Ba file chính là `E02.joblib`, `E03.joblib`, `challenger/S05-F07.joblib`. Mỗi file chứa estimator, calibrator, cột, ngưỡng và trạng thái nghiên cứu. Dùng đúng phiên bản thư viện trong uv.lock.
- Đã nạp lại 6 model baseline, đối chiếu xác suất với sai số tuyệt đối tối đa cho phép 10⁻⁶ và xác nhận toàn bộ quyết định khớp. Kiểm vector trên 15 snapshot gốc, gồm 11 ca dự phòng và một ca cho mỗi ô TP/FP/TN/FN. Nạp lại CatBoost và đối chiếu xác suất riêng.
- Kiểm tra tính cộng TreeSHAP trên raw margin của E03, sai số tối đa khoảng 5 × 10⁻⁶. Ba biến có trung bình độ lớn đóng góp cao nhất là tỷ lệ liên kết ngoài miền, độ dài path và số cấp miền phụ. Chưa kiểm E-ID và vị trí DOM thủ công, chưa kiểm TreeSHAP cho CatBoost. Chưa đo độ trễ toàn tuyến.
- Giữ tập train gốc theo nhóm, không cân bằng lại. Chưa so sánh trọng số lớp và 1:1. Đây là lượt thử 6/56 tệp train, chưa chạy toàn bộ PhreshPhish.
