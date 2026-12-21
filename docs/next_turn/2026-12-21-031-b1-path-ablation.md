# Sau 031 · Giữ độ dài và độ sâu

Kaggle 153855511 v2 hoàn tất trên experiment/ml-b1-path-ablation-031 hướng tới develop, chưa merge. AVG đủ biến 85,87% recall, 1,85% FPR. F3104 và V05 còn mở. Giữ 022, B3, chuẩn hóa 020 và test đóng.

1. Đọc hai nhật ký, khóa 022, spec, plan và tasks 003. Không bỏ hai biến path. Dùng hash chia nhóm và trọng số đã kiểm.
2. Đề xuất 032 kiểm giá trị của chính sách trọng số dương ngoài gốc. So trọng số đều với nhân 3 như 021 B, giữ đủ biến, cùng calibration, ngân sách và chia nhóm. Đo riêng TP/FP gốc, ngoài gốc theo giao thức và dải độ dài. Không chỉnh theo dữ liệu giữ lại.
3. Ưu tiên xác nhận Việt Nam mới đủ hai lớp và âm có query. Không dùng các nguồn đã xem để duyệt baseline.

[Báo cáo](../../reports/kaggle-031.md) · [CSV](../../reports/kaggle-031/summary.csv) · [Nhật ký liên quan](../rut_kinh_nghiem/2026-12-21-031-b1-path-ablation.md) · [Training 003](../specs/training/003-b1-b3-lock/spec.md)
