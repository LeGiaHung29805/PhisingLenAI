# Lượt 027 · Hai LinearSVC và ExtraTrees

**Giữ [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** AVG đạt 810/910 TP và 61/3.090 FP validation. Để đạt 90% và dưới 2% cần thêm 9 TP mà không tăng tổng FP. Pilot mất 2 TP và tăng 1 FP. Chưa có xác nhận mới V05. B3 giữ nguyên. Test và nhãn confirmation đóng.

[Kaggle 153741610 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-fusion-027) · [Log gốc](kaggle-027/kaggle-log.json) · [SHA-256](kaggle-027/sha256.json) · [Tham số](kaggle-027/hyperparameters.json) · [Lịch sử](kaggle-027/history.csv) · [Biểu đồ](kaggle-027/comparison.png)

## Kiểm chứng

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) 367b9c1, mã 0668749. Từ gốc repo chạy `uv run --locked --group ml python -m phisingml.training.stage_027 JOB` với thư mục mới, gửi bằng `kaggle kernels push -p JOB -t 1800`. CPU riêng tư offline, seed 42. Script tải ngược có SHA-256 5da2bd7dcabfbad66f12a2748789fd71b9cb4105584b7c1051e3fb65e0b3b291. PhreshPhish eca603e0ecd4f698f8d4d226c088659e72681239, split 011 dc543caa2412db6f1f97874caf3aed44f29763d9a70b8a136250bd3a3c8cc2a9.

Script chạy 201,56 giây, CPU cộng dồn 262,84 giây, RAM đỉnh 4.858,73 MiB. Theo đồng hồ log, ba fold kết thúc ở giây 58,97, 91,41 và 126,23. Phát lại P ở giây 142,50. Bốn lớp kết hợp học trên 3.000 mẫu calibration từ điểm đã tính sẵn, chọn AVG ở giây 143,28, khóa ở 152,93, đo RMIT ở 159,34 và PhiUSIIL ở 210,67. Log kết thúc ở giây 210,68, bao gồm thời gian khởi động.

## [Bất đồng ngoài fold](kaggle-027/folds.csv)

Ba fold tách nhóm trên 89.827 hàng train. Fit lại SVM 022, SVM P và một ExtraTrees dùng chung trong phần fit. Mỗi thành phần có trần 1,8% FP trên âm của phần giữ lại để phân tích. Mã ba bit lần lượt là SVM 022, SVM P và ExtraTrees. Bit 1 là vượt hoặc bằng ngưỡng. Hai SVM bất đồng trên 1.726 hàng, trong đó 1.034 dương và 692 âm.

| Tín hiệu riêng khi cây không báo | Fold 0 TP/FP | Fold 1 | Fold 2 | Tổng TP/FP |
|---|---:|---:|---:|---:|
| P (010) |98/90|112/91|116/98|326/279|
| 022 (100) |145/97|118/97|134/109|397/303|

Trong 2.762 dương mà cả SVM 022 và cây bỏ sót, P phát hiện 326. Nếu chấp nhận mọi cảnh báo riêng của P sẽ thêm 279 FP. Còn 2.436 dương cả ba đều bỏ sót. Các con số này là chẩn đoán ở ngưỡng từng thành phần, không phải kết quả của lớp kết hợp.

## [Chọn trên 4.000 validation](kaggle-027/budgets.csv)

Phát lại 022 đạt 802/60 validation và 498/15 pilot, 026 P đạt 800/61 validation. Giữ chuẩn hóa 020, hai SVM đã fit và điểm ExtraTrees 022 (400 cây, sai số giữa hai bản ≤10⁻¹⁰). Mỗi cấu hình dùng thêm điểm cây, spline 5 nút bậc 2, tương tác đôi và logistic C=10. AVG và MIX lấy trung bình có trọng số của hai điểm quyết định SVM trước lớp kết hợp. TRI dùng hai điểm riêng. GAP thêm chênh lệch tuyệt đối.

| Bản | Vòng logistic | TP/FP trần 55 | TP/FP trần 61 | Recall trần 61 | FPR trần 61 |
|---|---:|---:|---:|---:|---:|
| 022 |—|798/54|802/60|88,13%|1,94%|
| AVG 50/50 |23|805/55|810/61|89,01%|1,97%|
| MIX 75/25 |23|798/54|804/61|88,35%|1,97%|
| TRI |24|794/53|799/60|87,80%|1,94%|
| GAP |32|793/53|797/61|87,58%|1,97%|

AVG phát hiện lại 5/97 FN chung cũ và 4 FN khác, mất 1 TP, thêm 7 FP và loại 6 FP. Khoảng 95% bootstrap nhóm 2.000 lần cho recall 86,53–91,41%, FPR 1,46–2,49%. Khóa AVG ở 0,5072515658310527 rồi nạp lại thành công. Không đổi quyết định trên 10.323 cặp URL.

## [Đánh giá sau khóa](kaggle-027/metrics.csv)

| Tập và tuyến | TP/FP/TN/FN | Recall | FPR |
|---|---|---:|---:|
| Validation B1 |810/61/3029/100|89,01%|1,97%|
| Pilot B1 |496/16/925/117|80,91%|1,70%|
| Pilot B3 |501/12/920/110|82,00%|1,29%|
| Pilot dự phòng |2/0/9/0|100%|0%|
| Pilot B3 + B1 |503/12/929/110|82,06%|1,28%|
| RMIT Việt Nam B1 |149/—/—/29|83,71%|Không có âm|
| PhiUSIIL B1 |48331/2333/117561/10946|81,53%|1,95%|

So 022, AVG tăng 3 TP trên RMIT và tăng 186 TP cùng 181 FP trên PhiUSIIL. Khoảng 95% recall RMIT 78,21–88,83%, PhiUSIIL 80,74–82,39% và FPR PhiUSIIL 1,87–2,02%. Các nguồn đã dùng chỉ hỗ trợ chẩn đoán. Chưa có bằng chứng FPR Việt Nam. Không chỉnh ngưỡng theo nguồn ngoài.

[Lỗi](kaggle-027/errors.csv) · [Thành phần](kaggle-027/strata.csv) · [022](kaggle-022.md) · [026](kaggle-026.md)
