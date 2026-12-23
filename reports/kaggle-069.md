# 069 · Học từ mẫu khó ngoài nhóm

Phase 5 · [Đăng ký trước](../docs/specs/training/003-b1-b3-lock/plan.md) · [Bàn giao 068](../docs/next_turn/2026-12-23-068-brand.md) · [Bài học 068](../docs/rut_kinh_nghiem/2026-12-23-068-brand.md)

**Học cả hai lớp khó giúp W25 giảm báo nhầm rõ hơn mức tăng Recall.** Trung bình thêm 3,8 TP và giảm 10,6 FP so với gốc. Recall 83,919%, FPR 1,635%. Chưa đạt 90%. Cờ tiêu đề 068 vẫn có Recall cao nhất ở W25. Giữ nguyên baseline 022, B3 016 và ngưỡng.

[Kaggle 154276317 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-hard-mining-069/versions/1) COMPLETE · CPU offline, 370,61 giây trong script, không có số liệu tiền tệ. Spec `c73d21d`, code `ee8f903`. 248 kiểm thử đạt. Khớp số đếm theo fold của gốc và tiêu đề 068.

## Phạm vi và cách kiểm soát học vẹt

- Chỉ PhreshPhish pilot train. Giữ 8.590 nhóm website và khung DOM đã nối ở 065, năm seed × năm fold ngoài như 068. Trong mỗi fold, chỉ tìm mẫu khó trong phần learn. Tách ba fold nội bộ theo nhóm. Mỗi lần giữ riêng một fold chấm điểm, lấy một phần năm số nhóm còn lại cho hiệu chuẩn nội bộ và học lại toàn bộ mô hình trên phần còn lại. Kiểm mỗi hàng learn được chấm đúng một lần, tách nhóm giữa các vai trò.
- Dùng W25 với 25% điểm B1 và 75% B3. Xét trên hàng có HTML. Nếu xác suất gán cho nhãn đúng từ 5% đến dưới 50%, coi mẫu là khó. Mốc 50% chỉ phục vụ chọn mẫu học, khác ngưỡng vận hành. Vì vậy không phải tất cả mẫu bỏ sót ở ngưỡng 047 đều được tăng trọng số.
- Không tăng trọng số khi xác suất nhãn đúng dưới 5% hoặc nhóm DOM trong learn có cả hai nhãn. Đây là dấu hiệu cần thận trọng, không xác định nhãn sai. Có thể loại cả trường hợp khó thật. Không đổi nhãn hay xóa hàng. Mỗi nhóm có tổng phần cộng bằng 1 chia đều cho các hàng được chọn. Chuẩn hóa lại trong từng lớp để giữ tổng trọng số, từng hàng tối đa 2.
- Thử riêng dương khó, âm khó và cả hai trên B3 62 cột. Đối chứng ngẫu nhiên hoán vị trọng số của phương án cả hai trong từng lớp trên các hàng đủ điều kiện. Giữ phân bố trọng số theo lớp, không bảo toàn trần phần cộng của từng nhóm sau hoán vị. So với W25 gốc và cờ tiêu đề 068 tách riêng. B1 pilot giữ nguyên điểm trong mọi phương án, B3 hiệu chuẩn trên cal ngoài tự nhiên. Không dùng điểm hay nhãn held để chọn trọng số.
- Khi chấm ngoài, giữ ngưỡng số 047 cho B1 pilot, W25 và W50 (hai điểm bằng nhau), ngưỡng 051 cho B3 riêng. B1 dự phòng cho 102 hàng thiếu HTML. Hai tuyến ghép và B1 có 4.297 dương, 6.592 âm. B3 riêng có 4.270 dương, 6.517 âm. Mỗi seed chấm cùng hàng một lần. Đây là đánh giá phát triển trên pilot đã dùng chọn ngưỡng, chưa phải G2. Không mở pilot validation, nguồn 072, confirmation hoặc test. Không chấm lại B1 quốc tế hoặc Việt Nam.


## Kết quả ngoài fold

