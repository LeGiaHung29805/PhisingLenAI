# Sau 030 · Giữ 022

Kaggle 153749080 v2 hoàn tất trên experiment/ml-b1-feature-audit-030 hướng tới develop, chưa merge. AVG FULL đạt 85,87% và 1,85%, MASK 83,95% và 1,96%, NEUTRAL 82,10% và 1,97%. F3005 và V05 còn mở. Giữ 022, B3, chuẩn hóa 020, test và nhãn confirmation đóng.

1. Đọc spec, plan, tasks 003, khóa 022 và báo cáo 028–030. Không bỏ cờ HTTPS chỉ vì tỷ lệ FN chung cao.
2. Đăng ký trước thử nghiệm 031 về giá trị cấu trúc path. So mô hình học lại khi bỏ riêng độ dài, độ sâu và khi bỏ cả hai. Kiểm tín hiệu thay thế qua chiều dài tổng và n-gram. So cùng giao thức, dải độ dài, gốc, query và subdomain, đếm TP cứu/mất và FP thêm/bớt. Giữ nhóm và ngưỡng nội bộ 028.
3. Ưu tiên xác nhận mới đủ hai lớp Việt Nam và cả hai giao thức, loại trùng nhóm theo V05. Không dùng nhãn ngoài fold để chỉnh ngưỡng.

[Báo cáo](../../reports/kaggle-030.md) · [28 biến](../../reports/kaggle-030/features.md) · [Nhật ký liên quan](../rut_kinh_nghiem/2026-12-21-030-b1-feature-audit.md) · [Training 003](../specs/training/003-b1-b3-lock/spec.md)
