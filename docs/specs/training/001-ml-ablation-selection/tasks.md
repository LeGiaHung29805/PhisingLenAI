# Công việc · Training 001

[Đặc tả](spec.md) · [Kế hoạch](plan.md)

- [x] T001 [US1] Đo thiếu, cột hằng, cột trùng, Spearman và permutation trên năm fold train.
- [x] T002 [US1] So các phép loại thử độc lập và kết hợp trên hai đối chứng.
- [x] T003 [US2] Kiểm tính cộng của TreeSHAP cho cả hai estimator và đối chiếu tập vị trí được hỗ trợ trên TP/FP/TN/FN. Xem [báo cáo Phase 4](../../../../reports/p04-ablation.md).
- [x] T004 [US3] Tuning trong train, so cách xử lý phân bố lớp và độ ổn định giữa seed.
- [x] T005 [US3] Fit Platt trên calibration, cố định ngưỡng validation và ghi [biên bản G2 chưa đạt](../../../../reports/p05-selection.md).
- [ ] T006 [US3] Nghiệm thu G2 trước khi mở test. Còn thiếu tập xác nhận Việt Nam có giao thức gốc đủ hai lớp, tập âm khó nhiều miền độc lập, chất lượng B1 và độ trễ qua API có lưu P1.
- [x] T007 [US3] Đo thử chuyển nguồn PhishVN v4 trên phần train và val, cố định ngưỡng và [báo theo cách xử lý giao thức](../../../../reports/p05-phishvn.md).
- [x] T008 [US3] Đo [B1 Việt Nam, hiệu chuẩn và lát âm khó ban đầu](../../../../reports/g2-vietnam.md) trên dữ liệu phát triển.
- [x] T009 [US2] Đo [E-ID, dự phòng và p95 qua HTTP trong cùng tiến trình ASGI](../../../../reports/g2-http-replay.md), ghi rõ số locator xác minh được và phạm vi độ trễ.
