# Bài học · Kiểm tra G2 lượt 003

[Nhật ký](../next_turn/2026-12-20-003-g2-development-checks.md) · [Dữ liệu và hiệu chuẩn](../../reports/g2-vietnam.md) · [E-ID](https://github.com/LeGiaHung29805/PhisingLenAI/blob/57ba0045914284ec20e982d643f51a0ee53d1985/reports/g2-http-replay.md)

- Chuẩn hóa cùng biểu diễn URL giúp loại việc đoán giao thức. Kết quả riêng trên PhishVN vẫn nhạy với tỷ lệ dương theo tập. Kiểm ECE và FPR theo miền cùng với Brier.
- Platt và isotonic cho Brier validation gần nhau. Đổi calibrator không giải quyết được sai số B1 trên tập này.
- Tám trang hợp lệ chỉ cho hai ca độc lập ở cùng một miền khi đối chiếu cả hai nguồn. Khi mở rộng âm khó, ưu tiên thêm miền đã xác minh cùng nhiều loại nội dung.
- Phản hồi nghiên cứu cho thấy locator có thể kiểm được cùng snapshot và giữ nguyên quyết định. Độ trễ của phiên replay chỉ phản ánh thành phần đã chạy.
