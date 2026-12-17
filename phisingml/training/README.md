# Huấn luyện mô hình

Đặt entry point fit và calibration tại đây. Đọc manifest và split từ pipeline `ml/datasets/`, cấu hình từ `ml/experiments/`, dùng extractor trong `phisinglenai.features`. Fit preprocessing trên train, hiệu chuẩn trên calibration, chọn ngưỡng bằng validation và dành test cho đánh giá cuối.

Mỗi lần chạy lưu run_id, code revision, dataset revision, split, seed, schema, ngưỡng và artifact liên quan dưới `artifacts/runs/`. Xuất bundle có phiên bản vào `artifacts/models/` để inference kiểm tương thích. Bắt đầu với T013–T015 trong [backlog](../../docs/specs/001-phishing-assessment/tasks.md).
