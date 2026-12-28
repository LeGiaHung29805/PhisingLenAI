# Công việc · Khóa B1 và B3

[Spec](spec.md) · [Kế hoạch](plan.md)

## Đã chốt trước lượt 015

- [x] L01 [Tổng kết 001–014](../../../../reports/ml-review-001-014.md) và phân biệt bằng chứng theo tập đo.
- [x] L02 Khóa thuật toán, vai trò, cách kết hợp điểm, [danh sách biến](features.json) và điều kiện thiếu dữ liệu.
- [x] L03 Đăng ký phạm vi tuning B1, đối chứng và quy tắc chọn. Giữ nguyên B3.

## [015 đã chạy](https://github.com/LeGiaHung29805/PhisingLenAI/blob/c4012fc136cff43d5164f76ed411b6f43ff1d5f8/reports/kaggle-015.md) · L07 và L08 còn mở

- [x] L04 Kiểm [T019](../001-ml-ablation-selection/tasks.md), quyền dùng, đủ lớp, giao thức gốc, manifest, tách nhóm và nguồn xác nhận mới. Ghi rõ phạm vi dữ liệu đủ điều kiện.
- [x] L05 Kiểm tương thích train và inference, smoke test. Chạy 015 trên Kaggle khi có yêu cầu, ghi log và đủ 6 trial cùng kiểm tra seed.
- [x] L06 Cập nhật số đếm, độ ổn định, CSV, biểu đồ, trạng thái và cả hai nhật ký.
- [ ] L07 Hiệu chuẩn riêng, khóa ngưỡng và kiểm cặp mới trên nhóm độc lập cho quốc tế, VN và tổng hợp. Báo riêng B1, B3 và toàn tuyến.
- [ ] L08 Duyệt G2 gồm XAI, P1, độ trễ, âm khó, thiếu HTML và chất lượng xác suất. Giữ test đóng đến khi có phê duyệt riêng.

## [Lượt 016](../../../../reports/kaggle-016.md) · Thành phần của L07

- [x] L07a Kiểm nguồn, SHA, giao nhóm, giới hạn T019 và nguồn xác nhận.
- [x] L07b Fit B1, hiệu chuẩn riêng, chọn ngưỡng và đo đối chiếu 1%.
- [x] L07c Phát lại B3, trừ ngân sách FP dự phòng, khóa và kiểm cặp sau khi nạp lại.
- [x] L07d Xuất kết quả, đối chiếu số đếm, cập nhật hai nhật ký.
- [ ] L07e Xác nhận trên nhóm mới đủ điều kiện quốc tế, Việt Nam và toàn tuyến. Không dùng lại validation.

## Lượt 017 · Đánh giá bản 016 đã khóa

[Bằng chứng Kaggle 017](../../../../reports/kaggle-017.md) · B1 có FPR 42,29% trên PhiUSIIL. Chưa đo được FPR Việt Nam. Giữ test đóng.

- [x] V01 Kiểm kê ba nguồn, quyền, lớp, giao nhóm và khả năng dùng dữ liệu hiện có.
- [x] V02 Rà nguồn bổ sung Việt Nam và quốc tế, khóa phạm vi phép đo.
- [x] V03 Kiểm SHA, tái hiện pilot trên Kaggle, đo độ trễ mô hình và TreeSHAP.
- [x] V04 Đo ngoài nguồn đủ điều kiện, báo mức độc lập và giới hạn.
- [ ] V05 Xác nhận đầy đủ B1, B3, toàn tuyến và Việt Nam trên nhóm mới đủ chuẩn. Đối chiếu L07e, L08.

## Lượt 018 · FPR của B1

[Bằng chứng 018](../../../../reports/kaggle-018.md) · FPR PhiUSIIL 49,20%, giữ mốc 016.

- [x] W01 Kiểm pipeline, phát lại và đo theo nhóm.
- [x] W02 Fit trọng số trên Kaggle và kiểm nạp lại.
- [x] W03 So pilot, chẩn đoán ngoài nguồn và ghi mức thay đổi.
- [x] W04 Rà thêm nguồn xác nhận Việt Nam và bàn giao.
- [ ] W05 Đạt mục tiêu và xác nhận độc lập theo V05 trước khi thay bản 016.

## Lượt 019 · Phân tích lỗi B1

[Bằng chứng 019](../../../../reports/kaggle-019.md) · Path trống làm thay đổi mạnh điểm. Không áp dụng thêm / đơn lẻ. W05 và V05 còn mở.

- [x] D01 Kiểm SHA, phát lại hai bản trên Kaggle.
- [x] D02 Đối chiếu thành phần, nhóm và ngưỡng chéo.
- [x] D03 Kiểm độ nhạy slash theo cặp, nêu giới hạn.
- [x] D04 Rà nguồn Việt Nam và ghi bằng chứng, bàn giao.

## Lượt 020 · Chuẩn hóa root B1

[Bằng chứng 020](../../../../reports/kaggle-020.md) · PhiUSIIL FPR 1,46%, recall 76,28%. B3 bất biến. N05 và V05 còn mở.

- [x] N01 Khóa dữ liệu, đối chiếu đủ biểu diễn trước và sau.
- [x] N02 Kiểm train và inference dùng cùng quy tắc, B3 bất biến.
- [x] N03 Fit, hiệu chuẩn, khóa và kiểm nạp lại trên Kaggle.
- [x] N04 Đo theo nhóm, kiểm cặp và bàn giao.
- [ ] N05 Xác nhận độc lập đạt theo V05 trước tích hợp.

## Lượt 021 · Tăng recall B1

[Bằng chứng 021](../../../../reports/kaggle-021.md) · B đạt 87,80% recall trên validation, 78,26% trên PhiUSIIL. R05 và V05 còn mở.

- [x] R01 Kiểm khóa, phát lại 020 và phân tích FN.
- [x] R02 Fit ba cấu hình, xuất đường học và đối chiếu ngân sách.
- [x] R03 Chọn trên validation, nạp lại, kiểm cặp và B3.
- [x] R04 Đo ngoài nguồn, ghi chỉ số và bàn giao.
- [ ] R05 Đạt recall ≥ 80%, FPR < 2% trên xác nhận mới theo V05.

## Lượt 022 · Ghép điểm B1

[Bằng chứng 022](../../../../reports/kaggle-022.md) · Validation 802/910 TP và 60/3.090 FP. Chưa đủ 90%. F05 và V05 còn mở.

- [x] F01 Phát lại 021 và đếm bất đồng theo nhóm.
- [x] F02 Fit bảy cấu hình logistic trên calibration, so đối chứng ở hai trần FP.
- [x] F03 Khóa ứng viên, kiểm nạp lại, cặp URL và B3.
- [x] F04 Báo kết quả, giới hạn và bàn giao.
- [ ] F05 Xác nhận mới đủ lớp đạt recall ≥ 90%, FPR < 2% theo SC-022 và V05.

## Lượt 023 · Dương khó ngoài fold

[Bằng chứng 023](../../../../reports/kaggle-023.md) · Giữ [baseline 022](baseline-b1.json). H2 đạt 802/910 TP, 61/3.090 FP. H05 và V05 còn mở.

- [x] H01 Khóa baseline 022 và tái lập 021/022.
- [x] H02 Dự đoán ngoài fold theo nhóm chỉ trên train, kiểm độ phủ và phân bố.
- [x] H03 Fit H2, H4, H2N trên Kaggle và khóa theo validation.
- [x] H04 So FN chung, FP, cặp URL, B3, ngoài nguồn và bàn giao.
- [ ] H05 Đạt recall ≥ 90%, FPR < 2% trên xác nhận mới đủ điều kiện V05.

## Lượt 024 · Nhãn và đặc trưng B1

- [x] A01 Tái tạo mẫu khó, kiểm nhãn nguồn và mâu thuẫn biểu diễn.
- [x] A02 Kiểm đặc trưng S, L, SL nhất quán khi fit và suy luận.
- [x] A03 Fit trên Kaggle, khóa ứng viên và kiểm bất biến B3.
- [x] A04 So 022, đo ngoài nguồn và bàn giao.
- [ ] A05 Xác nhận mới đạt recall ≥ 90%, FPR < 2% theo V05.

[Bằng chứng 024](../../../../reports/kaggle-024.md) · [Nhãn](../../../../reports/kaggle-024/label_audit.csv) · [Kết quả](../../../../reports/kaggle-024/metrics.csv). L đạt 806/60 validation, thiếu 13 TP. Giữ 022, B3 và test đóng.

## Lượt 025 · N-gram riêng từng thành phần

- [x] N01 Phát lại 022 và so ngoài fold theo nhóm, độ dài host.
- [x] N02 Kiểm định tuyến biến của LS, LT và tính nhất quán suy luận.
- [x] N03 Fit, so ngân sách FP, khóa ứng viên và kiểm B3 trên Kaggle.
- [x] N04 Đo ngoài nguồn, báo cáo và cập nhật hai nhật ký.
- [ ] N05 Đạt recall ≥ 90%, FPR < 2% trên xác nhận mới đủ điều kiện V05.

