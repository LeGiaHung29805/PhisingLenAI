# 070 · Quy mô PhreshPhish và đường học B1

Phase 5 · [Đăng ký trước](../docs/specs/training/003-b1-b3-lock/plan.md) · [Bàn giao 069](../docs/next_turn/2026-12-23-069-hard-mining.md) · [Bài học 069](../docs/rut_kinh_nghiem/2026-12-23-069-hard-mining.md)

**B1 còn hưởng lợi từ thêm dữ liệu.** Khi tăng từ 10.000 lên 77.243 hàng ngoài pilot, W50 tăng từ 82,085% lên 84,938% Recall và giảm từ 1,723% xuống 1,471% FPR. W25 tăng ít hơn. Không đủ căn cứ kết luận dataset đã bão hòa hay mô hình đạt 90%.

[Đường học 154391156 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-learning-curve-070/versions/1) và [kiểm tra 022 154391621 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-replay-070/versions/1) COMPLETE. CPU riêng tư offline, 192,39 và 58,83 giây trong script. Không có số liệu tiền tệ. Specs `5fc00cb`, mã `acc5eca`, kiểm tra bổ sung `1847767`.

## Kiểm kê

Đối chiếu 56 tệp train với [manifest 011](scale-011.json) tại revision eca603e0ecd4f698f8d4d226c088659e72681239, CC BY 4.0. Đọc lại khóa định danh train, dùng số loại trừ đã khóa của 011. Không mở test, pilot validation, confirmation hoặc nguồn 072. Không dùng mẫu kiểm tra làm dữ liệu học.

| Phân bổ | Số hàng |
|---|---:|
| Train gốc | 498.255 |
| Đã dành riêng | −89.982 |
| Giao nhóm bảo vệ | −298.155 |
| Không hợp lệ | −3.141 |
| Trùng hoặc mâu thuẫn | −2.150 |
| Còn lại | 104.827 |
| Xác nhận cách ly | −8.000 |
| Validation phát triển 011 | −4.000 |
| Calibration 011 | −3.000 |
| **Được fit B1 đường A** | **89.827** |
| Loại thêm liên kết với pilot train khi chuyển nguồn học | −12.584 |
| **Được fit B1 đường B** | **77.243** |

Mốc 100.000 vượt trần của cả hai đường. Không nhân bản mẫu. Trong mỗi đường dùng các tiền tố lồng nhau theo thứ tự nhóm 011, giữ nhóm trọn vẹn. Không quét lại nhãn ngoài phần phát triển. B1 022 đã dùng 89.827 hàng. Không có thêm hàng mới cho bản đó trong split hiện nay.

## Cách so sánh

- Đường A giữ 3.000 hàng hiệu chuẩn và 4.000 hàng chấm của 011 (910 dương, 3.090 âm). Giữ chuẩn 020, LinearSVC C=4, ExtraTrees 400 cây, trọng số x3 phishing ngoài gốc, hiệu chuẩn interaction và ngưỡng 022. Mỗi mốc fit lại cả từ vựng TF-IDF và chuẩn hóa số. Validation này đã được dùng khi chọn phiên bản 022.
- Đường B chỉ tăng dữ liệu học B1, giữ nguyên B3 trong mỗi fold. Loại mọi nhóm B1 chạm 10.889 hàng pilot train qua miền, URL, nội dung HTML, cụm văn bản hoặc snapshot. Kiểm ánh xạ toàn bộ 7.841 hàng pilot có trong gói 011. Dùng 64.643 nhóm ngoài pilot cho mốc tối đa. Không có khung DOM của toàn bộ phần mở rộng để kiểm giao template trên hai nguồn. B1 chỉ dùng URL.
- Gộp các liên kết xuyên shard mới với nhóm DOM 065 trước khi chia pilot. Năm seed × năm fold, hiệu chuẩn trên cal pilot theo fold. Chấm 4.297 dương và 6.592 âm, 102 hàng thiếu HTML dự phòng bằng B1. B3 riêng chấm 10.787 hàng. Ngưỡng số 047 cho B1, W25 và W50, B3 riêng 051. W25 dùng 25% B1, 75% B3, W50 dùng đều. Các mốc dùng cùng hàng held. Năm seed chia lại pilot, cùng thứ tự mở rộng dữ liệu B1. Đối chứng pilot học trong fold, khác phân bố học với đường B.
- Hai đường có tập chấm, hiệu chuẩn và ngưỡng khác nhau. Chỉ so các mốc trong từng đường. Không dùng chênh giữa hai đường để kết luận lợi ích ghép. Gói 011 chỉ có đặc trưng URL cho phần mở rộng, chưa đo đường học với B3 tăng quy mô. Không đo lại B1 Việt Nam.

![Hai đường học](kaggle-070/learning_curve.png)

## A · B1 trên validation 011

| Học | Dương học | TP | FN | FP | Recall % | FPR % | AP |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10000 | 2478 | 758 | 152 | 92 | 83.297 | 2.977 | 0.9390 |
| 30000 | 7592 | 783 | 127 | 71 | 86.044 | 2.298 | 0.9554 |
| 50000 | 12565 | 785 | 125 | 63 | 86.264 | 2.039 | 0.9590 |
| 89827 | 22707 | 801 | 109 | 60 | 88.022 | 1.942 | 0.9618 |

## B · Pilot train ngoài nhóm

Số đếm trung bình mỗi seed. Cột cuối đếm fold chạm hoặc vượt 2% FPR.

