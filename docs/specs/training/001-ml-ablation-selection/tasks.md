# Công việc · Training 001

[Đặc tả](spec.md) · [Kế hoạch](plan.md)

- [x] T001 [US1] Đo thiếu, cột hằng, cột trùng, Spearman và permutation trên năm fold train.
- [x] T002 [US1] So các phép loại thử độc lập và kết hợp trên hai đối chứng.
- [x] T003 [US2] Kiểm tính cộng của TreeSHAP cho cả hai estimator và đối chiếu tập vị trí được hỗ trợ trên TP/FP/TN/FN. Xem [báo cáo Phase 4](../../../../reports/p04-ablation.md).
- [x] T004 [US3] Tuning trong train, so cách xử lý phân bố lớp và độ ổn định giữa seed.
- [x] T005 [US3] Fit Platt trên calibration, cố định ngưỡng validation và ghi [biên bản G2 chưa đạt](../../../../reports/p05-selection.md).
- [ ] T006 [US3] Kiểm chứng bằng chứng thực, độ phủ tiếng Việt, âm khó và độ trễ toàn tuyến trước khi mở test.
- [x] T007 [US3] Đo thử chuyển nguồn PhishVN v4 trên phần train và val, cố định ngưỡng và [báo theo cách xử lý giao thức](../../../../reports/p05-phishvn.md).

- [x] T010 [US3] Train lại B1, khóa ngưỡng và [xác nhận mục tiêu recall ≥ 80%, FPR < 2%](../../../../reports/g2-b1-recall-fpr.md). Toàn tuyến đạt trên PhreshPhish, B1 chạy riêng còn thiếu.

- [ ] T011 [US3] Xác minh GPU trên Kaggle. Lượt 005 yêu cầu T4 nhưng môi trường PyTorch chỉ có CPU.
- [x] T013 [US3] Đóng gói hai dataset riêng tư và chạy [đối chứng CPU trên Kaggle](../../../../reports/kaggle-005.md).
- [ ] T012 [US3] Kiểm nguồn, revision, hash và giao nhóm trong job. Train theo [plan](plan.md), lưu bằng chứng CUDA, xuất CSV và cập nhật hai nhật ký theo [quy định](../README.md). Giữ test đóng.
- [x] T014 [US3] [Kaggle CPU 006](../../../next_turn/2026-12-20-006-kaggle.md) · B1 SVM còn thiếu hai TP. Hai mô hình vượt ngân sách FP trên val Việt Nam.
- [x] T015 [US3] [Kaggle CPU 007](../../../next_turn/2026-12-20-007-kaggle.md) · Giảm báo nhầm đi kèm giảm recall. Không chọn cấu hình theo val tác giả.
- [x] T016 [US3] [Kaggle CPU 008](../../../next_turn/2026-12-20-008-kaggle.md) · B1 đạt trên tập chọn ngưỡng. Cần xác nhận độc lập mới. VN chỉ phát hiện 14/24, cần ít nhất 20/24.
- [x] T017 [US3] [Kaggle CPU 009](../../../next_turn/2026-12-20-009-kaggle.md) · Đo SVM, Extra Trees và CatBoost kết hợp. Val PhishVN chưa đạt cả hai mục tiêu.
- [x] T018 [US3] [Xác nhận B1 008 trên nhóm mới](../../../next_turn/2026-12-20-010-b1-confirmation.md) · Recall 83,00%, FPR 2,97%. Chưa đạt.
- [ ] T019 [US3] Xác minh nguồn Việt Nam hai lớp có giao thức gốc, quyền dùng và nhóm độc lập.
- [x] T021 [US3] [Kaggle CPU 013](../../../../reports/kaggle-013.md) · 20 trial, 5 fold, lịch sử và biểu đồ đã kiểm tra. T019 còn mở.
- [x] T022 [US4] Kiểm tra nguồn T019, khóa dữ liệu 012 và vai trò fold cho 014.
- [x] T023 [US4] Chạy Kaggle CPU bốn cấu hình, ba seed, năm lượt quay. Kiểm tra tách miền và ngưỡng cố định.
- [x] T024 [US4] Đối chiếu log và số đếm, báo độ ổn định, cập nhật hai nhật ký và kết luận theo SC-014. [Bằng chứng 014](../../../../reports/kaggle-014.md). Không cấu hình nào đạt. T019 còn mở.