Số đếm trung bình trên năm seed. Δ so với gốc cùng tuyến. Cột cuối đếm số fold FPR ≥2% trên 25 fold. So sánh chính là W25 tăng trọng số cả hai lớp với W25 gốc và đối chứng hoán vị.

| Tuyến | Phương án | Recall % | FPR % | TP | FN | FP | Δ TP | Δ FP | Fold ≥2% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 | Gốc | 74.359 | 1.629 | 3195.2 | 1101.8 | 107.4 | +0.0 | +0.0 | 6/25 |
| B3 | Gốc | 81.321 | 1.780 | 3472.4 | 797.6 | 116.0 | +0.0 | +0.0 | 11/25 |
| B3 | Tiêu đề 068 | 81.457 | 1.792 | 3478.2 | 791.8 | 116.8 | +5.8 | +0.8 | 11/25 |
| B3 | Dương khó | 81.400 | 1.792 | 3475.8 | 794.2 | 116.8 | +3.4 | +0.8 | 12/25 |
| B3 | Âm khó | 81.208 | 1.663 | 3467.6 | 802.4 | 108.4 | -4.8 | -7.6 | 10/25 |
| B3 | Cả hai | 81.321 | 1.676 | 3472.4 | 797.6 | 109.2 | +0.0 | -6.8 | 12/25 |
| B3 | Hoán vị | 81.110 | 1.829 | 3463.4 | 806.6 | 119.2 | -9.0 | +3.2 | 11/25 |
| W25 | Gốc | 83.831 | 1.796 | 3602.2 | 694.8 | 118.4 | +0.0 | +0.0 | 10/25 |
| W25 | Tiêu đề 068 | 84.077 | 1.772 | 3612.8 | 684.2 | 116.8 | +10.6 | -1.6 | 10/25 |
| W25 | Dương khó | 83.891 | 1.793 | 3604.8 | 692.2 | 118.2 | +2.6 | -0.2 | 10/25 |
| W25 | Âm khó | 83.910 | 1.669 | 3605.6 | 691.4 | 110.0 | +3.4 | -8.4 | 10/25 |
| W25 | Cả hai | 83.919 | 1.635 | 3606.0 | 691.0 | 107.8 | +3.8 | -10.6 | 8/25 |
| W25 | Hoán vị | 83.868 | 1.769 | 3603.8 | 693.2 | 116.6 | +1.6 | -1.8 | 10/25 |
| W50 | Gốc | 83.328 | 1.793 | 3580.6 | 716.4 | 118.2 | +0.0 | +0.0 | 11/25 |
| W50 | Tiêu đề 068 | 83.291 | 1.766 | 3579.0 | 718.0 | 116.4 | -1.6 | -1.8 | 11/25 |
| W50 | Dương khó | 83.202 | 1.766 | 3575.2 | 721.8 | 116.4 | -5.4 | -1.8 | 11/25 |
| W50 | Âm khó | 83.374 | 1.696 | 3582.6 | 714.4 | 111.8 | +2.0 | -6.4 | 11/25 |
| W50 | Cả hai | 83.468 | 1.629 | 3586.6 | 710.4 | 107.4 | +6.0 | -10.8 | 10/25 |
| W50 | Hoán vị | 83.202 | 1.808 | 3575.2 | 721.8 | 119.2 | -5.4 | +1.0 | 11/25 |

### Từng seed của W25

Mỗi ô là Δ TP / Δ FP so với gốc. Δ FN bằng −Δ TP.

| Seed | Tiêu đề | Dương khó | Âm khó | Cả hai | Hoán vị |
|---|---:|---:|---:|---:|---:|
| 47 | +16 / +2 | +12 / +8 | -6 / -6 | -2 / -12 | +4 / -1 |
| 147 | +10 / -12 | +13 / -11 | -2 / -7 | +10 / -20 | +15 / -11 |
| 247 | +13 / +6 | -8 / +7 | +0 / -8 | -10 / -5 | -5 / +9 |
| 347 | +8 / +0 | +0 / -6 | +11 / -8 | +13 / -7 | -1 / -3 |
| 447 | +6 / -4 | -4 / +1 | +14 / -13 | +8 / -9 | -5 / -3 |

