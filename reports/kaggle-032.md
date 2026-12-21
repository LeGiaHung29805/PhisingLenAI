# Lượt 032 · Trọng số phishing ngoài gốc

**Giữ x3 và [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** Trên cả năm fold, chuyển sang trọng số đều tăng TP và FP ở gốc, đồng thời giảm cả hai ngoài gốc. Không có fold AVG nào đạt cả recall ≥90% và FPR <2%. Giữ B3, đóng test và nhãn confirmation. Không xuất mô hình thay thế.

[Kaggle 153862637 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-weights-032) · [Log](kaggle-032/kaggle-log.json) · [SHA-256](kaggle-032/sha256.json) · [Tham số và CI](kaggle-032/hyperparameters.json) · [Gộp](kaggle-032/pooled.csv) · [Theo nhóm](kaggle-032/summary.csv)

## Đối chứng ngoài fold

Cùng 89.827 mẫu train, 22.707 dương và 67.120 âm. FULL dùng x3 cho dương ngoài gốc, còn lại x1 rồi chia trung bình trong fit. UNIFORM dùng 1 cho mọi hàng. Giữ 28 biến, chuẩn hóa 020, TF-IDF, hai LinearSVC C=4, ExtraTrees 400 cây. Mỗi fold học lại mô hình, hiệu chuẩn và chọn ngưỡng riêng trước khi chấm phần giữ lại. 022 trong bảng là quy trình học lại, artifact khóa giữ nguyên.

| Quy trình | Trọng số | TP | FP | Recall | FPR | Log loss |
|---|---|---:|---:|---:|---:|---:|
| 022 | x3 | 19.483 | 1.272 | 85,80% | 1,90% | 0,131092 |
| 022 | Đều | 19.472 | 1.271 | 85,75% | 1,89% | 0,131074 |
| AVG | x3 | 19.499 | 1.240 | 85,87% | 1,85% | 0,129870 |
| AVG | Đều | 19.504 | 1.260 | 85,89% | 1,88% | 0,129719 |

AVG đều cứu 155, mất 150, thêm 94 và bỏ 74 báo nhầm. Chênh lệch đều trừ x3 theo điểm phần trăm là +0,022 recall (CI 95% −0,142 đến +0,182) và +0,030 FPR (−0,006 đến +0,067). Cả hai khoảng đều chứa 0. Bootstrap ghép cặp 2.000 lần theo nhóm, dùng delta trong UNIFORM.vs_full_AVG. Trong các trường vs_full, hai tiền tố 022 và AVG của hàm CI dùng chung lần lượt chỉ FULL và UNIFORM của cùng quy trình.

[FULL](kaggle-032/FULL_metrics.csv) vượt FPR ở fold 2 (2,12%). [UNIFORM](kaggle-032/UNIFORM_metrics.csv) vượt ở fold 2 (2,16%) và 4 (2,01%). Với ngân sách nội bộ phụ ≤1,8%, hai bản AVG cùng 1.151 FP, đều giảm 49 TP so với x3. Ngân sách nội bộ không bảo đảm kết quả trên fold giữ lại.

## Ảnh hưởng theo nhóm AVG

| Nhóm | Recall x3 → đều | FPR x3 → đều | ΔTP | ΔFP |
|---|---:|---:|---:|---:|
| Gốc | 89,37% → 90,17% | 6,72% → 7,39% | +123 | +76 |
| Ngoài gốc | 78,35% → 76,71% | 0,85% → 0,75% | −118 | −56 |
| HTTPS ngoài gốc | 74,49% → 72,65% | 0,56% → 0,49% | −111 | −43 |
| HTTP gốc | 99,68% → 99,77% | 71,59% → 75,76% | +5 | +11 |

Ngoài gốc, giảm lần lượt 44, 49 và 25 TP ở dải 2–10, 11–30 và >30 ký tự. HTTP gốc chỉ có 264 âm. Toàn bộ nhóm có query chỉ có 4 âm. Các tỷ lệ này mô tả dữ liệu train, chưa đại diện lưu lượng thực. [Số đếm từng fold](kaggle-032/slices.csv).

## Tái lập

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [plan](../docs/specs/training/003-b1-b3-lock/plan.md) 5172370, mã 87db419. Chạy `uv run --locked --group ml python -m phisingml.training.stage_032 JOB` với thư mục mới rồi `uvx kaggle kernels push -p JOB -t 1800`. CPU riêng tư offline, seed 42. Script tải lại khớp SHA. Thời gian script 418,50 giây, RAM đỉnh 3.567 MiB. Log xác minh FULL ở giây 233,75 và UNIFORM ở 428,11. [Lịch sử x3](kaggle-032/FULL_history.csv) và [đều](kaggle-032/UNIFORM_history.csv) ghi số vòng, cây, loss, ngưỡng và tài nguyên.

20 hash chia nhóm khớp, năm hash trọng số x3 và kết quả FULL khớp 031. [Phát lại](kaggle-032/replay.csv) B3 pilot TP/FP/TN/FN 501/12/920/110. Sau khi tải output, đổi tên log thành kaggle-log.json và gọi summarize(Path("reports/kaggle-032")) từ phisingml.training.summary_031 để tạo pooled.csv và summary.csv. Không có xác nhận mới B1 Việt Nam hoặc tuyến kết hợp, V05 còn mở.
