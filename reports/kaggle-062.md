# 062 · Có cần nhớ số liên kết chính xác?

**Phân khoảng có lợi nhẹ khi kết hợp tỷ lệ tách thiếu, chưa đủ để đổi mô hình.** Trên W25, so với cặp đếm chính xác cũng tách thiếu, trung bình mỗi seed tăng 3 TP và giảm 1,4 FP. TP tăng ở ba seed, hòa một và giảm một. Với số đếm chưa từng có trên learn, tăng 1 TP và giảm 0,4 FP, nhưng trung bình chỉ có 48 phishing mỗi seed trong lát này. Chưa thể kết luận phân khoảng ngăn được học vẹt.

[Kaggle 154149627 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-link-bins-062/versions/1) COMPLETE · [Log](kaggle-062/kaggle-log.json) · [Cấu hình](kaggle-062/hyperparameters.json) · [Lịch sử](kaggle-062/history.csv) · [SHA-256](kaggle-062/sha256.json) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md)

## Hiệu năng ngoài fold

Recall / FPR trung bình qua năm lần chia cùng pilot train. B3 chấm 10.787 hàng đủ HTML. W25 và W50 dành 25% và 50% trọng số cho B1, chấm 10.889 hàng với B1 dự phòng khi thiếu HTML. Tune và held đếm số fold W25 có FPR ≥1,5% và ≥2% trong 25 fold. Cột 051 đếm số mẫu trong 327 hàng khó được W25 phát hiện từ ba lần.

| Cấu hình | B3 | W25 | W50 | Tune | Held | 051 |
|---|---|---|---|---|---|---|
| Gốc | 81,799% / 1,623% | 84,222% / 1,632% | 83,831% / 1,620% | 0 | 6 | 0 |
| Navigation đủ | 82,932% / 1,507% | 84,864% / 1,517% | 84,263% / 1,553% | 9 | 6 | 11 |
| Số đếm | 82,773% / 1,498% | 84,724% / 1,526% | 84,105% / 1,529% | 8 | 5 | 7 |
| Cờ có đích | 82,159% / 1,553% | 84,222% / 1,569% | 83,728% / 1,562% | 7 | 6 | 2 |
| Phân khoảng | 82,276% / 1,476% | 84,585% / 1,499% | 84,082% / 1,526% | 8 | 4 | 5 |
| Đếm + tỷ lệ | 82,857% / 1,550% | 84,729% / 1,559% | 84,170% / 1,556% | 10 | 6 | 7 |
| Đếm + tỷ lệ tách thiếu | 82,763% / 1,544% | 84,706% / 1,556% | 84,296% / 1,569% | 10 | 4 | 4 |
| Khoảng + tỷ lệ | 82,899% / 1,562% | 84,836% / 1,578% | 84,231% / 1,544% | 8 | 5 | 6 |
| Khoảng + tỷ lệ tách thiếu | 82,909% / 1,584% | 84,775% / 1,535% | 84,338% / 1,572% | 8 | 4 | 8 |

Phân khoảng theo 0, 1, 2–5, 6–20, 21–100, ≥101. Tỷ lệ nội miền gốc bằng 0 cả khi thiếu đích và khi chỉ có liên kết ngoài. Tách thiếu dùng −1 khi không có đích, vẫn giữ 0 khi có đích nhưng không có liên kết nội miền. Hàng thiếu HTML không điền giá trị.

[Metrics](kaggle-062/metrics.csv) · [Từng fold](kaggle-062/folds.csv) · [Tổng hợp](kaggle-062/summary.csv) · [Lỗi 051](kaggle-062/misses.csv) · [Số lần phát hiện](kaggle-062/repeated.csv). B1 gốc đạt 74,685% / 1,465%. B1 Việt Nam chưa được đánh giá trong lượt này.

## Kiểm tra phụ thuộc dữ liệu

