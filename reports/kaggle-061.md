# 061 · Từng biến điều hướng đóng góp gì?

**Số liên kết hữu dụng là biến đơn ổn định nhất.** Thêm riêng usable_links hoặc thêm vào bốn biến còn lại đều tăng TP trong 5/5 seed và giảm FP trung bình. internal_ratio cũng đạt tiêu chí đóng góp đã đăng ký với 4/5 seed ở cả hai phép so. Ba cờ còn lại làm giảm TP khi thêm riêng. Chưa có cấu hình W25 nào đủ điều kiện đề xuất xác nhận.

[Kaggle 154146788 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-navigation-061/versions/1) COMPLETE · [Log](kaggle-061/kaggle-log.json) · [Cấu hình](kaggle-061/hyperparameters.json) · [Lịch sử](kaggle-061/history.csv) · [SHA-256](kaggle-061/sha256.json) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md)

## Hai phép đo trên W25

Mỗi dòng đo thay đổi khi có biến so với khi thiếu biến, trung bình mỗi seed. “Riêng” so B3 thêm đúng một biến với B3 gốc. “Trong bộ” so đủ năm biến với bốn biến còn lại. TP dương là phát hiện thêm phishing, FP dương là báo nhầm thêm. Cột thắng đếm số seed tăng TP trong năm lần chia. Hai cột cuối chỉ xét trang có đích HTTP(S) hữu dụng. [Bảng đối chiếu](kaggle-061/contrasts.csv).

| Biến | Phép đo | ΔTP | ΔFP | Thắng | ΔTP có đích | ΔFP có đích |
|---|---|---|---|---|---|---|
| no_anchor | Riêng | -7,4 | -1,6 | 1 | -2,2 | -2,4 |
| no_anchor | Trong bộ | +0,8 | +1,4 | 2 | -4,8 | +1,6 |
| no_usable_target | Riêng | -10,2 | -3,4 | 1 | -10,4 | -3,8 |
| no_usable_target | Trong bộ | +1,2 | +0,6 | 2 | -4,6 | +0,8 |
| internal_only | Riêng | -5,0 | -2,6 | 2 | -5,4 | -3,8 |
| internal_only | Trong bộ | +3,2 | +2,2 | 1 | +0,4 | +2,4 |
| usable_links | Riêng | +21,6 | -7,0 | 5 | +4,2 | -8,4 |
| usable_links | Trong bộ | +14,2 | -1,8 | 5 | +6,0 | -2,6 |
| internal_ratio | Riêng | +18,0 | -6,6 | 4 | -2,4 | -9,8 |
| internal_ratio | Trong bộ | +20,0 | -1,2 | 4 | +5,4 | -3,0 |

Khi thêm riêng usable_links, mức tăng ròng 21,6 TP mỗi seed gồm 17,4 trên trang không có đích hữu dụng và 4,2 trên trang có đích. Như vậy khoảng 81% mức tăng ròng nằm ở nhóm đầu. Trung bình 51,2 nhóm website tăng TP và 35,8 nhóm giảm, chênh lệch tuyệt đối lớn nhất trong một nhóm là 9 TP. Với internal_ratio riêng, TP trên trang có đích còn giảm 2,4 dù tổng tăng 18. Cần kiểm tra liệu mô hình đang dựa vào trạng thái thiếu liên kết khi thu thập. Đây là phân tích theo nhóm sau khi fit, chưa chứng minh mô hình học vẹt hay khái quát sang nguồn khác.

## Kết quả ngoài fold

W25 dùng 25% B1 và 75% B3. B3 riêng chỉ chấm 10.787 hàng đủ HTML. W25 và W50 chấm 10.889 hàng, dùng B1 cho 102 hàng thiếu. Tune và held đếm fold có FPR ≥1,5% và ≥2% tương ứng trên 25 fold của W25. Cột 051 đếm số hàng trong 327 mẫu khó được W25 phát hiện ít nhất ba lần. Các dòng “Bỏ” là hiệu năng của chính bộ bốn biến.

| Cấu hình | B3(Recall/FPR) | W25(Recall/FPR) | W50(Recall/FPR) | Tune | Held | 051 |
|---|---|---|---|---|---|---|
| Gốc | 81,799% / 1,623% | 84,222% / 1,632% | 83,831% / 1,620% | 0 | 6 | 0 |
| Đủ 5 biến | 82,932% / 1,507% | 84,864% / 1,517% | 84,263% / 1,553% | 9 | 6 | 11 |
| Thêm no_anchor | 81,892% / 1,614% | 84,049% / 1,608% | 83,859% / 1,569% | 11 | 8 | 2 |
| Bỏ no_anchor | 82,632% / 1,476% | 84,845% / 1,496% | 84,180% / 1,556% | 9 | 3 | 7 |
| Thêm no_usable_target | 81,522% / 1,636% | 83,984% / 1,581% | 83,747% / 1,559% | 8 | 5 | 1 |
| Bỏ no_usable_target | 82,768% / 1,467% | 84,836% / 1,508% | 84,212% / 1,559% | 7 | 3 | 8 |
| Thêm internal_only | 81,827% / 1,593% | 84,105% / 1,593% | 83,779% / 1,593% | 7 | 6 | 0 |
| Bỏ internal_only | 82,637% / 1,501% | 84,789% / 1,484% | 84,170% / 1,502% | 8 | 4 | 4 |
| Thêm usable_links | 82,773% / 1,498% | 84,724% / 1,526% | 84,105% / 1,529% | 8 | 5 | 7 |
| Bỏ usable_links | 82,319% / 1,596% | 84,533% / 1,544% | 84,059% / 1,596% | 8 | 8 | 8 |
| Thêm internal_ratio | 82,604% / 1,584% | 84,640% / 1,532% | 84,045% / 1,593% | 9 | 6 | 6 |
| Bỏ internal_ratio | 82,379% / 1,538% | 84,398% / 1,535% | 84,040% / 1,547% | 6 | 5 | 5 |

