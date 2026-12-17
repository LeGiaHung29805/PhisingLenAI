# Hướng dẫn PostgreSQL và dữ liệu mẫu

PostgreSQL là nơi lưu dữ liệu của sản phẩm khi xây bản dùng thật. Bộ bàn giao có thiết kế và file để tạo thử; ứng dụng hiện chưa được nối vào các bảng này.

## Chạy đúng thứ tự

| File | Dùng để làm gì? | Thứ tự |
|---|---|---:|
| [001_schema.sql](001_schema.sql) | Tạo 32 bảng và các quy tắc dữ liệu | 1 |
| [002_seed.sql](002_seed.sql) | Thêm 6 bản sao trang giả, 42 ô nhãn và 26 tình huống kiểm tra | 2 |
| [003_assertions.sql](003_assertions.sql) | Thử các giới hạn quan trọng; dữ liệu phát sinh trong phép thử được hoàn tác | 3 |
| [fixture-manifest.json](fixture-manifest.json) | Ghi nguồn và mã kiểm tra nội dung các mẫu | Đối chiếu |
| [data-model.md](data-model.md) | Giải thích từng trường và giới hạn người viết mã phải giữ | Đọc trước khi viết phần lưu dữ liệu |

Chỉ chạy trên **database mới để thử**, không chạy vào dữ liệu đang sử dụng. Tạo bảng bằng file 001 một lần; muốn thử lại toàn bộ thì dùng một database mới có tên khác. Không có lệnh xóa database trong bộ hướng dẫn này.

## Lệnh chạy từ thư mục bàn giao

Cài PostgreSQL 18 và công cụ `psql`, `createdb` trước. Cấu hình đăng nhập trên máy; không viết mật khẩu vào tài liệu hoặc đưa lên kho mã.

```powershell
createdb phisinglenai_bangiao_20261217
psql -X -v ON_ERROR_STOP=1 -d phisinglenai_bangiao_20261217 -f ./04_POSTGRESQL/001_schema.sql
psql -X -v ON_ERROR_STOP=1 -d phisinglenai_bangiao_20261217 -f ./04_POSTGRESQL/002_seed.sql
psql -X -v ON_ERROR_STOP=1 -d phisinglenai_bangiao_20261217 -f ./04_POSTGRESQL/003_assertions.sql
```

Mỗi lệnh phải thành công mới chạy lệnh sau. Lỗi kết nối/đăng nhập phải được xử lý trước; không bỏ tùy chọn dừng khi gặp lỗi.

Kiểm số lượng:

```sql
SELECT count(*) FROM information_schema.tables
WHERE table_schema IN ('app', 'research'); -- 32
SELECT count(*) FROM research.sample;     -- 6
SELECT count(*) FROM research.annotation; -- 42
SELECT count(*) FROM research.scenario;   -- 26
```

## Dữ liệu được chia ra sao?

`app` giữ dữ liệu khi ứng dụng hoạt động: người dùng/quyền, bản sao trang, đánh giá, căn cứ, hỏi đáp, hướng dẫn, góp ý và nhật ký. `research` giữ dữ liệu nghiên cứu: nguồn được phép dùng, mẫu, nhãn, cách chia tập và lần huấn luyện. Không tự chuyển thông tin riêng của phiên hỏi đáp sang phần nghiên cứu.

Sáu mẫu trong file 002 khớp sáu tình huống Workbench. Điểm là số được đặt sẵn để thử cách xử lý, không phải kết quả dự đoán thật. Không huấn luyện hoặc báo cáo độ chính xác trên sáu mẫu giả này. Nguồn dữ liệu nghiên cứu và cách chống trùng giữa các tập được nêu trong mục 6 của [bản thiết kế](../03_BACKEND/HANDOVER.md).

## Các giới hạn phải giữ khi viết mã

- Điểm ban đầu nằm từ 0 đến 1 và không được sửa sau khi đã ghi thành công.
- Căn cứ phải thuộc đúng lượt đánh giá và đúng bản sao trang.
- Xóa lượt không được cấp lại quyền soạn lời khuyên đã dùng.
- Ghi nhớ cách trình bày và đóng góp mẫu là hai quyền riêng, ban đầu đều tắt.
- Người soạn và người duyệt cùng bản hướng dẫn phải khác nhau.
- Nhãn “chưa biết” không được tự đổi thành “không có”.
- Dữ liệu cùng miền hoặc cùng nhóm nội dung gần trùng phải nằm cùng một tập nghiên cứu.

SQL chỉ chặn được một phần. Các bước kiểm quyền, duyệt đúng nội dung, chia nhóm và chọn nguồn còn hạn vẫn cần viết ở phần xử lý. Trước khi dùng thật phải thử nhiều kết nối cùng thao tác và kiểm việc sao lưu/khôi phục. Lần bàn giao đã chạy SQL trên PostgreSQL nhúng; chưa thay cho phép kiểm PostgreSQL server và nhiều người dùng thật.
