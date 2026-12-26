# 075B · Đánh giá ngoài nguồn trên CompPhish v5

Ngày 26/12/2026 · experiment/ml-compphish-075b → develop · [SC-075B](../docs/specs/training/003-b1-b3-lock/plan.md#sc-075b). Đăng ký 6770504, khóa trước chấm 4fa8115. Không đạt G2. Giữ 022, 016, quy tắc 047 và test đóng.

## Kết quả trên cùng 4.110 trang đủ HTML

714 phishing, 3.396 hợp lệ, 3.761 nhóm. Khoảng 95% bằng bootstrap 2.000 lần theo nhóm liên thông, seed 750, cố định mô hình. Với hai tuyến W50, lấy trung bình chỉ số của 25 cặp seed/fold trên cùng các trang. Số đếm thập phân là trung bình. Khoảng phản ánh biến thiên mẫu theo nhóm, không bao gồm bất định do thay tập train hoặc thay nguồn.

| Tuyến | TP / FP / TN / FN | Recall % [95%] | FPR % [95%] | Precision % | F1 % | Macro-F1 % | ROC-AUC |
|---|---|---|---|---:|---:|---:|---:|
| B1 022 | 513 / 750 / 2646 / 201 | 71,85 [64,39–78,43] | 22,08 [20,65–23,57] | 40,62 | 51,90 | 68,33 | 0,8240 |
| B3 016 | 463 / 561 / 2835 / 251 | 64,85 [57,32–71,98] | 16,52 [15,17–18,00] | 45,21 | 53,28 | 70,38 | 0,8277 |
| W50 | 532,92 / 546,20 / 2849,80 / 181,08 | 74,64 [67,08–80,83] | 16,08 [14,91–17,28] | 50,57 | 59,68 | 74,14 | 0,8565 |
| W50 + 073 | 532,60 / 588,76 / 2807,24 / 181,40 | 74,59 [66,98–80,98] | 17,34 [16,18–18,53] | 48,64 | 58,32 | 73,08 | 0,8506 |

073 tăng trung bình 42,56 FP và giảm 0,32 TP so với W50. FP tăng ở 23/25 cặp. FPR W50 dao động 8,86–27,03%. Với 3.396 trang hợp lệ, tối đa 67 FP mới đạt dưới 2%. Chưa thể quy nguyên nhân riêng cho ngưỡng, nguồn nhãn hay quy trình thu thập.

Trên 4.117 URL, thêm 7 trang hợp lệ thiếu HTML dùng B1 dự phòng tương ứng. Recall không đổi, FPR lần lượt 22,04%, 16,49%, 16,05%, 17,30%. [Bảng tổng hợp và AP](kaggle-075b/summary075.csv) · [Từng ngưỡng và ma trận](kaggle-075b/decisions075.csv).

## Phạm vi độc lập

[Richa Goenka, CompPhish v5](https://data.mendeley.com/datasets/fmbs4kp9wz/5), DOI 10.17632/fmbs4kp9wz.5, CC BY 4.0. Chỉ dùng nội bộ phần đã lọc và biến đổi thành đặc trưng. Mô tả có nhắc v4 nên khóa manifest v5 và [SHA tệp](kaggle-075b/comp075.json). Thu 09/2024–08/2025, phishing từ PhishTank/OpenPhish và hợp lệ từ DataForSEO Top-1000. URL có giao thức nhưng nguồn có thể thử giao thức từ miền. Không bảo đảm scheme ban đầu hay đại diện lưu lượng Việt Nam.

- Ghép đúng 15.358 ID với tệp HTML. Nhãn 1 có 7.204 trang, nhãn 0 có 8.154. Xử lý tĩnh, không mở URL, không chạy mã trong mẫu.
- Đối chiếu 498.255 hàng từ 56 shard train PhreshPhish theo miền, hash URL chuẩn, HTML và cụm văn bản. Khung DOM từ 20 thẻ chỉ so với 10.787 trang pilot train. So miền với PhishVN phần phát triển, fixture Việt Nam, RMIT và UCI. Không đối chiếu test đóng hay toàn bộ nguồn từng khảo sát.
- Loại trực tiếp 9.504 hàng do giao khóa, xung đột nhãn URL hoặc HTML, hay có ký tự thay thế U+FFFD. Lý do có giao nhau. Loại 1.510 hàng liên thông và 227 bản trùng URL hoặc nội dung theo thứ tự ID. Còn 3.768 nhóm, 3.868 miền. Trong 714 phishing có 598 HTTPS, trong 3.403 hợp lệ có 3.289 HTTPS.
- Chỉ còn 9,91% phishing và 41,73% hợp lệ ban đầu. Đây là phép đo chuyển nguồn trên phần còn lại sau lọc. Không suy rộng cho toàn bộ CompPhish. Nguồn đã chấm, không dùng để học, chỉnh ngưỡng hoặc chọn mô hình.

## Tái lập và kiểm toán

1. [Tái tạo Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-replay-075b/versions/1) chỉ gắn đầu vào cũ của 073. Tái tạo theo phê duyệt vì thiếu trọng số fold. SHA của splits, folds, content_folds và frequency khớp 073 trước khi lưu [trọng số đã khóa theo SHA](kaggle-075b/pins075.json). [Log replay](kaggle-075b/replay-log.json).
2. [Lọc ngoại tuyến](../phisingml/datasets/comp_075b.py) và [khóa DOM](../phisingml/datasets/pilot_075b.py). Chỉ chuyển ma trận số, nhãn, mã nhóm và manifest lên Kaggle riêng tư. Không gửi HTML hoặc URL thô.
3. [Inference Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-compphish-075b/versions/1) chạy CPU tắt Internet, 16,90 giây trong hàm chính. B1 và B3 đơn dùng ngưỡng 0,534132 và 0,809776. W50 dùng B1 tái tạo của 073 và B3 pilot 62 biến hoặc combined 83 biến, trung bình xác suất 50/50. Giữ cùng ngưỡng 047 từng fold từ 0,557869 đến 0,782193. Tính xong dự đoán mới đọc nhãn để chấm. [Cấu hình](kaggle-075b/config075.json) · [Log](kaggle-075b/kaggle-log.json) · [SHA mã tải lại và bằng chứng](kaggle-075b/sha256.json).