| Tuyến | Học B1 | TP | FN | FP | Recall % | FPR % | AP | Fold ≥2% |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B1 | Pilot | 3173.8 | 1123.2 | 115.0 | 73.861 | 1.745 | 0.9579 | 10/25 |
| W25 | Pilot | 3572.6 | 724.4 | 127.0 | 83.142 | 1.927 | 0.9721 | 10/25 |
| W50 | Pilot | 3567.2 | 729.8 | 125.0 | 83.016 | 1.896 | 0.9737 | 9/25 |
| B3 | Pilot | 3437.8 | 832.2 | 128.4 | 80.511 | 1.970 | 0.9629 | 7/25 |
| B1 | 10000 | 3121.6 | 1175.4 | 101.2 | 72.646 | 1.535 | 0.9484 | 7/25 |
| W25 | 10000 | 3560.0 | 737.0 | 121.8 | 82.848 | 1.848 | 0.9687 | 7/25 |
| W50 | 10000 | 3527.2 | 769.8 | 113.6 | 82.085 | 1.723 | 0.9685 | 8/25 |
| B1 | 30000 | 3296.2 | 1000.8 | 96.0 | 76.709 | 1.456 | 0.9617 | 6/25 |
| W25 | 30000 | 3585.4 | 711.6 | 116.8 | 83.440 | 1.772 | 0.9725 | 7/25 |
| W50 | 30000 | 3593.8 | 703.2 | 103.2 | 83.635 | 1.566 | 0.9746 | 6/25 |
| B1 | 50000 | 3385.6 | 911.4 | 91.6 | 78.790 | 1.390 | 0.9694 | 7/25 |
| W25 | 50000 | 3600.0 | 697.0 | 113.8 | 83.779 | 1.726 | 0.9750 | 8/25 |
| W50 | 50000 | 3629.4 | 667.6 | 101.2 | 84.464 | 1.535 | 0.9784 | 5/25 |
| B1 | 77243 | 3460.4 | 836.6 | 88.0 | 80.531 | 1.335 | 0.9724 | 4/25 |
| W25 | 77243 | 3601.8 | 695.2 | 112.0 | 83.821 | 1.699 | 0.9761 | 7/25 |
| W50 | 77243 | 3649.8 | 647.2 | 97.0 | 84.938 | 1.471 | 0.9800 | 3/25 |

## Đọc kết quả

- **Đường A.** Từ 10.000 đến 89.827 hàng, thêm 43 TP và giảm 32 FP. Chỉ mốc cuối có FPR dưới 2%. Từ 50.000 lên tối đa vẫn thêm 16 TP và giảm 3 FP. Phần dương học thay đổi từ 24,78% lên 25,28%. Không có cơ sở khẳng định đã hết lợi ích. Chưa chứng minh thêm dữ liệu sẽ đạt 90%.
- **Sai lệch bản fit lại.** Ngưỡng 0,534131775186149 giữ nguyên. Job chính có 801 TP và 60 FP, cờ replay022 bằng false. Bản 022 đã lưu đúng SHA có 802 TP và 60 FP, Recall 88,132%. Job kiểm tra chỉ fit lại hiệu chuẩn đã đổi một quyết định ở sát ngưỡng, chênh điểm tối đa 2,78 × 10⁻¹⁶. Fit lại 400 cây một lần cho 802 TP trong job kiểm tra, theo ba mốc 64/200/400 cho 801 TP. Mọi chênh điểm so với artifact dưới 3 × 10⁻¹⁵ trong job kiểm tra, mọi quyết định đổi đều sát ngưỡng. Phù hợp với sai số số thực. Không lưu điểm từng hàng của job chính để xác minh chính xác danh tính mẫu lệch. Giữ nguyên số liệu gốc của cả hai job.
- **Đường B.** Sau gộp còn 8.321 nhóm thay vì 8.590. Không so trực tiếp với fold 069. Từ 10k lên tối đa, B1 tăng 7,885 điểm Recall, W25 tăng 0,973 và W50 tăng 2,853. Phần dương học 23,66% → 24,47%. Riêng 50k → tối đa, W25 chỉ thêm 1,8 TP và giảm 1,8 FP, W50 thêm 20,4 TP và giảm 4,2 FP. W50 có 3/25 fold FPR ≥2%. Còn thiếu trung bình 218,2 TP để đạt ít nhất 3.868/4.297. Các ngưỡng 047 đã chọn trước khi gộp lại nhóm, chưa phải ngưỡng của bản triển khai.
- **Quyết định.** Giữ B1 022, B3 016 và ngưỡng 047. Ưu tiên W50 với B1 mở rộng làm đối chứng ở 071, so cùng fold với W25 và kiểm riêng ảnh hưởng quy mô B3 khi có đầu vào tương thích. Giữ ghép theo độ tin cậy là mục hoãn. Không xác nhận G2 từ các kết quả này.

## Tái lập

Chuẩn bị nhóm train bằng `phisingml.datasets.prepare_070`, đối chiếu [manifest](kaggle-070/groups070.json). Dựng hai thư mục mới bằng `uv run --locked --group ml python -m phisingml.training.stage_070 <thư_mục>` và module `phisingml.training.stage_replay_070`. Chạy trên Kaggle CPU, giới hạn 1.800 giây. Vẽ lại bằng module `phisingml.training.plot_070` từ CSV.

[SHA mã tải lại và tệp](kaggle-070/sha256.json) · [Cấu hình](kaggle-070/hyperparameters.json) · [Các mốc và thời gian fit](kaggle-070/fits.csv) · [Lịch sử pilot](kaggle-070/history.csv) · [Split](kaggle-070/splits.csv) · [Fold và ngưỡng](kaggle-070/folds.csv) · [Metrics theo seed](kaggle-070/metrics.csv) · [So bản khóa](kaggle-070/replay.csv) · [Log train](kaggle-070/kaggle-log.json) · [Log kiểm tra](kaggle-070/replay-log.json).