[Bằng chứng 025](../../../../reports/kaggle-025.md) · [Fold](../../../../reports/kaggle-025/folds.csv) · [Kết quả](../../../../reports/kaggle-025/metrics.csv). LS 801/59, LT 799/60. Giữ 022, B3 và test đóng.

## Lượt 026 · Tách hostname và path

- [x] U01 Dựng lại URL, kiểm hash và ánh xạ tách kênh.
- [x] U02 So ba fold và nhóm hostname, kiểm nhất quán suy luận.
- [x] U03 Fit trên Kaggle, kiểm ExtraTrees và B3, khóa ứng viên.
- [x] U04 Báo cáo đánh giá sau khóa, bằng chứng và hai nhật ký.
- [ ] U05 Đạt recall ≥ 90%, FPR < 2% trên xác nhận mới theo V05.

[Bằng chứng 026](../../../../reports/kaggle-026.md) · [Fold](../../../../reports/kaggle-026/folds.csv) · [Kết quả](../../../../reports/kaggle-026/metrics.csv). P đạt 800/61, thiếu 19 TP. Giữ 022, B3 và test đóng.

## Lượt 027 · Kết hợp ba thành phần

- [x] J01 Kiểm khóa và phát lại 022, 026.
- [x] J02 Đếm bất đồng ngoài fold, TP cứu và FP mới.
- [x] J03 Fit bốn lớp kết hợp, kiểm suy luận, khóa ứng viên và kiểm B3.
- [x] J04 Đo ngoài nguồn, đối chiếu log và bàn giao.
- [ ] J05 Xác nhận mới đạt recall ≥90% và FPR <2% theo V05.

[Bằng chứng 027](../../../../reports/kaggle-027.md) · [Bất đồng](../../../../reports/kaggle-027/folds.csv) · [Kết quả](../../../../reports/kaggle-027/metrics.csv). AVG đạt 810/61, thiếu 9 TP. Giữ 022, B3 và test đóng.

## Lượt 028 · Độ ổn định ngoài fold

- [x] K01 Kiểm hash và phát lại 022, AVG và B3.
- [x] K02 Chứng minh tách nhóm và bao phủ ngoài fold.
- [x] K03 Fit lại cả calibration, khóa ngưỡng trước chấm và kiểm hai ngân sách.
- [x] K04 Đối chiếu ghép cặp, log, kết quả và bàn giao.
- [ ] K05 Xác nhận mới đạt recall ≥90%, FPR <2% theo V05.

[Bằng chứng 028](../../../../reports/kaggle-028.md) · [Chia nhóm](../../../../reports/kaggle-028/splits.csv) · [Kết quả](../../../../reports/kaggle-028/metrics.csv). AVG 85,87% recall và 1,85% FPR, 0/5 fold đạt cả hai. Giữ 022, B3 và test đóng.

## Lượt 029 · Chẩn đoán FN

- [x] D2901 Tái lập 028 trên Kaggle và kiểm B3.
- [x] D2902 Phân nhóm FN, độ phủ, khoảng ngưỡng và bất đồng.
- [x] D2903 Đối chiếu ngân sách, báo cáo và bàn giao.
- [ ] D2904 Đạt recall ≥90%, FPR <2% trên xác nhận mới theo V05.

[Bằng chứng 029](../../../../reports/kaggle-029.md) · [Chẩn đoán](../../../../reports/kaggle-029/diagnosis.csv). 2.995 FN chung, chưa đạt recall. Giữ 022, B3 và test đóng.

## Lượt 030 · Giá trị feature

- [x] F3001 Kiểm cặp giao thức và tái lập đối chứng.
- [x] F3002 Học lại MASK và NEUTRAL ngoài fold, kiểm B3.
- [x] F3003 Đo độ nhạy từng cột và giải thích FN, FP.
- [x] F3004 Báo cáo, xác minh và bàn giao.
- [ ] F3005 Đạt recall ≥90%, FPR <2% trên xác nhận mới V05.

[Bằng chứng 030](../../../../reports/kaggle-030.md) · [28 biến](../../../../reports/kaggle-030/features.md). Bỏ giao thức giảm TP. Giữ 022, B3 và test đóng.

## Lượt 031 · Đối chứng path

- [x] F3101 Tái lập 028 và kiểm trọng số, B3.
- [x] F3102 Train bốn cấu hình trên năm fold và đo tín hiệu thay thế.
- [x] F3103 So ghép cặp, phân nhóm, xác minh và bàn giao.
- [ ] F3104 Xác nhận mới đạt recall ≥90%, FPR <2% theo V05.

[Bằng chứng 031](../../../../reports/kaggle-031.md) · [Kết quả](../../../../reports/kaggle-031/pooled.csv). Giữ hai biến, baseline 022, B3 và test đóng.

## Lượt 032 · Trọng số ngoài gốc

- [x] F3201 Kiểm hash, replay, tái lập FULL và cách ly nhóm.
- [x] F3202 Train hai chính sách, lưu tham số, log, CSV, kiểm số đếm và CI.
- [x] F3203 Phân tích các lát, cập nhật báo cáo và hai nhật ký.
- [ ] F3204 Đạt recall ≥90% với FPR <2% ngoài fold trên AVG.

[Bằng chứng 032](../../../../reports/kaggle-032.md) · [CSV](../../../../reports/kaggle-032/pooled.csv). Giữ x3, 022 và B3. Chưa đạt F3204 và V05.

## Lượt 033 · Chẩn đoán theo giao thức

- [x] F3301 Tái lập FULL x3, 022, B3 và hai nhóm lỗi 032.
- [x] F3302 Đo độ phủ, tác động từng thành phần, kiểm số đếm.
- [x] F3303 Ghi CSV, bằng chứng và hai nhật ký.
- [ ] F3304 AVG đạt recall ≥90% với FPR <2% ngoài fold.

[Bằng chứng 033](../../../../reports/kaggle-033.md) · [CSV](../../../../reports/kaggle-033/diagnostic_summary.csv). Tái lập 032, chưa đạt F3304 và V05.

## Lượt 034 · Che HTTPS riêng cho SVM

- [x] F3401 Tái lập FULL, kiểm SHA, x3, B3 và chia nhóm.
- [x] F3402 Học đối chứng, kiểm đầu vào và điểm cây, xuất lịch sử và CSV.
- [x] F3403 So sai số ghép cặp và cập nhật hai nhật ký.
- [ ] F3404 AVG đạt recall ≥90%, FPR <2% OOF.

[Bằng chứng 034](../../../../reports/kaggle-034.md) · [CSV](../../../../reports/kaggle-034/pooled.csv). Giữ FULL x3, chưa đạt F3404 và V05.

## Lượt 035 · Độ phủ dữ liệu

- [x] F3501 Tái lập FULL, B3, trọng số và chia nhóm.
- [x] F3502 Kiểm độ phủ 32 ô, 28 biến và n-gram theo fold, đối chiếu tổng OOF.
- [x] F3503 Ghi bằng chứng, giới hạn và hai nhật ký.
- [ ] F3504 AVG đạt recall ≥90%, FPR <2% ngoài fold.

[Bằng chứng 035](../../../../reports/kaggle-035.md) · [CSV](../../../../reports/kaggle-035/support.csv). Giữ FULL x3, chưa đạt F3504 và V05.

## Lượt 036 · Thiên lệch dữ liệu và nguồn

- [x] F3601 Kiểm nguồn, nhãn và trùng biểu diễn train.
- [x] F3602 Tái lập FULL và đo phân bố, lỗi cùng khả năng phân biệt đợt lấy mẫu ngoài fold.
- [x] F3603 Báo cáo CSV, giới hạn và hai nhật ký.
- [ ] F3604 AVG đạt recall ≥90%, FPR <2% OOF.
- [ ] F3605 Kiểm chứng chéo giữa các nguồn thu thập độc lập có provenance.

[Bằng chứng 036](../../../../reports/kaggle-036.md) · [CSV](../../../../reports/kaggle-036/cohorts.csv). Chưa đạt F3604 và V05. F3605 thiếu nguồn độc lập có thông tin xuất xứ từng mẫu.

## Lượt 037 · Kiểm kê Kaggle

- [x] F3701 Tìm và phân loại nguồn, ưu tiên Việt Nam.
- [x] F3702 Kiểm tĩnh dữ liệu phát triển trên Kaggle, lưu bằng chứng.
- [x] F3703 Tách danh mục, báo cáo và hai nhật ký.
- [ ] F3704 Có tập bổ sung đủ điều kiện nhập train.
- [ ] F3705 Có tập xác nhận Việt Nam mới độc lập đủ hai lớp theo V05.

[Bằng chứng 037](../../../../reports/kaggle-037.md) · [CSV](../../../../reports/kaggle-037/screen.csv). F3704 và F3705 còn mở. Chỉ tách danh mục, chưa duyệt hàng dữ liệu.

