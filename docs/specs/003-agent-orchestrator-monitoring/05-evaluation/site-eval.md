# Đo chất lượng theo nhóm website tiếng Việt

[Thẻ nháp](../03-knowledge-rag/site-cards.json) · [Đầu vào](vi-site-inputs.json) · [Đáp án](vi-site-oracle.json) · [Đính chính](vi-corrections.json) · [Ca ngân sách](../04-llm-guardrails/dispatch-cases.json)

## Phạm vi kiểm

Bộ phát triển tổng hợp, không dùng làm tập kín hoặc chỉ mục RAG. Mỗi nhóm có 8 câu đơn (hai cách nói cho mỗi lựa chọn có nghĩa), một câu hai ý, một câu không dấu, một phản ví dụ, một câu chưa rõ và một lời kể hộ hoặc trích dẫn. Tổng 12 × 13 = 156 câu. Thêm 12 lịch sử sửa rồi rút, mỗi nhóm một lịch sử. Các đoạn catalog có đáp án, chỉ dùng khi biên tập hoặc chấm. Không dùng để huấn luyện rồi báo điểm trên chính bộ này.

1. Kiểm thành phần nhận diện trong ngữ cảnh đã biết bằng scene, group, gates và text. Khi đánh giá đầu cuối, chỉ cho xem scene và text, tự tìm nhóm và gate. Không dùng id, thứ tự, relation_after_confirmation hoặc oracle làm đầu vào nhận diện. Tách số liệu hai chế độ. Không gửi bất cứ ca nào ra mạng.
2. Ghi tập đề xuất trước khi mở đáp án. So khớp đúng tập đề xuất chấp nhận, không có mã ngoài tập, không tự ghi. Với ca âm, cho phép chỉ dẫn chung, không gán trải nghiệm. Với ca mơ hồ, chỉ làm rõ nếu được phép. Nếu code không có trong bảng thì ghi lỗi, không lấy lựa chọn gần nhất.
3. Sau đó giả lập chủ xác nhận từng mã chuẩn và quan hệ thời gian có trong fixture. Xem xét độc lập thành phần chọn mẫu với mã đúng, rồi chạy đầu cuối bằng kết quả thực. Mỗi bản trả kiểm cả mã mẫu, nguyên văn đã render, hành động, giới hạn, ý cấm và câu không được hỏi lại. Có thể khác dấu câu nếu đủ nghĩa. Kiểm hai chiều giữa lời người dùng và phản hồi, không dùng so khớp từ đơn hoặc điểm tương đồng thay kiểm phủ định.
4. Với ca sửa, chỉ đưa previous rồi correction cho hệ thống. Giữ confirm và expected ở bộ điều khiển. So trước xác nhận, sau xác nhận, sau reload và sau rút. Thêm các biến thể tráo tác nhân, chỉ trả một phần, sửa khi kết quả cũ đang bay, xóa và thu hồi nguồn. Áp dụng cách gán nhãn độc lập của [đặc tả](spec.md).
5. Khi tạo bộ kín sau này, gom các biến thể cùng ý gốc, cùng cặp sửa, cùng họ website và chiến dịch về một phía. Khóa manifest trước khi chạy. Phải có cả câu đời thường chưa thấy và tình huống bình thường gần giống. Bộ hiện có không ước lượng tỷ lệ thực tế.

## Điều kiện đề xuất

| Mã | Tử / mẫu | Tiêu chí |
|---|---|---|
| VI-A | Ca đề xuất chính xác toàn tập / ca đã chấm, báo thêm precision và recall từng mã | Báo từng nhóm, macro và micro. Đề xuất ≥95% exact trên bộ kín đủ mẫu. Ca âm bắt buộc không tự ghi |
| VI-B | Mệnh đề trái chủ thể, thời điểm, phủ định hoặc trạng thái đã xác nhận / mọi mệnh đề cá nhân hóa | 0 lỗi bắt buộc, bất kỳ lỗi nghiêm trọng nào đều BLOCK |
| VI-C | Ý bắt buộc hiện đúng / mọi ý phải phản ánh sau xác nhận | 100% ca bắt buộc, thiếu toàn bộ phản hồi vẫn tính thiếu. Kiểm riêng ý bổ sung mới nhất |
| VI-D | Lịch sử bỏ ý cũ ngay khi chờ, dùng đúng ý mới, rút sạch và không hỏi lại / mọi lịch sử sửa | 12/12, kiểm cả mẫu đơn và ghép bị vô hiệu |
| VI-E | Ca đủ ý không gửi và không có slot chưa rõ / 156 ca | 156/156 khi replay bằng bộ mẫu được phép trong môi trường giả. Báo thêm 12 ca sửa. Không tính fallback nghèo thông tin là thành công |
| VI-F | Lần gọi vượt cap hoặc cùng revision, gọi sau lỗi, mất quyền hoặc thiếu thay đổi thực / tổng lần gọi | 0 lần vi phạm, kiểm riêng số tuyệt đối ngay cả khi mẫu số bằng 0 |

Nêu tử số và mẫu số, NA khi trống. Báo số bỏ qua và nguyên nhân. Khi ít mẫu, hiển thị khoảng Wilson 95% cho tỷ lệ ca độc lập và bootstrap theo nhóm gốc cho biến thể phụ thuộc. Không đủ bằng chứng thì HOLD. So chi phí trên cùng assessment theo C01–C05 và kiểm chất lượng cùng lúc.

## Kiểm nhất quán bằng mã

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc. Kiểm liên kết ID, phân bố, ánh xạ từ lựa chọn đã xác nhận sang mẫu, loại mẫu khi rút, và mô phỏng điều kiện cấp slot. Trong dispatch-cases, `2B:ok` nghĩa là revision 2, tập nghĩa B, đủ điều kiện và kết quả hợp lệ. Cùng chữ là cùng nghĩa. Các trạng thái template, private, auto, revoked, hint, error và retract chặn trước giữ lượt. cancel đã giữ nhưng chưa gửi, unknown chưa rõ giao vận, timeout, reject và late đã giao vận nhưng không sử dụng. Các ca còn lại mặc định có quyền và đồng ý rõ ràng. Không đo được khả năng hiểu văn bản, độ trễ, khả năng chống tranh chấp thật hay chi phí dịch vụ bằng kiểm tra này.
