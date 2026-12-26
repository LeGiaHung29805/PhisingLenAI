# 077 · Trang gốc hợp lệ và độ nhạy với HTTPS

26/12/2026 · Phase 5 · experiment/ml-root-https-077 → develop · [Đăng ký trước khi chạy](../docs/specs/training/003-b1-b3-lock/plan.md#sc-077) tại e61f467.

## Thiết kế

- B1 quốc tế nghiên cứu dùng 77.243 hàng học PhreshPhish tách nhóm khỏi pilot, trong đó có 10.253 trang gốc hợp lệ. Revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split pilot `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Kiểm SHA pool và [100 phần chia](kaggle-073/splits.csv). Không thay artifact B1 022 và B3 016. B1 Việt Nam chưa có đánh giá mới.
- BASE giữ trọng số x3 cho phishing ngoài gốc. ROOT thêm x2 cho trang hợp lệ có path / kể cả query, chuẩn hóa trọng số trung bình 1. MASK đặt cờ HTTPS bằng 0 khi học và dự đoán cho cả LinearSVC và ExtraTrees. BOTH áp dụng cả hai. Không đổi URL 020, n-gram hay HTML. Thử đảo cờ chỉ tác động đầu vào B1.
- Mỗi cấu hình học một B1 trên pool riêng biệt với pilot. Giữ nguyên B3 pilot theo từng fold từ job tái tạo train cũ. Fit logistic interaction trên phần cal, giữ ngưỡng 047 của B1 và W50 theo seed/fold. W50 lấy trung bình hai xác suất khi có HTML, dùng B1 khi thiếu. Không dùng tune hoặc held để điều chỉnh. Không gắn CompPhish, job chấm độc lập hay nguồn UCI.
- Báo trung bình của 5 seed. Mỗi seed ghép 5 fold held, mỗi mẫu được tính một lần. 10.787 trang đủ HTML gồm 4.270 phishing và 6.517 hợp lệ. Điểm toàn pilot thêm 102 trang thiếu HTML. Số đếm thập phân là trung bình. Đây là chẩn đoán phát triển trên cùng pilot, không chứng minh chuyển nguồn hay đạt G2.

## Bằng chứng

[Job v1](https://www.kaggle.com/code/thomastedison/phisinglenai-root-https-077/versions/1) dừng khi so khớp tuyệt đối hai lần tính điểm MASK. Không dùng kết quả v1. [Job v2](https://www.kaggle.com/code/thomastedison/phisinglenai-root-https-077/versions/2) chạy lại từ đầu, kiểm đầu vào MASK giống hệt và sai số tuyệt đối điểm tối đa 1e-14. Thiết kế giữ nguyên.

[Log](kaggle-077/kaggle-log.json) · [Siêu tham số](kaggle-077/config077.json) · [Lịch sử và SHA trọng số](kaggle-077/history.csv) · [Hiệu chuẩn](kaggle-077/calibration.csv) · [Ngưỡng và từng fold](kaggle-077/folds.csv) · [Từng lát cắt](kaggle-077/metrics.csv) · [Tổng hợp cục bộ từ CSV Kaggle](kaggle-077/summary.csv) · [SHA](kaggle-077/sha256.json).

Dựng mã bằng module phisingml.training.stage_077 và tổng hợp bằng phisingml.training.report_077. Bốn tệp joblib trong đầu ra Kaggle riêng tư lưu nhãn cấu hình, B1, các calibrator và ngưỡng. Khi tái lập cần áp dụng features77 theo cấu hình trước margins. W50 cần thêm B3 đúng seed và fold theo SHA trong config077.json.

## Kết quả

Kaggle 155196884 v2 COMPLETE, CPU 147,39 giây trong hàm chính. LinearSVC C=4 lần lượt 338, 314, 304, 250 vòng cho BASE, ROOT, MASK, BOTH. ExtraTrees 400 cây mỗi cấu hình. Không có epoch. 100 lần hiệu chuẩn B1. MASK và BOTH có sai khác điểm tối đa 3,33 × 10⁻¹⁶ sau đảo cờ, không đổi quyết định. Tất cả ngưỡng và số đếm đối chứng khớp 076.

| Tuyến | Cấu hình | Recall % | FPR % | FPR gốc % | Recall HTTPS ngoài gốc % | Đổi quyết định khi đảo cờ B1 % |
|---|---|---:|---:|---:|---:|---:|
| B1 | BASE | 80,52 | 1,33 | 4,61 | 70,24 | 22,29 |
| B1 | ROOT | 80,28 | 1,26 | 3,81 | 71,17 | 22,60 |
| B1 | MASK | 78,08 | 1,51 | 6,51 | 70,51 | 0 |
| B1 | BOTH | 78,05 | 1,49 | 5,44 | 72,46 | 0 |
| W50 | BASE | 84,96 | 1,47 | 5,84 | 70,98 | 6,24 |
| W50 | ROOT | 84,92 | 1,43 | 5,26 | 71,64 | 6,37 |
| W50 | MASK | 84,31 | 1,47 | 6,43 | 71,38 | 0 |
| W50 | BOTH | 84,42 | 1,41 | 5,62 | 72,18 | 0 |

### Báo nhầm W50 theo nhóm

| Trang hợp lệ | n | BASE | ROOT | MASK | BOTH |
|---|---:|---:|---:|---:|---:|
| HTTP gốc | 26 | 18,2 | 16,8 | 7,4 | 6,8 |
| HTTP ngoài gốc | 56 | 9,2 | 9,8 | 1,2 | 1,8 |
| HTTPS gốc | 967 | 39,8 | 35,4 | 56,4 | 49,0 |
| HTTPS ngoài gốc | 5468 | 28,8 | 31,4 | 31,0 | 34,6 |

- ROOT giảm FP ở 3/5 seed, hòa 2. Trung bình sửa 8 FP, tạo 5,4 FP. Phát hiện thêm 16,8 nhưng mất 18,6 phishing. Riêng HTTPS gốc giảm 4,4 FP và mất 12,8 TP. FPR HTTPS gốc giảm từ 4,12% xuống 3,66%, Recall cùng nhóm giảm từ 89,64% xuống 88,89%.
- BOTH giảm 18,8 FP trên HTTP nhưng thêm 15 FP trên HTTPS. Giảm 49,6 TP trên HTTP, tăng 26,4 TP trên HTTPS. FPR HTTPS gốc tăng lên 5,07%. Chỉ có 82 âm HTTP. Không suy rộng lợi ích tổng thể sang nguồn khác. MASK loại ảnh hưởng trực tiếp của cờ B1 nhưng không loại các tín hiệu liên quan còn lại hay thay đổi B3.
- Trên seed 247, W50 BASE có 124 FP, ROOT 117, MASK 139 và BOTH 129 trên 6.517 âm. MASK vượt 2%. Với ROOT, Recall trước và từ 01/06/2025 lần lượt 89,09% và 76,03%. FPR tiếng Anh 1,37%, ngôn ngữ khác 1,58%. Toàn pilot có dự phòng, W50 ROOT đạt 84,91% Recall và 1,43% FPR.

### Quyết định

Không phương án nào thỏa đồng thời điều kiện đăng ký vì Recall chung đều giảm. ROOT gần nhất, chênh lệch nhỏ chưa chứng minh ổn định. Giữ đối chứng và test đóng. Không chọn mô hình từ pilot. Hướng nghiên cứu nếu tiếp tục là giảm một phần ảnh hưởng cờ thay vì ẩn hoàn toàn, đánh giá riêng TP bị mất ở HTTP và HTTPS gốc, giữ nguyên ngưỡng. Cần nguồn xác nhận mới. Không merge develop.