## Lượt 038 · Kiểm toán tính tương thích

- [x] F3801 Kiểm kê phiên bản, metadata và quyền truy cập ba nguồn.
- [x] F3802 Kiểm nghiệm các gói phát triển truy cập được trên Kaggle.
- [x] F3803 Lập bảng từng feature, phân loại khả năng ghép và cập nhật nhật ký.
- [ ] F3804 Xác minh trực tiếp hàng và giao nhóm Content Study khi có quyền.
- [ ] F3805 Kiểm trùng toàn phạm vi và tương thích trước khi ghép thực tế.

[Bằng chứng 038](../../../../reports/kaggle-038.md) · [Ma trận](../../../../reports/kaggle-038/compatibility.csv). Chưa có quyền đọc hàng Content Study, chưa đủ khóa ghép toàn nguồn.

## Lượt 039 · Chuẩn hóa hostname

- [x] F3901 Tái lập train, kiểm khóa nhóm và chuẩn hóa 9 cột.
- [x] F3902 Kiểm giao miền, lặp và xung đột đầu vào.
- [x] F3903 Dựng hai ma trận riêng trên Kaggle và xác minh thống kê.
- [x] F3904 Báo cáo, bằng chứng và hai nhật ký.

[Bằng chứng 039](../../../../reports/kaggle-039.md) · [Kiểm giao](../../../../reports/kaggle-039/overlap.json) · [Bảng feature](../../../../reports/kaggle-039/features.csv). Kaggle 153887781 v1 hoàn tất. Chưa fit hoặc thay baseline.

## Lượt 040 · Đối chứng nguồn

- [x] F4001 Xác minh 039 và cách ly nhóm giữa ba phần.
- [x] F4002 Kaggle 3 phương án × 5 fold, log quá trình fit.
- [x] F4003 Kiểm confusion matrix, hiệu chuẩn và ảnh hưởng hàng lặp.
- [x] F4004 Bằng chứng, giới hạn, hai nhật ký và kiểm thử.

[Báo cáo 040](../../../../reports/kaggle-040.md) · [Theo nguồn và fold](../../../../reports/kaggle-040/metrics.csv) · [Lịch sử](../../../../reports/kaggle-040/history.csv). Kaggle 153972856 v1 hoàn tất 15 lần fit. Chưa đạt hai chỉ tiêu, chưa xác nhận độc lập.

## Lượt 041 · Trọng số theo nguồn

- [x] F4101 Tái lập split và đối chứng tự nhiên 040.
- [x] F4102 Kiểm tổng trọng số, chạy 2 × 5 fold Kaggle.
- [x] F4103 So điểm từng mô hình, ngưỡng và thay đổi quyết định theo nguồn.
- [x] F4104 Kiểm thử, báo cáo và cập nhật hai nhật ký.

[Báo cáo 041](../../../../reports/kaggle-041.md) · [Trọng số](../../../../reports/kaggle-041/splits.csv) · [Metrics](../../../../reports/kaggle-041/metrics.csv) · [Điểm](../../../../reports/kaggle-041/profiles.csv). Kaggle 153975340 v1 hoàn tất, tái lập 040, chưa đạt mục tiêu.

## Lượt 042 · Hiệu chuẩn 50/50

- [x] F4201 Kiểm split, điểm chung và đối chứng tự nhiên khớp 041.
- [x] F4202 Kaggle 5 cặp nền và 10 lần hiệu chuẩn, kiểm tổng trọng số.
- [x] F4203 So chất lượng xác suất, quyết định và nhóm khó theo nguồn.
- [x] F4204 Kiểm thử, bằng chứng và hai nhật ký.

[Báo cáo 042](../../../../reports/kaggle-042.md) · [SHA điểm, trọng số](../../../../reports/kaggle-042/splits.csv) · [Metrics](../../../../reports/kaggle-042/metrics.csv). Kaggle 153991310 v1 hoàn tất 5 cặp nền và 10 lần hiệu chuẩn, khớp 041, chưa đạt mục tiêu.

## Lượt 043 · Trở lại B1 đầy đủ

- [x] F4301 Rà 001–042 theo phạm vi đánh giá và chọn cặp đối chiếu.
- [x] F4302 Kaggle tái lập 5 fold, trọng số, số đếm và kiểm B3.
- [x] F4303 Phân rã lỗi chung, bất đồng và đối chiếu theo tầng.
- [x] F4304 Kiểm thử, báo cáo và hai nhật ký.

[Tổng kết 001–042](../../../../reports/ml-review-001-042.md) · [Báo cáo 043](../../../../reports/kaggle-043.md) · [Đối chứng theo tầng](../../../../reports/kaggle-043/matched.csv). Kaggle 154005262 v1 tái lập 032 FULL và 2.995 FN chung, chưa có xác nhận độc lập mới.

## Lượt 044 · Kiểm tra n-gram và đuôi miền

- [x] F4401 Khôi phục và kiểm đếm n-gram chạm đuôi theo khóa train.
- [x] F4402 Kaggle tái lập 043 và đo sức hỗ trợ theo nhóm fit.
- [x] F4403 Kiểm độ nhạy, FN/TP cùng tầng và thay đổi quyết định.
- [x] F4404 Kiểm thử, báo cáo và cập nhật hai nhật ký.

[Báo cáo 044](../../../../reports/kaggle-044.md) · [Độ phổ biến](../../../../reports/kaggle-044/support_summary.csv) · [Tác động](../../../../reports/kaggle-044/pooled.csv). Kaggle 154052562 v1 hoàn tất, tái lập 043. Chưa có xác nhận độc lập mới.

## Lượt 045 · Bổ sung B3

- [x] F4501 Kiểm khóa và tái lập B1, B3.
- [x] F4502 Kaggle đối chiếu quyết định ghép cặp và thiếu HTML.
- [x] F4503 Kiểm lỗi chung, khoảng theo nhóm và ngân sách FP.
- [x] F4504 Kiểm thử, báo cáo và cập nhật hai nhật ký.

[Báo cáo 045](../../../../reports/kaggle-045.md) · [Quyết định](../../../../reports/kaggle-045/metrics.csv) · [Lỗi](../../../../reports/kaggle-045/errors.csv). Kaggle 154061966 v1 hoàn tất, B3 bắt 65/115 FN của B1. OR vượt trần FP, chưa có xác nhận độc lập mới.

## Lượt 046 · Ghép điểm B1 và B3

- [x] F4601 Kiểm nguồn và tách nhóm hai tầng.
- [x] F4602 Kaggle học điểm ngoài fold và Logistic, chốt ngưỡng riêng.
- [x] F4603 So ba trọng số và các đối chứng, kiểm bất đồng, coverage và khoảng theo nhóm.
- [x] F4604 Bằng chứng, kiểm thử và hai nhật ký.

[Báo cáo 046](../../../../reports/kaggle-046.md) · [Kaggle 154069560 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-score-fusion-046/versions/1) COMPLETE · 20 cặp ngoài nhóm, 141 test đạt. 50/50 đạt 85,11% / 1,987% gộp, vượt 2% ở ba fold. Chưa đạt G2.

## Lượt 047 · Độ ổn định B1 + B3

- [x] F4701 Khóa nguồn, cách chia và kiểm tách nhóm.
- [x] F4702 Chạy Kaggle và đối chiếu 046 ở 2%.
- [x] F4703 Đo biến động qua năm seed, chênh lệch ngân sách và thiếu HTML.
- [x] F4704 Kiểm thử, lưu báo cáo, cập nhật hai nhật ký.

[Báo cáo 047](../../../../reports/kaggle-047.md) · [Kaggle 154075280 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-fusion-stability-047/versions/1) COMPLETE · 30 cặp, khớp 046, 146 kiểm thử đạt. Ở 1,5%, cả hai đạt 5/5 lần chia gộp, vẫn có fold vượt 2%. Chưa đủ G2.

## Lượt 048 · Ngưỡng và nhóm website

- [x] F4801 Tái hiện hash và quyết định tổng hợp 047.
- [x] F4802 Kaggle kiểm hai phép bootstrap riêng ở 1,5%.
- [x] F4803 Đo tập trung FP, tái diễn và độ nhạy từng fold.
- [x] F4804 Kiểm thử, báo cáo và hai nhật ký.

[Báo cáo 048](../../../../reports/kaggle-048.md) · [Kaggle 154077027 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-fpr-diagnosis-048/versions/1) COMPLETE · 25 fold khớp 047, 151 kiểm thử đạt. 9/11 trường hợp vi phạm nhạy hơn với ngưỡng. Chưa đủ G2.

## Lượt 049 · Bootstrap Median Threshold

- [x] F4901 Khóa thiết kế và kiểm hash, đối chứng 048.
- [x] F4902 Chạy Kaggle, so trung vị và kiểm ngân sách 1,5%.
- [x] F4903 Đo độ ổn định, Recall và báo nhầm lặp lại.
- [x] F4904 Kiểm thử, báo cáo và hai nhật ký.

