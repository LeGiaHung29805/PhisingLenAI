# 041 · Cân bằng trọng số hai nguồn cho B1

**Trên PhishVN, 50/50 tăng Recall 9,121 điểm phần trăm và tăng 2 báo nhầm so với ghép tự nhiên.** Recall và AP tăng ở cả 5 fold VN. FPR vẫn vượt 2% trên 3 fold và trên tổng số đếm. Chưa đạt mục tiêu trên cả hai nguồn. Giữ 022, B3 và test đóng.

[Kaggle 153975340 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-weights-041/versions/1) · [Log](kaggle-041/kaggle-log.json) · [Cấu hình](kaggle-041/hyperparameters.json) · [Lịch sử](kaggle-041/history.csv) · [Trọng số và ngưỡng](kaggle-041/splits.csv) · [Metrics](kaggle-041/metrics.csv) · [Đổi quyết định](kaggle-041/changes.csv) · [Điểm theo lớp](kaggle-041/profiles.csv) · [SHA](kaggle-041/sha256.json)

## Kết quả ngoài fold

| Đo | Trọng số fit | TP | FP | TN | FN | Recall | FPR | Precision | AP |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PhreshPhish | Tự nhiên | 10.911 | 197 | 66.923 | 11.796 | 48,051% | 0,294% | 98,227% | 88,349% |
| PhreshPhish | 50/50 | 11.225 | 213 | 66.907 | 11.482 | 49,434% | 0,317% | 98,138% | 88,337% |
| PhishVN | Tự nhiên | 549 | 130 | 6.094 | 679 | 44,707% | 2,089% | 80,854% | 74,940% |
| PhishVN | 50/50 | 661 | 132 | 6.092 | 567 | 53,827% | 2,121% | 83,354% | 78,816% |

![So sánh ngoài fold](kaggle-041/folds.png)

- Trên VN, 114 phishing trước bị bỏ sót được phát hiện, 2 mẫu chuyển ngược lại. Thêm 7 báo nhầm, sửa được 5. So [VN riêng 040](kaggle-040.md) trên cùng hàng, 50/50 mất 312 TP để giảm 7 FP. Khoảng cách còn lớn dù đổi trọng số.
- Trên PH, 453 phishing được phát hiện thêm và 139 chuyển thành bỏ sót. Tăng ròng 314 TP và 16 FP. Khi mỗi chữ ký được tính tổng trọng số 1 lúc đo, Recall/FPR 50/50 là 50,466%/0,321% trên PH và 53,827%/2,122% trên VN.
- Nhóm cách ly vẫn chỉ bắt 1/33 phishing PH và 0/2 VN ở cả hai phương án. Báo nhầm giữ 8/68 trên PH và giảm 6 xuống 5 trên 181 âm VN. Không suy rộng từ 2 mẫu dương VN.

## Xếp hạng và ngưỡng

AP dưới đây là trung bình cộng AP từng fold cho từng kênh. Bảng chính tính AP gộp. Trong profiles.csv, AP của hai lớp trong cùng kênh và fold là cùng một phép đo, các phân vị tách theo nhãn.

| Kênh | PH tự nhiên → 50/50 | VN tự nhiên → 50/50 |
|---|---:|---:|
| Margin LinearSVC | 87,951 → 88,083% | 75,123 → 78,111% |
| Xác suất ExtraTrees | 67,164 → 64,307% | 46,418 → 52,913% |
| Sau kết hợp và hiệu chuẩn | 88,343 → 88,337% | 74,644 → 78,415% |

Trên VN, cả hai mô hình xếp hạng tốt hơn trước hiệu chuẩn. Trung bình trung vị điểm phishing sau hiệu chuẩn tăng 0,857 → 0,893, trung bình phân vị 98% điểm hợp pháp giảm 0,888 → 0,878. Ngưỡng VN vẫn cao hơn PH cả 5 fold ở 50/50 (0,840–0,907 so với 0,583–0,601), nên quyết định ngưỡng chung. Chênh lệch số hàng giải thích một phần kết quả. Chưa tách được tác động riêng của từng mô hình hoặc hiệu chuẩn. Không dùng tên nguồn lúc suy luận.

## Tái lập

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [plan](../docs/specs/training/003-b1-b3-lock/plan.md) b3e8279, mã 8349223. CPU riêng tư offline, seed 42, 185,80 giây, RAM đỉnh tiến trình 787,3 MiB. Không có thông tin hóa đơn. SHA script tải lại khớp. Kiểm 4 NPZ 039, 77.012 thành phần và split_hash 040. Tự nhiên khớp cả bốn số đếm của BOTH 040 theo từng nguồn và fold.

Chỉ đổi trọng số lúc fit SVM và cây. Mỗi hàng nguồn s nhận N/(2 n_s) theo số hàng trong ba fold fit. Trọng số PH 0,539–0,542 và VN 6,429–6,974. Tổng từng nguồn N/2. Không đổi 9 số hostname, n-gram 2–5, TF-IDF, scaler hoặc cách chia nhóm. Học lại logistic và ngưỡng trên fold hiệu chuẩn không trọng số. Chấm fold còn lại trên toàn train gốc. SVM 160–554 vòng, 400 cây mỗi fit, logistic 20–26 vòng. Không có epoch.

Trong metrics.csv, fold -1 là kết quả gộp, all là toàn train, unique giảm trọng số bản lặp, candidate và blocked tách nhóm theo 039. PR-AUC dùng average precision, ECE 10 khoảng đều. Chưa đủ khóa nội dung xuyên nguồn, chưa xác nhận G2 hay chấm tuyến B1–B3. Không xuất mô hình triển khai.

Chạy `uv run --locked --group ml python -m phisingml.training.stage_041 JOB` rồi `uvx kaggle kernels push -p JOB -t 1800`. Lưu các bảng tổng hợp và log đổi tên kaggle-log.json ở reports/kaggle-041. Dựng biểu đồ bằng `uv run --locked --group ml python -m phisingml.training.plot_041`.
