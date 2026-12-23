# 067 · Cân bằng ngôn ngữ và cấu trúc URL

Phase 5 · [SC-067](../docs/specs/training/003-b1-b3-lock/spec.md) · [Đăng ký trước](../docs/specs/training/003-b1-b3-lock/plan.md) · [Bàn giao 066](../docs/next_turn/2026-12-23-066-cross-source.md) · [Bài học 066](../docs/rut_kinh_nghiem/2026-12-23-066-cross-source.md)

**Giữ W25 gốc.** Khi cân bằng cả hai trục, W25 giảm trung bình 12,8 báo nhầm nhưng bỏ sót thêm 14,8 mẫu phishing. Recall giảm ở cả năm seed. Không phương án nào đạt 90% trên pilot. B3 cân bằng URL có tín hiệu tốt để kiểm riêng.

[Kaggle 154246502 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-language-url-067/versions/1) COMPLETE · CPU offline, 540,33 giây trong script, không có số liệu chi phí tiền tệ. Spec `c761279`, code `10ff23d`. Kiểm thử 230 đạt. Số đếm ngoài fold và ngưỡng của cả hai đối chứng khớp [066](kaggle-066.md).

## Cách đọc kết quả

So sánh chính là W25 cân bằng đồng thời hai trục với W25 gốc từ 066. W25 dùng 25% điểm B1, 75% B3. W50 dùng hai điểm bằng nhau. Khi thiếu HTML cả hai dùng quyết định B1. Số đếm báo trung bình mỗi seed trên cùng 10.889 hàng ngoài fold, gồm 4.297 dương và 6.592 âm. B3 riêng dùng 4.270 dương và 6.517 âm có HTML. Mỗi seed chấm một lần mỗi hàng. Không cộng năm lần rồi diễn giải như năm tập độc lập.

### Thiết kế

- Chỉ dùng PhreshPhish pilot train theo [chữ ký 066](kaggle-066/html/axes066.json). 8.590 nhóm sau nối khung DOM, năm seed 47, 147, 247, 347 và 447 × năm fold. Cùng held, cùng ngưỡng 047 cho B1 pilot và tuyến kết hợp, 051 cho B3 riêng. Ngân sách khi khóa 1,5% không bảo đảm FPR từng fold dưới 2%. Không chọn ngưỡng trên tune hoặc held lần này.
- Trên cùng learn và cal, thử gốc, lang, url và joint. Lang dùng en và mã khác en, để nguyên 228 hàng thiếu mã. URL dùng giao thức × path gốc/ngoài gốc. Joint chia theo giao hai trục trên hàng có mã. Chỉ điều chỉnh learn, không đưa mã ngôn ngữ vào inference. Từng lớp nhân căn bậc hai của số hàng trung bình các ô có mặt chia cho số hàng ô tương ứng, chặn hệ số trước chuẩn hóa trong [0,5, 2]. Chuẩn hóa bảo toàn tổng trọng số từng lớp. B1 giữ nền x3 phishing ngoài gốc. B3 tính trọng số riêng trên hàng có HTML. Đây là cân bằng một phần, không ép bằng số hàng.
- English chỉ giữ nhóm toàn tiếng Anh khi học và hiệu chuẩn. Matched lấy ngẫu nhiên nhóm nguyên vẹn trong cùng vai trò, khớp chính xác số âm và dương có và thiếu HTML của từng nhóm. Hạt giống 100 × seed + 2 × fold cho learn, cộng 1 cho cal. Chấm trên cùng 2.662 hàng ngoài tiếng Anh. Không suy ra tác động của từng ngôn ngữ hay riêng Việt Nam. Hai vai trò cùng thay đổi nên chưa tách được tác động riêng của calibration.
- Lát từ tháng 6 chỉ lọc hàng held, không loại mẫu cùng giai đoạn khỏi learn. Không so với phép thử chỉ học dữ liệu cũ của 066. Chỉ số pilot dùng bản fit theo fold, không thay artifact B1 022, B3 016 hoặc kết quả xuyên nguồn. Không mở pilot validation, confirmation, nguồn dự phòng 072 hay test.


## Kết quả trên pilot train

Trung bình trên năm seed. Δ là chênh lệch với gốc cùng tuyến. Δ FN bằng −Δ TP. Cột cuối đếm fold có FPR ≥2% trên 25 fold.