Mỗi ô là thay đổi TP / FP trung bình mỗi seed trên W25 so với gốc. Số TP dương và FP âm là cải thiện. HTML nhỏ nếu dưới 4.096 byte hoặc dưới 20 thẻ. “Có đích, lớn” loại HTML nhỏ. “Chưa gặp” chỉ xét số đếm dương chưa thấy trên phần học cùng fold. Các lát có giao nhau. Cột thắng tính số seed tăng TP trên trang có đích và HTML không nhỏ.

| Cấu hình | Không đích | Có đích | Có đích, lớn | Chưa gặp | Thắng |
|---|---|---|---|---|---|
| Navigation đủ | +26,4 / +4,2 | +1,2 / -11,8 | +1,4 / -11,4 | -0,4 / +0,2 | 2 |
| Số đếm | +17,4 / +1,4 | +4,2 / -8,4 | +4,0 / -8,2 | -0,4 / +1,0 | 4 |
| Cờ có đích | +11,2 / +3,2 | -11,2 / -7,4 | -11,4 / -7,4 | +1,0 / +0,2 | 1 |
| Phân khoảng | +13,6 / +2,2 | +2,0 / -11,0 | +1,8 / -10,8 | +1,4 / 0 | 2 |
| Đếm + tỷ lệ | +23,2 / +3,4 | -1,4 / -8,2 | -1,4 / -8,0 | -0,8 / +1,0 | 2 |
| Đếm + tỷ lệ tách thiếu | +22,6 / +4,4 | -1,8 / -9,4 | -1,8 / -9,4 | -0,2 / +1,0 | 3 |
| Khoảng + tỷ lệ | +27,6 / +4,6 | -1,2 / -8,2 | -1,2 / -7,8 | +0,2 / +1,0 | 2 |
| Khoảng + tỷ lệ tách thiếu | +21,6 / +3,6 | +2,2 / -10,0 | +2,4 / -9,8 | +0,8 / +0,6 | 3 |

So với W25 gốc, cặp phân khoảng và tỷ lệ tách thiếu tăng ròng 23,8 TP, giảm 6,4 FP mỗi seed. Trong đó 21,6 TP tăng thêm (90,8%) thuộc trang không có đích, đi kèm tăng 3,6 FP. Riêng trang không có đích nhưng HTML không nhỏ đóng góp 20,8 TP. Dữ liệu cho thấy sự phụ thuộc vào nhóm thiếu đích. Kích thước HTML không xác định được việc trang có bị thu thập thiếu, dùng JavaScript hay vốn không có liên kết.

Trên trang có đích và HTML không nhỏ, chỉ số đếm riêng đạt tiêu chí ổn định so gốc, TP tăng 4/5 seed, trung bình +4 TP và −8,2 FP. Cặp phân khoảng tách thiếu tăng TP ở 3/5 seed. Tỷ lệ cao trên tổng thể chưa chứng minh tổng quát hóa. Không sử dụng các nhóm chẩn đoán để thay đổi quyết định từng hàng.

### Đối chiếu chính khi cùng tách tỷ lệ thiếu

Chênh lệch của cặp phân khoảng trừ cặp số đếm. Mẫu số và số đếm tính trung bình mỗi seed. [Chi tiết từng lát](kaggle-062/states.csv) · [Đối chiếu](kaggle-062/comparisons.csv).

| Nhóm | Phishing | Hợp pháp | ΔTP | ΔFP |
|---|---|---|---|---|
| Tất cả | 4297.0 | 6592.0 | +3,0 | -1,4 |
| Không đích, nhỏ | 188.0 | 27.0 | -0,2 | -0,2 |
| Không đích, còn lại | 1119.0 | 243.0 | -0,8 | -0,6 |
| Có đích, nhỏ | 78.0 | 5.0 | -0,2 | -0,2 |
| Có đích, còn lại | 2885.0 | 6242.0 | +4,2 | -0,4 |
| Số đếm chưa gặp | 48.0 | 279.6 | +1,0 | -0,4 |
| Chỉ có đích ngoài | 711.0 | 257.0 | -2,6 | -1,6 |
| 0 liên kết | 1307.0 | 270.0 | -1,0 | -0,8 |
| 1 liên kết | 364.0 | 145.0 | -1,8 | -1,0 |
| 2–5 liên kết | 597.0 | 531.0 | +1,4 | -0,8 |
| 6–20 liên kết | 331.0 | 530.0 | +0,6 | +0,4 |
| 21–100 liên kết | 1196.0 | 2269.0 | +2,0 | +0,6 |
| ≥101 liên kết | 475.0 | 2772.0 | +1,8 | +0,2 |

