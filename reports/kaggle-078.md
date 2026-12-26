# 078 · Giảm một phần ảnh hưởng của HTTPS

26/12/2026 · Phase 5 · experiment/ml-partial-https-078 → develop · [Đăng ký df7c31b](../docs/specs/training/003-b1-b3-lock/plan.md#sc-078) · [Kaggle 155207181 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-partial-https-078/versions/1).

## Thiết kế và phạm vi

- PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, pilot split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Đối chiếu SHA pool và [100 phần chia](kaggle-073/splits.csv). Giữ chuẩn hóa 020, artifact 022 và 016. B1 dưới đây là B1 nghiên cứu của pilot quốc tế. Không đo lại B1 Việt Nam.
- Mỗi cấu hình huấn luyện một B1 trên 77.243 hàng cách ly nhóm khỏi pilot, gồm 10.253 trang gốc hợp lệ. Giữ trọng số ROOT x2 cho hợp lệ gốc và x3 cho phishing ngoài gốc, chuẩn hóa trung bình 1. Không thay nhãn. Chỉ đảo cờ số 21 của ma trận học B1, trước khi chuẩn hóa. ROOT giữ nguyên. P05 và P15 lấy 3.862 và 11.586 hàng đầu trong cùng một hoán vị ngẫu nhiên seed 78. Một lần lấy mẫu nhiễu cho mỗi mức nên chưa đánh giá biến thiên do chọn hàng.
- Cờ thật được dùng khi hiệu chuẩn và chấm. Logistic interaction học trên cal theo từng fold. B3 pilot giữ nguyên theo fold từ job tái tạo trên train cũ. W50 trung bình hai xác suất khi đủ HTML, dự phòng B1 khi thiếu. Ngưỡng 047 theo seed và fold. Không sử dụng tune hoặc held để chỉnh ngưỡng. Không gắn CompPhish hay đầu ra job chấm độc lập, không mở xác nhận hoặc test.
- Mỗi seed ghép 5 fold held, mỗi hàng được chấm một lần. Lấy trung bình 5 seed. Báo chính trên 10.787 trang đủ HTML gồm 4.270 phishing và 6.517 hợp lệ. Toàn pilot thêm 102 hàng thiếu HTML. Độ nhạy là tỷ lệ đổi quyết định và trung bình trị tuyệt đối chênh lệch xác suất khi chỉ đảo cờ B1 trên held. Đây là phép đo ảnh hưởng trực tiếp của cờ. Tín hiệu liên quan vẫn có thể hiện diện ở các biến khác và B3.

## Bằng chứng

[Log](kaggle-078/kaggle-log.json) · [Cấu hình](kaggle-078/config078.json) · [Lịch sử và SHA mô hình](kaggle-078/history.csv) · [Hiệu chuẩn](kaggle-078/calibration.csv) · [Ngưỡng từng fold](kaggle-078/folds.csv) · [Các nhóm](kaggle-078/metrics.csv) · [Tổng hợp cục bộ từ CSV Kaggle](kaggle-078/summary.csv) · [SHA](kaggle-078/sha256.json).

Dựng script bằng module phisingml.training.stage_078, tổng hợp bằng phisingml.training.report_078. Ba tệp joblib riêng tư trên Kaggle chứa tên cấu hình, mô hình B1, calibrator và ngưỡng. W50 cần B3 đúng seed và fold theo SHA đã ghi. Khi dự đoán luôn dùng cờ HTTPS thật.

## Kết quả

Kaggle v1 COMPLETE trên CPU, 119,73 giây trong hàm chính. LinearSVC C=4 hội tụ sau 314, 247, 283 vòng lần lượt cho ROOT, P05, P15. ExtraTrees 400 cây mỗi cấu hình. Không có epoch. 75 lần hiệu chuẩn. ROOT khớp số đếm và ngưỡng lượt 077 trên 25 fold.

| Tuyến | Mức | Recall % | FPR % | FPR HTTPS gốc % | Recall HTTPS ngoài gốc % | Đổi quyết định % | Chênh xác suất tuyệt đối TB (điểm %) |
|---|---|---:|---:|---:|---:|---:|---:|
| B1 | ROOT | 80,28 | 1,26 | 2,83 | 71,17 | 22,60 | 28,08 |
| B1 | P05 | 80,37 | 1,26 | 3,39 | 72,31 | 10,10 | 11,94 |
| B1 | P15 | 79,63 | 1,32 | 4,07 | 72,20 | 5,09 | 5,85 |
| W50 | ROOT | 84,92 | 1,43 | 3,66 | 71,64 | 6,37 | 14,04 |
| W50 | P05 | 84,98 | 1,35 | 4,22 | 71,94 | 3,79 | 5,97 |
| W50 | P15 | 84,92 | 1,35 | 4,49 | 72,09 | 2,22 | 2,93 |

### Lỗi W50 theo nhóm

| Nhóm | Số hợp lệ | FP ROOT | FP P05 | FP P15 | Δ TP P05 | Δ TP P15 |
|---|---:|---:|---:|---:|---:|---:|
| HTTP gốc | 26 | 16,8 | 10,4 | 8,6 | −3,2 | −7,8 |
| HTTP ngoài gốc | 56 | 9,8 | 5,0 | 3,8 | −7,0 | −12,2 |
| HTTPS gốc | 967 | 35,4 | 40,8 | 43,4 | +8,4 | +13,2 |
| HTTPS ngoài gốc | 5468 | 31,4 | 31,8 | 32,0 | +4,6 | +7,0 |

- Số đếm trung bình trên 5 seed. P05 sửa 14,2 FP, thêm 8,8 FP, phát hiện thêm 25,4 và mất 22,6 phishing so với ROOT. P15 sửa 18,2 FP, thêm 12,6 FP, phát hiện thêm 35,2 và mất 35 phishing. Cả hai giảm FP ở 4/5 seed, riêng seed 247 tăng từ 117 lên 124 và 125.
- P05 giảm 11,2 FP trên 82 trang HTTP hợp lệ nhưng tăng 5,8 FP trên 6.435 trang HTTPS hợp lệ. Lợi ích chung nhạy với cơ cấu nguồn. B1 P05 tăng nhẹ FP từ 82 lên 82,2 dù FPR làm tròn giống nhau. B1 P15 xuống dưới 80% Recall.
- W50 P05 có Recall 89,15% trước và 76,12% từ 01/06/2025. FPR tiếng Anh 1,29%, ngôn ngữ khác đã biết 1,52%. Trên toàn pilot có dự phòng, W50 P05 đạt Recall 84,97% và FPR 1,35%.

### Quyết định

Cả P05 và P15 giảm độ nhạy trực tiếp nhưng đều tăng FPR HTTPS gốc, vi phạm điều kiện đã đăng ký. Giữ ROOT làm đối chứng, không thay baseline. Đây là kết quả phát triển, chưa xác nhận khả năng chuyển nguồn hoặc đạt G2. Tiếp tục 079 để đo đóng góp từng nhóm feature trên các lát cắt nêu trên. Không mở test.
