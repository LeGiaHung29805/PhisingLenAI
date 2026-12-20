# Dữ liệu cho baseline nhị phân

Từ lượt 005, chỉ chạy lệnh tải và xử lý dữ liệu trong [Hugging Face Jobs](../../docs/specs/training/README.md). Khi test còn khóa, không gọi lệnh mặc định lấy cả shard test.

Nguồn [PhreshPhish v1.0.1](https://huggingface.co/datasets/phreshphish/phreshphish/tree/eca603e0ecd4f698f8d4d226c088659e72681239) do nhóm tác giả [PhreshPhish](https://arxiv.org/abs/2507.10854) công bố theo CC BY 4.0. Dùng nội bộ cho nghiên cứu. Biến đổi gồm chuẩn hóa miền, tạo đặc trưng tĩnh, kiểm trùng, loại nhãn mâu thuẫn và chia lại phần train. Dùng `label`, tuyệt đối không lấy `target` làm nhãn. Không truy cập trang trong dữ liệu hoặc chạy mã nhúng.

## Tái lập lượt thử

Chạy từ gốc repo với Python 3.12, uv và curl. Cần khoảng 12 GB cho dữ liệu nén và thêm dung lượng cho môi trường, cache và kết quả. Dùng nguồn công khai đã khóa revision, không cần đăng nhập.

```powershell
uv sync --locked --group ml
uv run --locked --group ml python -m phisingml.datasets.import_sources --workers 3
uv run --locked --group ml python -m phisingml.datasets.extract --workers 4
uv run --locked --group ml python -m phisingml.datasets.split_groups
uv run --locked --group ml pytest -q
```

- Lượt đầu dùng các phần train 000, 001, 014, 028, 042 và 054 để lấy mẫu trải trên các tệp trong giới hạn ổ đĩa. Không suy rộng điểm sang cả bộ. Tất cả 21 phần test gốc chỉ đọc ID, URL, HTML để loại giao nhóm. Không đọc nhãn test gốc. Mỗi shard được xác minh SHA-256 trước khi xử lý. Không đưa tập gốc, điểm từng URL hay artifact lên Git.
- ID là `sha256` do tác giả cấp. Hash nội dung tính riêng trên HTML UTF-8. Loại URL không đủ giao thức, hostname hoặc sai port. Dùng PSL đi kèm tldextract, không tải danh sách động. Ghép bắc cầu theo miền đăng ký, URL đã chuẩn hóa, ID, hash nội dung và cụm văn bản tĩnh sau khi bỏ script/style, chuẩn hóa khoảng trắng và chuỗi số. Với trang quá ngắn, ít từ hoặc lớn hơn 5 MB, dùng hash gốc cho cụm. Đây là phép xấp xỉ, không phát hiện mọi mẫu giao diện giống nhau. Nguồn này không có cột chiến dịch.
- Tách toàn bộ thành phần liên thông chạm test gốc rồi loại trùng nội bộ. Phân 10 phần theo nhóm, cân bằng hai lớp, gộp 7 phần train và chia train thành 5 fold. Ghi manifest, samples, labels, splits, khóa đối chiếu với tác giả và lý do loại trong `data/splits/<extractor>/pilot/`. Không dùng test để chọn cấu hình.
- Tên và thứ tự 62 biến trong `src/phisinglenai/features/schema.json` lấy từ Explorer. Danh sách thương hiệu, tên miền, từ khóa, cách tính độ đầy đủ và xung đột trong `web.py` là quy ước thử nghiệm. Trùng tên thương hiệu không xác minh quyền sở hữu. Khi HTML trống hoặc lớn hơn 2 MiB, chỉ được dùng A. DOM/JS chỉ phân tích tĩnh. Mỗi phiên bản phải kiểm lại tính đồng nhất với `snapshot_features` trước khi dùng.

Đây là pipeline file cục bộ cho nghiên cứu. Chưa đồng bộ PostgreSQL, chưa gán nhãn thủ đoạn T01–T07 hay phát hành model.
