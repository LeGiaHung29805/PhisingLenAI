# G2 · Kiểm tra phát triển lượt 003

[Bài học](../rut_kinh_nghiem/2026-12-20-003-g2-development-checks.md) · [Spec](../specs/training/001-ml-ablation-selection/spec.md) · [Tasks](../specs/training/001-ml-ablation-selection/tasks.md)

Hai nhánh ablation và tuning đã vào develop tại `e0dbcd5`. Các nhánh tiếp theo ở local.

- `experiment/ml-g2-vietnam-calibration` · Run `g2-vietnam-001`. Thử B1 độc lập với giả định giao thức, so Platt và isotonic của B1 PhreshPhish, thử tám URL âm khó. [Kết quả](../../reports/g2-vietnam.md)
- `feature/backend-g2-evidence-replay` · Đo E-ID, đường dự phòng và p95 qua HTTP trong cùng tiến trình ASGI. [Kết quả](https://github.com/LeGiaHung29805/PhisingLenAI/blob/57ba0045914284ec20e982d643f51a0ee53d1985/reports/g2-http-replay.md)

G2 chưa đạt. Test nội bộ và các test tác giả vẫn đóng. Cần tập Việt Nam mới có giao thức gốc và hai lớp đã xác minh, mở rộng âm khó độc lập theo miền, cải thiện Brier B1 và ECE/Macro-F1 của ứng viên PhishVN. Tích hợp API sản phẩm, bổ sung vị trí còn thiếu và đo lại p95 có lưu P1.
