# Lượt 031 · Có nên giữ độ dài và độ sâu path?

**Giữ cả hai biến và [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** Khi học lại, cả ba cách bỏ biến đều giảm recall gộp và tăng log loss của cả 022 và AVG. Chưa đạt đồng thời recall ≥90% và FPR <2%. Giữ B3, test và nhãn confirmation đóng. Không xuất ứng viên mới.

[Kaggle 153855511 v2](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-path-031) · [Log gốc](kaggle-031/kaggle-log.json) · [SHA-256](kaggle-031/sha256.json) · [Tham số và CI](kaggle-031/hyperparameters.json) · [Tổng hợp](kaggle-031/pooled.csv) · [Phân nhóm](kaggle-031/summary.csv)

## Đối chứng trên 89.827 mẫu ngoài fold

Mỗi lần loại biến, cố định cột tương ứng bằng 0 trong cả fit và dự đoán. Cột 3 là số ký tự path, cột 5 là số dấu / sau chuẩn hóa 020. Để chỉ đo đóng góp trực tiếp, trọng số dương ngoài gốc vẫn tính từ bản gốc như 021 B. Năm hash trọng số trùng giữa các cấu hình. Giữ nguyên các biến còn lại, hai cách biểu diễn n-gram, tham số và 20 hash chia nhóm 028. Học lại hai SVM, cây, calibration và ngưỡng trong từng fold. Mỗi mô hình có ngưỡng riêng theo cùng ngân sách nội bộ. FULL khớp 028. [Phát lại](kaggle-031/replay.csv) B3 pilot TP/FP/TN/FN 501/12/920/110.

| Đầu vào | Bản | TP / FP | Recall | FPR | Log loss |
|---|---|---:|---:|---:|---:|
| [Đủ](kaggle-031/FULL_metrics.csv) |022|19.483 / 1.272|85,80%|1,90%|0,13109|
| [Bỏ độ dài](kaggle-031/NO_LEN_metrics.csv) |022|19.391 / 1.259|85,40%|1,88%|0,13251|
| [Bỏ độ sâu](kaggle-031/NO_DEPTH_metrics.csv) |022|19.449 / 1.268|85,65%|1,89%|0,13192|
| [Bỏ cả hai](kaggle-031/NEITHER_metrics.csv) |022|19.357 / 1.252|85,25%|1,87%|0,13352|
| Đủ |AVG|19.499 / 1.240|85,87%|1,85%|0,12987|
| Bỏ độ dài |AVG|19.450 / 1.253|85,66%|1,87%|0,13110|
| Bỏ độ sâu |AVG|19.442 / 1.235|85,62%|1,84%|0,13070|
| Bỏ cả hai |AVG|19.448 / 1.258|85,65%|1,87%|0,13204|

Mức phụ 1,8% khi chọn ngưỡng cũng cho AVG đủ biến nhiều TP nhất (19.382 so với 19.303, 19.297 và 19.260). Mức chính AVG đủ biến chỉ giữ FPR dưới 2% ở 4/5 fold. Còn thiếu 938 TP, dư địa tăng 102 FP trên 22.707 dương và 67.120 âm.

## Phân tích ghép cặp

| AVG so với đủ biến | TP cứu / mất | ΔTP | ΔFP | Fold giảm TP | Khoảng 95% Δ recall, điểm % |
|---|---:|---:|---:|---:|---:|
| Bỏ độ dài |51 / 100|−49|+13|4/5|−0,325 đến −0,102|
| Bỏ độ sâu |39 / 96|−57|−5|5/5|−0,358 đến −0,150|
| Bỏ cả hai |89 / 140|−51|+18|5/5|−0,368 đến −0,080|

Bootstrap 2.000 lần theo nhóm trên dự đoán đã có. Khoảng chênh FPR đều chứa 0. Chênh recall của 022 lần lượt có khoảng −0,543 đến −0,270, −0,271 đến −0,026 và −0,727 đến −0,390 điểm %. Các khoảng này không bao gồm biến động do chia và học lại lần khác. Trong JSON, các mục vs_full dùng delta theo chiều bản bỏ biến trừ FULL.

- Bỏ độ dài khiến AVG mất ròng 49 TP HTTPS và không đổi tổng TP HTTP. Bỏ độ sâu mất 54 TP HTTPS và 3 TP HTTP.
- Bỏ cả hai làm AVG mất 70 TP ở gốc, giảm 9 FP. Ngoài gốc tăng 19 TP nhưng thêm 27 FP. Riêng path dài trên 30 ký tự tăng 15 TP và thêm 12 FP. Nhóm có query chỉ có 4 âm, chưa đủ đánh giá FPR.
- Đóng góp phụ thuộc biến còn lại. Khi đã bỏ độ sâu, bỏ thêm độ dài tăng 6 TP AVG nhưng thêm 23 FP và tăng loss. Không cộng hai hiệu ứng riêng lẻ. Với 022, bỏ độ dài giảm 92 TP khi có độ sâu và cũng giảm 92 TP khi thiếu độ sâu.
- Lượt 030 xáo trộn độ dài trên AVG đã fit làm mất ròng 1.023 TP. Lượt 031 học lại mất 49. Từ tổng độ dài trừ giao thức, hostname, query và dấu phân cách có thể suy ra đúng độ dài path ở 89.807/89.827 hàng. Tổng số n-gram path thô 2–5 của bản P phù hợp công thức theo độ dài ở cả 89.827 hàng. Điều này cho thấy có tín hiệu thay thế trước lọc và chuẩn hóa, chưa chứng minh mô hình đã học phép tính ấy. Không suy rộng sang giá trị toàn bộ path hay miền mới.

## Bằng chứng và tái lập

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) d0567a5. V1 dừng trước fit do kiểm số đếm phát lại thất bại, thiếu log để xác định nguyên nhân. V2 (5b40789) ghi số đếm thô và thêm xử lý một điểm validation sát ngưỡng trong 10⁻¹². Log v2 xác nhận mọi số đếm thô khớp ngay, không dùng xử lý này. Ngưỡng ngoài fold không đổi quy tắc.

Từ gốc repo chạy `uv run --locked --group ml python -m phisingml.training.stage_031 JOB` với thư mục mới rồi `kaggle kernels push -p JOB -t 1800`. CPU riêng tư offline, seed 42. Script tải lại có SHA-256 28310007e4a9ddb0e76a598af5803d9cc38561ebef585eccb357fcaa7a2f9349. Log xác minh FULL ở giây 284,1, NO_LEN 547,2, NO_DEPTH 803,9 và NEITHER 1.064,3. Script 1.053,99 giây, CPU cộng dồn 1.390,95 giây, RAM đỉnh 3.543 MiB. Tổng hợp CSV bằng `uv run --locked --group ml python -m phisingml.training.summary_031` sau khi tải kết quả. [Chi tiết từng fold](kaggle-031/slices.csv). Không đánh giá lại nguồn ngoài, chưa đạt xác nhận mới V05.
