# Lượt 022 · Kết hợp hai điểm B1

**Chưa đạt recall 90%.** B1 phát hiện 802/910 mẫu phishing trên validation, thiếu 17 TP. FPR 60/3.090 = 1,94%, chỉ còn dư địa một cảnh báo sai. Thiếu xác nhận độc lập. Giữ test đóng, không triển khai hoặc merge.

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-fusion-022) · [Kết quả](kaggle-022/metrics.csv) · [So sánh 8 cấu hình](kaggle-022/comparison.csv) · [Bất đồng](kaggle-022/disagreements.csv) · [Lỗi theo nhóm](kaggle-022/errors.csv) · [Phân tầng](kaggle-022/strata.csv) · [Tham số và SHA](kaggle-022/hyperparameters.json)

## Cách chọn

Theo [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md), giữ nguyên trọng số LinearSVC, ExtraTrees của [021](kaggle-021.md), chuẩn hóa URL 020 và B3 016. Kiểm SHA, nhóm, phát lại 799 TP/54 FP validation và 493 TP/13 FP pilot. Chỉ fit bảy tầng logistic mới trên 3.000 hàng calibration. Tầng cũ là đối chứng. So sánh theo trần FP trên 4.000 validation. Mỗi ô dưới ghi TP / FP.

| Cách ghép | Trần 55 | Trần 61 |
|---|---:|---:|
| Logistic 021 |799 / 54|802 / 61|
| Chuẩn hóa C=0,1 |787 / 55|794 / 60|
| Chuẩn hóa C=10 |799 / 54|802 / 61|
| Đa thức bậc 2 |796 / 55|802 / 60|
| Đa thức bậc 3 |797 / 55|801 / 59|
| Spline 5 nút |797 / 54|801 / 61|
| Spline 9 nút |793 / 52|802 / 61|
| Spline 5 nút và tương tác |798 / 54|802 / 60|

Chọn interaction ở trần 61 theo quy tắc đã ghi trước. Cùng TP và FP với đa thức bậc 2, Brier thấp hơn (0,034381 so với 0,034442). Ngưỡng 0,534131775186149. Tầng này dùng spline bậc 2 cho từng điểm, hai điểm gốc và tích hai điểm, logistic C=10 hội tụ sau 15 vòng.

Ở trần 55, cách mới phát hiện ít hơn đối chứng một mẫu. Khi đổi trần 55 → 61 trên đối chứng, tăng 3 TP và 7 FP. Đổi cách ghép tại trần 61 giữ nguyên số TP và giảm 1 FP. Không có bằng chứng cách ghép mới tự tăng recall validation ở cùng ngân sách. Brier đối chứng 0,034374 vẫn thấp hơn một chút. Không chọn lại theo nguồn ngoài.

## Kết quả tại ngưỡng khóa

| Nguồn | TP | FP | TN | FN | Recall 021 → 022 | FPR 021 → 022 |
|---|---:|---:|---:|---:|---:|---:|
| Validation B1 |802|60|3030|108|87,80 → 88,13%|1,75 → 1,94%|
| Pilot B1 |498|15|926|115|80,42 → 81,24%|1,38 → 1,59%|
| Pilot B3 |501|12|920|110|82,00 → 82,00%|1,29 → 1,29%|
| Pilot dự phòng |2|0|9|0|100 → 100%|0 → 0%|
| Pilot toàn tuyến |503|12|929|110|82,06 → 82,06%|1,28 → 1,28%|
| RMIT B1 |146|—|—|32|80,34 → 82,02%|Thiếu mẫu âm|
| PhiUSIIL B1 |48145|2152|117742|11132|78,26 → 81,22%|1,57 → 1,79%|

PhiUSIIL tăng 1.756 TP và 274 FP. Precision 95,72%, Macro-F1 0,9127, PR-AUC 0,9639, ROC-AUC 0,9793, ECE 0,0423 và Brier 0,0528. Các nguồn ngoài chỉ chẩn đoán. Không thể suy ra FPR Việt Nam từ 178 URL dương RMIT.

Bootstrap 2.000 lần theo nhóm ở ngưỡng cố định cho khoảng 95% validation của recall 85,54–90,68%, FPR 1,42–2,45%. Khoảng FPR vượt 2% ở cận trên. Chênh Macro-F1 so 021 nằm trong khoảng −0,00329 đến +0,00143. Đây là tập đã chọn cấu hình. Trên PhiUSIIL, khoảng recall 80,35–82,11%, FPR 1,72–1,87%. RMIT có khoảng recall 76,40–87,57%.

## Lỗi còn lại và bước tiếp

Dùng ngưỡng riêng của hai thành phần từ 021 để chia nhóm. Trong 111 FN cũ, 97 nằm dưới cả hai ngưỡng, 5 chỉ SVM vượt và 9 chỉ cây vượt. 022 phát hiện lại 4 nhưng bỏ sót thêm 1. Còn 108 FN đều dùng HTTPS, gồm 97 dưới cả hai ngưỡng, 4 chỉ SVM vượt và 7 chỉ cây vượt. Recall trung bình trên nhóm có dương đạt 88,34%. Ngưỡng thành phần chỉ phục vụ phân tích, tầng logistic nhận điểm liên tục.

Ưu tiên kiểm tín hiệu còn thiếu của hai mô hình cơ sở trên các nhóm phát triển. Dùng dự đoán ngoài fold theo miền trước khi chọn mẫu khó, tránh lấy lỗi trên validation để đưa vào train. Giữ B3, chuẩn hóa 020 và tập xác nhận mới cách ly. Rà lại theo cùng trần FP, không hạ ngưỡng dựa vào PhiUSIIL hay RMIT.

## Tái lập

Spec cc0ccc6, mã 225cc8b, Kaggle 153715348 v1 CPU riêng tư offline seed 42. SHA-256 script tải lại b2efbbd6ae5d0d1025b66f70f68a70ec11013f7c674b94df39e5a0709242bdad. Dùng stage_022.py với bundle riêng tư từ 021 và CatBoost từ 016. Script 69,57 giây, CPU 79,01 giây, RAM đỉnh 2.685,42 MiB. Không mua quota. Ghi tham số, số vòng tối ưu, thời gian và loss từng cấu hình. Không có epoch hoặc vòng tăng cây trong lượt này.

Bundle research022.joblib lưu riêng trên Kaggle, dùng predict_b1 của 020 sau kiểm SHA. Nạp lại và kiểm điểm validation với dung sai 10⁻¹². Không đảo quyết định trên 10.323 cặp URL. B3 giữ ngưỡng 0,8097757217068369 và số đếm cũ. Không mở test, nhãn confirmation hoặc tập Việt Nam dành riêng.