[Báo cáo 049](../../../../reports/kaggle-049.md) · [Kaggle 154082306 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-bootstrap-median-049/versions/1) COMPLETE · 25 fold khớp 048, 156 kiểm thử đạt. Số fold vượt FPR không giảm. Giữ đối chứng 047, chưa đủ G2.

## Lượt 050 · Điều tra báo nhầm dai dẳng

- [x] F5001 Khớp nhóm, ngưỡng, số đếm và lỗi lặp.
- [x] F5002 Đối chiếu hai tỷ lệ và đóng góp điểm.
- [x] F5003 Kiểm SHAP, đặc trưng đối chứng, dấu hiệu nhãn và giới hạn.
- [x] F5004 Kiểm thử, báo cáo và hai nhật ký.

[Báo cáo 050](../../../../reports/kaggle-050.md) · [Kaggle 154112245 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-persistent-fp-050/versions/1) COMPLETE · 25 fold khớp 048, 161 kiểm thử đạt. 57 nhóm lặp cùng hàng, 42 nhóm chung. Chưa đủ G2.

## Lượt 051–057 · Lỗi chung và feature

- [x] F51 Phân tích FN chung và đối chiếu FP 050.
- [x] F52 Kiểm 62 cột và hành vi trích xuất.
- [x] F53 Phân loại ứng viên và khóa thiết kế.
- [x] F54 Kiểm độ phủ, rò rỉ và nhất quán.
- [x] F55 So riêng từng nhóm.
- [x] F56 Kiểm kết hợp nếu đủ điều kiện.
- [x] F57 Kiểm ổn định và thiên lệch.

[051–052 · Kaggle 154122760 v1](../../../../reports/kaggle-051.md) · Đã kiểm vector và fixture, chưa đối chiếu toàn bộ HTML.

[053–057 · Kaggle 154126934 v1](../../../../reports/kaggle-055.md) · 9 biến từ vector, 150 lần fit CatBoost. 167 kiểm thử đạt. B+C 25/75 tăng 0,041 điểm Recall, chưa ổn định theo nhóm. Phần tái trích xuất HTML mới kiểm một tệp, chưa thử các biến cần DOM toàn pilot. Chưa đạt G2.

## Lượt 058 · Kiểm soát thiên lệch HTTPS và cấu trúc URL

- [x] F5801 Khóa ngưỡng, kiểm hash chia nhóm và đối chứng 047.
- [x] F5802 Kaggle cân bằng B1 trong phần học và dùng chung B3.
- [x] F5803 Kiểm độ phủ, chênh lệch có điều kiện, hiệu năng và lỗi ưu tiên.
- [x] F5804 Kiểm thử, CSV, báo cáo và hai nhật ký.

