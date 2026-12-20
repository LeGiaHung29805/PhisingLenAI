# Công việc · Khóa B1 và B3

[Spec](spec.md) · [Kế hoạch](plan.md)

## Đã chốt trước lượt 015

- [x] L01 [Tổng kết 001–014](../../../../reports/ml-review-001-014.md) và phân biệt bằng chứng theo tập đo.
- [x] L02 Khóa thuật toán, vai trò, cách kết hợp điểm, [danh sách biến](features.json) và điều kiện thiếu dữ liệu.
- [x] L03 Đăng ký phạm vi tuning B1, đối chứng và quy tắc chọn. Giữ nguyên B3.

## Chưa thực hiện

- [ ] L04 Kiểm [T019](../001-ml-ablation-selection/tasks.md), quyền dùng, đủ lớp, giao thức gốc, manifest, tách nhóm và nguồn xác nhận mới. Ghi rõ phạm vi dữ liệu đủ điều kiện.
- [ ] L05 Kiểm tương thích train và inference, smoke test. Chạy 015 trên Kaggle khi có yêu cầu, ghi log và đủ 6 trial cùng kiểm tra seed.
- [ ] L06 Cập nhật số đếm, độ ổn định, CSV, biểu đồ, trạng thái và cả hai nhật ký.
- [ ] L07 Hiệu chuẩn riêng, khóa ngưỡng và kiểm cặp mới trên nhóm độc lập cho quốc tế, VN và tổng hợp. Báo riêng B1, B3 và toàn tuyến.
- [ ] L08 Duyệt G2 gồm XAI, P1, độ trễ, âm khó, thiếu HTML và chất lượng xác suất. Giữ test đóng đến khi có phê duyệt riêng.

## Lượt 016 · Thành phần của L07

- [ ] L07a Kiểm nguồn, SHA, giao nhóm, giới hạn T019 và nguồn xác nhận.
- [ ] L07b Fit B1, hiệu chuẩn riêng, chọn ngưỡng và đo đối chiếu 1%.
- [ ] L07c Phát lại B3, trừ ngân sách FP dự phòng, khóa và kiểm cặp sau khi nạp lại.
- [ ] L07d Xuất kết quả, đối chiếu số đếm, cập nhật hai nhật ký.
- [ ] L07e Xác nhận trên nhóm mới đủ điều kiện quốc tế, Việt Nam và toàn tuyến. Không dùng lại validation.
