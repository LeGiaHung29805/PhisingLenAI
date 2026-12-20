# P03 · So sánh 21 tổ hợp trên cùng 10.787 mẫu train có HTML

20/12/2026 · [Dữ liệu](p01-data.md) · [Sàng lọc URL](p02-benchmark.md) · [Kết quả validation](baseline.md)

Mỗi ô là recall trung bình (%) ở FPR tối đa 1% của năm fold tách nhóm. Cùng ID, seed 42 và cùng cột cho từng hàng. Ngưỡng của từng fold chỉ phục vụ sàng lọc. Dùng lại bốn cấu hình đã chạy, bổ sung F01, F04 và F05 trên train. Danh sách từng cột theo nhóm được lưu trong `feature-groups.json`.

| Đầu vào | Số biến | XGBoost | LightGBM | CatBoost |
|---|---:|---:|---:|---:|
| F01 · URL lexical | 16 | 45,30 | 45,63 | 45,75 |
| F02 · URL đầy đủ | 28 | 60,52 | 60,01 | 59,96 |
| F03 · HTML/DOM | 24 | 59,59 | 58,19 | 58,79 |
| F04 · URL và thuộc tính tài liệu | 37 | 74,46 | 74,57 | 74,90 |
| F05 · URL, HTML/DOM, bỏ J | 49 | 79,44 | 78,88 | 79,33 |
| F06 · URL và HTML/DOM | 52 | 79,51 | 78,44 | 79,63 |
| F07 · Thêm tương tác thương hiệu và miền | 62 | 79,42 | 79,58 | 80,82 |

**Quyết định** — Fit thêm CatBoost F07 theo recall train CV cao nhất. XGBoost E03 giữ vai trò đối chứng. B2 vẫn dùng miền hiện tại làm gốc đối chiếu các tài nguyên ngoài trang, không nhận 28 cột A. J gồm tỷ lệ script ngoài miền, chuyển trang bằng JavaScript và chặn thao tác sao chép. Các tín hiệu đều lấy từ nội dung tĩnh.

Hai biến `is_url_shortener` và `is_free_hosting_platform` không đổi trên phần train ghép cặp. Cần kiểm tra ảnh hưởng của việc loại nhóm miền trùng test gốc trước khi quyết định bỏ chúng. Tách biệt với kiểm chứng từng biến ở Phase 4.

## Chạy lại

Thay giá trị của `$run` bằng thư mục run mới sau [P02](p02-benchmark.md). Mỗi thư mục chỉ thực hiện phép xác nhận ứng viên một lần để tránh ghi đè.

```powershell
$run = 'artifacts/runs/baseline-20261220T104943Z'
uv run --locked --group ml python -m phisingml.training.compare_groups $run
uv run --locked --group ml python -m phisingml.training.fit_challenger $run
```