[Metrics](kaggle-061/metrics.csv) · [Từng fold](kaggle-061/folds.csv) · [Tổng hợp](kaggle-061/summary.csv) · [Lỗi 051](kaggle-061/misses.csv) · [Số lần phát hiện](kaggle-061/repeated.csv). B1 gốc đạt 74,685% / 1,465%. Chưa đánh giá B1 Việt Nam trong lượt này.

## Bốn nhóm URL và biên ngưỡng W25

Recall / FPR trung bình trên cùng hàng qua năm lần chia. Cột cuối là số báo nhầm mới trên tune có điểm gốc cách ngưỡng không quá 0,02 trên tổng báo nhầm mới so với gốc. Số lượt có thể lặp hàng. [Phân tầng](kaggle-061/slices.csv) · [Biên](kaggle-061/edges.csv) · [Trạng thái HTML](kaggle-061/states.csv).

| Cấu hình | HTTP ngoài gốc | HTTP gốc | HTTPS ngoài gốc | HTTPS gốc | Gần/tổng |
|---|---|---|---|---|---|
| Gốc | 96,989% / 12,857% | 99,118% / 77,692% | 69,110% / 0,568% | 89,830% / 4,985% | — |
| Đủ 5 biến | 97,204% / 13,929% | 99,063% / 68,462% | 70,511% / 0,510% | 90,135% / 4,719% | 18/60 |
| Thêm no_anchor | 97,061% / 12,143% | 99,201% / 75,385% | 68,391% / 0,560% | 90,018% / 4,964% | 17/52 |
| Bỏ no_anchor | 96,989% / 13,929% | 99,229% / 66,923% | 70,410% / 0,521% | 90,146% / 4,556% | 15/51 |
| Thêm no_usable_target | 96,918% / 13,571% | 99,146% / 73,846% | 68,303% / 0,560% | 89,982% / 4,740% | 18/46 |
| Bỏ no_usable_target | 96,918% / 13,929% | 99,091% / 68,462% | 70,372% / 0,528% | 90,228% / 4,556% | 14/53 |
| Thêm internal_only | 96,846% / 12,500% | 99,146% / 77,692% | 68,467% / 0,539% | 90,146% / 4,903% | 17/42 |
| Bỏ internal_only | 97,133% / 12,857% | 99,229% / 70,000% | 70,183% / 0,513% | 90,193% / 4,494% | 15/56 |
| Thêm usable_links | 96,918% / 11,786% | 99,201% / 77,692% | 69,678% / 0,528% | 90,545% / 4,556% | 17/45 |
| Bỏ usable_links | 97,276% / 13,929% | 99,146% / 75,385% | 69,552% / 0,503% | 90,146% / 4,760% | 15/49 |
| Thêm internal_ratio | 97,276% / 14,286% | 99,311% / 73,077% | 69,767% / 0,513% | 90,146% / 4,658% | 17/52 |
| Bỏ internal_ratio | 97,133% / 13,571% | 99,063% / 73,077% | 69,401% / 0,557% | 90,006% / 4,474% | 17/54 |

Với usable_links riêng, W25 cứu trung bình 63 phishing nhưng mất 41,4 mẫu từng bắt đúng, sửa 21,4 báo nhầm và thêm 14,4 báo nhầm. Trong 327 hàng 051, bắt được 35 hàng ít nhất một lần, 7 hàng từ ba lần, 1 hàng cả năm lần. FPR trên HTTP gốc vẫn 77,692% với chỉ 26 hàng hợp pháp. Trên tune, 17/45 báo nhầm mới nằm gần biên theo điểm gốc. 8/25 fold không giữ được ngân sách 1,5% và 5/25 fold held có FPR ≥2%. Giữ nguyên ngưỡng và bản gốc.

## Tái lập và giới hạn

Phase 5, SC-061, đăng ký 7407b1f, code 6758475. Kaggle CPU offline 397.1 giây trong script. 25 lần fit B1 dùng chung và 300 lần fit CatBoost 180 vòng, hiệu chuẩn Platt riêng. PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Ma trận DOM 059 `9aaabb84ab04dfdeca80a0109b7a46bc5ccbebcc404ff9011704809f5fcc7171`. [Hash các phần](kaggle-061/splits.csv). Kiểm lại gốc và Navigation 060, bao gồm 327 hàng 051. B1 022, chuẩn 020, B3 016 và ngưỡng 047 được giữ nguyên. B3 riêng dùng ngưỡng 051 do 047 thiếu tuyến này.

Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_061 <thư-mục-mới>`. Sau khi lấy CSV Kaggle, chạy `uv run --locked --group ml python -m phisingml.training.summary_061`. Đóng pilot validation, confirmation và test. Năm seed lặp trên cùng pilot, không thay thế xác nhận độc lập. Các biến có thể suy ra một phần từ nhau. Huấn luyện lại cũng thay đổi cách CatBoost chia cây nên không cộng các chênh lệch hay diễn giải theo quan hệ nhân quả.
