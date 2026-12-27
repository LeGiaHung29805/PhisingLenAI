# G2 · E-ID và độ trễ qua ASGI cục bộ

[Training 001](../docs/specs/training/001-ml-ablation-selection/spec.md) · [Dữ liệu Việt Nam và B1](g2-vietnam.md)

Chạy bản nghiên cứu `/research/replay` bằng HTTP trong cùng tiến trình ASGI. Dùng B1 XGBoost và B3 CatBoost đã lưu ở `tuning-001`, xác minh checksum trước khi nạp. Giữ test đóng. B3 dùng 20 snapshot validation PhreshPhish, 5 ca cho mỗi TP/FP/TN/FN. B1 dùng 11 mẫu hạ cấp tự nhiên và 20 snapshot tương ứng khi bỏ HTML ở đầu vào để kiểm đường dự phòng. 20 ca bỏ HTML chỉ dùng kiểm luồng và độ trễ.

| Tuyến | Snapshot | E-ID đã kiểm / top 5 | Request đo sau làm nóng | p95 |
|---|---:|---:|---:|---:|
| B1 XGBoost | 31 | 90 / 155 | 155 | 6,12 ms |
| B3 CatBoost | 20 | 76 / 100 | 100 | 67,68 ms |

Kiểm xác suất với điểm của bundle, quyết định theo ngưỡng khóa, dấu và tổng TreeSHAP, giá trị tại locator, E-ID cùng snapshot và tính lặp của phản hồi. Kiểm HTML quá lớn chuyển B1, body vượt giới hạn trả 413, dữ liệu sai định dạng trả 422 và phản hồi lỗi không lặp nội dung nhập.

Thời gian gồm mã hóa request JSON, phân tích snapshot, trích đặc trưng, suy luận, hiệu chuẩn, TreeSHAP, locator và phản hồi HTTP qua ASGI cục bộ. Mốc 150/500 ms của spec áp dụng cho tuyến tích hợp. Kết quả này đo phạm vi nghiên cứu, API sản phẩm hiện mới có health. Cần thực thi phép đo trên tuyến có xác thực, ghi P1, lấy snapshot và lớp lưu trữ. Còn 65 tín hiệu B1 và 24 tín hiệu B3 thiếu locator đã xác minh. Không gán E-ID cho các tín hiệu đó.

```powershell
uv run --locked --group ml python -m eval.xai.measure_replay artifacts/runs/baseline-20261220T104943Z artifacts/runs/tuning-001 artifacts/runs/g2-vietnam-001/http-replay.json
```
