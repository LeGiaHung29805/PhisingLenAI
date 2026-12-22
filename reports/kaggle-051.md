# 051–052 · Phishing bị cả hai thành phần bỏ sót và kiểm toán cột

[Kaggle 154122760 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-missed-audit-051/versions/1) COMPLETE, CPU 100.3 giây, xem [thời gian thực](kaggle-051/hyperparameters.json), không có số liệu phí. [Log](kaggle-051/kaggle-log.json) · [SHA](kaggle-051/sha256.json) · [Lịch sử](kaggle-051/history.csv) · [Ngưỡng gốc](kaggle-051/folds.csv) · [B3 riêng](kaggle-051/b3.csv) · [Phân nhóm](kaggle-051/splits.csv).

**327 hàng phishing thuộc 206 nhóm bị cả B1 và B3 bỏ sót cả năm lần chia.** Mỗi seed có 4.270 phishing đủ HTML và 27 thiếu HTML. Dùng ngưỡng riêng từng thành phần trên khối chọn ngưỡng với ngân sách dưới 1,5%. Trung bình 505,4 FN chung mỗi seed. Trong 678 FN của 25/75, 477 cũng là FN chung (70,4%) và 6 thiếu HTML. 50/50 có 462,2 FN chung trong 694,8 FN. Các lần chia lặp cùng dữ liệu.

[Đếm theo seed](kaggle-051/misses.csv) · [Lỗi lặp](kaggle-051/cohorts.csv) · [Đặc trưng và SHAP](kaggle-051/profiles.csv)

Cả 206 nhóm có đối chứng theo quy mô nhóm và đủ HTML. Đối chứng là nhóm không bỏ sót phishing đủ HTML ở cả hai thành phần. Điểm B1/B3 trung bình nhóm lỗi 0,333/0,281, đối chứng 0,984/0,984. So với đối chứng, chênh lệch đóng góp SHAP vào điểm thô B3 âm mạnh nhất ở HTTPS (−0,787), độ dài path (−0,751), tỷ lệ liên kết ngoài (−0,658), dung lượng HTML (−0,527). Cả ba biến đầu có chiều chênh lệch ngược với FP 050. Đó là chênh lệch trung bình sau chọn lỗi, chưa xác nhận nhân quả.

| Đặc điểm | Phishing bị bỏ sót | Phishing đối chứng |
|---|---:|---:|
| HTTPS | 99,51% | 62,80% |
| Độ dài path | 24,79 | 5,77 |
| HTML (byte) | 221.140 | 87.002 |
| Có ô mật khẩu | 34,95% | 11,44% |
| Có form sang miền khác | 9,71% | 5,34% |
| Có từ thúc giục | 16,55% | 8,75% |

[Kiểm toán 62 cột](kaggle-051/audit.csv) trên 10.787 hàng đủ HTML không thấy giá trị vô hạn hay NaN. Hai cờ rút gọn URL và hosting miễn phí đều bằng 0, nhưng fixture dương hoạt động. Hai cặp có |Spearman| ≥0,95 là khoảng cách tên hiệu với độ dài hostname, độ hoàn thiện DOM với thiếu tiêu đề. Cờ khớp thương hiệu ở title chỉ có 7 hàng. Bộ trích xuất dựa vào từ điển nhỏ, không xác nhận chủ sở hữu miền. Tỷ lệ liên kết ngoài bằng 0 gộp trang không có liên kết và chỉ có liên kết nội bộ. Các số đếm toàn trang không liên kết từng input với đích gửi. [Kiểm tra bổ sung](audit-052.json) tái hiện chính xác 266 hàng từ một tệp train. Chưa xác minh lại toàn bộ HTML gốc.

Đăng ký e6472ea, mã 36fc2dd, đóng gói bằng stage_051. Ngưỡng và số đếm 25 fold khớp 050. Giữ nguyên 022, 020, B3 016 và 047. Chưa có đánh giá VN hay xác nhận độc lập. Test đóng.
