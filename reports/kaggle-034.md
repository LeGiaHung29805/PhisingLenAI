# Lượt 034 · Che HTTPS riêng cho hai LinearSVC

**Giữ FULL x3 và [baseline 022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json).** Với AVG, che cờ chỉ tăng ròng 4 TP nhưng thêm 88 FP. Nhóm HTTPS ngoài gốc mất thêm 32 TP. Chưa đạt recall ≥90% và FPR <2% đồng thời. B3 giữ nguyên, test và nhãn confirmation đóng.

[Kaggle 153868639 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-svm-034) · [Log gốc](kaggle-034/kaggle-log.json) · [SHA-256](kaggle-034/sha256.json) · [Tham số và CI](kaggle-034/hyperparameters.json) · [Gộp](kaggle-034/pooled.csv) · [Theo nhóm](kaggle-034/summary.csv)

## Kết quả ngoài fold

Cùng 89.827 mẫu train gồm 22.707 dương và 67.120 âm. FULL tái lập 033. SVM_MASK cố định cột 21 bằng 0 trước scaler khi fit và dự đoán trên cả hai SVM, kiểm hệ số bằng 0. Giữ nguyên 27 biến còn lại, n-gram và trọng số dương ngoài gốc x3 chuẩn hóa. Cây luôn nhận đủ 28 biến gốc. Học lại TF-IDF, scaler, hai LinearSVC C=4, ExtraTrees 400 cây, calibration và ngưỡng nội bộ theo từng fold. 022 trong bảng là quy trình học lại, artifact khóa giữ nguyên.

| Quy trình | Cấu hình | TP | FP | FN | TN | Recall | FPR | Log loss |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 022 | FULL | 19.483 | 1.272 | 3.224 | 65.848 | 85,80% | 1,90% | 0,131092 |
| 022 | SVM_MASK | 19.462 | 1.292 | 3.245 | 65.828 | 85,71% | 1,92% | 0,132504 |
| AVG | FULL | 19.499 | 1.240 | 3.208 | 65.880 | 85,87% | 1,85% | 0,129870 |
| AVG | SVM_MASK | 19.503 | 1.328 | 3.204 | 65.792 | 85,89% | 1,98% | 0,131452 |

- AVG cứu 375 TP, mất 371, thêm 343 FP và bỏ 255. Chênh lệch SVM_MASK trừ FULL theo điểm phần trăm là +0,018 recall (CI 95% −0,257 đến +0,308) và +0,131 FPR (+0,058 đến +0,205). Bootstrap ghép cặp theo nhóm 2.000 lần. Trong SVM_MASK.vs_full_AVG, đọc delta_recall và delta_fpr. Hai tiền tố 022 và AVG trong mục này lần lượt chỉ cấu hình đầu và sau của cùng quy trình.
- Recall AVG tăng ở 3/5 fold. [SVM_MASK](kaggle-034/SVM_MASK_metrics.csv) vượt 2% FPR ở fold 2 (2,29%) và 4 (2,41%). [FULL](kaggle-034/FULL_metrics.csv) vượt ở fold 2 (2,12%). Không fold nào đạt cả hai mục tiêu. SVM_MASK còn thiếu 934 TP và chỉ có thể tăng thêm 14 FP theo số đếm gộp.
- Với ngân sách nội bộ phụ ≤1,8%, AVG che cờ đạt 85,05% và 1,76%, mất 69 TP và tăng 32 FP so với FULL cùng ngân sách.

## Hai nhóm lỗi 033 và chi phí ở nhóm khác

| Nhóm AVG | TP cứu / mất | FP thêm / bỏ | ΔTP | ΔFP |
|---|---:|---:|---:|---:|
| HTTPS ngoài gốc | 101 / 133 | 80 / 38 | −32 | +42 |
| HTTP gốc | 1 / 64 | 2 / 51 | −63 | −49 |
| HTTPS gốc | 273 / 80 | 261 / 55 | +193 | +206 |
| HTTP ngoài gốc | 0 / 94 | 0 / 111 | −94 | −111 |

HTTPS ngoài gốc tăng từ 1.540 lên 1.572 FN. HTTP gốc giảm từ 189 xuống 140 FP trên 264 âm, FPR vẫn 53,03%. Lợi ích TP chủ yếu ở HTTPS gốc, cũng là nơi tăng FP nhiều nhất. [Lượt 033](kaggle-033.md) đo phản ứng khi thay điểm trên mô hình đã fit. Khi học lại, các hệ số, calibration và ngưỡng có thể đổi. ExtraTrees cùng các biến số gián tiếp vẫn mang thông tin giao thức.

[Theo fold](kaggle-034/slices.csv), gộp dải path 2–10, 11–30 và >30 ký tự lần lượt giảm 1, 56 và 69 TP, ΔFP +6, −52, −23. Có subdomain giảm 89 TP và 72 FP, thiếu subdomain tăng 93 TP và 160 FP. Có query tăng 30 TP, FP không đổi trên chỉ 4 âm. Thiếu query giảm 26 TP, tăng 88 FP. Không cộng các lát chồng lấn.

## Bằng chứng

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [plan](../docs/specs/training/003-b1-b3-lock/plan.md) đăng ký tại 45ea49a, mã 7213ee4. CPU riêng tư offline, seed 42, script 469,07 giây, RAM đỉnh 3.495 MiB. SHA script tải lại khớp. Log xác minh FULL ở giây 256,40 và SVM_MASK ở 480,08. 20 hash chia nhóm và 5 hash trọng số khớp 033. [15 lần so điểm cây](kaggle-034/tree_checks.csv) sai khác tối đa 3,33 × 10⁻¹⁶. [Lịch sử FULL](kaggle-034/FULL_history.csv) và [SVM_MASK](kaggle-034/SVM_MASK_history.csv) ghi số vòng, loss, ngưỡng và tài nguyên. [Replay](kaggle-034/replay.csv) B3 pilot TP/FP/TN/FN 501/12/920/110. Chưa có xác nhận mới B1 Việt Nam hoặc tuyến kết hợp theo V05.

Chạy `uv run --locked --group ml python -m phisingml.training.stage_034 JOB` với thư mục mới rồi `uvx kaggle kernels push -p JOB -t 1800`. Tải output, đổi tên log thành kaggle-log.json. Dùng hàm summarize(Path("reports/kaggle-034")) của phisingml.training.summary_031 để tạo pooled.csv và summary.csv.
