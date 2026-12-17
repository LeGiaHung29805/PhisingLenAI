# Hướng dẫn xây phần xử lý phía sau

“Backend” là phần nhận yêu cầu từ giao diện, kiểm tra quyền, đọc dữ liệu, chạy đánh giá và lưu kết quả. Màn hình trong prototype hiện chỉ mô phỏng phần việc này.

## Đọc những file nào?

1. [Thứ tự làm P1/P2](../01_THU_TU_LAM_P1_P2.md) — biết việc nào cần làm trước.
2. [HANDOVER.md](HANDOVER.md) — mục 3 ghi từng chức năng; mục 5 chỉ cách xử lý; mục 6–7 giải thích dữ liệu.
3. [contracts/api.md](contracts/api.md) — các địa chỉ gọi và dữ liệu phải gửi/nhận. Có phân biệt phần đã thiết kế với phần mới đề nghị.
4. [data-model.md](../04_POSTGRESQL/data-model.md) và [SQL](../04_POSTGRESQL/001_schema.sql) — tên bảng, trường và giới hạn dữ liệu.
5. [tasks.md](tasks.md) — file cần tạo/sửa cho từng việc.

Các tên như FastAPI, SQLAlchemy, psycopg và Alembic trong bản thiết kế là tên thư viện để người viết mã tra cứu/cài đặt. Không đưa những tên này vào lời hướng dẫn thông thường dành cho người dùng.

## Tình trạng mã nguồn hiện có

Dự án dùng Python cho phần xử lý, React cho giao diện và PostgreSQL là nơi lưu dữ liệu được chọn trong bản bàn giao. Phần xử lý hiện mới có địa chỉ kiểm tra tình trạng chạy. Các địa chỉ kiểm tra website, hỏi đáp, góp ý và quản trị vẫn phải viết. Danh sách trong tài liệu trao đổi dữ liệu chưa có nghĩa là tính năng đó đã chạy thật.

Mã nguồn thật nằm trong repository gốc. Những đường dẫn dưới đây tính từ gốc dự án, không từ thư mục bàn giao.

| Nơi viết mã | Phần việc |
|---|---|
| `src/phisinglenai/api/` | Nhận dữ liệu từ giao diện, kiểm đăng nhập/quyền, trả kết quả hoặc lỗi |
| `src/phisinglenai/persistence/` và `migrations/` | Phần cần tạo thêm để kết nối PostgreSQL và quản lý thay đổi bảng |
| `src/phisinglenai/snapshots/`, `features/` | Đọc bản sao trang và lấy các dấu hiệu dùng cho đánh giá |
| `src/phisinglenai/inference/`, `assessment/`, `orchestrator/` | Chọn công cụ đánh giá đã được duyệt, điều phối và ghi kết quả ban đầu |
| `src/phisinglenai/evidence/` | Chỉ rõ nhận xét dựa vào đoạn nào của bản sao |
| `src/phisinglenai/verification/`, `agents/` | Hỏi điều còn thiếu, cho sửa/bỏ qua và chọn lời khuyên |
| `src/phisinglenai/knowledge/`, `feedback/`, `observability/` | Quản lý hướng dẫn, nhận góp ý và theo dõi lỗi |
| `frontend/src/features/` | Viết giao diện thật theo hành vi đã thống nhất trong prototype |
| `phisingml/` | Chuẩn bị dữ liệu, huấn luyện và kiểm tra cách đánh giá |

## Làm một lượt kiểm tra như thế nào?

1. Xác định ai gửi, người đó có quyền dùng bản sao không, địa chỉ có hợp lệ không.
2. Nhận diện lần gửi lại: cùng người, cùng mã yêu cầu và cùng nội dung thì trả lại kết quả đã có; nội dung khác thì báo xung đột.
3. Đọc bản sao ở trạng thái không cho chạy mã trang; ghi rõ đọc được địa chỉ, nội dung hay thiếu phần nào.
4. Ghim bản công cụ đánh giá, hướng dẫn và câu hỏi đang được phép dùng. Chạy đánh giá trên đúng bản sao đó.
5. Lưu kết quả ban đầu cùng căn cứ trong một lần ghi dữ liệu thống nhất. Không có công cụ hợp lệ thì báo chưa đánh giá được, không gán nguy cơ thấp.
6. Cho người dùng xem cảnh báo trước; chỉ mời trả lời thêm khi phù hợp. Có thể bỏ qua mà vẫn xem được hướng dẫn.
7. Chỉ ghi câu trả lời đã được xác nhận. Sửa câu thì dùng lựa chọn mới, giữ nguyên điểm ban đầu.
8. Ưu tiên lời khuyên đã duyệt. Nếu cần soạn thêm, chỉ một bên được giữ quyền gửi tối đa một lần; chờ quá lâu chuyển về mẫu, không tự gọi lần hai.
9. Khi xem lại, kiểm hướng dẫn đã bị thu hồi/hết hạn chưa. Nếu có, bỏ lời khuyên đó và đưa hướng dẫn chung.

## Những quy tắc không được làm sai

- Không tin mã người dùng do giao diện tự gửi để quyết định quyền. Lấy danh tính từ đăng nhập đã kiểm tra.
- Không lưu mật khẩu, mã xác nhận, câu trò chuyện nguyên văn hoặc địa chỉ có thông tin bí mật vào nhật ký.
- Không sửa điểm ban đầu từ câu trả lời, phản hồi hay kết quả thử nghiệm phía sau.
- Không cho một người tự soạn rồi tự duyệt cùng nội dung.
- Không xóa dấu ghi nhận lượt soạn lời khuyên khi xóa lịch sử, vì có thể cấp lại lượt đã dùng.
- Không đưa câu trả lời sau đánh giá ban đầu hoặc mẫu giả vào dữ liệu huấn luyện ban đầu.

## Kiểm xong mới nối giao diện

Mỗi phần phải thử trường hợp đúng, dữ liệu thiếu/sai, người khác truy cập, gửi lại và hai bên cùng gửi. Đối chiếu phần P1/P2 trong lộ trình và [tiêu chí kiểm](../05_CACH_CHAY/quickstart.md). Khi thay đổi cách gửi/nhận dữ liệu, sửa tài liệu hợp đồng trước rồi sửa cả hai phía.
