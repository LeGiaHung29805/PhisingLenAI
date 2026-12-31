# Bài học · Ablation, tuning và PhishVN

[Nhật ký cùng lượt](../next_turn/2026-12-20-002-ablation-tuning.md) · [Ablation](../../reports/p04-ablation.md) · [Tuning](../../reports/p05-selection.md) · [PhishVN](../../reports/p05-phishvn.md)

- XGBoost và CatBoost phản ứng khác nhau khi bỏ nhóm C. Đo hiệu quả theo từng estimator và ghi mức dao động giữa fold trước khi giản lược schema.
- Điểm CV XGBoost B3 tăng sau tuning trong khi recall validation giảm. Giữ baseline và khóa tập xác nhận mới khi tiếp tục điều chỉnh.
- Kết quả trên PhishVN phụ thuộc mạnh vào cách xử lý URL thiếu giao thức. Đếm độ phủ theo lớp ở nguồn trước khi báo hiệu quả. Giữ ngưỡng cố định cho phép chuyển nguồn và báo mẫu số theo miền.
- Khi tập chỉ còn một lớp, recall hoặc FPR có thể thiếu mẫu số. Trình báo cáo dùng giá trị rỗng, kể cả bootstrap. Kiểm thử trường hợp này trước khi nghiệm thu một lát.
