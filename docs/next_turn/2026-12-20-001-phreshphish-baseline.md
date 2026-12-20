# PhreshPhish · Lượt 001

[Bài học](../rut_kinh_nghiem/2026-12-20-001-phreshphish-baseline.md) · [Báo cáo](../../reports/baseline.md) · [Task gốc](../specs/002-hax-postgresql-handover/tasks.md) · [Kế hoạch](../../phisingml/KE_HOACH_TRAIN.md)

## Đã chỉnh sửa gì

- `feature/ml-data-pipeline` tại `1b74a0b` thêm dependency ML, nhập nguồn, kiểm SHA, extractor 28/24/10, chia nhóm và test.
- `experiment/ml-model-benchmark` nối tiếp nhánh dữ liệu. Code train `0d2e8c2`, kiểm tra lại artifact `2bd7a34`. Tám mô hình URL, sáu bundle nghiên cứu, validation và TreeSHAP cho E03.
- `experiment/ml-feature-groups` nối tiếp benchmark. Code `b863bc5` hoàn tất ma trận 3 × 7 và fit CatBoost F07. Báo cáo đi kèm trong reports. Các thay đổi chỉ ở local.

## Bằng chứng và quyết định

Run `baseline-20261220T104943Z`, thư mục `artifacts/runs/baseline-20261220T104943Z/`. Kiểm tra `run.json`, `audit.json`, `feature-groups.json`, `challenger/run.json` và [manifest dữ liệu theo hướng dẫn](../../phisingml/datasets/README.md). Không nạp artifact từ bên ngoài. Chưa mở test hay triển khai sản phẩm.

## Bước kế tiếp

1. Giữ nguyên split 434367634ddb/pilot. Kiểm tác động của nhóm miền dùng chung, hai cột hằng và ca B1 dự phòng. Mở Phase 4 trên fold train với `experiment/ml-feature-ablation` khi tiếp tục. So riêng C, kiểm dấu SHAP và vị trí E-ID trên TP, FP, TN, FN.
2. Chuẩn bị tập Việt Nam và âm khó có quyền dùng, thẩm định nhãn trước khi so. Không gộp nhãn scam rộng vào phishing nếu chưa xác minh.
3. Chạy tuning và so trọng số lớp trong train. Chỉ chốt G2 khi đạt đủ điều kiện B1, B3, độ trễ toàn tuyến, hiệu chuẩn và XAI. Tách tập xác nhận mới nếu đã dùng validation để điều chỉnh nhiều vòng.
