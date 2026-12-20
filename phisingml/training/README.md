# Huấn luyện mô hình

Mọi lượt fit mới chạy trong [Hugging Face Jobs trên GPU](../../docs/specs/training/README.md). Các đường dẫn artifact bên dưới tính trong job. Phải lưu đầu ra cần giữ trước khi job kết thúc.

Theo [kế hoạch huấn luyện sáu phase](../KE_HOACH_TRAIN.md) để chọn công việc và điều kiện hoàn thành.

Đặt entry point fit và calibration tại đây. Đọc manifest và split từ pipeline `phisingml/datasets/`, cấu hình từ `phisingml/experiments/`, dùng extractor trong `phisinglenai.features`. Fit preprocessing trên train, hiệu chuẩn trên calibration, chọn ngưỡng bằng validation và dành test cho đánh giá cuối.

Mỗi lần chạy lưu run_id, code revision, dataset revision, split, seed, schema, ngưỡng và artifact liên quan dưới `artifacts/runs/`. Xuất bundle có phiên bản vào `artifacts/models/` để inference kiểm tương thích. Bắt đầu với T013–T015 trong [backlog](../../docs/specs/001-phishing-assessment/tasks.md).
