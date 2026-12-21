# Lượt 033 · Vì sao AVG bỏ sót HTTPS ngoài gốc và báo nhầm HTTP gốc?

**Quyết định rất nhạy với giao thức ở cả hai nhóm.** Dữ liệu fit có nhiều HTTP gốc phishing nhưng ít HTTP gốc hợp pháp. Chiều ngược lại xuất hiện ở HTTPS ngoài gốc. Chênh lệch này phù hợp với việc mô hình dựa nhiều vào giao thức. Thử nghiệm đo phản ứng của mô hình, chưa xác định nguyên nhân tạo ra phân bố dữ liệu hoặc nhãn thực địa.

[Kaggle 153866175 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-errors-033) · [Log gốc](kaggle-033/kaggle-log.json) · [SHA-256](kaggle-033/sha256.json) · [Tham số](kaggle-033/hyperparameters.json) · [Lịch sử](kaggle-033/FULL_history.csv) · [Tổng hợp](kaggle-033/diagnostic_summary.csv) · [Từng fold](kaggle-033/diagnostics.csv)

## Kiểm tra tái lập

[SC-033](../docs/specs/training/003-b1-b3-lock/spec.md) và [kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md) đăng ký ở 3cc23e3. Học lại FULL x3 trên 89.827 mẫu train, 5 fold nhóm, 28 biến, seed 42, chuẩn hóa 020. Khớp 20 hash chia nhóm, 5 hash trọng số và số đếm 032. Tách fit, calibration, chọn ngưỡng và đánh giá trong mỗi fold. Không thay ngưỡng theo kết quả held.

| Quy trình OOF | TP | FP | TN | FN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|
| 022 | 19.483 | 1.272 | 65.848 | 3.224 | 85,80% | 1,90% |
| AVG | 19.499 | 1.240 | 65.880 | 3.208 | 85,87% | 1,85% |

[Chi tiết](kaggle-033/FULL_metrics.csv). AVG thiếu 938 TP, còn tối đa 102 FP bổ sung ở số đếm gộp. Fold 2 có FPR 2,12%. Không fold nào đạt cả hai mục tiêu. [Phát lại](kaggle-033/replay.csv) B3 pilot TP/FP/TN/FN 501/12/920/110. Giữ [022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json), B3, test và nhãn confirmation đóng. Chưa có xác nhận mới B1 Việt Nam hay tuyến kết hợp theo V05.

## Phân bố và độ tập trung lỗi của AVG

| Nhóm | Fit dương mỗi fold | Fit âm mỗi fold | Dương / âm OOF | Lỗi chính | Số nhóm có lỗi / nhóm cùng nhãn |
|---|---:|---:|---:|---:|---:|
| HTTPS ngoài gốc | 4.279–4.455 | 39.527–39.777 | 6.036 / 55.094 | 1.540 FN (25,51%) | 1.259 / 4.889 |
| HTTP gốc | 4.285–4.329 | 184–198 | 5.985 / 264 | 189 FP (71,59%) | 188 / 263 |

Nhóm nhiều lỗi nhất có 17 FN và 2 FP tương ứng. Chỉ 111/1.540 FN và 13/189 FP nằm cách ngưỡng tối đa 0,05 điểm xác suất. Lỗi trải rộng và phần lớn cách xa ngưỡng.

- HTTPS ngoài gốc có tỷ lệ bỏ sót 19,39%, 29,05%, 32,67% theo độ dài path 2–10, 11–30, >30. Có subdomain là 31,47%, thiếu subdomain 21,86%. Theo độ dài host ≤12, 13–20 và >20 là 26,88%, 26,85% và 22,88%.
- Không có query chiếm 1.528/1.540 FN (1.528/5.249 dương). Có query chỉ 12/787 FN nhưng chỉ có 3 âm để so. Không suy rộng tỷ lệ này.
- HTTP gốc thiếu subdomain có 90/93 FP, có subdomain 99/171. Cả ba dải độ dài host có FPR trên 70%. Chỉ 1 âm có query. Các lát có thể chồng lấn, chưa tách tác động độc lập.

## Đổi giao thức trong đầu vào, giữ nhãn và ngưỡng

Dùng cặp 030 thay cờ, tổng độ dài URL, tỷ lệ chữ số và entropy URL. Giữ n-gram. Lần lượt đưa điểm mới của hai SVM, cây hoặc cả hai vào cùng lớp hiệu chuẩn AVG. Hàng cuối chỉ lật cờ để đo độ nhạy trực tiếp, tạo tổ hợp feature có thể không nhất quán.

| Điểm đưa vào AVG | HTTPS → HTTP cứu FN | FP mới | HTTP → HTTPS bỏ FP | FN mới |
|---|---:|---:|---:|---:|
| Chỉ SVM | 1.250 | 5.937 | 108 | 449 |
| Chỉ ExtraTrees | 555 | 1.041 | 73 | 110 |
| Cả hai | 1.384 | 10.895 | 169 | 2.008 |
| Chỉ lật cờ trên cả hai | 1.387 | 11.094 | 171 | 2.060 |

Bảng ghi số chuyển trạng thái, riêng cây còn làm mất 4 TP HTTPS ngoài gốc. Đổi đầy đủ vẫn còn 156 FN và 20 FP ban đầu. Trong 1.384 FN và 169 FP đổi đúng, lần lượt 133 và 48 cần thay đồng thời hai điểm. Không cộng kết quả từng thành phần. Chỉ thay SVM sửa nhiều FN hơn chỉ thay cây ở 5/5 fold và nhiều FP hơn ở 4/5 fold. Số quyết định đổi khi chỉ lật cờ gần với đổi đầy đủ, chưa chứng minh chúng trùng từng mẫu.

Đây là phép thử độ nhạy trên dữ liệu phát triển. Đổi giao thức hàng loạt gây thêm nhiều lỗi. [Lượt 030](kaggle-030.md) cũng ghi nhận giảm recall khi học lại sau khi che giao thức toàn bộ. Đề xuất 034 kiểm soát riêng tín hiệu này ở SVM, giữ cây và đối chứng x3.

## Tái lập công việc

Mã 34fe97c, script tải lại từ Kaggle khớp SHA. CPU riêng tư, tắt Internet, thời gian script 277,32 giây, RAM đỉnh 3.602 MiB. Chạy từ gốc repo với thư mục JOB mới bằng `uv run --locked --group ml python -m phisingml.training.stage_033 JOB` rồi `uvx kaggle kernels push -p JOB -t 1800`. Sau khi tải output về thư mục báo cáo và đổi tên log thành kaggle-log.json, chạy `uv run --locked --group ml python -m phisingml.training.summary_033` để gộp CSV. Chỉ cộng nhóm held tách rời, báo khoảng fit vì các fold có phần fit giao nhau.
