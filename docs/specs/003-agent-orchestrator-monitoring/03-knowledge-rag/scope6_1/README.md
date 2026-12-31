# VN-SCOPE-6.1 · Xác định lời kể và sự kiện

[Đặc tả kho tri thức](../spec.md) · [BM25, Gemini và hợp đồng thay provider](../scope6/README.md) · [Thiết kế sửa/rút](../../02-agent-rules-risk/scope6.md) · [Kết quả](../../../../../eval/agents/vn_scope6_1/README.md)

## Dữ liệu và quyền sử dụng

[Danh mục bổ sung](predicate-support.json) có ba miền, mỗi miền 14 cụm nhận diện chủ đề và 10 cụm cho mỗi trong bốn trạng thái. Tổng 42 gợi ý miền và 120 biểu thức chỉ trạng thái. Cụm từ được kiểm tra hash trước khi nạp và đưa vào chỉ mục theo các hồ sơ đã có. Mỗi lần đổi danh mục phải đổi phiên bản cache. Đây là dữ liệu mô phỏng ở trạng thái `DRAFT_LOCAL`. Một cụm khớp không thể thay bằng chứng người hỏi đã thực hiện hành động hay tạo quyền trích nguồn.

| Miền | Hai thông tin phải tách | Thử nghiệm cần kiểm tra |
|---|---|---|
| INVEST | Dòng tiền vào ngân hàng, cách thu phí | Báo thành công trên màn hình, sao kê của người khác, nộp tiền rời, trừ ngay từ khoản rút. |
| JOB | Khoản ứng cho đúng việc, nơi nhận | Còn nợ phần sau dù đã ứng một ít. Đổi người tư vấn có thể giữ nguyên nơi nộp. Đổi ca không tự chuyển cọc. |
| RECOVERY | Khoản trả riêng cho nhóm hỗ trợ, quyền trên máy của người hỏi | Mất tiền lần đầu, phí thu hồi, đã mở quyền, đã từ chối, bấm nhầm chưa chắc và cấp quyền trên máy của người khác. |

## Trình tự xử lý

1. [Bộ thử](../../../../../eval/agents/vn_scope6_1/agent.py) tạo bản sao trạng thái trước khi xử lý một câu. Chỉ nhận văn bản. Chặn đầu vào, câu dẫn, đổi miền chưa xác nhận, nhiều sự kiện chưa tách và vượt giới hạn trước khi sửa. Không chuyển nhãn kỳ vọng hay mã cặp vào quá trình này.
2. [Bộ nhận diện tiếng Việt](../../../../../src/phisinglenai/agents/discourse_vi.py) xác định diễn đạt người khác, dự định, mốc thay đổi, yếu tố thật sự mới và dấu hiệu hỏi lại. Giữ cả văn bản Unicode và bản chuẩn hóa. Câu mơ hồ vẫn cần hỏi lại. Chỉ xét một sự kiện trong một lần cập nhật.
3. Dùng [phép cập nhật](../../../../../src/phisinglenai/agents/context_revision.py) cho trường thay đổi của đúng sự kiện. Loại dữ kiện đã rút khỏi phần trả lời. Khi hỏi lại không để câu hỏi mới trở thành bằng chứng. Không ghi dữ kiện của người ngoài vào lịch sử của người hỏi. Đây là yêu cầu thiết kế, các ca chưa đạt nằm trong báo cáo.
4. Xếp hạng bằng BM25 và các hồ sơ vector cục bộ. Lọc lại theo miền, quyền, trạng thái thu hồi và dữ kiện trong lời người dùng. Không dùng bằng chứng yếu khi thẻ bị thu hồi. Giữ nguyên câu trả lời xác định từ bảng trạng thái để so sánh các cấu hình.
5. Ghi mã thẻ đã xếp hạng, đủ điều kiện, có dẫn chứng và thực dùng. Tệp replay thử nghiệm chỉ chứa nội dung tổng hợp hoặc dẫn chiếu đến nội dung tổng hợp. Không lấy nội dung hội thoại của người dùng thật làm dữ liệu chung.

## Điều kiện còn thiếu

[50 lượt phát triển](../../../../../eval/agents/vn_scope6_1/conversation-dev.json) và [24 câu kiểm tra nhầm chủ thể](../../../../../eval/agents/vn_scope6_1/attribution-dev.json) đều đã biết trước khi khóa. Kết quả trên đề mới còn 32/276 lượt gán nhầm và 25/48 nhánh rút mất ý cần giữ. Cần tách rõ chủ hành động, người sở hữu tiền hoặc máy và người kể. Phải chịu được đảo ngữ “chưa được trả”, tên của người thân, cụm nhắc một vụ đã nói, câu gõ tắt và câu nhờ hồi tưởng sau khi rút. Giữ `HOLD` cho đến khi kiểm chứng trên lô chưa dùng, có thẩm định nguồn, duyệt lời khuyên và thử tích hợp.