| Tuyến | Cân bằng | TP | FN | FP | Δ TP | Δ FP | Recall % | FPR % | Fold ≥2% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 | Gốc | 3195.2 | 1101.8 | 107.4 | +0.0 | +0.0 | 74.359 | 1.629 | 6/25 |
| B1 | Ngôn ngữ | 3196.2 | 1100.8 | 107.6 | +1.0 | +0.2 | 74.382 | 1.632 | 6/25 |
| B1 | URL | 3182.6 | 1114.4 | 106.2 | -12.6 | -1.2 | 74.066 | 1.611 | 6/25 |
| B1 | Cả hai | 3190.4 | 1106.6 | 106.0 | -4.8 | -1.4 | 74.247 | 1.608 | 6/25 |
| B3 | Gốc | 3472.4 | 797.6 | 116.0 | +0.0 | +0.0 | 81.321 | 1.780 | 11/25 |
| B3 | Ngôn ngữ | 3463.8 | 806.2 | 122.0 | -8.6 | +6.0 | 81.119 | 1.872 | 11/25 |
| B3 | URL | 3481.8 | 788.2 | 104.4 | +9.4 | -11.6 | 81.541 | 1.602 | 10/25 |
| B3 | Cả hai | 3466.8 | 803.2 | 109.0 | -5.6 | -7.0 | 81.190 | 1.673 | 11/25 |
| W25 | Gốc | 3602.2 | 694.8 | 118.4 | +0.0 | +0.0 | 83.831 | 1.796 | 10/25 |
| W25 | Ngôn ngữ | 3589.8 | 707.2 | 117.8 | -12.4 | -0.6 | 83.542 | 1.787 | 10/25 |
| W25 | URL | 3586.2 | 710.8 | 103.0 | -16.0 | -15.4 | 83.458 | 1.562 | 7/25 |
| W25 | Cả hai | 3587.4 | 709.6 | 105.6 | -14.8 | -12.8 | 83.486 | 1.602 | 8/25 |
| W50 | Gốc | 3580.6 | 716.4 | 118.2 | +0.0 | +0.0 | 83.328 | 1.793 | 11/25 |
| W50 | Ngôn ngữ | 3575.2 | 721.8 | 116.6 | -5.4 | -1.6 | 83.202 | 1.769 | 11/25 |
| W50 | URL | 3561.4 | 735.6 | 104.4 | -19.2 | -13.8 | 82.881 | 1.584 | 7/25 |
| W50 | Cả hai | 3563.2 | 733.8 | 100.0 | -17.4 | -18.2 | 82.923 | 1.517 | 8/25 |

### Cùng đích ngoài tiếng Anh

| Tuyến | Recall chỉ en % | Recall ghép % | FPR chỉ en % | FPR ghép % | Δ TP | Δ FP |
|---|---:|---:|---:|---:|---:|---:|
| B1 | 53.746 | 70.203 | 3.551 | 1.775 | +284.2 | -16.6 |
| B3 | 34.655 | 79.883 | 1.302 | 1.171 | +773.4 | -1.2 |
| W25 | 37.753 | 82.015 | 1.476 | 0.984 | +764.4 | -4.6 |
| W50 | 42.038 | 79.514 | 1.968 | 1.091 | +647.2 | -8.2 |

Trên 25 fold, ghép thay 20.357/97.664 lượt nhóm học, giữ 77.307. Calibration thay 3.377/16.192 lượt, giữ 12.815. Đây là số lượt nhóm qua các fold, không phải nhóm duy nhất. Ghép đúng số hàng, nhóm và tỷ lệ nhãn theo độ phủ HTML. Chênh 44,26 điểm Recall của W25 cho thấy quy mô và tỷ lệ lớp không giải thích hết khác biệt 066. Đích ngoài en có thể khác cả về thời gian, cấu trúc URL và loại website. Đối chứng đa ngôn ngữ có cả nhóm thiếu mã. Không coi đây là bằng chứng về một ngôn ngữ riêng.

### Vì sao W25 chưa tăng Recall?

| Seed | Δ TP | Δ FN | Δ FP khi cân bằng cả hai |
|---:|---:|---:|---:|
| 47 | −30 | +30 | −6 |
| 147 | −10 | +10 | −14 |
| 247 | −4 | +4 | −11 |
| 347 | −16 | +16 | −19 |
| 447 | −14 | +14 | −14 |

- HTTPS ngoài gốc thêm 23,6 TP nhưng thêm 10,4 FP. HTTPS gốc mất 36,4 TP và giảm 18,6 FP. HTTP ngoài gốc thêm 1,6 TP, HTTP gốc mất 3,6 TP. Phần mất ở HTTPS gốc lớn hơn phần thu được ngoài gốc. Không dùng FPR HTTP gốc để chọn ngưỡng vì chỉ có 26 mẫu lành.
- Ngoài tiếng Anh giảm 14 TP. Không query giảm 15,4 TP. Tỷ lệ link ngoài bằng 0 còn FPR 6,45% so với 7,31%. Từ tháng 6, Recall từ 74,22% xuống 73,89%. Các lát có giao nhau, không cộng số lỗi. Nhóm có query chỉ có một âm.
- B3 cân bằng URL tăng TP ở 4/5 seed, trung bình thêm 9,4 TP và giảm 11,6 FP. Vẫn có 10/25 fold FPR ≥2%. Chưa thử ghép B1 gốc với riêng B3 này. B1 pilot cân bằng ngôn ngữ chỉ tăng TP ở 1/5 seed. Không thay mô hình khóa. B1 quốc tế và Việt Nam không chấm lại trong 067, RMIT vẫn thiếu âm.

### Tái lập và quyết định

Dựng job bằng `uv run --locked --group ml python -m phisingml.training.stage_067 <thư_mục_mới>`. Chạy Kaggle riêng tư, không Internet, CPU, giới hạn 1.800 giây. [SHA mã tải lại và tệp](kaggle-067/sha256.json) · [Cấu hình và revision](kaggle-067/hyperparameters.json) · [Hash từng split](kaggle-067/splits.csv) · [150 lần fit, loss vòng 1/60/120/180](kaggle-067/history.csv) · [Log](kaggle-067/kaggle-log.json) · [Ngưỡng và fold](kaggle-067/folds.csv) · [Chỉ số từng seed và lát](kaggle-067/metrics.csv) · [Trung bình và chênh lệch](kaggle-067/comparison.csv). AP là average precision. LinearSVC dùng số vòng lặp, ExtraTrees dùng 400 cây và CatBoost 180 vòng.

068 kiểm feature bất đồng thương hiệu theo lộ trình. Giữ W25 gốc và chạy riêng đối chứng B1 gốc + B3 cân bằng URL để tránh trộn tác động. Chưa đạt mục tiêu 90%, chưa đủ G2. Giữ nguồn dành cho 072 cách ly.
