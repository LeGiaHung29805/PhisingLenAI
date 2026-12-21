# Lượt 026 · N-gram hostname và path riêng cho LinearSVC

**Giữ [baseline B1 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** P đứng đầu ba ứng viên nhưng đạt 800/910 TP, thiếu 19 TP. FPR PhiUSIIL 2.400/119.894 = 2,0018% vượt trần. B3 giữ nguyên. Chưa có xác nhận mới V05. Test và nhãn confirmation đóng.

[Kaggle 153735238 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-host-path-026) · [Log gốc](kaggle-026/kaggle-log.json) · [SHA-256](kaggle-026/sha256.json) · [Tham số](kaggle-026/hyperparameters.json) · [Lịch sử](kaggle-026/history.csv) · [Biểu đồ](kaggle-026/comparison.png)

## Bằng chứng và tái lập

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) 3a6d577, mã f1033ee. Gói riêng tư CPU offline, seed 42. Script chạy 306,72 giây, CPU cộng dồn 373,86 giây, RAM đỉnh 3.289,43 MiB. Theo đồng hồ log Kaggle, ánh xạ 96.827 hàng lúc 32,82 giây, hoàn tất fold cuối lúc 199,55, chọn P lúc 259,59, khóa lúc 265,25, đo RMIT lúc 272,89 và PhiUSIIL lúc 317,78. Hoàn tất lúc 317,79. Mã tải ngược khớp SHA-256 d1ebd13eef7fd85c2c4ba5f3dbf7c27498815f82402c2872080576ba32c0edfe.

Dùng split011.npz đã khóa cùng uci.zip và rmit.xlsx đúng [SHA nguồn 017](audit-017.json), chỉ mục khóa và manifest pilot. Chạy `uv run --locked --group ml python -m phisingml.datasets.channels_026 DIR` trong thư mục tạm mới chứa ba file trên. Đối chiếu hash từng URL phát triển từ 50 shard train PhreshPhish. Không truy cập website. [Gói đặc trưng](channels-026.json) chứa 337.701 khóa từ 338.867 bản ghi ứng viên, mọi khóa trùng đều cho cùng vector. Chỉ lấy hàng khớp bộ đã khóa khi chấm. Dữ liệu tạm trên máy đã xóa. Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_026 JOB`, gửi bằng `kaggle kernels push -p JOB -t 1800`.

Giữ chính sách 020, tách hai không gian hash 2²⁰ ô mỗi phần, ký tự 2–5, min_df=2, TF-IDF sublinear, 520.723 cột giữ lại. LinearSVC C=4, 28 biến số và trọng số B 021. Tái sử dụng ExtraTrees 400 cây từ 022, sai số điểm tối đa trên validation 2,22 × 10⁻¹⁶. Học lại logistic interaction C=10 trên 3.000 calibration. Phát lại 022 đạt 802/60 validation và 498/15 pilot.

## [Ba fold trên train](kaggle-026/folds.csv)

Mỗi fold fit một ExtraTrees chỉ trên nhóm fit và dùng chung cho bốn SVM. Mỗi thành phần đặt ngưỡng chẩn đoán 1,8% âm trên phần giữ lại. FN chung là dương cả hai bỏ sót, FP là âm ít nhất một bên báo nhầm. Quy tắc này khác quyết định của logistic cuối. Tổng 89.827 hàng. Ba nhóm host lần lượt ≤12, 13–20 và >20 ký tự.

| Bản | FN chung | Cứu / mất so 022 | FP | FN chung theo nhóm host |
|---|---:|---:|---:|---|
| 022 |2.762|0 / 0|2.071|439 / 1.327 / 996|
| HP |2.858|264 / 360|2.037|457 / 1.376 / 1.025|
| H |2.982|243 / 463|2.043|461 / 1.451 / 1.070|
| P |2.833|326 / 397|2.047|458 / 1.356 / 1.019|

## [Validation theo trần FP](kaggle-026/budgets.csv)

| Bản | Host / path | Vòng SVM | TP/FP trần 55 | TP/FP trần 61 | Recall trần 61 | FPR trần 61 |
|---|---|---:|---:|---:|---:|---:|
| 022 |Ghép|—|798/54|802/60|88,13%|1,94%|
| HP |1/1|276|792/53|798/61|87,69%|1,97%|
| H |2/1|298|785/55|787/59|86,48%|1,91%|
| P |1/2|242|787/52|800/61|87,91%|1,97%|

P cứu 8/97 FN chung của 022 và 5 FN khác, mất 15 TP, thêm 14 FP và loại 13 FP. Khoảng 95% bootstrap theo nhóm 2.000 lần cho recall 85,36–90,37%, FPR 1,49–2,51%. Khóa P ở 0,49650315791698485, nạp lại thành công. Không đổi quyết định trên 10.323 cặp 019.

## [Đánh giá sau khóa](kaggle-026/metrics.csv)

| Tập và tuyến | TP/FP/TN/FN | Recall | FPR |
|---|---|---:|---:|
| Validation B1 |800/61/3029/110|87,91%|1,97%|
| Pilot B1 |495/16/925/118|80,75%|1,70%|
| Pilot B3 |501/12/920/110|82,00%|1,29%|
| Pilot dự phòng |2/0/9/0|100%|0%|
| Pilot B3 + B1 |503/12/929/110|82,06%|1,28%|
| RMIT Việt Nam B1 |146/—/—/32|82,02%|Không có âm|
| PhiUSIIL B1 |47451/2400/117494/11826|80,05%|2,0018%|

So 022, P mất 3 TP và thêm 1 FP pilot, ngang recall RMIT, mất 694 TP và thêm 248 FP PhiUSIIL. Khoảng 95% recall RMIT 76,27–87,23%, PhiUSIIL 79,24–80,95% và FPR PhiUSIIL 1,92–2,08%. Đây là các nguồn chẩn đoán đã dùng. Không chỉnh ngưỡng ngoài nguồn. Chỉ P được đo sau khóa.

[Lỗi](kaggle-026/errors.csv) · [Thành phần](kaggle-026/strata.csv) · [022](kaggle-022.md)
