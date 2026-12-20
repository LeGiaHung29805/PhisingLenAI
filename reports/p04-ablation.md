# Phase 4 · Loại thử đặc trưng và kiểm tra bằng chứng

[Đặc tả Training 001](../docs/specs/training/001-ml-ablation-selection/spec.md) · [Baseline](baseline.md)

16 phép so trên cùng 10.787 snapshot có HTML, dùng năm fold train và seed 42. Mỗi ô ghi recall trung bình (%) tại điểm FPR ≤ 1% của fold giữ ra. Chỉ dùng điểm này để sàng lọc.

| Cấu hình | XGBoost | CatBoost |
|---|---:|---:|
| Đầy đủ | 79,42 | 80,82 |
| Bỏ C | 79,51 | 79,63 |
| Bỏ A và C | 59,59 | 58,79 |
| Bỏ B và C | 60,52 | 59,96 |
| Bỏ J | 78,93 | 79,44 |
| Bỏ riêng cột rút gọn URL | 79,42 | 80,82 |
| Bỏ riêng cột hosting miễn phí | 79,42 | 80,82 |
| Bỏ cả hai cột hằng | 79,42 | 80,50 |

Kết quả ủng hộ việc giữ URL và DOM. Lợi ích của C phụ thuộc estimator. Hai cột hằng có thể hữu ích trên nguồn khác. Giữ cấu hình đầy đủ do chưa xác nhận được lợi ích độ trễ và độ phủ của bản rút gọn. Đây là phân tích trên dữ liệu pilot đã dùng để sàng lọc.

Mỗi phần fit đã được rà tỷ lệ thiếu, cột hằng, cột trùng và cặp Spearman có |ρ| ≥ 0,95. Hoán vị từng cột ba lần trên mỗi fold giữ ra, đo mức giảm AP. Độ dài path và tỷ lệ liên kết ngoài miền đứng đầu ở cả hai estimator, với thứ tự đảo nhau. Đây là tín hiệu về độ nhạy của model với từng cột.

## TreeSHAP và vị trí

| Model | Snapshot kiểm TreeSHAP | Sai số cộng lớn nhất | Vị trí đã xác minh | p95 ngoại tuyến trên 20 ca |
|---|---:|---:|---:|---:|
| XGBoost E03 | 1.543 | 5,25 × 10⁻⁶ | 64/100 | 49,48 ms |
| CatBoost S05-F07 | 1.543 | 1,15 × 10⁻¹⁴ | 76/100 | 41,79 ms |

Chọn 5 TP, 5 FP, 5 TN và 5 FN cho mỗi estimator. Với mỗi ca, kiểm giá trị top 5 có dấu, phần đóng góp còn lại và các vị trí được hỗ trợ trên chính snapshot. Kết quả chỉ lưu loại vị trí và tên cột. Độ trễ gồm trích xuất ngoại tuyến, kiểm top 5 và dự đoán sau khi đã đọc snapshot. Còn thiếu ánh xạ E-ID ở API, rà thủ công theo tình huống và phép đo toàn tuyến. Chưa mở test.

```powershell
$baseline = 'artifacts/runs/baseline-20261220T104943Z'
$out = 'artifacts/runs/ablation-001'
uv run --locked --group ml python -m phisingml.training.ablation $baseline $out
uv run --locked --group ml python -m eval.xai.validate_evidence $baseline "$out/xai.json"
```

Mã chạy ablation `76f138a`. Tệp cục bộ `ablation.json` và `xai.json` ghi số liệu theo fold, tên biến và phạm vi audit. Chọn thư mục kết quả mới khi chạy lại.
