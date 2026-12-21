# Lượt 028 · Kiểm độ ổn định của AVG ngoài fold

**Giữ [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** AVG đạt 85,87% recall và 1,85% FPR gộp ở mức chính. Chưa có bằng chứng rõ về lợi thế recall so với 022. Không cấu hình nào đạt đồng thời recall ≥90% và FPR <2% ở bất kỳ fold nào. Giữ B3, test và nhãn confirmation đóng. Không xuất mô hình thay thế.

[Kaggle 153745000 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-stability-028) · [Log gốc](kaggle-028/kaggle-log.json) · [SHA-256](kaggle-028/sha256.json) · [Tham số và khoảng tin cậy](kaggle-028/hyperparameters.json) · [Biểu đồ](kaggle-028/stability.png)

## Thiết kế và bằng chứng

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) a5226e6, mã e6948e1. Từ gốc repo chạy `uv run --locked --group ml python -m phisingml.training.stage_028 JOB` với thư mục mới, gửi bằng `kaggle kernels push -p JOB -t 1800`. CPU riêng tư offline, seed 42. SHA-256 script tải lại 56d9266bb7229dbb299082212035c2612c365d642294b23d7eacaa76b4779631. PhreshPhish eca603e0ecd4f698f8d4d226c088659e72681239, split 011 dc543caa2412db6f1f97874caf3aed44f29763d9a70b8a136250bd3a3c8cc2a9.

Script chạy 235,61 giây, CPU cộng dồn 316,60 giây, RAM đỉnh 3.603,52 MiB. Theo log Kaggle, năm fold kết thúc ở giây 76,22, 110,82, 145,63, 182,24 và 217,18. Tổng hợp hai mức ở giây 230,74 và 244,27. Hoàn tất lúc 245,95 giây kể cả khởi động.

[Phát lại](kaggle-028/replay.csv) xác nhận đúng TP/FP validation 802/60 và 810/61, pilot 498/15 và 496/16 theo thứ tự 022 và AVG. B3 pilot TP/FP/TN/FN 501/12/920/110. Kết quả cũ 89,01% là của 4.000 validation dùng chọn ngưỡng và cấu hình. Phép đo mới dùng mẫu và quy mô fit khác, nên không thể quy toàn bộ chênh lệch cho calibration hay kết luận có rò rỉ ở 027.

[Chia nhóm](kaggle-028/splits.csv) trên 89.827 hàng train, 72.208 nhóm, 22.707 dương và 67.120 âm. Mỗi fold fit trên 64.514–64.737 hàng, calibration 3.541–3.718, chọn ngưỡng 3.566–3.629 và chấm 17.965–17.966. Bốn phần tách nhóm. Mỗi hàng được chấm đúng một lần cho từng phương pháp và mức. Học lại TF-IDF, scaler, hai SVM, ExtraTrees 400 cây dùng chung và hai lớp spline tương tác logistic từ đầu trong mỗi fold. Dùng cấu hình 022 và 027 AVG cố định. Kiểm log cho thấy cả hai lần khóa ngưỡng của mỗi fold đều trước dòng kết quả đầu tiên.

## [Chỉ số ngoài fold](kaggle-028/metrics.csv)

Mức chính chọn ngưỡng với FPR dưới 2% trên phần chọn ngưỡng. Mức phụ đặt trần 1,8% khi chọn. Hai mức đều đánh giá theo mục tiêu cuối FPR <2% trên phần giữ lại.

| Mức | Bản | TP / FP / TN / FN | Recall | FPR | Fold FPR <2% | Fold đạt cả hai |
|---|---|---|---:|---:|---:|---:|
| Chính |022|19483 / 1272 / 65848 / 3224|85,80%|1,90%|3/5|0/5|
| Chính |AVG|19499 / 1240 / 65880 / 3208|85,87%|1,85%|4/5|0/5|
| Phụ |022|19368 / 1212 / 65908 / 3339|85,30%|1,81%|3/5|0/5|
| Phụ |AVG|19382 / 1151 / 65969 / 3325|85,36%|1,71%|5/5|0/5|

| Fold chính (mã CSV) | Recall 022 | Recall AVG | FPR 022 | FPR AVG |
|---|---:|---:|---:|---:|
| 0 |84,52%|85,79%|1,37%|1,49%|
| 1 |87,86%|87,37%|2,14%|1,93%|
| 2 |86,81%|87,01%|2,24%|2,12%|
| 3 |85,37%|85,37%|1,76%|1,80%|
| 4 |84,34%|83,73%|1,96%|1,90%|

[Thay đổi ghép cặp](kaggle-028/changes.csv) ở mức chính cho thấy AVG cứu 229 TP và mất 213, thêm 127 FP và loại 159. Recall cao hơn ở hai fold, thấp hơn ở hai fold và ngang ở một fold. Cần ít nhất 20.437 TP để đạt 90% gộp, còn thiếu 938. Khi đổi từ mức chính sang mức phụ, AVG giảm 89 FP nhưng mất 117 TP.

Bootstrap ghép cặp 2.000 lần theo nhóm. Khoảng 95% của AVG ở mức chính là 85,23–86,45% recall và 1,74–1,96% FPR. Chênh AVG trừ 022 tính bằng điểm phần trăm là +0,070 với khoảng [−0,123, +0,268] cho recall và −0,048 với khoảng [−0,097, +0,004] cho FPR. Cả hai khoảng chứa 0. Ở mức phụ chênh FPR là −0,091 [−0,139, −0,042], chênh recall +0,062 [−0,137, +0,270]. Các khoảng dùng dự đoán cố định, chưa tính biến động khi chia lại và fit lại.

[Calibration và lịch sử](kaggle-028/history.csv) cho thấy trên các phần giữ lại, trung bình không trọng số của năm fold theo thứ tự 022 → AVG là log loss 0,13109 → 0,12987, Brier 0,03717 → 0,03684, ECE 0,00602 → 0,00622. Ngưỡng chính 022 dao động 0,5296–0,6163, AVG 0,5736–0,6454. Không lấy trung bình các ngưỡng làm ngưỡng triển khai.

Đây là kiểm tra nội bộ trên dữ liệu đã dùng nghiên cứu. Không chấm lại RMIT hay PhiUSIIL, không có chỉ số Việt Nam mới, chưa có xác nhận độc lập V05. [Kết quả ngoài nguồn 027](kaggle-027.md).
