# Lượt 024 · Kiểm nhãn và đặc trưng B1

**Giữ [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** 024 L tăng 4 TP trên validation, mất 8 TP trên pilot, 7 trên RMIT và 4.055 trên PhiUSIIL. Còn thiếu 13 TP trên validation để đạt 819/910. B3 giữ nguyên. Test và nhãn confirmation vẫn đóng. Chưa có xác nhận mới đủ hai lớp theo V05.

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-features-024) · [Spec](../docs/specs/training/003-b1-b3-lock/spec.md) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) · [Tham số và SHA](kaggle-024/hyperparameters.json) · [Lịch sử](kaggle-024/history.csv) · [Đường học](kaggle-024/learning_curve.png)

## Kiểm nhãn nguồn

Từ 50 shard train PhreshPhish đã khóa, kiểm mã snapshot và hash URL chuẩn hóa ở các hàng được chọn. Gói [đối chiếu](source-024.json) riêng tư chứa 91.748 bản ghi ứng viên thuộc nhóm train trước khi khớp. Tệp tạm đã xóa. Kaggle ghép theo nhóm và hash của 28 biến số cùng n-gram đã chuẩn hóa 020. Không truy cập website.

Trên 89.827 hàng train, 89.816 khớp duy nhất và 11 khớp nhiều bản cùng nhãn. Không thiếu, không mâu thuẫn hay sai ánh xạ. Tái tạo đúng 2.762 dương khó thuộc 2.225 nhóm bằng ba fold của 023. Có 2.761 khớp duy nhất và một khớp nhiều bản cùng nhãn. Kết quả xác nhận tính nhất quán khi chuyển nhãn từ nguồn. Độ chính xác của nhãn gốc vẫn cần thẩm định riêng.

Trong mẫu khó, 46 hàng thuộc 34 nhóm có cả hai lớp, 354 hàng trùng 28 biến số với ít nhất một âm. Không hàng khó nào trùng n-gram hoặc toàn bộ biểu diễn với âm. Không đổi nhãn, loại mẫu hay tăng trọng số mẫu khó.

[Đối chiếu nhãn](kaggle-024/label_audit.csv) · [Fold](kaggle-024/folds.csv) · [Mẫu khó](kaggle-024/mining.csv)

## So sánh đặc trưng

Spec 487e179, mã ed07ec9. Kaggle CPU riêng tư, offline, seed 42, 417,3 giây trong script, đỉnh 4.561 MiB. SHA-256 mã tải lại trùng bản gửi EA22ED0E8B741CF97E9A79E632139AF250DCCBF4FF1974687897F77D6FC27E20. Dùng trọng số B của 021 và tầng interaction 022. LinearSVC C=4, ExtraTrees 64/200/400 cây, logistic C=10 trên 3.000 calibration. S thêm 8 tỷ lệ và tương tác cấu trúc URL, L thêm 8 thống kê tần suất n-gram, SL ghép cả hai. So [TP/FP](kaggle-024/budgets.csv) tại 400 cây.

| Bản | Trần 55 FP | Trần 61 FP | Recall trần 61 | FPR trần 61 |
|---|---:|---:|---:|---:|
| 022 |798/54|802/60|88,13%|1,94%|
| S |795/54|800/61|87,91%|1,97%|
| L |796/55|806/60|88,57%|1,94%|
| SL |795/54|802/61|88,13%|1,97%|

Chọn L trên validation theo trần 61 FP, khóa ngưỡng 0,525197192474097 trước đánh giá ngoài. L phát hiện lại 9/97 mẫu cả hai thành phần bỏ sót và 1 FN khác, mất 6 TP cũ. Thêm 10 FP và loại được 10 FP cũ. Khoảng bootstrap 95% theo nhóm qua 2.000 lần cho recall 85,99–90,94% và FPR 1,44–2,45%. Kiểm tra nạp lại đạt, không đổi quyết định trên 10.323 cặp URL.

## Đánh giá sau khóa

| Tập và tuyến | TP/FP/TN/FN | Recall | FPR |
|---|---|---:|---:|
| Pilot B1 |490/14/927/123|79,93%|1,49%|
| Pilot B3 |501/12/920/110|82,00%|1,29%|
| Pilot dự phòng |2/0/9/0|100%|0%|
| Pilot B3 + B1 |503/12/929/110|82,06%|1,28%|
| RMIT Việt Nam B1 |139/—/—/39|78,09%|Không có âm|
| PhiUSIIL B1 |44090/2303/117591/15187|74,38%|1,92%|

RMIT chỉ đo recall, khoảng 95% là 71,91–83,89%. Với PhiUSIIL, khoảng recall là 73,32–75,53% và FPR là 1,839–2,001%. Đây là các nguồn chẩn đoán đã dùng. Không chọn lại ngưỡng từ kết quả này. Tuyến dự phòng chỉ có 11 hàng.

[Chỉ số](kaggle-024/metrics.csv) · [Lỗi theo nhóm](kaggle-024/errors.csv) · [Thành phần](kaggle-024/strata.csv) · [So 022](kaggle-022.md)
