# Lượt 030 · Kiểm tra sự phụ thuộc vào giao thức

**Giữ [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** Cờ HTTPS ảnh hưởng mạnh đến quyết định. Khi học lại, bỏ cờ giảm báo nhầm HTTP nhưng làm mất nhiều TP HTTP và thêm FP HTTPS. Chưa có cấu hình đạt cả hai mục tiêu. B3 giữ nguyên, test và nhãn confirmation đóng.

[Bảng 28 feature](kaggle-030/features.md) · [Kaggle 153749080 v2](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-features-030) · [Log](kaggle-030/kaggle-log.json) · [SHA-256](kaggle-030/sha256.json) · [Tham số](kaggle-030/hyperparameters.json)

## Vì sao bỏ sót?

Trong 89.827 hàng, HTTP có 7.159 dương và 894 âm, tức 88,90% dương. HTTPS có 15.548 dương và 66.226 âm, tức 19,01% dương. Đây là phân bố mẫu nghiên cứu. Tỷ lệ ngoài thực tế chưa biết. Chia nhóm giúp tách miền nhưng không tự xóa tương quan này.

[Can thiệp ghép cặp](kaggle-030/pairs-summary.csv) giữ nguyên mô hình FULL, ngưỡng, hostname, path, cổng và query. Chỉ lật cờ HTTPS thành HTTP khiến AVG chuyển sang cảnh báo ở 2.765/2.995 FN chung. Khi đổi cả giao thức và tính lại độ dài, tỷ lệ chữ số, entropy, có 2.759 FN chung đổi quyết định. Trên toàn nhóm HTTPS gốc, 2.966 dương và 17.974 âm chuyển sang cảnh báo. Chiều HTTP sang HTTPS làm 2.191 dương và 323 âm mất cảnh báo. Đây là độ nhạy đầu vào. Không suy ra trang thật đổi nhãn hoặc có thể cứu từng ấy mẫu khi triển khai.

Sau khi học lại MASK, đổi giao thức đầy đủ trên nhóm HTTPS vẫn làm 283 dương chuyển sang cảnh báo và 17 dương mất cảnh báo. Vẫn có tín hiệu qua ba biến gián tiếp. NEUTRAL đưa cả hai phiên bản về cùng biểu diễn nên không lật quyết định. Đó là kiểm tra tính bất biến, không bảo đảm mô hình hết học theo nguồn.

## [Học lại trên cùng năm fold](kaggle-030/slices-summary.csv)

Mỗi fold tách fit, calibration, chọn ngưỡng và chấm như 028. FULL dùng 28 biến, MASK cố định cờ bằng 0, NEUTRAL quy giao thức về HTTP trước tính bốn biến. Giữ nguyên n-gram và siêu tham số. Mỗi bản tự học ngưỡng trong fold theo cùng trần. Bảng dùng mức chính.

| Bản | TP | FP | Recall | FPR |
|---|---:|---:|---:|---:|
| [022 FULL](kaggle-030/FULL_metrics.csv) |19.483|1.272|85,80%|1,90%|
| [022 MASK](kaggle-030/MASK_metrics.csv) |19.018|1.328|83,75%|1,98%|
| [022 NEUTRAL](kaggle-030/NEUTRAL_metrics.csv) |18.479|1.284|81,38%|1,91%|
| AVG FULL |19.499|1.240|85,87%|1,85%|
| AVG MASK |19.062|1.318|83,95%|1,96%|
| AVG NEUTRAL |18.643|1.324|82,10%|1,97%|

| AVG | Recall HTTP | FPR HTTP | Recall HTTPS | FPR HTTPS | FN chung 029 cứu được |
|---|---:|---:|---:|---:|---:|
| FULL |99,44%|39,37%|79,62%|1,34%|0|
| MASK |90,84%|8,28%|80,78%|1,88%|334|
| NEUTRAL |85,08%|4,47%|80,73%|1,94%|323|

AVG MASK cứu 415 dương, mất 852. Trên HTTPS tăng ròng 179 TP và 356 FP, trên HTTP mất 616 TP và giảm 278 FP. NEUTRAL cứu 406, mất 1.262. Cả hai giảm TP so với FULL ở 5/5 fold. AVG FULL có 4/5 fold giữ FPR dưới 2%, hai biến thể còn lại 3/5. Với 22.707 dương và 67.120 âm, AVG FULL thiếu 938 TP và còn dư 102 FP. Mức phụ xem các CSV metrics, không dùng để chọn lại.

## Giá trị ngoài giao thức

[Hoán vị](kaggle-030/sensitivity-summary.csv) từng biến một lần mỗi fold trên FULL. Độ dài path làm loss tăng khi bị xáo trộn ở cả hai giao thức và cả năm fold gộp. AVG mất ròng 1.023 TP, giảm 28 FP. Độ sâu path cũng tăng loss ở cả hai giao thức. Độ dài URL tổng có tác động trái chiều. Độ dài query có vẻ quan trọng nhưng chỉ có 4 âm chứa query. Các biến tương quan có thể tạo đầu vào thiếu thực tế khi xáo trộn. Không loại biến chỉ dựa vào bảng này. Chỉ giao thức được kiểm bằng cả học lại và can thiệp cặp.

Đề xuất tiếp theo là kiểm đường dẫn trên nhóm có cùng giao thức và độ dài tương đương, tách gốc, query và subdomain. Cần tập mới có đủ âm và dương cho cả hai giao thức trước khi kết luận tín hiệu bền vững. Không chấm lại nguồn ngoài hay chọn theo test.

## Tái lập

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) 81d825d. Với split011.npz trong DIR mới và chỉ mục train đã khóa, chạy `uv run --locked --group ml python -m phisingml.datasets.protocol_030 DIR`. [Gói riêng tư](protocol-030.json) chỉ có khóa và bốn giá trị dẫn xuất từ 50 shard train. Không truy cập trang. Đã xóa file dữ liệu tạm. Dùng `uv run --locked --group ml python -m phisingml.training.stage_030 JOB` và `kaggle kernels push -p JOB -t 1800`. Sau tải kết quả chạy `uv run --locked --group ml python -m phisingml.training.summary_030`.

V1 dừng vì sai số tính nhanh tối đa 1,93 × 10⁻⁸ vượt 10⁻⁸. V2 (2b3fc95) dùng hiệu số float64, chấm cặp trực tiếp và kiểm lại với cùng dung sai. SHA-256 mã 7b521bae216669b85ee4b5a228fd0198f196dcb20d1cb86e094f6f647b951f68. CPU riêng tư offline seed 42. Log xác minh FULL lúc 407,6 giây, MASK 656,6 và NEUTRAL 899,2. Script chạy 888,96 giây, CPU cộng dồn 1.346,79 giây, RAM đỉnh 3.682 MiB. FULL tái lập 028, các biến thể khớp 20 hash chia nhóm. [Phát lại B3](kaggle-030/replay.csv) 501/12/920/110. Bảng tổng hợp được tính từ CSV gốc, không phải đầu ra Kaggle riêng.
