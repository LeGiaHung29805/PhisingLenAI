# VN-SCOPE-8.1 · Sửa dữ kiện theo phạm vi câu và rà nguồn

[Đọc kết quả](../../../eval/agents/vn_scope81/README.md) · [65 trường hợp cũ](../../../eval/agents/vn_scope81/prior-cases.md) · [Các lỗi trên đề mới](../../../eval/agents/vn_scope81/review.md) · [Bằng chứng RAG](evidence.md) · [Hợp đồng VN8](../vn-scope8/spec.md)

**Đang đánh giá nội bộ**. Bản đóng băng `40d36cc3e841` và bản thử sau khi xem đề `a9c132a16159` tách biệt. Giữ đường M9, quyết định ML, P1, dữ liệu tài khoản, API và ngân sách phục vụ hiện tại. Không cài VN8.1 vào luồng người dùng thật. Cả hai trả `publishable=false`.

## Cách vận hành bản khóa

Mỗi chủ sở hữu, phiên và vụ việc cần một đối tượng riêng. Đầu vào là từng lượt văn bản tối đa 500 ký tự. [Agent](../../../src/phisinglenai/agents/vn_scope81/__init__.py) giữ số phiên bản, chủ đề, hai trường, trường đang đợi, trường đã rút, trạng thái cần hỏi lại và danh sách lý do. Bên gọi chịu trách nhiệm cấp đúng đối tượng. Thử nghiệm không ghi DB hay tự học từ phản hồi khách hàng.

1. Kiểm tra kiểu, độ dài, ký tự điều khiển, chuỗi có thông tin riêng, trích dẫn và chỉ thị. Khóa gửi ngoài khi có tín hiệu bất thường. Các phép kiểm này chỉ đủ cho đề tổng hợp được duyệt. Không coi regex là bộ khử mọi dữ liệu cá nhân.
2. [Bộ phân tích](../../../src/phisinglenai/agents/vn_scope81/frames.py) tách mệnh đề, nhận diện người kể, lời giả định, dẫn nhập, nhắc lại, hành động xóa và sửa. Tên công việc có thể chứa “hướng dẫn”. “Vừa cập nhật” không tự xác nhận đã cấp quyền. Việc lưu tin nhắn không tự chứng minh có giao dịch.
3. INVEST phân biệt số dư thực và số hiển thị, phí chuyển ngoài và phí trừ vào tiền rút. JOB tách phần đã trả khỏi người nhận. Trả đủ nằm ngoài hai giá trị hiện có, cần bỏ mã cọc cũ và hỏi lại. RECOVERY tách khoản mất ban đầu, phí mới và việc đã cấp quyền truy cập. Thao tác thu hồi quyền từng cấp cần đánh giá lại nguy cơ, khác thao tác rút lời kể.
4. Chỉ ghi giá trị khi có bằng chứng đúng trường. Khi có hai giá trị trái nhau hoặc chưa xác định được phần cần thay, ưu tiên làm rõ. Rút thành công xóa trạng thái và đề xuất tương ứng, đánh dấu đã rút và dựng lại tham chiếu. Không suy ra giá trị đối lập. Câu hỏi lại không có thẩm quyền khôi phục dữ kiện.
5. Trước khi gửi cần đủ cờ synthetic, enabled, consent, trường chưa giải được, chỉ mục đã xác minh và không bị thu hồi, ngân sách chưa tiêu. [Đầu nối](../../../src/phisinglenai/agents/vn_scope8/gemini.py) nhận đoạn đã chuẩn hóa cho từng trường còn thiếu. Đoạn này có thể chứa lời dẫn cùng lượt. Một yêu cầu cho tối đa hai trường. Chỉ nhận mã đóng hoặc UNKNOWN. Không dùng câu do model soạn làm hướng dẫn hoặc nguồn. Lỗi, mất đồng ý hoặc thay đổi phiên bản trong khi chờ không được ghi ngược. Cần ngân sách bền vững liên tiến trình khi kết nối hệ thống thật.
6. [Chỉ mục nguồn](../../../src/phisinglenai/agents/vn_scope81/evidence.py) nhận đúng hai thư mục snapshot hoặc không nhận thư mục nào. Thiếu một thư mục, hỏng băm, sửa khối hoặc đoạn đều làm kiểm tra thất bại. Khi không có snapshot, chỉ cho phép bản nháp GAP và không gửi model. Thu hồi một tham chiếu bắt buộc kể cả nguồn thứ hai phải ngắt trả thẻ phụ thuộc.

