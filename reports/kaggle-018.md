# Lượt 018 · Tăng trọng số URL hợp lệ có đường dẫn ngắn

**Loại ứng viên 018.** Trên PhiUSIIL, FPR tăng 6,91 điểm phần trăm, tương đương 8.280 FP thêm trên cùng 119.894 URL hợp lệ. Giữ 016 làm mốc nghiên cứu. G2 chưa đạt, test đóng.

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-fpr-018) · [Metrics](kaggle-018/metrics.csv) · [Theo nhóm](kaggle-018/strata.csv) · [Lịch sử](kaggle-018/history.csv) · [Tham số và SHA](kaggle-018/hyperparameters.json) · [Nguồn Việt Nam](../docs/DATASETS.md) · [Đối chứng](kaggle-017.md)

## Phép so sánh

Spec 9925758, mã 35b57f0. Kaggle 153636033 bản 1, riêng tư, CPU ngoại tuyến, không dùng GPU. SHA-256 script tải lại trùng bản gửi 7c492770b899f297ed339dd7dd6820b660b910e5a226498891c25a529f13ae6a. Thời gian trong script 97,93 giây, CPU 138,80 giây, đỉnh RAM 1.975,39 MiB. Không mua quota, không có số liệu tính phí.

Đối chiếu scale_freeze và audit_017 với kaggle_lexical. Cùng normalize, url_features, path_length ở chỉ số 3 và is_https ở 21, url_text host/path cùng hashing ký tự 2–5 trên 2²¹ chiều. Không phát hiện lệch công thức. Đã kiểm SHA, split, số đếm 016 trên pilot và validation. Không đọc nhãn confirmation, không mở test.

B1 fit trên 89.827 hàng. 11.396 hàng âm path dài 0 hoặc 1 nhận trọng số tương đối 6, các hàng khác 1, sau đó chuẩn hóa. LinearSVC 236 vòng, ExtraTrees 400 cây, logistic 14 vòng trên 3.000 calibration không trọng số. Ngưỡng B1 0,5546136763050045 chọn trên 4.000 validation. Nạp lại bundle và kiểm điểm trước khi chấm bên ngoài. B3 nguyên bản 016, ngưỡng 0,8097757217068369.

| Tập và tuyến | TP | FP | TN | FN | Recall 016 → 018 | FPR 016 → 018 |
|---|---:|---:|---:|---:|---:|---:|
| Validation B1 |798|44|3046|112|87,36 → 87,69%|1,46 → 1,42%|
| Pilot B1 |494|10|931|119|79,93 → 80,59%|0,96 → 1,06%|
| Pilot B3 |501|12|920|110|82,00 → 82,00%|1,29 → 1,29%|
| Pilot B1 dự phòng |2|0|9|0|100 → 100%|0 → 0%|
| Pilot toàn tuyến |503|12|929|110|82,06 → 82,06%|1,28 → 1,28%|
| RMIT B1 |177|—|—|1|99,44 → 99,44%|Thiếu mẫu âm|
| PhiUSIIL B1 |53694|58989|60905|5583|89,50 → 90,58%|42,29 → 49,20%|

Hai dòng ngoài nguồn so với bản 016 được chấm ở 017. Bootstrap 2.000 lần theo miền, khoảng 95% trên PhiUSIIL cho recall là 89,84–91,22% và FPR là 48,91–49,49%. Độ chính xác trong số cảnh báo giảm từ 51,13% xuống 47,65%. Không dùng hai nguồn để chỉnh ngưỡng.

## Vì sao dừng

Trên validation, FP của HTTPS đường dẫn ngắn giảm từ 22 xuống 15 trên 535 URL hợp lệ, nhưng FP ba nhóm khác cộng lại tăng từ 23 lên 29. Trên pilot, nhóm HTTPS ngắn giảm từ 3 xuống 1 FP trong khi nhóm HTTPS dài tăng từ 3 lên 6 FP. Toàn tuyến chỉ có 11 mẫu dự phòng nên chưa phản ánh mức rủi ro của B1.

Trên PhiUSIIL, toàn bộ mẫu âm cùng thuộc nhóm HTTPS ngắn. Chênh lệch FPR của nhóm này giữa validation (15/535) và PhiUSIIL (58.989/119.894) cho thấy chỉ phân tầng theo HTTPS và độ dài path chưa đủ. Cả trọng số và ngưỡng sau hiệu chuẩn đều thay đổi, chưa thể quy nguyên nhân cho từng yếu tố. Cần kiểm tiếp path trống so với dấu gạch chéo, www, độ dài host và phân bố điểm từng thành phần trên dữ liệu phát triển.

Bốn nguồn Việt Nam đã rà không tạo được tập xác nhận độc lập đủ chuẩn. Chưa đo được FPR Việt Nam. W05, V05, L07e và L08 còn mở.

![Chỉ số theo số cây](kaggle-018/learning_curve.png)
