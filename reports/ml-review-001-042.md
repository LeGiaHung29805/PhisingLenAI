# 001–042 · Chọn mốc đối chiếu B1 cho lượt 043

**Giữ 022 làm baseline.** Dùng AVG FULL x3 làm đối chứng chính để phân tích lỗi chung. Chưa có bằng chứng một cấu hình thắng ở mọi nguồn. Chỉ so trực tiếp trong cùng tập và cùng quy tắc đánh giá. Các tỷ lệ theo thứ tự Recall / FPR.

## Bằng chứng cho từng quyết định

| Câu hỏi | Kết quả | Cách dùng |
|---|---|---|
| B1 nào đã vượt 80% / dưới 2% trên xác nhận quốc tế tách nhóm? | [011](kaggle-011.md) LinearSVC + ExtraTrees, 1.614 TP, 78 FP trên 8.000 mẫu, 86,45% / 1,27%. | Số liệu lịch sử của 011. Không gán cho 022, AVG hay Việt Nam, không mở lại nhãn. |
| B1 đầy đủ nào bắt nhiều nhất trên validation trong cặp đã khóa? | [027 AVG](kaggle-027.md) 810/910 và 61/3.090, 89,01% / 1,97%. [022](kaggle-022.md) 802 và 60, 88,13% / 1,94%. | Tập đã chọn cấu hình. AVG còn thiếu 9 TP để đạt 90%, không còn dư địa tăng FP. |
| Pilot và chuyển nguồn có ủng hộ thay baseline? | Pilot B1 022 có 498 TP, 15 FP đối với AVG 496 TP, 16 FP. PhiUSIIL 022 đạt 81,22% / 1,79%, AVG 81,53% / 1,95%. | Pilot nghiêng về 022. PhiUSIIL chỉ chẩn đoán, RMIT thiếu âm. |
| B3 có cần thay ở lượt này? | [016](kaggle-016.md) CatBoost F07 trên 1.543 hàng pilot đủ HTML đạt 82,00% / 1,29%. Tuyến 016 trên 1.554 hàng đạt 82,06% / 1,28%. | Đóng băng B3. Không cộng kết quả hai mô hình trên tập khác nhau. |
| PhishVN có bằng chứng riêng nào? | [040](kaggle-040.md) chỉ hostname train riêng VN 79,235% / 2,233% ngoài fold. [042](kaggle-042.md) ghép nguồn, cân bằng cả hai bước 54,397% / 2,137%. | Chưa đạt. Không dùng số hostname để đánh giá B1 đủ URL. |

## Ngoài fold B1 đầy đủ trên train 011

Cùng 22.707 phishing và 67.120 hợp pháp, ngân sách chính dưới 2% trên phần chọn ngưỡng. Dữ liệu gốc ở [031](kaggle-031/pooled.csv), [032](kaggle-032/pooled.csv), [034](kaggle-034/pooled.csv). Phân biệt 50/50 trung bình margin SVM của AVG với 50/50 trọng số nguồn ở 041–042.

| Cấu hình | TP | FP | Recall | FPR |
|---|---:|---:|---:|---:|
| 022 FULL x3 | 19.483 | 1.272 | 85,802% | 1,895% |
| AVG FULL x3 | 19.499 | 1.240 | 85,872% | 1,847% |
| AVG trọng số đều | 19.504 | 1.260 | 85,894% | 1,877% |
| AVG che HTTPS ở SVM | 19.503 | 1.328 | 85,890% | 1,979% |
| AVG bỏ độ sâu | 19.442 | 1.235 | 85,621% | 1,840% |

Trong bảng, trọng số đều dẫn Recall nhưng thêm 20 FP để tăng 5 TP so với AVG FULL x3 và mất TP ngoài gốc. Bỏ độ sâu tiết kiệm 5 FP nhưng mất 57 TP. AVG FULL x3 giữ đủ biến, có ít FP nhất trong ba phương án AVG dùng đủ 28 biến ở ít nhất một mô hình nền trong bảng. [028](kaggle-028.md) cho chênh Recall AVG FULL trừ 022 là +0,070 điểm phần trăm, khoảng 95% theo nhóm [−0,123, +0,268]. Chưa có cơ sở thay 022. Mức phụ 1,8% của AVG FULL cho 19.382 TP và 1.151 FP, đánh đổi khác mức chính.

## Nhật ký quyết định theo mốc

- **001–004** [Bảng từng lượt](ml-review-001-014.md) ghi benchmark 28 số, ablation HTML, chuyển nguồn VN và logistic n-gram. XGBoost dẫn bài URL số ban đầu, CatBoost F07 giữ 62 biến cho B3. Toàn tuyến cũ 004 chỉ dùng B1 ở 61 ca.
- **005–010** [Cùng bảng](ml-review-001-014.md) so XGBoost, SVM và tổ hợp. 008 vượt mục tiêu trên validation nhưng ngưỡng khóa sang 010 cho 83,00% / 2,97%.
- **011–014** [011](kaggle-011.md) tăng quy mô. 012 cho thấy rủi ro đoán giao thức VN. 013–014 tách sàng lọc và kiểm ngưỡng, không đủ cơ sở đổi kiến trúc.
- **015–019** [015](https://github.com/LeGiaHung29805/PhisingLenAI/blob/c4012fc136cff43d5164f76ed411b6f43ff1d5f8/reports/kaggle-015.md) chọn C=4. [016](kaggle-016.md) khóa hiệu chuẩn. [017](kaggle-017.md) kiểm nguồn ngoài, [018](kaggle-018.md) tăng báo nhầm. [019](kaggle-019.md) xác định nhạy với dấu gạch chéo cuối.
- **020–024** [020](kaggle-020.md) chuẩn hóa URL gốc, [021](kaggle-021.md) tăng trọng số, [022](kaggle-022.md) ghép điểm bằng logistic có tương tác. [023](kaggle-023.md) và [024](kaggle-024.md) thiếu lợi ích nhất quán trên nguồn khác.
- **025–029** [025](kaggle-025.md) tách thử n-gram, [026](kaggle-026.md) tách host/path, [027](kaggle-027.md) trung bình hai margin rồi ghép điểm cây. [028](kaggle-028.md) kiểm ngoài fold cả hiệu chuẩn, [029](kaggle-029.md) đếm FN chung.
- **030–036** [030](kaggle-030.md) thử giao thức, [031](kaggle-031.md) kiểm độ dài và độ sâu, [032](kaggle-032.md) thử x3, [033](kaggle-033.md) phân tích HTTPS ngoài gốc, [034](kaggle-034.md) che HTTPS riêng SVM. [035](kaggle-035.md) đếm độ phủ, [036](kaggle-036.md) kiểm lệch giữa hai đợt cùng nguồn. Độ phủ không chứng minh phân bố đại diện.
- **037–042** [037](kaggle-037.md) rà nguồn bổ sung, [038](kaggle-038.md) đối chiếu schema và [039](kaggle-039.md) tách nhóm trùng. [040](kaggle-040.md) so nguồn, [041](kaggle-041.md) cân bằng fit, [042](kaggle-042.md) cân bằng logistic. Chưa có khóa đối chiếu toàn bộ nội dung xuyên nguồn.

[Lượt 043](kaggle-043.md) dùng lại quy trình 032 FULL, giữ nhóm, trọng số và ngưỡng học riêng từng fold. Không chọn tham số từ chẩn đoán này.
