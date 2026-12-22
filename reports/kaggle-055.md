# 053–057 · Thử 9 tương tác trên B3

**Giữ mô hình đã khóa.** B+C ở 25/75 qua tiêu chí sàng lọc và ổn định đã đăng ký nhưng chỉ tăng 0,041 điểm phần trăm Recall trên bốn seed kiểm tra. Trong hai seed tăng TP và hai seed giảm TP. Không có bằng chứng tăng bền vững trên nguồn mới. Chưa đạt 90%.

[Kaggle 154126934 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-feature-study-055/versions/1) · [Log](kaggle-055/kaggle-log.json) · [Cấu hình](kaggle-055/hyperparameters.json) · [Lịch sử](kaggle-055/history.csv) · [SHA](kaggle-055/sha256.json) · [Hash nhóm](kaggle-055/splits.csv)

## 053–054 · Thiết kế và kiểm tra

Từ [051–052](kaggle-051.md), thử tương tác ở cấp trang giữa trường nhạy cảm và các dấu hiệu khác. Tất cả tính từ số đo có sẵn lúc suy luận, không dùng nhãn, hostname cụ thể, nhóm hay nguồn. Có ô mật khẩu hoặc trường OTP/PIN/thẻ được tính là có trường nhạy cảm. Các biến không xác định đích nhận thông tin thực sự.

| Nhóm | Ba biến đồng hiện | Số trang có từng biến trên 10.787 |
|---|---|---|
| A | Mật khẩu và OTP/PIN/thẻ, nhạy cảm và form khác miền, nhạy cảm và thúc giục | 71, 101, 248 |
| B | Nhạy cảm kèm xung đột thương hiệu, thiếu link liên hệ/chính sách, từ khóa URL | 310, 862, 228 |
| C | Nhạy cảm kèm chuyển hướng, tỷ lệ link ngoài bằng 0, có POST và không thấy action nội miền | 450, 664, 37 |

[Độ phủ theo lớp](kaggle-055/coverage.csv). Không cột mới nào hằng hoặc trùng chính xác với cột cũ hay cột mới khác. Nhóm C có một biến chỉ xuất hiện 37 lần. Các tương tác không bổ sung dữ liệu gốc mới. Giữ riêng việc xác minh chủ sở hữu miền, phân biệt thiếu điều hướng, action rỗng, tỷ lệ input nhạy cảm và quan hệ input trong cùng form. Chưa đủ HTML hay nguồn xác thực cho các biến đó.

[Đối chiếu HTML 052](audit-052.json) bằng verify_052 xác minh SHA và trích xuất lại đúng 266 hàng train của train-000. Trong 264 hàng đủ HTML có 37 trang thiếu a[href] và 44 trang có a[href] cùng đạt external_link_ratio = 0. Có anchor chưa đảm bảo có điều hướng hữu ích. Năm tệp còn lại gặp ngắt kết nối hoặc timeout, không sử dụng tệp tải dở. Phần kiểm tra này là mẫu thuận tiện, không đại diện toàn bộ pilot. Huấn luyện dùng đủ vector của pilot train.

## 055–056 · Sàng lọc trên seed 47

| Thử nghiệm 25/75 | Recall | FPR | Fold vi phạm 2% |
|---|---:|---:|---:|
| Gốc | 84,11% | 1,654% | 2/5 |
| A | 83,99% | 1,547% | 1/5 |
| B | 84,45% | 1,593% | 2/5 |
| C | 84,15% | 1,502% | 1/5 |
| A+B+C | 84,11% | 1,517% | 1/5 |
| B+C | 84,92% | 1,866% | 2/5 |

B và C tăng TP, giữ FPR gộp dưới 2% và không tăng số fold vi phạm. B+C tăng 35 TP và 14 FP. A+B+C là đối chứng định trước. Không dùng 4 seed sau để thay đổi lựa chọn.

## 057 · Độ ổn định trên seed 147, 247, 347, 447

| Biến | 25/75 Recall | FPR | Fold ≥2% | 50/50 Recall | FPR | Fold ≥2% |
|---|---:|---:|---:|---:|---:|---:|
| Gốc | 84,25% | 1,627% | 4/20 | 83,77% | 1,585% | 3/20 |
| A | 83,88% | 1,563% | 5/20 | 83,46% | 1,547% | 4/20 |
| B | 84,41% | 1,631% | 6/20 | 83,74% | 1,585% | 3/20 |
| C | 84,15% | 1,684% | 7/20 | 83,79% | 1,563% | 4/20 |
| A+B+C | 84,68% | 1,752% | 7/20 | 83,83% | 1,646% | 6/20 |
| B+C | 84,29% | 1,612% | 4/20 | 83,58% | 1,449% | 2/20 |

[Tổng hợp](kaggle-055/summary.csv) · [Chỉ số theo seed](kaggle-055/metrics.csv) · [Ngưỡng từng fold](kaggle-055/folds.csv) · [Theo HTTPS và path](kaggle-055/slices.csv)

- Tất cả phương án đạt 80% / dưới 2% khi gộp từng seed. B+C 25/75 tăng ròng 7 TP và giảm 4 FP trên bốn lượt chấm cùng dữ liệu. 50/50 giảm 36 FP và mất 34 TP.
- B+C 25/75 vẫn bỏ sót 1.981/6.340 lượt phishing HTTPS ngoài gốc, tăng 23 FN so với gốc. HTTP gốc có 75 FP trên 104 lượt âm (26 hàng âm lặp bốn lần). Đây là chênh lệch rất lớn dù FPR tổng thấp. Cần đối chứng theo giao thức và cấu trúc URL trước khi bổ sung thêm tương tác.
- Mỗi seed chia lại 10.889 hàng pilot train. Các seed không độc lập với nhau, đã được dùng trong chẩn đoán trước. Không suy ra hiệu năng VN hoặc nguồn chưa gặp. B1 đối chứng 5 seed vẫn đạt 74,68% / 1,465%. Giữ 022, 020 và B3 016, test và confirmation đóng. Không xét G2 bằng các kết quả này.

Kaggle CPU riêng tư offline COMPLETE, 226,98 giây, phí không có trong log. Đăng ký 2e81781, mã 1aadb1b. Dùng stage_055 để đóng gói. 25 lần học B1 dùng chung, 150 lần fit CatBoost 180 vòng trên 6 cấu hình. Kiểm hash, số đếm và ngưỡng gốc khớp 051. Tổng hợp summary.csv bằng trung bình Recall và FPR, cộng TP, FP, số fold vi phạm và số seed đạt, nhóm theo route và trial sau khi loại seed 47.
