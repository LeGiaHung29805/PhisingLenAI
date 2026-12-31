# P02 · Sàng lọc mô hình chỉ dùng URL

20/12/2026 · [Dữ liệu](p01-data.md) · [Cấu hình](../phisingml/experiments/baselines.json)

**Phép đo** — 10.889 mẫu train, 28 biến URL, năm fold tách nhóm giống nhau, seed 42. Tính recall lớn nhất ở FPR ≤ 1% từ đường ROC của mỗi fold giữ ra. Dùng điểm này để sàng lọc. Ngưỡng vận hành được chọn riêng trên validation sau hiệu chuẩn. AP là average precision. Thời gian gồm fit và chấm điểm năm fold trên CPU.

| Mã | Mô hình | Recall trung bình | Độ lệch chuẩn | AP | Giây |
|---|---|---:|---:|---:|---:|
| E02 | XGBoost | 61,14% | 4,27 điểm % | 0,9290 | 1,01 |
| S04 | LightGBM | 60,93% | 4,13 điểm % | 0,9302 | 0,60 |
| S05 | CatBoost | 60,23% | 4,34 điểm % | 0,9259 | 3,04 |
| S02 | Random Forest | 58,30% | 3,98 điểm % | 0,9244 | 3,15 |
| S03 | Extra Trees | 58,06% | 2,60 điểm % | 0,9220 | 2,03 |
| E01 | Logistic Regression | 40,47% | 0,92 điểm % | 0,8710 | 0,19 |
| S06 | LinearSVC | 40,35% | 0,75 điểm % | 0,8696 | 0,41 |
| S01 | Decision Tree | 0,00% | 0,00 điểm % | 0,8558 | 0,22 |

Giữ E02, S04, S05 theo recall. Chênh lệch nhỏ hơn độ dao động giữa fold. S01 không có ngưỡng phát hiện được lớp dương trong ngân sách báo nhầm ở cả năm fold. E01 vẫn là đối chứng. Hoãn S07 MLP tới sau nghiệm thu ML và XAI theo v4.1.

Run `baseline-20261220T104943Z` tại commit `0d2e8c2`. Chạy `uv run --locked --group ml python -m phisingml.training.train_baselines` từ gốc sau bước dữ liệu. Kết quả ngoài fold nằm ở `artifacts/runs/<run_id>/oof.parquet`. Chạy `uv run --locked --group ml python -m eval.ml.audit_baseline artifacts/runs/<run_id>` để kiểm lại model và ca dự phòng với dữ liệu trên máy. Chỉ nạp joblib do chính nhóm train và đã xác minh.
