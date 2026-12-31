# VN-SCOPE-7.1 · Phân biệt dữ kiện mới với lời kể cũ

**HOLD · DRAFT_LOCAL.** [Bản từ vựng](revision.vi.json) · [Bộ đọc](../../../../../src/phisinglenai/agents/revision_guard_vi.py) · [Trạng thái Agent](../../../../../eval/agents/vn_scope7_1/agent.py) · [Cách xử lý](../../02-agent-rules-risk/scope7_1.md) · [Đo độc lập theo thời điểm khóa](../../../../../eval/agents/vn_scope7_1/README.md) · [Thử đề xuất mã và lời trích](event-lab.md) · [Giao diện tự sửa theo từng ý](../../02-agent-rules-risk/vn71-owner.md)

[Câu hỏi theo nhóm website](site-review.md) · [Từ vựng theo mục đích](site-purpose.vi.json) · [Phép đo từng mã](../../../../../eval/agents/vn_scope7_1/site-metrics.json). Các tài nguyên thử sau chấm tách khỏi 404 mục đã khóa. Trên 36 câu viết sau lần khóa luật theo trang, nhánh phát triển đạt 35/36, còn thiếu trạng thái chỉ thấy tiền trên sàn ở P32.

## Dữ liệu được phép dùng

Bản 7.1 thêm **404 mục thuộc 18 vai trò** cho lời kể tiếng Việt. Một mục trong hai vai trò được đếm hai lần. Đây là cụm nhận diện quan hệ trong câu. Một từ khớp không chứng minh người dùng đã chuyển tiền, đã cấp quyền hay đã nhận được tiền. Mỗi dòng trong JSON phải qua chuẩn hóa tiếng Việt dùng chung, escape ký tự đặc biệt và kiểm trùng trong cùng vai trò. Khớp cụm dài trước, theo ranh giới từ. Sai phiên bản, sai hash, thiếu vai trò, mục rỗng hoặc trùng sau chuẩn hóa đều phải dừng nạp.

| Công dụng | Vai trò và số mục | Ranh giới khi áp dụng |
|---|---|---|
| Xác định ý đính chính | `replace` 28, `new_value` 19, `remove` 30, `keep` 15, `cancel` 20 | Tách ý cũ khỏi ý mới. Phân biệt rút tiền, rút lời và thu hồi quyền thiết bị. Hủy đề nghị sửa không tương đương phủ định sự kiện |
| Xác định người nói | `reported` 28, `outsider` 28 | Phân biệt người thực hiện với người nhận tiền. Chỉ dùng mệnh đề về bản thân khi tách được hai chủ thể |
| Phân biệt vụ | `stay` 17, `job` 22, `recovery` 21 | Cọc phòng, ứng tiền nhận việc và phí đòi tiền thuộc ba vụ khác nhau. Tên miền, từ cọc hay từ chuyển riêng lẻ không xác nhận chủ đề |
| JOB | `recipient` 27, `unchanged` 26, `changed` 24, `part` 22 | Đổi người liên hệ có thể chưa đổi tài khoản thu cọc. Trả một phần khác với chưa nộp |
| RECOVERY | `support_cost` 18, `access` 18 | Tách phí mới của bên nhận lấy lại tiền khỏi thiệt hại ban đầu. Có người yêu cầu điều khiển máy chưa đủ căn cứ ghi đã cho điều khiển |
| INVEST | `deduct` 20, `extra` 21 | Phân biệt trừ trong khoản rút với chuyển thêm. Kiểm tra riêng tình trạng tiền về thực tế |

## Ghép với các kho trước

1. [Từ vựng 7 và 30 câu hỏi](../scope7/README.md) tiếp tục phân tích chủ thể, diễn biến và trường cần xác minh. Câu hỏi xem trước chỉ dành cho người duyệt có quyền trên đúng phiên bản. Nếu ý cần sửa chưa rõ, việc nhắc lại không được xác nhận thay cho chủ phiên.
2. [Chỉ mục và lựa chọn provider](../scope6/README.md) giữ nguyên. BM25 xếp hạng bằng từ có trong văn bản. Nhánh dense dùng điểm tương đồng đã lưu giữa 36 mẫu truy vấn và 21 tài liệu. Agent chỉ ánh xạ cụm từ sang mẫu cục bộ. Từ vựng 7.1 không được tự bổ sung vào embedding, chỉ mục, tập nguồn hay câu trả lời đã duyệt.
3. [Bằng chứng hành động](../scope5/README.md) và [nguồn câu hỏi](../scope5_1/README.md) là hai tập riêng. Căn cứ cho một câu hỏi không tự chuyển thành căn cứ cho mọi bước tư vấn. Từng bước phải có đoạn tương ứng và còn quyền sử dụng. Kết quả rà ở [bảng độ phủ](../../../../../eval/agents/vn_scope7_1/evidence-coverage.json).
4. Nội dung người dùng bổ sung chỉ là dữ kiện của chủ phiên sau xác nhận. Chỉ gửi mã, đối tượng, phiên bản và yêu cầu rút nếu có vào API thử. Không học trực tiếp từ hội thoại, không đưa dữ kiện riêng vào bảng từ, embedding chung hoặc E-ID. Chuyển một cách nói mới thành mục chung cần mẫu tổng hợp, kiểm xung đột, rà quyền, khóa bản khác rồi thử trên đề mới.

## Kiểm nguồn và việc còn thiếu

[Thử thu hồi](../../../../../eval/agents/vn_scope7_1/revocation.json) dùng 16 nguồn, 12 hành động và 24 bước trong vùng cách ly. Trong 1.678 lượt đúng cả nội dung và hành động, chỉ có 353 lượt đủ đoạn hỗ trợ trực tiếp ở dạng nháp, 1.132 lượt có ít nhất một bước chỉ được hỗ trợ về bối cảnh, 193 lượt có ít nhất một bước thiếu đoạn. **Không có lượt đủ điều kiện công bố.**

| Thu hồi riêng | Lượt phát sinh thiếu đoạn | Lượt mất đủ hỗ trợ trực tiếp | Cần tìm căn cứ độc lập cho |
|---|---:|---:|---|
| A13 | 589 | 143 | Chứng từ nộp một phần, dừng quyền truy cập, xử lý phí đã gửi để lấy lại tiền |
| A06 | 435 | 0 | Tách khoản phí mới và bước trình báo |
| A14 | 435 | 143 | Từ chối quyền truy cập, kênh kiểm tra và thiết bị khác |
| A07 | 370 | 73 | Đổi người nhận và thời điểm phải nộp tiền |
| A03 | 347 | 73 | Xác minh lời mời trước khi ứng tiền |

Không cộng các hàng vì một lượt có thể phụ thuộc nhiều nguồn. Khi rút hết, cả 1.678 lượt đều có bước thiếu căn cứ. Mỗi lần đổi epoch phải vô hiệu kết quả cũ, lọc lại đoạn còn quyền và kiểm lại ngay khi chốt. Kịch bản chạy trên đối tượng duyệt cục bộ. Còn phải kiểm cache dùng chung, rollback, lịch sử, bản sao lưu và quyền công bố thật theo [R-03 và SV06](../../08-acceptance/spec.md).
