# 049 · Trung vị ngưỡng bootstrap có ổn định hơn không?

**Giữ cách chọn ngưỡng 047 làm đối chứng.** Trung vị giảm FPR trung bình một lượng nhỏ và giảm mức cao nhất của 25/75. Cả hai tỷ lệ vẫn vi phạm FPR ở đúng các fold cũ và mất một ít Recall. Chưa có lý do thay quy tắc hiện tại.

[Kaggle 154082306 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-bootstrap-median-049/versions/1) · [Log](kaggle-049/kaggle-log.json) · [Cấu hình](kaggle-049/hyperparameters.json) · [Lịch sử fit](kaggle-049/history.csv) · [SHA-256](kaggle-049/sha256.json)

## Kết quả ngoài fold trên pilot train PhreshPhish

Recall và FPR là trung bình của 5 cách chia, mỗi lần chấm 4.297 phishing và 6.592 mẫu hợp pháp. Độ lệch chuẩn mẫu của FPR tính trên 25 fold theo điểm phần trăm. Cột đạt xét cả Recall ≥80% và FPR <2% bằng số đếm gốc.

| Tuyến | Ngưỡng | Recall | FPR | Fold FPR ≥2% | FPR lớn nhất | Độ lệch chuẩn | Fold đạt |
|---|---|---:|---:|---:|---:|---:|---:|
| B1 đối chứng | 047 | 74,68% | 1,465% | 4/25 | 2,566% | 0,536 | 2/25 |
| B1 đối chứng | Trung vị | 74,62% | 1,459% | 4/25 | 2,566% | 0,533 | 1/25 |
| 25/75 | 047 | 84,22% | 1,632% | 6/25 | 3,094% | 0,588 | 16/25 |
| 25/75 | Trung vị | 84,17% | 1,611% | 6/25 | 2,695% | 0,554 | 15/25 |
| 50/50 | 047 | 83,83% | 1,620% | 5/25 | 2,582% | 0,558 | 14/25 |
| 50/50 | Trung vị | 83,75% | 1,602% | 5/25 | 2,582% | 0,557 | 14/25 |

[Tổng hợp](kaggle-049/summary.csv) · [Từng fold và ngưỡng](kaggle-049/folds.csv) · [Chỉ số theo seed và HTML](kaggle-049/metrics.csv) · [Thay đổi quyết định](kaggle-049/changes.csv) · [FP tái diễn](kaggle-049/recurrence.csv)

Cả hai cách chọn ngưỡng cho hai tuyến ghép đều đạt 5/5 lần chia gộp. B1 đối chứng đạt 0/5. Năm lần chấm dùng lại cùng hàng nên các con số sau tính theo lượt dự đoán, không phải số website riêng biệt.

- 25/75 sửa 8 FP, thêm 1 FP, cứu 8 phishing và mất 19. Riêng seed 147 fold 2 giảm từ 41 xuống 35 FP, mất 4 TP. FPR còn 2,642%. Fold xấu nhất sau đổi là seed 447 fold 2.
- 50/50 sửa 6 FP và mất 18 TP. Cả 57 nhóm của 25/75 và 53 nhóm của 50/50 bị báo nhầm cả năm lần trước đây vẫn bị báo nhầm cả năm lần. Ổn định ngưỡng chưa xử lý được lỗi lặp.

## Phương pháp và kiểm chứng

Đăng ký c000bcc, mã 6232adc. Kaggle CPU riêng tư offline COMPLETE, script 115,56 giây. Log không ghi chi phí. Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_049 DIR`. Mã tải ngược khớp SHA. Tạo summary.csv bằng `uv run --locked --group ml python -m phisingml.training.report_049`.

[Hash chia nhóm](kaggle-049/splits.csv), ngưỡng đối chứng, số đếm và trung vị thô khớp 048. Mỗi fold học lại một cặp đối chứng rồi cố định điểm. Lấy 1.000 mẫu theo nhóm chỉ trong khối chọn ngưỡng như phép A của 048. Dùng trung vị riêng cho B1 và từng tuyến ghép. Kiểm lại trên khối chọn ngưỡng gốc, trừ FP dự phòng B1 trước khi xét hàng đủ HTML. Phải nâng trung vị 25/75 ở 3/25 fold, B1 và 50/50 ở 0/25. Tất cả đều giữ FPR <1,5% trên khối chọn ngưỡng. Không dùng nhãn chấm để điều chỉnh.

Đây là phép thử phát triển trên cùng pilot. Chưa có kết luận cho B1 Việt Nam hoặc G2. Giữ nguyên B1 022, chuẩn 020, B3 016. Pilot validation, confirmation và test đóng.
