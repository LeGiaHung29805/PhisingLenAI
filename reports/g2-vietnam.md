# G2 · Dữ liệu Việt Nam và hiệu chuẩn B1

[Training 001](../docs/specs/training/001-ml-ablation-selection/spec.md) · [Kết quả chuyển nguồn lần trước](p05-phishvn.md)

## Phép thử PhishVN

Dùng [PhishVN v4](https://data.mendeley.com/datasets/b97hxbxtpd/4), archive công khai đã kiểm SHA-256 như lượt 002. Theo tài liệu nguồn, URL chuẩn hóa mất thông tin giao thức và nhãn dương có sai số kiểm toán. [Bài báo](https://pmc.ncbi.nlm.nih.gov/articles/PMC13572074/)

Ứng viên B1-VN tính 27 biến URL trên biểu diễn dùng chung cho HTTP và HTTPS. Giao thức chuẩn trong biểu diễn chỉ dùng để tính biến, bỏ cột HTTPS. Fit trên train gold/silver của tác giả sau khi loại 789 URL thuộc miền PhreshPhish. Chia theo miền thành 7.452 fit, 2.485 calibration và 2.485 chọn ngưỡng. Giữ val của tác giả riêng để đánh giá ngưỡng 0,583135 đã chọn trên phần train. Kết quả chỉ áp dụng cho dữ liệu phát triển và dùng nhãn công bố. Lượt trước đã xem số liệu gộp của train và val nên cần tập xác nhận độc lập mới.

| Phép đo | Chọn ngưỡng | Val tác giả |
|---|---:|---:|
| Dương / âm | 410 / 2.075 | 24 / 1.430 |
| TP / FP / TN / FN | 185 / 20 / 2.055 / 225 | 9 / 8 / 1.422 / 15 |
| Recall | 45,12% | 37,50% |
| FPR | 0,96% | 0,56% |
| Macro-F1 | 0,7727 | 0,7155 |
| ECE | 0,0230 | 0,1339 |
| Brier | 0,0735 | 0,0385 |

CI 95% theo miền ở val cho recall từ 17,13% đến 57,14%, FPR từ 0,21% đến 1,02%. Brier cần đọc cùng tỷ lệ dương thấp, ECE và Macro-F1 đều chưa đạt. Dữ liệu công khai chưa đủ để xác nhận khả năng tổng quát hóa trên URL có giao thức gốc.

## Hiệu chuẩn B1 PhreshPhish và âm khó

Trên cùng B1 XGBoost đã tune, Brier CV trong calibration là 0,10890 cho Platt và 0,11025 cho isotonic. Trên validation, cả hai vẫn quanh 0,0904–0,0905, vượt mức 0,08. Giữ Platt theo CV calibration.

[Sổ tám URL âm khó](../phisingml/datasets/vietnam_hard_negatives.json) gồm tài liệu OTP và thanh toán trên các trang chính thức. Sáu trang giao miền với pool phát triển PhishVN. Hai trang còn lại cùng miền Techcombank, B1 PhreshPhish báo nhầm 0/2, B1-VN báo nhầm 2/2. Mẫu này phát hiện lỗi cụ thể. Cần nhiều miền độc lập để ước lượng FPR. Phép thử dùng URL và nhãn nguồn, không tải HTML.

Run `g2-vietnam-001` tại `67d591d`. `run.json` và `gap-audit.json` ghi split hash, ngưỡng, số đếm và SHA bundle. Bao phủ PhishVN và âm khó vẫn là điều kiện G2 còn thiếu. Test nội bộ và test của các nguồn vẫn đóng.

```powershell
$base = 'artifacts/runs/baseline-20261220T104943Z'
$zip = 'data/raw/PhishVN_v3.1.0_open.zip'
$out = 'artifacts/runs/g2-vietnam-001'
uv run --locked --group ml python -m phisingml.training.vietnam_development $zip $base $out
uv run --locked --group ml python -m eval.ml.g2_calibration $zip $base artifacts/runs/tuning-001 $out
```
