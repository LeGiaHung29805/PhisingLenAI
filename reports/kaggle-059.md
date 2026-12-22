# 059 · Độ phủ đặc trưng DOM theo bốn nhóm URL

**Đã trích xuất 21 biến trên 10.787/10.889 hàng train (99,06%).** Toàn bộ 10.787 hàng đủ HTML đều xử lý thành công. 102 hàng còn lại thiếu HTML theo quy tắc của pilot, giữ giá trị thiếu để B1 dự phòng. Ưu tiên kiểm chứng biến điều hướng trước vì chúng tách được các trường hợp mà tỷ lệ liên kết ngoài cũ gộp chung. Chưa đo tác động lên Recall hoặc FPR.

[Kaggle 154138895 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-dom-coverage-059/versions/1) · [Dataset riêng](https://www.kaggle.com/datasets/thomastedison/phisinglenai-dom-059) · [Log](kaggle-059/kaggle-log.json) · [Cấu hình](kaggle-059/run.json) · [SHA-256](kaggle-059/sha256.json) · [Định nghĩa và tái lập](../phisingml/datasets/DOM_059.md)

## Độ phủ

| Nhóm | Train | Trích xuất | Thiếu | Độ phủ | Hợp pháp đủ HTML | Phishing đủ HTML |
|---|---:|---:|---:|---:|---:|---:|
| HTTP gốc | 752 | 748 | 4 | 99,47% | 26 | 722 |
| HTTP ngoài gốc | 335 | 335 | 0 | 100% | 56 | 279 |
| HTTPS gốc | 2.686 | 2.666 | 20 | 99,26% | 967 | 1.699 |
| HTTPS ngoài gốc | 7.116 | 7.038 | 78 | 98,90% | 5.468 | 1.570 |
| Tổng | 10.889 | 10.787 | 102 | 99,06% | 6.517 | 4.270 |

[Đếm theo nhóm và nhãn](kaggle-059/coverage.csv) · [Tần suất 21 biến](kaggle-059/features.csv) · [Cờ hằng và trùng](kaggle-059/quality.csv) · [Đối chiếu cách đo cũ](kaggle-059/comparison.csv)

Trong CSV, cell 0, 1, 2, 3 lần lượt là HTTP ngoài gốc, HTTP gốc, HTTPS ngoài gốc, HTTPS gốc. Label 0 là hợp pháp, 1 là phishing, −1 chỉ tổng. Path gốc dài 1 sau chuẩn 020. Độ phủ lấy mẫu số là toàn bộ hàng train trong nhóm. Tần suất kích hoạt chỉ xét hàng đủ HTML.

![Tần suất các dấu hiệu theo nhãn và nhóm URL](kaggle-059/dom-coverage.png)

## Liên kết và điều hướng

Trong 3.462 trang có external_link_ratio cũ bằng 0, có 1.168 trang không có thẻ a, 409 trang có thẻ nhưng thiếu đích HTTP(S) hữu dụng, 1.884 trang chỉ có đích nội miền và 1 trang được bộ phân giải mới nhận diện có đích ngoài miền. Bộ mới xử lý base href và đích tương đối. Chưa xác minh riêng nguyên nhân của hàng lệch.

- HTTPS ngoài gốc có 587/1.570 trang phishing không có thẻ a (37,39%), so với 164/5.468 trang hợp pháp (3,00%). Cộng cả trường hợp có thẻ nhưng thiếu đích hữu dụng cho 766/1.570 (48,79%) so với 233/5.468 (4,26%).
- HTTPS gốc có 970/1.699 trang phishing chỉ có đích nội miền (57,09%), so với 70/967 trang hợp pháp (7,24%). Trong nhóm HTTPS ngoài gốc, cùng tín hiệu này chỉ chênh 10,32% và 9,56%.
- Dấu hiệu phụ thuộc mạnh vào cấu trúc URL. Không biến các tỷ lệ này thành luật phân loại. HTTP gốc chỉ có 26 hàng hợp pháp. Cần đo riêng lỗi tại các nhóm nhỏ.

## Biểu mẫu

Có 1.613 trang chứa form nhạy cảm và 321 trang có trường nhạy cảm không xác định được form sở hữu. Hai tập có thể giao nhau. Chỉ có 5 trang có cả mật khẩu và OTP ở hai ô cùng form. Không nên suy ra tính hữu ích từ mẫu nhỏ.

Cách 055 phát hiện 101 trang đồng thời có input nhạy cảm và form khác miền. Cách 059 phát hiện 38 trang có form nhạy cảm khai báo action khác miền (18 hợp pháp, 20 phishing). Hai cách cùng đánh dấu 37, chỉ cách cũ 64, chỉ cách mới 1. Khác biệt bao gồm cả thay đổi quy tắc nhận dạng ô nhập, cách phân giải đích và liên kết form. Không xem 64 trang là 64 báo nhầm của mô hình. Chưa có bằng chứng về hành vi gửi thật.

18/21 biến có biến thiên. Ba cờ ghi đè đích sang miền khác, đích không xác định và hạ từ HTTPS xuống HTTP đều bằng 0. Chỉ một trang có formaction trên nút của form nhạy cảm. Đề xuất 060 thử tách nhóm điều hướng và nhóm form, loại cờ hằng theo phần học, giữ nguyên B1 và so với B3 gốc. Đặc biệt đối chiếu nhóm FN 051 và FP 050 trong từng fold, không học theo định danh hoặc nguồn.

## Nguồn và kiểm chứng

[Job kiểm tra nguồn](https://www.kaggle.com/code/thomastedison/phisinglenai-dom-source-059/versions/1) gặp ConnectionError khi đọc Hugging Face. Theo phương án dự phòng đã đăng ký ở 160e6d0, tải theo từng phần sáu tệp train PhreshPhish đã khóa và xác minh đủ sáu SHA-256. Bộ trích xuất chạy ngoại tuyến trên máy cục bộ, chỉ chọn vị trí pilot train và kiểm URL, hash nội dung, kích thước HTML của hàng đủ điều kiện. Dọn tệp thô và từng phần tải về bằng cách chuyển vào Thùng rác. [Thông tin nguồn](kaggle-059/dom059.json) ghi thời gian chuẩn bị 485,81 giây gồm chờ tải, không bao gồm toàn bộ thời gian tải trước đó.

Mã 1aba442. Kaggle CPU riêng tư offline COMPLETE, thời gian kiểm toán 1,85 giây, log không ghi chi phí. Kaggle kiểm SHA của ma trận không nhãn, chữ ký thứ tự hàng, tách nhóm, nhãn train và quy mô bốn nhóm với 058. Mã tải ngược khớp SHA. Không huấn luyện, không thay 62 cột B3 đang khóa, baseline 022, chuẩn 020 hoặc ngưỡng 047. Không mở pilot validation, confirmation hoặc test. Không xét G2 hoặc hiệu năng Việt Nam.
