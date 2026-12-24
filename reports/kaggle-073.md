# 073 · Nội dung, mục đích, trường nhạy cảm và điều hướng

**Điều hướng là nhóm đơn lẻ tăng Recall nhiều nhất.** Ghép cả bốn tăng 0,554 điểm Recall và giảm 0,097 điểm FPR so với W50 pilot. Trong 209 trang cả hai mô hình 072 cùng bỏ sót liên tục, số phát hiện tăng từ 1,8 lên 2,6 mỗi seed. Chưa giải quyết được nhóm lỗi chính. Không đổi baseline.

[Kaggle 154576328 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-content-073/versions/1) COMPLETE, CPU riêng tư offline, 257,74 giây trong script. [Gói số](https://www.kaggle.com/datasets/thomastedison/phisinglenai-context-073) · [spec 5b17add](../docs/specs/training/003-b1-b3-lock/plan.md#sc-073) · mã b48123d · [SHA](kaggle-073/sha256.json) · [log](kaggle-073/kaggle-log.json) · [tham số](kaggle-073/hyperparameters.json) · [loss 1/60/120/180](kaggle-073/content_fits.csv).

## Phép so sánh

PhreshPhish eca603e0ecd4f698f8d4d226c088659e72681239. [6 shard khớp SHA](kaggle-073/context073.json), xác minh URL và HTML train theo hàng. Đã xóa dữ liệu tạm. Chỉ gửi ma trận số không nhãn. [Split](kaggle-073/splits.csv) 8413ffbaeedc9d43c6743c0120de8c9519b0e110122d31a7f7aacfa69213db77. Tái lập [072](kaggle-072.md) khớp ngưỡng, số đếm và tần suất lỗi. Bộ nạp 070 vẫn kiểm đếm calibration và validation 011, không dùng để học hay đánh giá 073. Xác nhận, pilot validation và test đóng.

Gói 50.003 chỉ có 62 biến. Tái lập mốc này để định nghĩa tập lỗi sau khi fit. Để so feature, mọi nhánh B3 đều học cùng hàng pilot trong fold, 5 seed × 5 fold × 6 cấu hình, 180 vòng CatBoost, Platt trên cal. B1 022 học 77.243 hàng như 070. W50, W25 dùng 50%, 25% B1 ở ngưỡng 047, B3 riêng 051. Dự phòng B1 trên 102 hàng thiếu HTML. Trung bình theo seed sau khi gộp fold. [Số đếm từng fold](kaggle-073/content_folds.csv) · [Chỉ số và thay đổi theo mẫu](kaggle-073/content_metrics.csv).

| Bổ sung vào 62 biến | B3 Recall / FPR (%) | W25 | W50 | W50 TP / FP | Fold W50 FPR ≥2% |
|---|---:|---:|---:|---:|---:|
| Không | 80,511 / 1,970 | 83,821 / 1,699 | 84,938 / 1,471 | 3.649,8 / 97 | 3/25 |
| Văn bản | 80,721 / 1,976 | 84,166 / 1,675 | 85,031 / 1,411 | 3.653,8 / 93 | 4/25 |
| Mục đích | 80,290 / 2,001 | 83,644 / 1,696 | 84,864 / 1,441 | 3.646,6 / 95 | 4/25 |
| Ngữ cảnh trường | 80,585 / 2,025 | 83,882 / 1,714 | 85,055 / 1,471 | 3.654,8 / 97 | 4/25 |
| Điều hướng | 81,400 / 1,964 | 84,845 / 1,626 | 85,353 / 1,347 | 3.667,6 / 88,8 | 4/25 |
| Cả 21 biến | 81,831 / 1,897 | 84,943 / 1,635 | 85,492 / 1,374 | 3.673,6 / 90,6 | 4/25 |

W50 ghép tăng TP và giảm FP ở cả 5 seed. Mỗi seed phát hiện thêm 61,6 phishing nhưng mất 37,8, sửa 19,8 báo nhầm và thêm 13,4. Còn 623,4 FN. So riêng điều hướng, ghép thêm ba nhóm thu ròng 6 TP với 1,8 FP tăng thêm. Cân đều mỗi nhóm website trong từng lớp, Recall tăng 85,636% → 86,138%, FPR giảm 1,490% → 1,396%. Fold xấu nhất vẫn 2,593%. B1 quốc tế giữ 80,531% / 1,335%. Chưa chấm lại B1 Việt Nam.

## Độ phủ và giới hạn

[Đặc trưng](../phisingml/datasets/content_073.py) dùng từ khóa Anh và Việt trên DOM tĩnh, không chạy JavaScript hay theo liên kết. Mục đích là dấu hiệu tại title, h1 và nút, chưa có nhãn xác nhận ý định. Ngữ cảnh lấy form sở hữu hoặc phần tử cha. Điều hướng đo liên kết dùng được, tỷ lệ nội bộ, dấu hiệu trợ giúp và tương tác với trường nhạy cảm. Không thể quy lợi ích cho riêng một biến trong khối.

- [Độ phủ](kaggle-073/coverage.csv) có 10.338/10.787 trang đủ HTML có chữ. 1.917 trang có trường nhạy cảm, khớp 059. 129 có từ xác nhận gần trường, 24 có lời thúc giục hoặc cảnh báo gần trường. Trong 340 FN liên tục đủ HTML, các số tương ứng là 183, 15 và 0. Trong 209 lỗi chung, có 121 trường hợp nhạy cảm, 8 có lời xác nhận gần trường. Tín hiệu hẹp và cũng xuất hiện ở trang hợp lệ.
- W50 pilot → ghép trên các nhóm 072 lần lượt phát hiện 15,2 → 18,6 trong 343 FN, 1,8 → 2,6 trong 209 lỗi chung, 1,8 → 3,4 trong 99 trang ít dấu hiệu. Các nhóm giao nhau và được chọn theo lỗi lịch sử. Không cộng kết quả hoặc diễn giải như xác nhận độc lập.
- HTTPS ngoài gốc tăng Recall 71,016% → 72,101%, FPR 0,539% → 0,452%. Khi không query, Recall nhóm này 66,950% → 68,147%. Toàn pilot chỉ có một trang hợp lệ có query, không suy FPR tổng quát từ nhóm này.
- HTTPS gốc giảm FPR 4,065% → 3,841%. Trên 1.211 trang hợp lệ có từ gợi ý đăng nhập, FPR 1,585% → 1,206%. Đây là nhóm từ khóa, không phải toàn bộ trang đăng nhập.
- Tiếng Anh có Recall 81,660% → 81,533%, FPR 1,415% → 1,220%. Ngoài tiếng Anh có Recall 87,910% → 89,473%, FPR 1,604% → 2,118%. Dấu hiệu trợ giúp ở 4.574/5.576 trang hợp lệ tiếng Anh đủ HTML và 225/922 trang hợp lệ ngoài tiếng Anh. Có nguy cơ lệch từ điển. Không dùng nhóm ngoài tiếng Anh thay dữ liệu Việt Nam. Nhóm thiếu mã ngôn ngữ chỉ có 19 trang hợp lệ.

## Quyết định

Giữ B1 022, B3 và ngưỡng 047. Chưa đạt 90%, chưa nghiệm thu G2. Lượt 074 rà điều kiện chuyển phase, kiểm tra rủi ro từ điển của điều hướng và nhu cầu ngữ nghĩa trước khi mở 004. Không tự động mở test hay xác nhận.