[Báo cáo 058](../../../../reports/kaggle-058.md) · [Kaggle 154131814 v2](https://www.kaggle.com/code/thomastedison/phisinglenai-url-bias-058/versions/2) COMPLETE. 174 kiểm thử đạt. Các ngưỡng số và kết quả chấm gốc khớp 047. Chênh lệch sát ngưỡng trên phần tune đã đo riêng. Giữ cấu hình gốc, chưa đủ G2.

## Lượt 059 · Độ phủ DOM

- [x] F5901 Xác minh nguồn, chỉ mục pilot train và bốn nhóm 058.
- [x] F5902 Trích xuất tín hiệu điều hướng và quan hệ form từ HTML gốc.
- [x] F5903 Kaggle kiểm độ phủ theo nhóm, nhãn và giới hạn.
- [x] F5904 Kiểm thử, CSV và hai nhật ký.

[Báo cáo 059](../../../../reports/kaggle-059.md) · [Kaggle 154138895 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-dom-coverage-059/versions/1) COMPLETE. 187 kiểm thử đạt. 21 biến, 10.787 hàng đủ HTML, bốn nhóm khớp 058. Trích xuất cục bộ sau lỗi kết nối nguồn Kaggle, kiểm toán trên Kaggle. Không fit hay xét G2.

## Lượt 060 · Đối chứng DOM

- [x] F6001 Kiểm ma trận 059, ngưỡng 047 và 051, hash split.
- [x] F6002 Fit bốn cấu hình, ghi lịch sử và chỉ số từng tuyến.
- [x] F6003 Kiểm bốn nhóm URL và tái hiện lỗi chung 051.
- [x] F6004 Kiểm thử, báo cáo, hai nhật ký và quyết định.

[Báo cáo 060](../../../../reports/kaggle-060.md) · [Kaggle 154140672 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-dom-ablation-060/versions/1) COMPLETE. 193 kiểm thử đạt. Khớp split và kết quả held gốc 047/051. W25 Navigation 84,864% / 1,517%, 9/25 fold tune ngoài ngân sách. Không thay baseline, không xét G2.

## Lượt 061 · Từng biến Navigation

- [x] F6101 Xác minh SHA, split, ngưỡng và replay hai đối chứng 060.
- [x] F6102 Fit thêm và bỏ từng biến trên 25 fold Kaggle.
- [x] F6103 Phân tích lỗi 051, nhóm URL, biên tune và phụ thuộc điều hướng.
- [x] F6104 Kiểm thử, báo cáo và hai nhật ký.

[Báo cáo 061](../../../../reports/kaggle-061.md) · [Kaggle 154146788 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-navigation-061/versions/1) COMPLETE. 198 kiểm thử đạt. Khớp hai đối chứng 060. usable_links và internal_ratio đạt tiêu chí đóng góp, chưa cấu hình nào qua toàn bộ điều kiện. Xem [bàn giao](../../../next_turn/2026-12-23-061-navigation.md) và [bài học](../../../rut_kinh_nghiem/2026-12-23-061-navigation.md).

## Lượt 062 · Cặp liên kết và phân khoảng

- [x] F6201 Kiểm mã hóa, ngưỡng, chữ ký, split và ba đối chứng 061.
- [x] F6202 Chạy chín cấu hình và lưu lịch sử Kaggle.
- [x] F6203 Đánh giá ngoài fold, lỗi 051, nguy cơ phụ thuộc dữ liệu.
- [x] F6204 Kiểm thử, báo cáo và cập nhật hai nhật ký.

[Báo cáo 062](../../../../reports/kaggle-062.md) · [Kaggle 154149627 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-link-bins-062/versions/1) COMPLETE. 203 kiểm thử đạt. Khớp ba đối chứng 061. W25 phân khoảng và tỷ lệ tách thiếu 84,775% / 1,535%, 8/25 fold tune không giữ ngân sách. Xem [bàn giao](../../../next_turn/2026-12-23-062-link-bins.md) và [bài học](../../../rut_kinh_nghiem/2026-12-23-062-link-bins.md).

<a id="lộ-trình-063070"></a>

## Lộ trình 063–072

- [x] F6301 Khóa split, ngưỡng và phát lại ba đối chứng 062 trên Kaggle.
- [x] F6302 Tách trạng thái đích, kiểm dấu hiệu chất lượng HTML và bốn nhóm URL.
- [x] F6303 Ghép tầng, kiểm độ phủ, thay đổi theo nhãn và độ nhạy theo nhóm.
- [x] F6304 Kiểm thử, báo cáo, giới hạn và hai nhật ký.
- [x] F6401 Tái hiện 051 và 063, kiểm ngưỡng, split, 327 hàng và 206 nhóm.
- [x] F6402 Phân tầng liên kết, bốn nhóm URL và tín hiệu 063.
- [x] F6403 Ghép ba phía, kiểm độ phủ, khoảng cách ngưỡng và SHAP ngoài fold.
- [x] F6404 Ghi giới hạn, bằng chứng, kiểm thử và hai nhật ký.
- [x] F6501 Rà trùng giao diện và cụm HTML.
- [x] F6502 Đối chứng không query, trọng số theo cụm và độ nhạy với mười nhóm lớn nhất theo 064.
- [x] F6503 Kiểm giao learn–held và độ nhạy khi tách nhóm theo khung DOM.
- [x] F6504 Kiểm thử, kết luận, giới hạn và hai nhật ký.
- [x] F6601 Replay B1 022 trên PhiUSIIL và RMIT, kiểm số đếm và bất định.
- [x] F6602 Kiểm hai chiều hostname PhreshPhish và PhishVN ở ngưỡng 040.
- [ ] F6603 Chấm B3 và tuyến kết hợp trên nguồn HTML độc lập khi có nguồn đủ điều kiện.
- [x] F6604 Đo riêng dịch chuyển thời gian và ngôn ngữ trong pilot train, giữ ngưỡng 047.
- [x] F6605 Kiểm thử, ma trận độ phủ, giới hạn, hai nhật ký và bằng chứng.
- [x] F6701 Cân bằng ngôn ngữ và HTTPS × gốc/ngoài gốc trên learn.
- [x] F6801 Kiểm độ phủ, trùng lặp và tách từng cờ bất đồng thương hiệu.
- [x] F6802 Ghép B1 gốc với B3 cân bằng URL và đối chiếu 067.
- [x] F6803 Báo kết quả, kiểm thử và cập nhật hai nhật ký.
- [x] F6901 Kiểm chia nhóm lồng nhau, độ phủ dự đoán và bộ lọc nhãn nghi nhiễu.
- [x] F6902 So ba phương án học mẫu khó với gốc, hoán vị và cờ tiêu đề 068.
- [x] F6903 Kiểm ngưỡng, số đếm, kiểm thử, bằng chứng và hai nhật ký.
- [x] F7001 Kiểm kê và đối chiếu các mốc B1 022.
- [x] F7002 Kiểm nhóm giao, đo tuyến ghép giữ B3 theo fold.
- [x] F7003 Đường học, kiểm thử và hai nhật ký.
- [ ] F7004 Hoãn ghép theo độ tin cậy đến khi đánh giá kết quả quy mô.
- [x] F7101 Xác minh HTML train và loại giao nhóm, khung DOM.
- [x] F7102 Đo đường học B3 và ghép với B1 mở rộng 070.
- [x] F7103 Kiểm thử, báo cáo và hai nhật ký.
- [ ] F7104 Hoãn tối ưu hyperparameter và calibration trong fold nội bộ, chốt pipeline và SHA trước xác nhận.
- [ ] F6G2 Kiểm T019 và xác nhận độc lập một lần khi đủ điều kiện Phase 6.

[Báo cáo 063](../../../../reports/kaggle-063.md) · [Kaggle 154153159 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-link-diagnosis-063/versions/1) COMPLETE. 208 kiểm thử đạt. Khớp ba đối chứng 062. Ghép được 709/723 trang thiếu đích ít dấu hiệu HTML thiếu. Không xác định được lỗi thu thập từ snapshot tĩnh. [Bàn giao](../../../next_turn/2026-12-23-063-link-diagnosis.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-063-link-diagnosis.md).

[Báo cáo 064](../../../../reports/kaggle-064.md) · [Kaggle 154155154 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-miss-audit-064/versions/1) COMPLETE. 213 kiểm thử đạt. Ghép ba phía đủ 327 hàng trên 22 tầng. 272 hàng xa cả hai ngưỡng, 18 hàng giao 723 trang của 063. [Bàn giao](../../../next_turn/2026-12-23-064-miss-audit.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-064-miss-audit.md).

[Báo cáo 065](../../../../reports/kaggle-065.md) · [Kaggle 154162808 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-template-audit-065/versions/1) COMPLETE. 218 kiểm thử đạt. Khớp 064, ghép không query 324/327 hàng, 194 khung DOM xuyên nhóm. Đã đo lại 25 fold sau gộp. [Bàn giao](../../../next_turn/2026-12-23-065-template-audit.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-065-template-audit.md).

[Báo cáo 066](../../../../reports/kaggle-066.md) · [URL 154214728 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-url-transfer-066/versions/1) và [HTML 154215160 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-html-shift-066/versions/1) COMPLETE. 223 kiểm thử đạt. Khớp 022, 040 và 065. F6603 thiếu nguồn HTML ngoài tương thích. [Bàn giao](../../../next_turn/2026-12-23-066-cross-source.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-066-cross-source.md).

[Báo cáo 067](../../../../reports/kaggle-067.md) · [Kaggle 154246502 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-language-url-067/versions/1) COMPLETE. 150 lần fit, 230 kiểm thử đạt. Giữ W25 gốc, chưa đạt 90%. [Bàn giao](../../../next_turn/2026-12-23-067-language-url.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-067-language-url.md).

[Báo cáo 068](../../../../reports/kaggle-068.md) · [Kaggle 154273233 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-brand-068/versions/1) COMPLETE. 241 kiểm thử đạt. Đối chứng khớp 067, W25 cờ tiêu đề 84,077% / 1,772%. Giữ W25 gốc. [Bàn giao](../../../next_turn/2026-12-23-068-brand.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-068-brand.md).

[Báo cáo 069](../../../../reports/kaggle-069.md) · [Kaggle 154276317 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-hard-mining-069/versions/1) COMPLETE. 248 kiểm thử đạt, 75 fold nội bộ. W25 học hai lớp khó 83,919% / 1,635%, 8/25 fold FPR ≥2%. [Bàn giao](../../../next_turn/2026-12-23-069-hard-mining.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-069-hard-mining.md).

[Báo cáo 070](../../../../reports/kaggle-070.md) · [Đường học 154391156 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-learning-curve-070/versions/1) và [kiểm tra 022 154391621 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-replay-070/versions/1) COMPLETE. 252 kiểm thử đạt. W50 mốc 77.243 đạt 84,938% / 1,471%. B1 fit lại lệch một TP so artifact ở validation 011. [Bàn giao](../../../next_turn/2026-12-23-070-learning-curve.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-070-learning-curve.md).

- [x] F7100 [Đối chứng pilot 071](../../../../reports/kaggle-071.md) · [Kaggle 154407456 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-pilot-curve-071/versions/1) COMPLETE. 257 kiểm thử đạt. Khớp 070 ở cả 25 fold. W50 84,938% / 1,471%. [Mở rộng 154442985 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-html-scale-071/versions/1) COMPLETE. 259 kiểm thử đạt. W50 50.003 đạt 85,446% / 1,289%, 4/25 fold FPR ≥ 2%. Giữ test đóng. [Bàn giao](../../../next_turn/2026-12-23-071-html-scale.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-23-071-html-scale.md).

## Lộ trình 072–074

- [x] F7201 Kiểm lại SHA 071, 25 fold, ngưỡng và số đếm.
- [x] F7202 Đếm FN theo seed, giao lỗi và độ nhạy với mốc đầy đủ.
- [x] F7203 Đối chiếu ba nhóm và kiểm tín hiệu ngoài 62 biến.
- [x] F7204 Kiểm thử, bằng chứng, nhật ký và giới hạn.
- [x] F7301 Đăng ký kiểm nội dung, mục đích trang và hành vi yêu cầu thông tin theo kết quả 072.
- [x] F7401 Đã rà Phase 6, T019, XAI và 004. Chưa đủ điều kiện mở.

[Báo cáo 072](../../../../reports/kaggle-072.md) · [Kaggle 154495443 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-https-misses-072/versions/1) COMPLETE. 263 kiểm thử đạt. Khớp 25 fold 071, 343 FN liên tục, 209 lỗi chung liên tục. [Bàn giao](../../../next_turn/2026-12-24-072-https-misses.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-24-072-https-misses.md).

## SC-073

- [x] F7302 Xác minh HTML train, ma trận và độ phủ.
- [x] F7303 Replay 072 và đối chứng bốn khối, kết hợp, kiểm tra ngưỡng và nhóm.
- [x] F7304 Phân tích nhóm lỗi, nguy cơ báo nhầm, cập nhật hai nhật ký và bằng chứng.

[Báo cáo 073](../../../../reports/kaggle-073.md) · [Kaggle 154576328 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-content-073/versions/1) COMPLETE. 270 kiểm thử đạt. 150 fit đối chứng, W50 pilot ghép 85,492% / 1,374%. FPR ngoài tiếng Anh 2,118%. [Bàn giao](../../../next_turn/2026-12-24-073-content.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-24-073-content.md).

## SC-074

- [x] F7402 Kiểm bằng chứng 071–073, giới hạn và độ nhạy theo nhóm.
- [x] F7403 Rà nguồn, G2, XAI, P1 và Phase 6 theo tuyến.
- [x] F7404 Đối chiếu N01–N06 và ghi quyết định, hai nhật ký cùng kiểm thử.

[Rà soát 074](../../../../reports/ml-readiness-074.md) · [CSV](../../../../reports/ml-readiness-074.csv) · [Bàn giao](../../../next_turn/2026-12-24-074-readiness.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-24-074-readiness.md). Kiểm 35 tệp và 270 kiểm thử đạt. Hoàn thành rà soát. T019, L07e, V05, F6603, F7104, L08 và G2 vẫn mở. Không chuyển Phase 6 hoặc 004. Không train hoặc mở test.

## Lộ trình 075–077

- [x] F7501 Rà nguồn cũ, tìm nguồn Việt Nam hai lớp và kiểm bằng chứng công khai.
- [x] F7502 Phân loại khả năng dùng cho từng tuyến, lập bảng thiếu hụt và kết luận T019.
- [x] F7503 Kiểm tra tài liệu, ghi bằng chứng và hai nhật ký.
- [ ] F76B1 Đăng ký và kiểm fixture P1, E-ID, XAI, dự phòng và p95.
- [ ] F77B1 Rà hiệu chuẩn, khóa bundle và lập quyết định G2 theo bằng chứng.

[075 · Rà soát nguồn](../../../../reports/independent-sources-075.md) · [CSV](../../../../reports/sources-075.csv) · [Metadata](../../../../reports/metadata-075.json) · [Bàn giao](../../../next_turn/2026-12-26-075-sources.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-26-075-sources.md). 270 kiểm thử đạt. Chưa duyệt nguồn nào trong 14 nguồn. T019, V05 và F6603 vẫn mở. Không train hoặc mở test.

## SC-075B

- [x] F75B1 Kiểm nguồn, SHA, ghép ID, giao thức, nhãn và giao nhóm.
- [x] F75B2 Kiểm artifact, replay và so sánh inference trên Kaggle.
- [x] F75B3 Báo bằng chứng, giới hạn, kiểm thử và hai nhật ký.

[Bằng chứng 075B](../../../../reports/kaggle-075b.md) · Kaggle replay và inference v1 hoàn tất, 274 kiểm thử đạt. W50 74,64% Recall và 16,08% FPR trên 4.110 trang. Không đạt G2. [Tiếp nối](../../../next_turn/2026-12-26-075b-compphish.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-26-075b-compphish.md).

## SC-076

- [x] F7601 Xác minh tách nguồn, ngưỡng, replay 022, 066 và 073.
- [x] F7602 Đo cấu trúc URL, độ nhạy HTTPS, chuyển nguồn và phân rã lỗi ngoài fold.
- [x] F7603 Ghi giới hạn, bằng chứng Kaggle, kiểm thử và hai nhật ký. Giữ F76B1 mở.

[076 · Báo cáo](../../../../reports/kaggle-076.md) · [CSV](../../../../reports/kaggle-076/metrics.csv) · [Bàn giao](../../../next_turn/2026-12-26-076-source-fpr.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-26-076-source-fpr.md). 278 kiểm thử đạt. Kaggle v1 hoàn tất. 25 fold khớp, 39 trang hợp lệ bị W50 báo nhầm cả 5 seed. Chưa xác lập nguyên nhân duy nhất, G2 mở.

## SC-077

- [x] F7701 Xác minh pool, replay ngoài fold và ngưỡng.
- [x] F7702 Train bốn cấu hình trên Kaggle và đối chiếu lỗi theo nhóm.
- [x] F7703 Lưu bằng chứng, kiểm thử, cập nhật hai nhật ký và quyết định.

[077 · Báo cáo](../../../../reports/kaggle-077.md) · [CSV](../../../../reports/kaggle-077/summary.csv) · [Bàn giao](../../../next_turn/2026-12-26-077-root-https.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-26-077-root-https.md). Kaggle 155196884 v2 hoàn tất, 284 kiểm thử đạt. ROOT giảm FPR gốc, cả ba phương án giảm Recall chung. Không thay baseline. F76B1, F77B1 và G2 còn mở.

## Lộ trình 078–081

- [x] F7801 Kiểm replay ROOT, pool, cô lập và ngưỡng.
- [x] F7802 Train ba cấu hình, đo độ nhạy và lỗi ngoài fold.
- [x] F7803 Lưu bằng chứng, kiểm thử và hai nhật ký.
- [x] F7901 Đăng ký và đo giá trị từng nhóm feature theo lát cắt.
- [x] F8001 Kiểm chuyển nguồn và báo giới hạn độ phủ.
- [ ] F81B1 Rà điều kiện và nguồn độc lập mới trước khi chấm một lần.

[078 · Báo cáo](../../../../reports/kaggle-078.md) · [CSV](../../../../reports/kaggle-078/summary.csv) · [Bàn giao](../../../next_turn/2026-12-26-078-partial-https.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-26-078-partial-https.md). Kaggle 155207181 v1 COMPLETE, 288 kiểm thử đạt. P05 và P15 giảm độ nhạy nhưng tăng FPR HTTPS gốc. Giữ ROOT. G2, 076B và 077B còn mở.

## SC-079

- [x] F7902 Tái lập ROOT và xác minh cách ly, trọng số, ngưỡng.
- [x] F7903 Train đối chứng bỏ từng nhóm đặc trưng, đo thay đổi lỗi theo cặp.
- [x] F7904 Báo cáo giới hạn, lưu bằng chứng, kiểm thử và hai nhật ký.

[079 · Báo cáo](../../../../reports/kaggle-079.md) · [CSV](../../../../reports/kaggle-079/summary.csv) · [Bàn giao](../../../next_turn/2026-12-26-079-https-root.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-26-079-https-root.md). Kaggle 155209346 v1 COMPLETE. 292 kiểm thử đạt. Bốn phương án giảm FP HTTPS gốc nhất quán nhưng giảm Recall. Giữ ROOT. Chưa đạt G2.

## SC-080

- [x] F8002 Kiểm cache, số đếm và tương thích cột.
- [x] F8003 Ghi bằng chứng, giới hạn, hai nhật ký và kiểm thử.

[080 · Báo cáo](../../../../reports/kaggle-080.md) · [CSV](../../../../reports/kaggle-080/profiles.csv) · [Bàn giao](../../../next_turn/2026-12-26-080-source-cache.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-26-080-source-cache.md). Kaggle 155211862 v1 COMPLETE. 295 kiểm thử đạt. Thiếu âm HTTPS gốc có query, chưa có xác nhận W50 ngoài nguồn hoặc FPR Việt Nam cho B1 đầy đủ.

## SC-081

- [x] F8101 Kiểm rò rỉ trực tiếp, preprocessing và nguồn gốc ngưỡng.
- [x] F8102 Đo thiên lệch, học tắt và nguy cơ quá khớp validation.
- [x] F8103 Ghi bằng chứng Kaggle, giới hạn, kiểm thử, hai nhật ký và quyết định G2.

[081 · Báo cáo](../../../../reports/kaggle-081.md) · [Giao mẫu](../../../../reports/kaggle-081/splits.csv) · [Bàn giao](../../../next_turn/2026-12-26-081-audit.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-26-081-audit.md). Kaggle 155213635 v1 COMPLETE. 299 kiểm thử đạt. Xác nhận giao tune lịch sử ở 25/25 fold, chỉ dùng kết quả ROOT hiện tại cho nghiên cứu. G2 và 081B mở.

## Lộ trình 082–085

- [x] [F8201](../../../../reports/kaggle-082.md) Kiểm kê lịch sử và SHA, ghi rủi ro cùng giới hạn.
- [x] [F8202](../../../../reports/kaggle-082.md) Đối chiếu 047, 065 và 070–073 trên Kaggle, đối soát 081.
- [x] [F8203](../../../../reports/kaggle-082.md) Bổ sung kiểm tra chống leakage, tài liệu, CI và hai nhật ký.
- [x] F8301 ROOT đánh giá lồng nhau với nguồn gốc ngưỡng từng fold.
- [x] F8401 So sánh cặp và bất định với đối chứng lịch sử.
- [x] F8501 Rà thiên lệch, học tắt và điều kiện xác nhận mới.

### SC-083 · ROOT lồng nhau

- [x] F8302 Rà toàn bộ lịch sử, khóa phân vai, thuật toán, ngân sách và đầu ra trước khi chạy.
- [x] F8303 Kiểm fixture, tập B1 ngoài, nhóm, 100 SHA, 25 proof và độ phủ held.
- [x] F8304 Train ROOT trên Kaggle, kiểm pin và ngân sách từng fold, đối soát 75 ngưỡng.
- [x] F8305 Xuất CSV, log, giới hạn, nhật ký, kiểm thử và trạng thái G2.

[083 · Kết quả](../../../../reports/kaggle-083.md) · [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-root-nested-083/versions/1) · [100 vai trò](../../../../reports/kaggle-083/splits.csv) · [75 ngưỡng](../../../../reports/kaggle-083/cuts.json) · [Chi tiết fold](../../../../reports/kaggle-083/folds.csv) · [Bàn giao](../../../next_turn/2026-12-27-083-root-nested.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-083-root-nested.md). 327 kiểm thử đạt, W50 86,27% / 1,40% có dự phòng, 16/25 fold đạt cả hai mốc. G2 còn mở.

### SC-084 · Đối chiếu từng mẫu

- [x] F8402 Khóa phạm vi, bằng chứng, 5 fold và phương pháp phân tích trước khi chạy.
- [x] F8403 Kiểm thứ tự, SHA, model, vai trò, điểm và quyết định bằng Kaggle CPU.
- [x] F8404 Ghép cặp 077–083, tách điểm/ngưỡng, bootstrap và phân tích FP từng fold.
- [x] F8405 Kiểm CSV, log, SHA, ghi giới hạn, kiểm thử và hai nhật ký.

[084 · Kết quả](../../../../reports/kaggle-084.md) · [Kaggle v2](https://www.kaggle.com/code/thomastedison/phisinglenai-root-paired-084/versions/2) · [Đối chiếu](../../../../reports/kaggle-084/changes.csv) · [5 fold](../../../../reports/kaggle-084/diagnosis.csv) · [Sai số tune](../../../../reports/kaggle-084/boundary.csv) · [Bàn giao](../../../next_turn/2026-12-27-084-root-paired.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-084-root-paired.md). 335 kiểm thử đạt. Đủ 54.445 lượt W50, 75 FP tune khớp và quyết định held 083 khớp. V1 dừng. V2 có 1 TP tune sát biên khác số gốc. Không fit hoặc sửa ngưỡng. G2 còn mở.

### SC-085 · Thiên lệch và học tắt

- [x] F8502 Rà cả hai nhật ký, chốt kiểm tra tách vai trò, phân tầng và phép thay biến.
- [x] F8503 Phát lại ROOT 083 trên Kaggle, kiểm điểm, quyết định, nhãn, nhóm và pin.
- [x] F8504 Đo độ nhạy B1, B3, W50, sai lặp, độ phủ, khả năng tách lớp và giới hạn tín hiệu.
- [x] F8505 So nguồn cũ bằng tổng hợp, không học từ nguồn ngoài. Ghi kiểm thử và bàn giao.

[085 · Kết quả](../../../../reports/kaggle-085.md) · [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-root-bias-085/versions/1) · [Độ phủ](../../../../reports/kaggle-085/coverage.csv) · [Can thiệp](../../../../reports/kaggle-085/influence.csv) · [So nguồn](../../../../reports/kaggle-085/source_support.csv) · [Bàn giao](../../../next_turn/2026-12-27-085-root-bias.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-085-root-bias.md). Khớp 54.445 lượt W50 và 75 ngưỡng. Đảo cờ HTTPS làm 18,61% quyết định đổi. Chưa xác định một feature thiếu cụ thể. Chỉ đọc số đếm nguồn ngoài đã lưu. 344 kiểm thử đạt. Không fit. G2 mở, test đóng.

## SC-086 · Kiểm toán 179 ca bỏ sót

- [x] F8601 Rà toàn bộ hai nhật ký, đăng ký tập đích và đối chứng, chạy kiểm tra 082–085.
- [x] F8602 Kiểm nhãn nguồn, định danh bản chụp và HTML train. Khóa bảng kiểm riêng tư.
- [x] F8603 Tái hiện 75 ngưỡng và 179 hàng trên Kaggle. Dừng khi sai bằng chứng.
- [x] F8604 Phân tích xung đột nhãn, độ đầy đủ HTML, tín hiệu bổ sung và đối chứng có phân tầng.
- [x] F8605 Đối chiếu số đếm và SHA, kiểm thử, ghi giới hạn, cập nhật nhật ký và sổ rủi ro.

[086 · Kết quả](../../../../reports/kaggle-086.md) · [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-root-misses-086/versions/1) · [Nhãn](../../../../reports/kaggle-086/consistency.csv) · [HTML](../../../../reports/kaggle-086/categories.csv) · [Đối chứng](../../../../reports/kaggle-086/comparison.csv) · [Bàn giao](../../../next_turn/2026-12-27-086-root-misses.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-086-root-misses.md). 10.889 nhãn khớp nguồn, 179 hàng thuộc 80 nhóm. Phân tầng đủ 170/179. 79 trang có yêu cầu nhưng đích không rõ, 55 trang có trường nhạy cảm không gắn được với form thuộc 7 nhóm. Chưa xác nhận hành vi hay giá trị sau khi fit. 354 kiểm thử đạt. Giữ ROOT, B1 022 và B3. 0 fit, test đóng, G2 mở.

## Lộ trình 087–092

- [x] F8701 Rà hai nhật ký, đăng ký [lộ trình](plan.md#lộ-trình-087092) và nguồn định nghĩa.
- [x] F8702 Đối chiếu 70 ↔ 62 và 87 lượt lịch sử. Phân biệt tương đương, gần đúng, đã thử và thiếu.
- [x] F8703 Đóng gói bảng không nhãn theo bản chụp, kiểm ghép và độ phủ trên Kaggle.
- [x] F8704 Rà nguồn, kiểm rủi ro học theo nhóm, kiểm thử, ghi báo cáo và bàn giao.
- [x] F8801 Đối chứng riêng quan hệ trường nhập, form, đích và đăng nhập hợp lệ.
- [x] F8901 Đối chứng vùng thương hiệu và khả năng tổng quát hóa ngoài miền quen.
- [x] F9001 Kiểm độ phủ và thử riêng tín hiệu tải tệp, liên kết, nội dung ẩn.
- [x] F9101 Đo từng biến, tổ hợp, kiểm độ bền theo nhóm, ngôn ngữ và thời gian B3.
- [ ] F9104 Để lại hẳn một nguồn và đo khả năng đoán nguồn theo từng lớp khi có ít nhất hai nguồn phát triển cùng đầu vào và đủ quyền.
- [x] F9201 Đã kiểm điều kiện từng tuyến. Giữ test đóng.
- [ ] F9204 Chấm một lần nguồn độc lập mới khi chứng minh được quyền, nhãn và tách nhóm, khóa ứng viên và được duyệt.

### Bằng chứng 087 · Bảng đối chiếu CompPhish và B3

Kaggle 155424364 v1 và 155430227 v1 COMPLETE. Kế hoạch 30b94db, mã 82731f9 và 1995a4f. 362 kiểm thử đạt. 70 định nghĩa, 62 cột gốc, 115 mục theo họ biến và 87 lượt lịch sử. Gắn thử 67 cột, 10.889 hàng và 8.321 nhóm. Kiểm 7.907 cặp trên 10.787 trang. Không fit, W50 của 083 vẫn 86,27% / 1,40% trên pilot. [Báo cáo](../../../../reports/kaggle-087.md) · [Bàn giao](../../../next_turn/2026-12-27-087-feature-audit.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-087-feature-audit.md). 088 tách trạng thái đích của đúng form và đo FP đăng nhập hợp lệ. Giữ Phish360 riêng đến khi rõ quyền, thời điểm và trùng nhóm.

### SC-088 · form-destination

- [x] F8802 Kiểm dữ liệu và proof 082, tái lập 083 và kiểm từng vai trò.
- [x] F8803 So kết quả từng seed, từng nhóm, độ bất định và kiểm tra bằng chứng.

### Bằng chứng 088 · Quan hệ trường nhập, form và đích nhận

Kaggle 155431951 v2 COMPLETE. 365 kiểm thử đạt. Đối soát 525 pin và 31.500 vòng CatBoost đạt. F70 tăng trung bình 4 TP và 4 FP. W50 đạt 86,37% / 1,46% so với 86,27% / 1,40%. Không biến nào vượt đủ tiêu chí sàng lọc. [Báo cáo](../../../../reports/kaggle-088.md) · [Bàn giao](../../../next_turn/2026-12-27-088-form-destination.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-088-form-destination.md). 089 kiểm riêng vùng thương hiệu trên cùng nhóm, không ghép các cờ form vào mô hình gốc.

### SC-089 · brand-regions

- [x] F8902 Kiểm dữ liệu và proof 082, tái lập 083 và kiểm từng vai trò.
- [x] F8903 So kết quả từng seed, từng nhóm, độ bất định và kiểm tra bằng chứng.

### Bằng chứng 089 · Thương hiệu theo vùng URL và HTML

Kaggle 155435170 v1 COMPLETE. 366 kiểm thử đạt. Kiểm 525 pin và 31.500 vòng CatBoost đạt. Chỉ heading của 068 qua tiêu chí thăm dò. W50 đạt Recall 86,43% và FPR 1,39%, tăng trung bình 6,8 TP, giảm 1 FP và còn 4/25 fold vi phạm. Không cột mới nào của 087 qua sàng lọc ở lượt này. [Báo cáo](../../../../reports/kaggle-089.md) · [Bàn giao](../../../next_turn/2026-12-27-089-brand-regions.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-089-brand-regions.md). 090 kiểm đích và nội dung tĩnh. Giữ nguyên tám tổ hợp 091 đã đăng ký ở aca54f7, không thay bằng cột đứng đầu.

### SC-090 · static-links

- [x] F9002 Kiểm dữ liệu và proof 082, tái lập 083 và kiểm từng vai trò.
- [x] F9003 So kết quả từng seed, từng nhóm, độ bất định và kiểm tra bằng chứng.

### Bằng chứng 090 · Đích tải tệp, rút gọn và dấu hiệu tĩnh

Kaggle 155437182 v1 COMPLETE. 367 kiểm thử đạt. Đã kiểm 375 pin và 22.500 vòng CatBoost. F57 đạt Recall 86,44% và FPR 1,49% ở W50. Tăng 7,2 TP đi kèm thêm 5,6 FP mỗi seed, trong đó thêm 1,8 FP ở trang đăng nhập. Không biến nào qua sàng lọc. [Báo cáo](../../../../reports/kaggle-090.md) · [Bàn giao](../../../next_turn/2026-12-27-090-static-links.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-090-static-links.md). 091 giữ tám tổ hợp đã đăng ký trước, bổ sung đối chứng thời gian B3 riêng cho heading từ 089.

### SC-091 · feature-stability

- [x] F9102 Kiểm dữ liệu và proof 082, tái lập 083 và kiểm từng vai trò.
- [x] F9103 So kết quả từng seed, từng nhóm, độ bất định và kiểm tra bằng chứng.

### Bằng chứng 091 · Độ bền của từng nhóm tín hiệu

Kaggle 155467369 v1 COMPLETE. 369 kiểm thử đạt. Đã kiểm 600 pin theo nhóm và 45 pin theo thời gian. TP, FP, TN, FN trùng khi tái lập F70, F65, F57. Ghép F70, F65, F57 làm W50 giảm Recall từ 86,27% xuống 85,77%, FPR từ 1,40% xuống 1,39%. Mất ròng 21,6 TP mỗi seed. Không tổ hợp nào qua sàng lọc. [Báo cáo](../../../../reports/kaggle-091.md) · [Bàn giao](../../../next_turn/2026-12-27-091-feature-stability.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-091-feature-stability.md). 092 rà điều kiện từng tuyến và giữ xác nhận đóng khi thiếu nguồn. Chưa đo xuyên nguồn vì chỉ một nguồn phát triển có đủ HTML và quyền. Không đưa cột mới vào mô hình đang giữ.

### SC-092 · Điều kiện xác nhận

- [x] F9202 Lập bảng nguồn, xác nhận bằng chứng chia nhóm và các chỉ số thăm dò.
- [x] F9203 Ghi giới hạn và quyết định từng tuyến, không dùng nguồn không đủ điều kiện.

### Bằng chứng 092 · Kiểm tra điều kiện xác nhận

Rà cục bộ, không có job huấn luyện 092. 370 kiểm thử đạt. Đã đối chiếu 2.070 ngưỡng và tái lập số đếm 3 cột qua các lượt. Giữ ROOT 083 và baseline 022. Mô hình chưa qua G2. W50 tham chiếu đạt Recall 86,27% và FPR 1,40% trên pilot, 5/25 fold vẫn chạm hoặc vượt trần 2%. Chưa có nguồn mới đủ điều kiện để nghiệm thu. [Báo cáo](../../../../reports/kaggle-092.md) · [Bàn giao](../../../next_turn/2026-12-27-092-readiness.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-27-092-readiness.md). Lượt tiếp nên so hai tập learn có cùng số nhóm, số trang và cơ cấu lớp, cùng tập đích thời gian, một tập chỉ dùng các nhóm cũ, một tập có thêm các nhóm cùng đợt nhưng không giao đích. Kiểm riêng ảnh hưởng thay đổi cal và tune. Giữ các mẫu dùng chẩn đoán tách khỏi nguồn xác nhận. Song song kiểm phạm vi quyền và thời điểm LNU-Phish, tìm nguồn Việt Nam mới hai lớp theo T019. Không chấm lại CompPhish.

### SC-093 · Kiểm soát thời gian, số lượng và ngưỡng

- [x] F9301 Đọc đủ hai bộ nhật ký, kiểm lại 082 và 087–092, khóa kế hoạch trước chạy.
- [x] F9302 Kiểm ghép nhóm, tách vai trò và tái tạo đối chứng 091 trên Kaggle.
- [x] F9303 Đối chiếu đủ 10 cấu hình, kết quả cặp từng seed, độ bất định và ngưỡng.
- [x] F9304 Rà metadata LNU-Phish và T019, ghi bằng chứng, giới hạn và bàn giao.

### Bằng chứng 093 · Đối chứng theo thời gian

[Job Kaggle 155725872 v2 COMPLETE](https://www.kaggle.com/code/thomastedison/phisinglenai-temporal-controls-093/versions/2) · [Báo cáo](../../../../reports/kaggle-093.md) · [Bảng so cặp](../../../../reports/kaggle-093/contrasts.csv) · [Bàn giao](../../../next_turn/2026-12-28-093-temporal-controls.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-28-093-temporal-controls.md).

Đã đọc 93 cặp nhật ký gồm 075B và khóa kế hoạch `8a12605`. v1 dừng do thứ tự ID nhóm. v2 `f1ad00f` khớp 091 trên 5 seed, 100 lần fit, 150 hiệu chuẩn, 250 ngưỡng và 379 kiểm thử đạt. OOO 61,52% / 1,18%. MOO 64,47% / 1,06% trên cùng số hàng và cơ cấu nhãn. PLUS 67,58% / 1,15% sau khi thêm các nhóm muộn ngoài fold. MOO và PLUS chỉ dùng cho nghiên cứu. [Rà 7 nguồn](../../../../reports/kaggle-093/metadata.json), chưa có nguồn mới đủ điều kiện. Giữ F9104, F9204, T019 và G2 mở. Giữ 016, 020, 022, ROOT 083, validation, xác nhận và test đóng. Không dùng CompPhish.

### SC-094 · Kiểm soát cấu trúc URL và đối chiếu W50

- [x] F9401 Đọc đủ nhật ký và sổ rủi ro, chạy kiểm tra lịch sử, đăng ký so cặp trước khi chạy.
- [x] F9402 Kiểm bốn phương án trên các vị trí chung, tách nhóm, đối chiếu OOO 093 và pool 083 trên Kaggle.
- [x] F9403 Kiểm đủ 325 fit B3, 975 ngưỡng, độ phủ ghép, FPR, các lát cắt và độ nhạy nhóm lớn.
- [x] F9404 Báo song song B3 và W50 đúng mẫu số, ghi bằng chứng, giới hạn, nhật ký và bước sau.

### Bằng chứng 094 · Cấu trúc URL và Recall

[Kaggle 155746997 v1 COMPLETE](https://www.kaggle.com/code/thomastedison/phisinglenai-url-structure-094/versions/1) · [Báo cáo](../../../../reports/kaggle-094.md) · [So cặp](../../../../reports/kaggle-094/contrasts.csv) · [Bàn giao](../../../next_turn/2026-12-28-094-url-structure.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-28-094-url-structure.md).

Kế hoạch `8226bc6`, mã chạy `a3fac9a`. Kiểm đủ 94 cặp đến 093 và các lượt tiền đề. 325 fit B3, 975 ngưỡng, 25 fold OOO tái lập số đếm B3 của 093, 389 kiểm thử đạt. Trên 3.704 trang muộn, B3 FREE 66,38% / 1,10% và BOTH 66,21% / 1,03%. Δ Recall −0,17 điểm, khoảng 95% chứa 0. W50 FREE 76,01% / 1,31% và BOTH 75,40% / 1,26%. Δ Recall −0,61 điểm, khoảng 95% từ −0,90 đến −0,27. Không có mức tăng Recall W50 ổn định so OOO. Giữ mốc W50 86,27% / 1,40% toàn pilot riêng. Chưa xác minh thời gian pool B1. Giữ các khóa cũ, test và xác nhận đóng. Không dùng CompPhish. G2 chưa đạt.

### SC-095 · Đối chiếu quyết định B3 và W50

- [x] F9501 Kiểm hai bộ nhật ký, lịch sử và đăng ký phân tích trước chạy.
- [x] F9502 Tái tạo OOO và FREE1–3 trên Kaggle, đối chiếu vai trò, ngưỡng, ROOT và số đếm với 094.
- [x] F9503 Phân rã B1, B3 và W50 theo từng chuyển đổi, biên điểm, nhóm URL, nhóm lớn và khoảng bootstrap.
- [x] F9504 Báo song song hai tuyến, mốc lịch sử, giới hạn, bằng chứng và hai nhật ký.

### Bằng chứng 095 · Chuyển đổi quyết định và biên điểm

[Kaggle 155751427 v1 COMPLETE](https://www.kaggle.com/code/thomastedison/phisinglenai-w50-recall-095/versions/1) · [Báo cáo](../../../../reports/kaggle-095.md) · [Bảng chéo](../../../../reports/kaggle-095/flow.csv) · [Bàn giao](../../../next_turn/2026-12-28-095-w50-recall.md) · [Bài học](../../../rut_kinh_nghiem/2026-12-28-095-w50-recall.md).

Khóa kế hoạch `f731dd4`, mã chạy `bc515f3`. Đã đọc 95 cặp, kiểm 082, 087, 092–095. Tái lập đúng số đếm OOO và FREE1–3 của 094, 100 fit B3, 300 ngưỡng, 600 dòng tune/held. 396 kiểm thử đạt. Trên đợt muộn, B3 tăng 4,855 điểm Recall, W50 tăng 0,347 điểm. Trong 103,53 ca B3 phát hiện thêm, W50 đã bắt 89,33. Trên toàn đích W50 tăng 26,80 và mất 22,07 TP. W50 FREE đạt 76,01% / 1,31% trên đợt muộn. Tách riêng mốc W50 86,27% / 1,40% toàn pilot. Giữ 022, ROOT 083, W50 và điều kiện F9104, F9204, T019. Không dùng CompPhish, không mở test, chưa G2.
