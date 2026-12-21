# Lượt 025 · Tách thống kê n-gram cho từng thành phần B1

**Giữ [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** LS đứng đầu hai cấu hình mới với 801 TP và 59 FP. So 022 giảm một báo nhầm và mất một phát hiện đúng. Thiếu 18 TP để đạt 819/910. Test và nhãn confirmation đóng. B3 giữ nguyên. Chưa có xác nhận mới V05.

[Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-ngram-025) · [Spec](../docs/specs/training/003-b1-b3-lock/spec.md) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) · [Tham số](kaggle-025/hyperparameters.json) · [Lịch sử](kaggle-025/history.csv) · [Đồ thị](kaggle-025/learning_curve.png)

## Tái lập

Kaggle 153729354 v1, CPU riêng tư offline, seed 42, script chạy 257,86 giây, đỉnh 3.920 MiB. Spec a2efde9, mã d04cfda. Chạy từ gốc repo với thư mục đầu ra mới bằng `uv run --locked --group ml python -m phisingml.training.stage_025 DIR`, gửi bằng `kaggle kernels push -p DIR -t 1800`. SHA-256 script tải lại trùng bản gửi 9F1DB12927E219BFF201D7188098C392CFA79A208DD2F6F63931BA0EB252CC64.

Phát lại 022 đạt 802/60 trên validation và 498/15 trên pilot. Giữ chuẩn hóa 020, trọng số B của 021, TF-IDF, LinearSVC C=4 và ExtraTrees 400 cây. LS chỉ thêm 8 thống kê L của 024 cho LinearSVC, LT chỉ thêm cho ExtraTrees. Sai số điểm lớn nhất trên validation của thành phần giữ nguyên lần lượt là 2,22 × 10⁻¹⁶ và 0. Học lại logistic interaction C=10 trên 3.000 calibration. Lưu 18 dòng chỉ số tại 64, 200 và 400 cây cho cả ba phần dữ liệu.

## So từng thành phần trên train

[Ba fold theo nhóm](kaggle-025/folds.csv) có 89.827 hàng, 72.208 nhóm. Mỗi hàng được chấm ngoài fold một lần. Từng mô hình đặt ngưỡng chẩn đoán theo 1,8% âm trong fold giữ lại. Cả bốn trường hợp có 1.207 FP. Đây là phép so theo cùng ngân sách trong train. Không dùng ngưỡng này cho pilot hoặc nguồn ngoài.

| Thành phần | TP trước → sau | Cứu / mất | ΔTP từng fold | ΔTP host ≤12 / 13–20 / >20 |
|---|---:|---:|---:|---:|
| LinearSVC |19.143 → 19.151|105 / 97|+2, +7, −1|+2, −8, +14|
| ExtraTrees |15.189 → 15.071|1.036 / 1.154|−74, +4, −48|−75, +89, −132|

L thay đổi ít kết quả của LinearSVC. ExtraTrees thay đổi nhiều hơn, đặc biệt mất phát hiện trên host dài. Không có cải thiện nhất quán qua ba fold.

## Chọn ứng viên theo validation

[TP/FP tại 400 cây](kaggle-025/budgets.csv). Chọn theo trần 61 FP đã đăng ký. [024 L](kaggle-024.md) là số liệu tham khảo khi cả hai thành phần cùng nhận L.

| Cấu hình | Trần 55 | Trần 61 | Recall trần 61 | FPR trần 61 |
|---|---:|---:|---:|---:|
| 022 |798/54|802/60|88,13%|1,94%|
| 024 L |796/55|806/60|88,57%|1,94%|
| 025 LS |796/53|801/59|88,02%|1,91%|
| 025 LT |790/52|799/60|87,80%|1,94%|

LS cứu 1/97 FN chung và 1 FN khác nhưng mất 3 TP. Thêm 6 FP và loại 7 FP. Bootstrap nhóm 2.000 lần cho khoảng 95% của recall 85,41–90,53% và FPR 1,40–2,41%. Ngưỡng LS khóa ở 0,5377874092554171. Kiểm nạp lại đạt và không đổi quyết định trên 10.323 cặp URL.

## Đo sau khóa

| Tập và tuyến | TP/FP/TN/FN | Recall | FPR |
|---|---|---:|---:|
| Pilot B1 LS |496/15/926/117|80,91%|1,59%|
| Pilot B3 |501/12/920/110|82,00%|1,29%|
| Pilot dự phòng |2/0/9/0|100%|0%|
| Pilot B3 + B1 |503/12/929/110|82,06%|1,28%|
| RMIT Việt Nam B1 LS |145/—/—/33|81,46%|Không có âm|
| PhiUSIIL B1 LS |48085/2178/117716/11192|81,12%|1,82%|

So 022, LS mất 2 TP pilot, 1 TP RMIT và 60 TP PhiUSIIL, thêm 26 FP PhiUSIIL. Khoảng 95% recall RMIT 75,82–86,75%, PhiUSIIL 80,27–82,00% và FPR PhiUSIIL 1,74–1,89%. Chỉ LS được đánh giá ngoài nguồn. Chưa thể quy mức giảm ngoài nguồn của 024 cho riêng ExtraTrees. Không chọn lại ngưỡng. Chỉ có 11 hàng dự phòng.

[CSV](kaggle-025/metrics.csv) · [Lỗi](kaggle-025/errors.csv) · [Thành phần](kaggle-025/strata.csv) · [022](kaggle-022.md)
