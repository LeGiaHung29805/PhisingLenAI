> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Cấu hình local

Chạy `python scripts/setup_env.py` ở gốc repo sau khi clone. Script sao chép hai bản mẫu vào đúng thư mục và giữ cấu hình đã có. Bản mặc định chạy được với dữ liệu mô phỏng trên máy cá nhân.

| File | Biến | Thành phần đọc | Mặc định |
|---|---|---|---|
| `.env` | `UVICORN_HOST` | Uvicorn qua `uv run --env-file .env uvicorn phisinglenai.api.main:app --reload` | `127.0.0.1` |
| `.env` | `UVICORN_PORT` | Port HTTP của backend | `8000` |
| `.env` | `UVICORN_LOG_LEVEL` | Mức log của Uvicorn | `info` |
| `frontend/.env` | `API_PROXY_TARGET` | Vite chuyển các request `/api` đến backend khi phát triển | `http://127.0.0.1:8000` |

Khi đổi port backend, cập nhật cả URL đích của Vite rồi khởi động lại hai tiến trình. Khi triển khai bản build, cấu hình web server chuyển `/api` về backend cùng origin. Frontend chỉ gửi đường dẫn tương đối. Biến có tiền tố `VITE_` có thể xuất hiện trong bundle trình duyệt.

Chia sẻ giá trị mẫu qua `.env.example`. Git bỏ qua hai file local, biến thể `.env.*`, cache công cụ, môi trường Python, node_modules, dữ liệu nghiên cứu và bundle huấn luyện.