## Bốn nhóm URL

Recall / FPR W25. Cột cuối là số báo nhầm mới trên tune mà điểm gốc cách ngưỡng tối đa 0,02 trên tổng báo nhầm mới. [Phân tầng](kaggle-062/slices.csv) · [Biên](kaggle-062/edges.csv).

| Cấu hình | HTTP ngoài gốc | HTTP gốc | HTTPS ngoài gốc | HTTPS gốc | Gần/tổng |
|---|---|---|---|---|---|
| Gốc | 96,989% / 12,857% | 99,118% / 77,692% | 69,110% / 0,568% | 89,830% / 4,985% | — |
| Navigation đủ | 97,204% / 13,929% | 99,063% / 68,462% | 70,511% / 0,510% | 90,135% / 4,719% | 18/60 |
| Số đếm | 96,918% / 11,786% | 99,201% / 77,692% | 69,678% / 0,528% | 90,545% / 4,556% | 17/45 |
| Cờ có đích | 96,487% / 13,571% | 99,284% / 76,923% | 68,871% / 0,535% | 90,064% / 4,719% | 15/43 |
| Phân khoảng | 97,204% / 13,571% | 99,256% / 76,154% | 69,274% / 0,492% | 90,498% / 4,515% | 19/55 |
| Đếm + tỷ lệ | 97,061% / 13,929% | 99,146% / 71,538% | 70,132% / 0,532% | 90,135% / 4,801% | 20/61 |
| Đếm + tỷ lệ tách thiếu | 97,348% / 14,286% | 99,146% / 71,538% | 69,981% / 0,553% | 90,170% / 4,637% | 17/59 |
| Khoảng + tỷ lệ | 97,491% / 12,857% | 99,146% / 73,846% | 70,006% / 0,513% | 90,451% / 5,026% | 17/50 |
| Khoảng + tỷ lệ tách thiếu | 96,918% / 12,500% | 99,284% / 71,538% | 70,044% / 0,528% | 90,299% / 4,740% | 14/54 |

Cặp phân khoảng tách thiếu tăng Recall HTTPS ngoài gốc từ 69,110% lên 70,044%. FPR HTTP gốc giảm từ 77,692% xuống 71,538% trên chỉ 26 hàng hợp pháp. Trong 327 hàng khó 051, bắt được 34 hàng ít nhất một lần, 8 hàng từ ba lần và không hàng nào cả năm lần. FPR tune ≥1,5% ở 8/25 fold, held ≥2% ở 4/25 fold. Không cấu hình nào qua toàn bộ điều kiện đề xuất xác nhận.

## Tái lập

Phase 5, SC-062, đăng ký f5a3939, code 6783152. Kaggle CPU offline 318.4 giây trong script. 25 lần fit B1 dùng chung, 225 lần fit CatBoost 180 vòng và hiệu chuẩn Platt riêng. PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Ma trận DOM 059 `9aaabb84ab04dfdeca80a0109b7a46bc5ccbebcc404ff9011704809f5fcc7171`. [Hash từng phần](kaggle-062/splits.csv). Đối chiếu gốc, số đếm và Navigation với 061. Giữ B1 022, chuẩn 020, B3 016 và ngưỡng 047. B3 riêng dùng ngưỡng 051 vì 047 không có tuyến này.

Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_062 <thư-mục-mới>`. Sau khi lấy CSV từ Kaggle, chạy `uv run --locked --group ml python -m phisingml.training.summary_062`. Pilot validation, confirmation và test đóng. Năm seed lặp trên cùng dữ liệu phát triển, không thay thế xác nhận độc lập.
