# Training 004 · Nghiên cứu ngữ nghĩa sau ML truyền thống

[Plan](plan.md) · [Tasks](tasks.md) · [Kiến trúc đang khóa](../003-b1-b3-lock/spec.md)

**Trạng thái hoãn.** Chỉ khởi động khi hoàn thành Phase 6 của ML truyền thống và nghiệm thu ML cùng XAI. Nếu bộ test đã được sử dụng, lập bộ xác nhận mới và giữ riêng test mới trước khi nghiên cứu. Không mở lại test cũ để tối ưu. Lượt 015 thuộc Training 003.

## Câu hỏi nghiên cứu

- **US1** Trên cùng trang tiếng Việt, PhoBERT hay XLM-R phân biệt tốt hơn lời thúc giục tiết lộ thông tin với cảnh báo lừa đảo hợp lệ? Đánh giá riêng XLM-R trên trang đa ngôn ngữ. Không so hai model trên hai tập khác nhau để kết luận model thắng.
- **US2** Trên cùng snapshot, điểm ngữ nghĩa có thêm giá trị ngoài các tín hiệu từ khóa, form và thương hiệu của B3 không? Đo riêng trang thiếu chữ, nội dung trộn ngôn ngữ và trang bị cắt ngắn.
- **US3** B4 là ứng viên nghiên cứu kết hợp điểm muộn. B1 vẫn dự phòng khi thiếu HTML. B3 vẫn chấm khi đủ đặc trưng nhưng thiếu văn bản hoặc mô hình ngôn ngữ không khả dụng. B2 tiếp tục làm đối chứng. Đóng băng trọng số, extractor, calibrator và ngưỡng B1/B3 trong thí nghiệm. Không thay tuyến đang dùng nếu chưa có quyết định tích hợp riêng.

## Điều kiện đề xuất B4

So cặp B4 với B3 trên cùng miền giữ ra và so toàn tuyến có dự phòng. Cận dưới CI 95% bootstrap theo nhóm của chênh lệch Macro-F1 phải lớn hơn 0 trên validation. Đồng thời kiểm recall ≥ 80%, FPR < 2%, mốc v4.1 FPR ≤ 1%, p95 toàn tuyến ≤ 800 ms, hiệu chuẩn, độ phủ, an toàn dữ liệu và XAI. Xác nhận lại trên nhóm độc lập trước khi đề xuất. Báo cả Việt Nam, quốc tế và tổng hợp. Nếu thiếu lớp hoặc thiếu dữ liệu độc lập, ghi chưa đủ bằng chứng. Không tự động thay B3.
