# Phase 5 · Tuning và điều kiện mở test

[Spec](../docs/specs/training/001-ml-ablation-selection/spec.md) · [Phase 4](p04-ablation.md) · [PhishVN](p05-phishvn.md)

Run `tuning-001` tại commit `349992a`. So 20 cấu hình cho mỗi tuyến với cùng năm fold train và seed 42. Sau khi chọn cấu hình theo recall tại FPR ≤ 1%, so thêm trọng số nghịch tần suất và lấy mẫu lớp thiểu số 1:1 trong phần fit. Cả ba tuyến giữ phân bố gốc. Kiểm thêm seed 2026 và 2027 rồi fit bằng seed 42. Phần calibration và validation giữ phân bố ban đầu. Số liệu recall trong bảng sau là trung bình trên fold giữ ra.

| Tuyến | Cây | Độ sâu | Learning rate | CV gốc | CV sau chọn | CV với trọng số | CV lấy mẫu 1:1 | Seed 2026 / 2027 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 XGBoost | 220 | 7 | 0,075 | 61,14% | 63,07% | 61,46% | 61,23% | 63,07% / 63,07% |
| B3 XGBoost | 150 | 8 | 0,150 | 79,42% | 81,24% | 80,54% | 80,40% | 81,24% / 81,24% |
| B3 CatBoost | 180 | 6 | 0,080 | 80,82% | 80,82% | 79,86% | 79,82% | 79,12% / 79,23% |

Fit Platt riêng trên calibration. Chọn ngưỡng trên validation theo FPR ≤ 1% và recall cao nhất. Hai B3 so trên cùng 1.543 mẫu đủ HTML. B1 đo trên 1.554 mẫu hợp lệ. Tất cả ba bundle đã được nạp lại và kiểm quyết định với số đếm validation.

| Ứng viên | Ngưỡng | TP / FP / TN / FN | Recall | FPR | Macro-F1 | ROC-AUC | ECE | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 XGBoost | 0,806242 | 403 / 8 / 933 / 210 | 65,74% | 0,850% | 0,8413 | 0,9319 | 0,0372 | 0,0905 |
| B3 XGBoost | 0,886151 | 476 / 9 / 923 / 135 | 77,91% | 0,966% | 0,8981 | 0,9856 | 0,0293 | 0,0452 |
| B3 CatBoost | 0,849229 | 485 / 9 / 923 / 126 | 79,38% | 0,966% | 0,9048 | 0,9851 | 0,0321 | 0,0451 |

CatBoost dẫn đầu validation và giữ nguyên cấu hình baseline. CI 95% cho chênh lệch Macro-F1 CatBoost so với B3 XGBoost đã tune nằm trong [−0,0042; +0,0173]. XGBoost B3 gốc đạt Macro-F1 0,9004, cao hơn bản đã tune. Giữ hai baseline đầy đủ để đối chiếu. Khi CatBoost hạ về B1 do thiếu HTML, toàn bộ validation có recall 79,45% và FPR 0,956%. Chỉ có 11 mẫu cần hạ cấp.

## G2 · Chưa đạt

- B1 đạt mục tiêu Macro-F1 trên pilot, Brier 0,0905 vượt 0,08. PhishVN cho thấy tỷ lệ cảnh báo nhầm cao khi dùng ngưỡng này và ảnh hưởng lớn của việc URL gốc thiếu giao thức.
- Cần tập phát triển Việt Nam có giao thức xác minh được, đủ hai lớp, cùng tập âm khó. Kiểm lại độ lệch nguồn, hiệu chuẩn và ngưỡng theo độ phủ. Giữ tập xác nhận độc lập khi thay đổi mô hình hoặc quy tắc nhập URL. Không mở test nội bộ hoặc test tác giả ở mốc này.
- Kiểm TreeSHAP ngoại tuyến đã có cho hai baseline. Còn thiếu nghiệm thu E-ID qua API, kiểm ca âm khó và p95 toàn tuyến. p95 model và hiệu chuẩn của ba ứng viên đều dưới 1,2 ms trong lượt cục bộ này.

```powershell
$baseline = 'artifacts/runs/baseline-20261220T104943Z'
$out = 'artifacts/runs/tuning-001'
uv run --locked --group ml python -m phisingml.training.tune_models $baseline $out
uv run --locked --group ml python -m eval.ml.audit_tuning $baseline $out
```

Chọn thư mục mới khi chạy lại. Kết quả, SHA của bundle và tất cả trial nằm trong `run.json`. Kiểm sau nạp lại ghi trong `audit.json`.
