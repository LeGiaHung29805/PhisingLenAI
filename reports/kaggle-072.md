# 072 · Vì sao W50 bỏ sót phishing HTTPS ngoài gốc?

**343 trang bị bỏ sót cả 5 lần, trong đó 337 trang vẫn bị bỏ sót cả 5 lần khi tăng từ 50.003 lên 70.831 mẫu HTML.** Tín hiệu nên kiểm tiếp là ngữ cảnh yêu cầu thông tin nhạy cảm, nhất là trên các trang có ít đường dẫn sử dụng được. Chưa có bằng chứng rằng thêm biến này sẽ tăng Recall.

[Kaggle 154495443 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-https-misses-072/versions/1) COMPLETE · CPU riêng tư offline, 86,99 giây trong script · spec ea56cc4 · mã 0c5cccb · [SHA](kaggle-072/sha256.json) · [log](kaggle-072/kaggle-log.json) · [tham số](kaggle-072/hyperparameters.json) · [loss](kaggle-072/fits.csv).

## Kiểm tra đối chứng

[071](kaggle-071.md) được tái lập trên PhreshPhish eca603e0ecd4f698f8d4d226c088659e72681239. SHA-256 [splits.csv](kaggle-072/splits.csv) 8413ffbaeedc9d43c6743c0120de8c9519b0e110122d31a7f7aacfa69213db77. Giữ B1 022, B3 CatBoost 180 vòng 62 biến, ngưỡng 047 và B3 riêng 051. [25 fold](kaggle-072/folds.csv) khớp từng ngưỡng và số đếm, [metrics](kaggle-072/metrics.csv) chỉ lệch Brier và ECE dưới 2 × 10⁻¹⁵. Chỉ phân tích held pilot train. Bộ nạp 070 kiểm đếm calibration và validation 011 như 071. Không dùng hai phần này để học, chọn ngưỡng hay chấm 072. Giữ nguồn xác nhận và test đóng.

| Tuyến | Recall | FPR |
|---|---:|---:|
| B1 quốc tế học 77.243 | 80,531% | 1,335% |
| B3 học 50.003 | 81,808% | 1,449% |
| W25 | 84,645% | 1,289% |
| W50 | 85,446% | 1,289% |
| W50 HTTPS ngoài gốc | 72,341% | 0,517% |
| W50 HTTPS gốc | 89,643% | 3,371% |

W50 vẫn có 4/25 fold FPR ≥ 2%. B1 Việt Nam chưa chấm lại. Đây là phân tích trên mốc đã chọn ở 071, chưa phải xác nhận độc lập.

## Đếm đúng đơn vị

Trong 1.585 phishing HTTPS có path_length > 1, [phân bố](kaggle-072/frequency.csv) theo số lần bị bỏ sót từ 0 đến 5 lần lượt là 1.060, 43, 45, 32, 62 và 343 trang. Tổng 525 trang từng bị bỏ sót, 182 trang thay đổi quyết định. 2.192 lượt lỗi chia 5 bằng 438,4 FN mỗi seed. 343 trang thuộc 144 nhóm chiếm 78,2% lượt lỗi. Mỗi trang xuất hiện ở cả 5 seed.

[Phân rã](kaggle-072/errors.csv) trung bình mỗi seed có 285,4 FN cả B1 lẫn B3 cùng sai, 93,8 chỉ B1 phát hiện, 55,4 chỉ B3 phát hiện và 3,8 dự phòng thiếu HTML. Trong nhóm 343, có 209 trang thuộc 90 nhóm mà cả hai mô hình cùng bỏ sót suốt 5 seed. Chỉ 13,8/340 trang đủ HTML mỗi seed cách ngưỡng W50 tối đa 0,05. Tăng quy mô giải cứu trung bình 11 trang nhưng mất 12,6 trang khác trên toàn nhóm HTTPS ngoài gốc.

## Tín hiệu nên kiểm tra tiếp

[Độ phủ](kaggle-072/support.csv) · [94 phép đo gồm 62 biến gốc](kaggle-072/signals.csv). Loại ba trang dự phòng. 338/340 FN liên tục có tầng so sánh chung với 400 TP liên tục và 5.460 trang hợp lệ sau khi loại nhóm chạm FN. Ghép theo độ dài và độ sâu path, sự hiện diện query và kích thước HTML. Bảng dùng trọng số theo nhóm trong mỗi nhánh trước khi chuẩn hóa về phân bố tầng của FN.

| Dấu hiệu | FN liên tục | TP liên tục | Hợp lệ |
|---|---:|---:|---:|
| Trường mật khẩu, OTP hoặc thẻ | 41,7% | 32,5% | 22,4% |
| Trường nhạy cảm và không có liên kết dùng được | 11,2% | 15,2% | 1,6% |
| Trường nhạy cảm không xác định được form sở hữu | 5,7% | 5,2% | 3,2% |
| Cờ bất đồng thương hiệu 068 | 8,5% | 10,6% | 5,0% |
| Không có cờ HTML mỏng, trường nhạy cảm hoặc bất đồng thương hiệu | 34,2% | 27,6% | 60,6% |

- 183/340 FN có trường nhạy cảm theo [059](../phisingml/datasets/DOM_059.md). Trong nhóm 209 lỗi chung, tỷ lệ theo nhóm là 43,8% so với 22,3% hợp lệ. B3 đã đếm mật khẩu và OTP. Điều còn thiếu cần kiểm là **trang yêu cầu gì, với lý do gì, người dùng được dẫn đi đâu**. Tín hiệu kết hợp thiếu liên kết chỉ phủ 22/340 FN thô. Tỷ lệ 1,6% trên đối chứng không phải FPR của mô hình mới.
- Cờ trường nhạy cảm không rõ form giảm từ 19,2% xuống 5,7% khi chuyển từ ghép theo hàng sang theo nhóm. Có nguy cơ học mẫu giao diện. Cờ thương hiệu chỉ phủ 18/340 trang. Không dùng riêng các cờ này để chặn.
- 99/340 FN không có cờ HTML mỏng, yêu cầu nhạy cảm hay bất đồng thương hiệu. Cờ mỏng gồm dưới 4 KiB, dưới 20 thẻ, độ hoàn thiện dưới 1 hoặc tỷ lệ văn bản dưới 1%. Chưa có kết luận về nội dung thực, trang động hay chất lượng thu thập.
- Cả 340 FN đủ HTML và 5.461 trang hợp lệ đối chứng đều không có query theo biến URL, trong khi 26% TP đối chứng thô có query. Đây là nguy cơ sai lệch dữ liệu, không dùng thiếu query làm luật. Không suy nhân quả từ so sánh sau chọn mẫu.

## Quyết định

Giữ đối chứng. 073 ưu tiên đo giá trị tăng thêm của văn bản gần biểu mẫu, nhãn nút, mục đích trang và quan hệ với điều hướng. Đối chứng với đăng nhập hợp lệ, kiểm nhóm không có trường nhạy cảm, không query, ngôn ngữ và mẫu giao diện. Không fit trên danh sách FN. Chưa mở 004 hoặc Phase 6.