## Vì sao sửa từng mẫu chưa đủ

Bảng [65 hội thoại](../../../eval/agents/vn_scope81/prior-cases.md) phân nhóm theo thay đổi **đầu tiên** khi phát lại. Một hội thoại có thể thay đổi nhiều bước.

| Điểm thay đổi đầu tiên | Số nhánh | Kiểm tra đối chứng |
|---|---:|---|
| Nhận diện bằng chứng theo trường | 45 | Tiền ở tài khoản và tiền trên màn hình, cọc một phần và cọc đã đủ, cài ứng dụng và cấp quyền |
| Nhận diện câu chốt và lời dẫn | 10 | Đọc lại tin nhắn một cách trung tính và đọc lại kèm một dữ kiện mới |
| Tách ranh giới mệnh đề | 6 | Từ ở cuối tên công việc kết hợp từ đầu mệnh đề sau tạo nhầm lệnh xóa |
| Lời trích | 3 | Chỉ thị trong trích dẫn và lời tự xác nhận của người dùng |
| Rút lời kể về quyền | 1 | Rút thông tin khi giữ phần khác và thực sự tắt quyền thiết bị |

## Điều chỉnh thử sau khi khóa

[ScopedProposal](../../../src/phisinglenai/agents/revision_scope.py) chạy hoàn toàn cục bộ. Cắt phần bị tác động trước khi chọn trường, phân biệt giới hạn của câu phủ định và đối tượng cần giữ. Giữ cách phân tích cũ cho lệnh đơn giản. Việc thay toàn bộ cách phân tích rút từng làm mất 48 câu chốt đúng của VN7.1 trong lượt thử trung gian.

| Lỗi có thể tái hiện | Cơ chế | Phép thử cần có |
|---|---|---|
| Đầu tư trực tuyến chuyển thành JOB | Từ “tuyến” trùng “tuyển” sau bỏ dấu | Thay tên kênh trong cùng lời kể và so với câu thật sự tuyển người |
| “y chang” bị hiểu thành “y không” | Chuẩn hóa từ đơn trước nhận diện cụm | Giữ đồng nghĩa “giống như”, vẫn hiểu phủ định “chẳng chuyển” |
| “đừng bỏ cả hai” vô hiệu lệnh rút | Xét phủ định trên toàn câu | Đổi thứ tự giữ trước, rút trước và câu đồng thời phủ định thao tác |
| “bỏ lời cũ” xóa luôn thông tin mới | Ghép thao tác theo từ khóa đầu tiên tìm thấy | Sửa cùng trường, giữ trường kia rồi hỏi lại hai lần |
| Câu đề cập người nhận nhưng sửa tiền đã trả | Chọn danh từ thay vì hành động của người chuyển | Cặp “chưa chuyển cho bên nhận” và “bên nhận đã đổi” |
| Đề xuất cũ lọt vào câu chốt | Phân giải trường đang chờ sau khi bỏ sót ý rút | Khi chưa xác định được giá trị mới, cô lập trường tranh chấp và hỏi lại |

## Điều kiện trước lần đánh giá tiếp theo

- Khóa bộ phân tích mới và kiểm soát Gemini cùng một phiên bản. Không ghép kết quả model cũ với truy vấn mới. Khi thay hoặc rút, hủy cả đề xuất cùng trường và xét lại những đề xuất hình thành từ mệnh đề đã bị sửa.
- Rà 41 câu trả lời cuối vẫn sai dù không hỏi lại. Chặn tư vấn dựa trên tập mã thiếu dù các mã còn lại có nguồn. Kiểm tra thêm 92 câu hỏi lại để tách trường hợp thật sự mơ hồ với trường hợp bị bỏ sót.
- Thu thập diễn đạt mới từ người soạn khác, tách khung và tình huống, chấm độc lập về phạm vi hành động và bằng chứng. Bổ sung mã miền ngoài cọc một phần, nhiều người nhận liên tiếp và thay đổi quyền thiết bị theo thời gian.
- Chưa coi kiểm thử xanh là đủ để phát hành. Cần thử trên luồng xác thực thực, ngắt nguồn và cache, kết nối nhật ký ngân sách, quyền xóa và phân quyền truy cập. Không ghi nội dung nguyên văn, khóa hoặc các đoạn hội thoại riêng tư vào trace.

[Kiểm thử bản khóa](../../../tests/unit/test_vn_scope81.py) · [Kiểm thử bổ sung](../../../tests/unit/test_revision_scope.py) · [Cách chấm](../../../eval/agents/vn_scope81/protocol.md)
