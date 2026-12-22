# 045 · B3 phát hiện được bao nhiêu phishing B1 bỏ sót?

**B3 bắt 65/115 mẫu B1 bỏ sót (56,52%). B1 cũng bắt 60/110 mẫu B3 bỏ sót.** Khi dùng OR trên toàn pilot, Recall đạt 91,84% nhưng FPR lên 2,55%. Ưu tiên B3 khi có HTML đạt 82,06% / 1,28%. Chưa có phương án nào đồng thời đạt 90% và dưới 2%. Giữ ngưỡng nghiên cứu và test đóng.

[Kaggle 154061966 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-b3-045/versions/1) · [Log](kaggle-045/kaggle-log.json) · [Khóa và thời gian](kaggle-045/hyperparameters.json) · [SHA](kaggle-045/sha256.json) · [Chỉ số mô hình](kaggle-045/scores.csv) · [Các tuyến và khoảng 95%](kaggle-045/metrics.csv) · [Phân tích lỗi](kaggle-045/errors.csv)

## Đối chiếu trên đúng 1.543 hàng đủ HTML

PhreshPhish pilot validation có 611 phishing, 932 hợp pháp trong 1.303 nhóm. Các ô đếm số hàng theo nhãn gốc và quyết định tại ngưỡng đã khóa.

| Quyết định | Phishing | Hợp pháp |
|---|---:|---:|
| Cả hai cảnh báo | 436 | 3 |
| Chỉ B1 cảnh báo | 60 | 12 |
| Chỉ B3 cảnh báo | 65 | 9 |
| Cả hai bỏ qua | 50 | 908 |

Thay B1 bằng B3 trên cùng hàng tăng ròng 5 TP và giảm 3 FP. B3 sửa 12 báo nhầm của B1 nhưng phát sinh 9 báo nhầm khác. OR giữ cả 15 báo nhầm của B1 và cộng 9, đồng thời giữ 60 TP riêng của B1. Hai mô hình có cả khác biệt thuật toán và feature, chưa thể quy toàn bộ phần tăng cho HTML.

| Quy tắc | TP | FP | TN | FN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|
| B1 022 | 496 | 15 | 917 | 115 | 81,18% | 1,61% |
| B3 016 | 501 | 12 | 920 | 110 | 82,00% | 1,29% |
| OR | 561 | 24 | 908 | 50 | 91,82% | 2,58% |
| AND | 436 | 3 | 929 | 175 | 71,36% | 0,32% |

## Kết hợp trên toàn bộ 1.554 hàng

Có 11 hàng chỉ có 28 biến URL. B1 bắt đúng 2 dương, không báo nhầm trên 9 âm. Mọi tuyến đều dùng B1 ở đây. Mẫu thiếu HTML quá nhỏ để kết luận về độ ổn định. Khi đủ HTML, B3_first dùng quyết định B3, OR cảnh báo nếu ít nhất một mô hình báo, AND yêu cầu cả hai báo.

| Tuyến | TP | FP | TN | FN | Recall (95%) | FPR (95%) |
|---|---:|---:|---:|---:|---|---|
| B1 | 498 | 15 | 926 | 115 | 81,24% (72,49–88,67) | 1,59% (0,84–2,45) |
| Ưu tiên B3 | 503 | 12 | 929 | 110 | 82,06% (74,45–88,10) | 1,28% (0,63–2,04) |
| OR | 563 | 24 | 917 | 50 | 91,84% (84,68–96,98) | 2,55% (1,59–3,62) |
| AND | 438 | 3 | 938 | 175 | 71,45% (62,73–78,92) | 0,32% (0,00–0,74) |

![So sánh bốn tuyến](kaggle-045/comparison.png)

- Với 613 dương và 941 âm, cần ít nhất 552 TP và tối đa 18 FP. So với OR, muốn đạt cả hai chỉ tiêu trên pilot cần giảm ít nhất 6 FP và mất tối đa 11 TP tính ròng. Đây là ngân sách hồi cứu. Không chọn ngưỡng trên pilot.
- Nếu giữ nguyên mọi quyết định dương của B1, chỉ có thể nhận thêm tối đa 3 FP, đồng thời cần bắt thêm ít nhất 54/65 TP riêng của B3 để đạt 90%. Điểm nghẽn là phân biệt 65 TP với 9 FP trong nhóm chỉ B3 cảnh báo.
- Bootstrap ghép cặp 2.000 lần theo 1.314 nhóm, seed 42. So với B1, ưu tiên B3 có khoảng chênh Recall từ −5,52 đến +7,17 điểm phần trăm và FPR từ −1,35 đến +0,64 điểm. Cả hai chứa 0. OR tăng Recall và cả FPR, khoảng chênh tương ứng +6,63 đến +15,95 và +0,42 đến +1,61 điểm. Khoảng này mô tả pilot với mô hình cố định, không bao gồm biến động train lại.

## Lỗi chung và nhóm bất đồng

- 50 FN chung thuộc 23 nhóm, tất cả dùng HTTPS. Trong 233 phishing HTTPS ngoài gốc có 43 FN chung (18,45%), so với 7/215 (3,26%) ở HTTPS gốc. Không gán HTTPS là nguyên nhân. 45/50 cách cả hai ngưỡng hơn 0,05 trên thang điểm tương ứng.
- 30/159 phishing có ô mật khẩu bị bỏ sót chung (18,87%) so với 20/452 khi không có (4,42%). 22/343 mẫu có form và 28/268 không form bị bỏ sót chung. Các lát có thể chồng lấn. Không suy ra ô mật khẩu luôn nằm trong form.
- 3 FP chung thuộc 3 nhóm, đều HTTPS và có form. 2/3 cách xa cả hai ngưỡng. 71 hàng có cờ đuôi rủi ro đều dương nên không ước lượng được FPR của lát này hoặc xác minh 39/41 báo nhầm của 044.
- Trong nhóm chỉ B3 báo có 42 TP và 1 FP ngoài gốc, 23 TP và 8 FP ở gốc. Không dùng kết quả chia lát này để chọn quy tắc trên cùng pilot.

## Tái lập và giới hạn

[Đăng ký](../docs/specs/training/003-b1-b3-lock/plan.md) 6c8ed64, mã 968e852. Kaggle CPU riêng tư offline. Script 8,56 giây vì chỉ suy luận và tính thống kê, không fit hay dò ngưỡng. Không có thông tin hóa đơn. SHA mã tải lại khớp. Kiểm revision, SHA gói và mô hình, thứ tự nhóm, split, nhãn, coverage và không giao chỉ số pilot với 011. Dựa vào cách ly thành phần đã khóa ở [011](kaggle-011.md) cho nhóm liên thông xuyên shard. Chuẩn 020 chỉ áp dụng cho URL B1, B3 giữ 62 biến gốc. Ngưỡng B1 0,534131775186149 và B3 0,8097757217068369. Số đếm khớp [043](kaggle-043/replay.csv).

Pilot đã dùng trong phát triển. Không ngoại suy tỷ lệ cứu sang 2.995 FN chung 022/AVG ngoài fold 043 hoặc Việt Nam. Chưa đủ xác nhận độc lập G2. Không mở test hay đọc nhãn confirmation. Không xuất xác suất cho OR và AND. Chạy `uv run --locked --group ml python -m phisingml.training.stage_045 JOB` rồi `uvx kaggle kernels push -p JOB -t 900`. Lưu CSV, JSON và log đổi tên kaggle-log.json tại reports/kaggle-045. Dựng hình bằng `uv run --locked --group ml python -m phisingml.training.plot_045`.
