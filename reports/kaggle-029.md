# Lượt 029 · Vì sao B1 bỏ sót phishing ngoài fold?

**Giữ [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** Hai bản cùng bỏ sót 2.995 dương thuộc 2.377 nhóm liên thông. Trong đó 2.307 mẫu dưới cả ba ngưỡng thành phần. Chỉ hạ ngưỡng AVG không đủ đạt mục tiêu. Lượt này chẩn đoán, không tối ưu lại hay xuất model. Giữ B3, test và nhãn confirmation đóng.

[Kaggle 153747077 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-errors-029) · [Chẩn đoán](kaggle-029/diagnosis.csv) · [Log](kaggle-029/kaggle-log.json) · [SHA-256](kaggle-029/sha256.json) · [Thông số](kaggle-029/hyperparameters.json)

## Đối chiếu [028](kaggle-028.md)

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) 18736e0, mã 8f560aa. CPU riêng tư offline, seed 42. Từ gốc repo chạy `uv run --locked --group ml python -m phisingml.training.stage_029 JOB` với thư mục mới rồi `kaggle kernels push -p JOB -t 1800`. Script tải ngược có SHA-256 1d59ca8ccf31ff2a4d634851caf72594ad79b12de412d94b7330b85a2d86a587. Revision PhreshPhish eca603e0ecd4f698f8d4d226c088659e72681239, split 011 dc543caa2412db6f1f97874caf3aed44f29763d9a70b8a136250bd3a3c8cc2a9.

Năm fold kết thúc ở giây 71,8, 105,4, 138,8, 173,9 và 207,5 của log. Kiểm lại 028 ở giây 231,3, hoàn tất lúc 233,7. Script 224,57 giây, CPU cộng dồn 304,17 giây, RAM đỉnh 3.607 MiB. Khớp [20 hash chia nhóm](kaggle-029/splits.csv), [chỉ số và ngưỡng](kaggle-029/metrics.csv) cùng [thay đổi ghép cặp](kaggle-029/changes.csv) ở cả hai ngân sách. Học lại cả calibration, khóa ngưỡng trước khi chấm. [Phát lại](kaggle-029/replay.csv) B3 pilot 501/12/920/110. [Lịch sử fit](kaggle-029/history.csv) và [biểu đồ](kaggle-029/stability.png).

| Mức chính | TP | FP | TN | FN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|
| 022 |19.483|1.272|65.848|3.224|85,80%|1,90%|
| AVG |19.499|1.240|65.880|3.208|85,87%|1,85%|

Đây là dự đoán ngoài fold trên train, không phải xác nhận mới. Không chấm lại RMIT hoặc PhiUSIIL. Mục tiêu gộp cần ít nhất 20.437 TP và tối đa 1.342 FP trên 22.707 dương và 67.120 âm. AVG thiếu 938 TP, còn dư 102 FP.

## Điểm thấp hay sát ngưỡng?

2.995 FN chung chiếm 93,36% FN của AVG. Ngưỡng chẩn đoán cho từng thành phần chỉ học trên phần chọn ngưỡng nội bộ với trần FPR dưới 2%. Trong số FN chung, 2.307 (77,03%) không vượt ngưỡng nào, 355 chỉ có cây báo, 186 chỉ có SVM P báo, 93 chỉ có SVM 022 báo, 54 có hai tín hiệu. Đây là phép phân tích riêng. Lớp kết hợp dùng điểm liên tục. Không kết luận các URL hoàn toàn không có tín hiệu.

| Khoảng dưới ngưỡng AVG | FN AVG | Trong đó FN chung | Âm hiện đoán đúng |
|---|---:|---:|---:|
| (0, 0,05] |283|174|215|
| (0,05, 0,15] |496|408|547|
| (0,15, 0,30] |719|703|1.287|
| >0,30 |1.710|1.710|63.831|

Giảm đều 0,05 ở từng fold sẽ đưa AVG lên 19.782 TP và 1.455 FP, tức recall 87,12%, FPR 2,17%. Giảm ít hơn chỉ có thể thu lại tối đa 283 TP, giảm nhiều hơn không thể giảm FP. Với 022, cùng khoảng đầu có 300 FN và 217 âm, cũng vượt ngân sách. Kết luận giới hạn ở cách dịch đều ngưỡng hiện tại. Không áp dụng thay đổi này.

## Nhóm cần nghiên cứu

Tỷ lệ FN chung tính trên số dương trong mỗi nhóm. Các trục chồng lấp, không cộng ngang. Nhóm liên thông không đồng nghĩa với từng tên miền.

| Nhóm | FN chung / dương | Tỷ lệ | FP AVG / âm |
|---|---:|---:|---:|
| Path khác gốc |1.451 / 7.210|20,12%|474 / 55.724|
| Gốc sau chuẩn hóa 020 |1.544 / 15.497|9,96%|766 / 11.396|
| Có subdomain |1.742 / 9.980|17,45%|501 / 47.852|
| Không subdomain |1.253 / 12.727|9,85%|739 / 19.268|
| HTTPS |2.961 / 15.548|19,04%|888 / 66.226|
| Không HTTPS |34 / 7.159|0,47%|352 / 894|
| Host 13–20 ký tự, path khác gốc |715 / 3.321|21,53%|214 / 30.892|

- Path khác gốc có tỷ lệ cao hơn ở cả 5 fold (16,72–23,69% so với 9,22–10,70%), kể cả khi chia từng dải độ dài host. Gốc vẫn có số FN chung lớn hơn và FPR AVG 6,72%, so với 0,85% ở phần còn lại. Cần giữ riêng hai nhóm khi đánh giá.
- Có subdomain cũng có tỷ lệ cao hơn trong cả 5 fold. Không thể suy ra nguyên nhân độc lập vì có thể trùng với các đặc điểm khác.
- FPR AVG ở nhóm không HTTPS là 39,37% (352/894). Có query chỉ có 4 âm. Kiểm tra chênh lệch phân bố và khả năng mô hình dựa quá nhiều vào giao thức trước khi thêm trọng số. Không dùng HTTPS làm quy tắc kết luận an toàn.
- Tỷ lệ bỏ sót chung theo độ phủ ô hash của SVM 022 sau min_df lần lượt 10,43%, 14,58%, 11,42% ở mức thấp, vừa, cao. Chưa thấy xu hướng đơn điệu. Có 1.743 FN chung thuộc nhóm một hàng. Lỗi không tập trung vào vài nhóm lớn.

Ưu tiên kiểm tra tác động của biến HTTPS và đặc trưng đường dẫn trong thí nghiệm đăng ký mới, đối chiếu cùng fold và ngân sách. Không chỉnh bằng nhãn phần giữ lại. Chưa có bằng chứng nguyên nhân nhân quả hay nhãn sai.
