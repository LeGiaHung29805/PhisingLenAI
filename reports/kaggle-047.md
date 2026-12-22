# 047 · Chọn ngân sách FPR cho B1 và B3

**Ưu tiên kiểm tra tiếp 25/75 với ngân sách chọn ngưỡng 1,5%.** Cả hai tỷ lệ ở mức này đạt Recall ≥80% và FPR <2% trên từng lần chia gộp. 25/75 có Recall trung bình cao hơn 0,39 điểm phần trăm, còn 50/50 có FPR xấu nhất theo fold thấp hơn. Chưa có cấu hình đạt 90% Recall gộp.

[Kaggle 154075280 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-fusion-stability-047/versions/1) · [Log](kaggle-047/kaggle-log.json) · [Cấu hình và hash nguồn](kaggle-047/hyperparameters.json) · [30 lần fit](kaggle-047/history.csv) · [SHA-256](kaggle-047/sha256.json)

## Năm cách chia mới

Mỗi cách chia chấm đủ 4.297 phishing và 6.592 mẫu hợp pháp. Trung bình và khoảng nhỏ nhất đến lớn nhất tính trên 5 lần chấm cùng tập hàng. Cột đạt yêu cầu cả Recall ≥80% và FPR <2% theo số đếm. Cột vi phạm chỉ xét FPR ≥2%.

| B1/B3 | Ngân sách | Recall trung bình (khoảng) | FPR trung bình (khoảng) | Lần chia đạt | Fold đạt | Fold vi phạm FPR |
|---|---:|---:|---:|---:|---:|---:|
| B1 | 1,5% | 74,68% (72,91–76,29) | 1,465% (1,229–1,790) | 0/5 | 2/25 | 4/25 |
| B1 | 2% | 77,47% (75,94–78,78) | 1,896% (1,563–2,260) | 0/5 | 2/25 | 9/25 |
| 25/75 | 1,5% | **84,22%** (83,85–84,43) | **1,632%** (1,487–1,820) | 5/5 | 16/25 | 6/25 |
| 25/75 | 2% | 86,15% (85,62–86,57) | 2,151% (2,048–2,275) | 0/5 | 12/25 | 13/25 |
| 50/50 | 1,5% | 83,83% (83,36–84,18) | 1,620% (1,456–1,760) | 5/5 | 14/25 | 5/25 |
| 50/50 | 2% | 86,30% (85,90–87,36) | 1,990% (1,911–2,063) | 3/5 | 13/25 | 10/25 |

[Tổng hợp](kaggle-047/summary.csv) · [Chỉ số từng seed và coverage](kaggle-047/metrics.csv) · [Ngưỡng, số đếm và chỉ số từng fold](kaggle-047/folds.csv) · [Chênh lệch ghép cặp](kaggle-047/paired.csv) · [Phân nhóm](kaggle-047/splits.csv)

## Chi phí khi giảm ngân sách từ 2% xuống 1,5%

- 25/75 giảm trung bình 34,2 báo nhầm, bỏ sót thêm 83 phishing mỗi lần chia (giảm 1,93 điểm Recall). FPR lớn nhất theo fold giảm từ 3,55% xuống 3,09%.
- 50/50 giảm 24,4 báo nhầm, bỏ sót thêm 106 phishing (giảm 2,47 điểm Recall). FPR lớn nhất theo fold giảm từ 3,27% xuống 2,58%.
- Trong 102 hàng thiếu HTML, cả hai dùng B1 dự phòng. Mỗi lần có 1 FP trên 75 hàng hợp pháp ở cả hai ngân sách. Bắt 20–22/27 phishing ở 1,5% và 20–23/27 ở 2%. Khác biệt FP đến từ hàng có HTML.

## Kiểm chứng và giới hạn

Kaggle CPU riêng tư offline COMPLETE, script 120 giây, chưa tính khởi tạo. Không có số liệu phí từ log. Đăng ký 1439d9b, mã 8f5ffb3. Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_047 DIR` với thư mục mới. Mã tải ngược khớp SHA. Chạy `uv run --locked --group ml python -m phisingml.training.report_047` để tổng hợp CSV đã lưu.

Seed 0 là đối chứng không xáo nhóm. Ở 2%, ngưỡng và số đếm từng fold khớp 046, 25/75 đạt 84,27% / 1,654% và 50/50 đạt 85,11% / 1,987%. Loại đối chứng khỏi tổng hợp. Năm seed 47, 147, 247, 347, 447 thay cả nhóm chấm và nhóm hiệu chuẩn, chọn ngưỡng. Mỗi fold học lại một cặp đối chứng với tham số 046. Dùng cùng điểm và thay ngân sách trên nhóm chọn ngưỡng riêng. Giới hạn khi chọn ngưỡng không đảm bảo FPR trên nhóm mới.

Mỗi lần chia lặp lại cùng pilot train PhreshPhish 9.169 nhóm. Các kết quả có tương quan, chưa xác nhận khả năng tổng quát hóa trên nguồn mới hay B1 Việt Nam. Không thay B1 022, chuẩn 020 hoặc B3 016. Không mở pilot validation, confirmation hoặc test cuối. Chưa đủ G2.
