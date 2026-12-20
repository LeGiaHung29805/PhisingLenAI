# Bài học · PhreshPhish 001

[Nhật ký cùng lượt](../next_turn/2026-12-20-001-phreshphish-baseline.md) · [Kết quả và giới hạn](../../reports/baseline.md)

- **Quan sát** — 27.993/44.764 mẫu thuộc nhóm có mặt trong test tác giả. Trong đó 27.055 trùng miền trực tiếp. Hai biến rút gọn URL và nền tảng miễn phí là hằng trên train đủ HTML. **Giả thuyết** — Các miền cung cấp dịch vụ lưu trữ chung bị loại nhiều. **Kiểm tiếp** — Thống kê mức loại theo loại miền trước và sau lọc. Giữ nguyên quy tắc chống rò rỉ khi báo cáo lượt này.
- **Quan sát** — XGBoost dẫn đầu chỉ dùng URL, CatBoost dẫn đầu với 62 biến. Chênh lệch Macro-F1 giữa hai mô hình đầy đủ chưa rõ. Giữ cả hai khi làm ablation. Không chọn chỉ dựa trên thứ hạng URL.
- **Quan sát** — Không có mẫu vi trên validation và chỉ có 11 ca dự phòng. Thử nghiệm tiếp cần bổ sung độ phủ, kiểm khác biệt nguồn và thời gian. Chưa suy rộng sang Việt Nam.
- **Tái lập** — Khi nạp lại Logistic Regression, bố cục mảng float32 gây chênh xác suất cỡ 10⁻⁷. Dùng mảng liên tục, dung sai tuyệt đối 10⁻⁶ và yêu cầu quyết định trùng tuyệt đối. Cùng seed phải cho cùng split, tránh ghi đè manifest đã dùng.