## Kết quả tìm mẫu khó

Trên 25 phần learn, mỗi lượt xuất hiện trong một fold tính một lần. Có 163.296 lượt hàng, 161.763 lượt đủ HTML, 10.692 lượt được chọn (6,61%). Gồm 6.621 dương, 4.071 âm, thuộc 7.963 lượt nhóm. Cả B1 và B3 cùng sai theo mốc nội bộ ở 5.356 lượt, hai thành phần bất đồng ở 5.336 lượt. Loại khỏi diện tăng trọng số 1.683 lượt gồm 829 lượt thuộc nhóm lẫn nhãn và 855 lượt có xác suất nhãn đúng dưới 5%, giao một lượt. Đây không phải số website hay số lỗi duy nhất.

- W25 học cả hai lớp phát hiện lại 57,8 mẫu nhưng mất 54 mẫu mỗi seed. Sửa 25 báo nhầm và tạo thêm 14,4. So với hoán vị, thêm 2,2 TP và giảm 8,8 FP. Recall chỉ tăng ở 3/5 seed so với gốc và 2/5 so với hoán vị. FP giảm ở cả năm seed so với gốc. Một lần hoán vị mỗi fold không đủ chứng minh hiệu quả thống kê hoặc loại hết nguy cơ học vẹt.
- HTTPS ngoài gốc tăng 14,6 TP, giảm 0,2 FP. HTTPS gốc mất 8,4 TP, giảm 8,6 FP, còn FPR 4,88%. Ngoài tiếng Anh, 20,4 mẫu phát hiện lại bị bù bởi 20,4 mẫu mới mất, giảm 2,4 FP. Các lát giao nhau, không cộng số đếm. Không đổi quyết định dự phòng.
- B3 riêng học cả hai lớp giảm 6,8 FP nhưng không tăng TP. W50 tăng 6 TP và giảm 10,8 FP. W25 học cả hai đủ điều kiện nghiên cứu tiếp đã đăng ký nhưng 8/25 fold vẫn chạm hoặc vượt 2%. Muốn đạt 90% trên 4.297 dương cần ít nhất 3.868 TP mỗi seed, còn thiếu 262 so với trung bình 3.606. Không đổi ngưỡng để bù.
- Lượt 070 so kết hợp theo độ tin cậy với W25/W50 cố định, giữ cờ tiêu đề và học mẫu khó là hai ứng viên riêng. Dùng dự đoán ngoài nhóm trong learn cho mọi quy tắc học được. Không tái sử dụng nhãn held làm đầu vào. Chưa thay mô hình hoặc xét G2.

## Tái lập

Dựng bằng `uv run --locked --group ml python -m phisingml.training.stage_069 <thư_mục_mới>`. Chạy Kaggle riêng tư, CPU offline, timeout 1.800 giây. Tổng cộng 75 cặp fit nội bộ và 25 cặp gốc bên ngoài, mỗi cặp gồm LinearSVC, ExtraTrees 400 cây và CatBoost 180 vòng. Thêm năm biến thể B3 mỗi fold ngoài, tổng cộng 225 lần fit CatBoost. Đếm cả các lần dùng để tạo điểm ngoài nhóm, không coi là 225 mô hình độc lập khi triển khai.

[SHA mã tải lại và tệp](kaggle-069/sha256.json) · [Cấu hình và revision](kaggle-069/hyperparameters.json) · [Split ngoài](kaggle-069/splits.csv) · [Split nội bộ](kaggle-069/inner.csv) · [Số mẫu khó](kaggle-069/mining.csv) · [Lịch sử fit và loss](kaggle-069/history.csv) · [Log](kaggle-069/kaggle-log.json) · [Ngưỡng và fold](kaggle-069/folds.csv) · [Chỉ số từng seed và lát](kaggle-069/metrics.csv) · [Độ phủ](kaggle-069/coverage.csv). AP là average precision.
