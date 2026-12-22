# 042 · Hiệu chuẩn theo nguồn khi giữ train 50/50

**Hiệu chuẩn 50/50 giúp xác suất sát thực tế hơn trên PhishVN nhưng làm xấu cả Brier và ECE trên PhreshPhish.** Chiều thay đổi nhất quán ở cả 5 fold. Khi chấm trên VN, chỉ tăng ròng 7 phát hiện và tăng 1 báo nhầm. Chưa đạt Recall ≥80% và FPR <2% đồng thời trên nguồn nào. Giữ 022 và B3.

[Kaggle 153991310 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-calibration-042/versions/1) · [Log](kaggle-042/kaggle-log.json) · [Cấu hình](kaggle-042/hyperparameters.json) · [Lịch sử](kaggle-042/history.csv) · [Trọng số, SHA điểm và ngưỡng](kaggle-042/splits.csv) · [Metrics](kaggle-042/metrics.csv) · [Chuyển quyết định](kaggle-042/changes.csv) · [Phân vị điểm](kaggle-042/profiles.csv) · [SHA](kaggle-042/sha256.json)

## Kết quả gộp ngoài fold trên train gốc

| Đo | Hiệu chuẩn | TP | FP | TN | FN | Recall | FPR | AP | Brier | ECE |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PhreshPhish | Tự nhiên | 11.225 | 213 | 66.907 | 11.482 | 49,434% | 0,317% | 88,337% | 0,073952 | 0,006437 |
| PhreshPhish | 50/50 | 11.239 | 226 | 66.894 | 11.468 | 49,496% | 0,337% | 88,239% | 0,077006 | 0,034517 |
| PhishVN | Tự nhiên | 661 | 132 | 6.092 | 567 | 53,827% | 2,121% | 78,816% | 0,075176 | 0,068740 |
| PhishVN | 50/50 | 668 | 133 | 6.091 | 560 | 54,397% | 2,137% | 78,936% | 0,067455 | 0,037527 |

![So sánh theo fold](kaggle-042/folds.png)

- VN có 20 phishing được phát hiện thêm, 13 chuyển sang bỏ sót. Phát sinh 5 báo nhầm và sửa được 4. Recall tăng 0,570 điểm phần trăm nhưng chỉ tăng ở 3/5 fold. AP tăng 0,120 điểm. Trên cùng hàng, [VN riêng 040](kaggle-040.md) phát hiện 973 mẫu, hơn 305 so với 50/50, kèm thêm 6 báo nhầm.
- PH có 202 phishing được phát hiện thêm, 188 chuyển sang bỏ sót. Phát sinh 28 báo nhầm và sửa được 15. Recall tăng 0,062 điểm phần trăm và AP giảm khoảng 0,098 điểm.
- Điểm và ngưỡng đổi cùng nhau. Ở cả hai phương án VN quyết định ngưỡng chung trong 5/5 fold. Khoảng ngưỡng từ 0,840–0,907 chuyển thành 0,707–0,817. Quy tắc FPR <2% đạt trên calibration từng nguồn nhưng vượt 2% trên 3/5 fold VN ngoài mẫu ở cả hai phương án. Không hạ ngưỡng theo kết quả chấm.
- Không hàng cách ly nào đổi quyết định. Cả hai bắt 1/33 phishing PH và 0/2 VN, báo nhầm 8/68 và 5/181. Khi giảm trọng số lặp để mỗi chữ ký đóng góp 1, Recall/FPR của hiệu chuẩn 50/50 là 50,541%/0,344% trên PH và 54,397%/2,138% trên VN. Không suy rộng từ hai dương VN.
- Brier đo sai số bình phương xác suất, ECE đo chênh lệch dự báo và tỷ lệ thực tế theo 10 khoảng đều. Cả hai càng thấp càng tốt. AP đo chất lượng xếp hạng. Kết quả cho thấy riêng đổi trọng số logistic chưa giải quyết được bỏ sót. Không kết luận đây là giới hạn của toàn bộ B1 từ thí nghiệm chỉ dùng hostname.

## Kiểm tra và tái lập

[Đăng ký](../docs/specs/training/003-b1-b3-lock/plan.md) cbd94d2, mã 48a9718. Kaggle CPU riêng tư offline, seed 42, 124,46 giây, RAM đỉnh tiến trình 795,39 MiB. Không có số liệu hóa đơn. SHA mã tải lại khớp. Đã kiểm bốn ma trận 039, hash 77.012 thành phần và TP/FP/TN/FN theo fold từng nguồn khớp [041 balanced](kaggle-041.md) với calibration tự nhiên 042.

Ba fold ứng viên fit một cặp LinearSVC C=4 và ExtraTrees 400 cây với tổng trọng số mỗi nguồn bằng nửa số hàng fit. Giữ 9 số hostname và TF-IDF n-gram 2–5. Dùng chung điểm thô chỉ đọc của cặp này cho cả hai phương án trên fold hiệu chuẩn và fold chấm, đối chiếu SHA. Giữ spline, tương tác và logistic C=10. Tự nhiên mỗi hàng trọng số 1. Cân bằng dùng M/(2 m_s) riêng trên fold calibration, PH 0,533–0,546 và VN 5,975–8,106. Chọn ngưỡng theo số âm không trọng số trên calibration từng nguồn, lấy max. Tổng 5 cặp nền, 10 lần hiệu chuẩn, SVM 161–554 vòng, logistic 21–34 vòng. Không có epoch.

CSV metrics dùng fold -1 cho gộp, all cho toàn train, unique giảm lặp, candidate và blocked theo 039. PR-AUC là average precision. Thiếu khóa đối chiếu nội dung xuyên nguồn. Chưa có xác nhận độc lập G2 hay chấm tuyến B1–B3. Test và confirmation đóng, không xuất mô hình triển khai.

Dựng job bằng `uv run --locked --group ml python -m phisingml.training.stage_042 JOB`, gửi `uvx kaggle kernels push -p JOB -t 1800`. Lưu CSV, JSON, log đổi tên kaggle-log.json vào reports/kaggle-042. Vẽ bằng `uv run --locked --group ml python -m phisingml.training.plot_042`.
