# Tiếp nối · Ablation và tuning

[Bài học](../rut_kinh_nghiem/2026-12-20-002-ablation-tuning.md) · [Spec](../specs/training/001-ml-ablation-selection/spec.md) · [Tasks](../specs/training/001-ml-ablation-selection/tasks.md)

Ba nhánh Phase 1–3 đã vào develop tại `63125c5`. Phase 4 ở `experiment/ml-feature-ablation` tại `790125b`. Runner Phase 5 ở `experiment/ml-hyperparameter-tuning` tại `349992a`.

- [Phase 4](../../reports/p04-ablation.md) · 16 phép bỏ đặc trưng, kiểm 2 model với TreeSHAP và đối chiếu locator. Run `ablation-001`.
- [Phase 5](../../reports/p05-selection.md) · 60 cấu hình sàng lọc và ba bundle, kiểm nạp lại cùng tuyến dự phòng. Run `tuning-001`.
- [PhishVN](../../reports/p05-phishvn.md) · Kiểm chuyển nguồn trên train/val gold/silver. Đã kiểm SHA bản công khai và loại giao miền.

## Bước tiếp

1. Thu và xác minh tập phát triển Việt Nam gồm URL có giao thức, hai lớp và lát âm khó. Cố định ranh giới nhóm trước khi chọn lại B1. Kiểm định nghĩa nhãn ở nguồn, tránh gộp các loại scam ngoài phạm vi.
2. Kiểm độ lệch đặc trưng và hiệu chuẩn B1 trên tập phát triển mới. Kiểm độ phủ dự phòng và giữ xác nhận độc lập nếu thích ứng theo nguồn. B1 hiện vượt trần Brier và báo nhầm cao trên PhishVN.
3. Hoàn thành đối chiếu locator qua E-ID và p95 toàn tuyến trên snapshot đủ điều kiện. Ghi biên bản G2 mới trước khi mở test.
