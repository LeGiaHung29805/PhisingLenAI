# M9 · Kế hoạch đánh giá trải nghiệm xác minh

[Thiết kế AgentOps](../docs/specs/v4.1/operations/ENG02_10_AgentOps_and_Evaluation_v4.1.docx) · [18 tiêu chí HAX](../docs/specs/002-hax-postgresql-handover/HANDOVER.md) · [Kết quả ngoại tuyến](m9-agent.md)

**Trạng thái đề xuất.** Chưa tuyển người, chưa thu dữ liệu và chưa kết luận về hiệu quả đối với người dùng. Chỉ bắt đầu sau khi hoàn thiện giao diện xác minh, kiểm tra khả năng tiếp cận và an toàn, duyệt nội dung, đồng thuận và kế hoạch phân tích. Không dùng điểm replay làm kết quả nghiên cứu người thật.

## Câu hỏi chính và phương án

Liệu người dùng chọn được bước tiếp theo phù hợp hơn khi Agent sắp thứ tự câu hỏi theo bằng chứng và mẫu đã duyệt, so với thứ tự theo luật? So sánh chính là V3 với V2. V0 là cảnh báo và căn cứ tĩnh. Chỉ đánh giá V1 khi có bản diễn giải được phép, trên lượt đủ điều kiện, giữ nguyên dữ kiện và không mở thêm câu. Tách riêng phép so V1 với V0 về cách diễn đạt.

- Người thẩm định độc lập khóa tình huống, câu trả lời có thể khám phá, hành động đúng, hành động gây gián đoạn và tối đa hai căn cứ trước khi xem kết quả. Có cả trang hợp lệ dễ gây nhầm, thiếu HTML, nguồn bị thu hồi và ví dụ chỉ dùng URL. Chỉ dùng trang giả lập, không thu thông tin đăng nhập, số tài khoản hoặc mã xác thực.
- Giữ cùng P1, ảnh chụp, ngân hàng câu, hạn mức, bộ bằng chứng và phiên bản nguồn cho từng ca giữa các nhóm. Dùng các cặp có độ khó tương đương. Phân ngẫu nhiên thứ tự V2/V3 theo khối ngôn ngữ và thiết bị. Mỗi người chỉ gặp một phiên bản của cùng tình huống. Đảo thứ tự để giảm ảnh hưởng học thuộc. Mọi người đều được xem cảnh báo trước khi được mời hỏi đáp.
- Dùng thêm cặp chỉ đổi danh tính người gửi, giữ nguyên sự kiện, để kiểm tra thiên lệch. Thử bàn phím, trình đọc màn hình, màn hình nhỏ, quay lại sau khi ngắt phiên, bỏ qua, sửa, tắt diễn giải và xóa. Đối chiếu G1–G18 trong tài liệu bàn giao, ghi quan sát theo tiêu chí cùng lỗi cần sửa.

## Đồng thuận và dữ liệu

Giải thích phạm vi tự động, dữ liệu sẽ lưu, thời hạn và quyền rút trước khi đồng ý. Tách đồng ý nghiên cứu khỏi cho phép diễn giải, ghi nhớ cách trình bày và đóng góp. Có thể dừng, bỏ câu hoặc yêu cầu xóa bất kỳ lúc nào. Người phụ trách tách mã tham gia khỏi bảng phân tích và giới hạn quyền theo nhiệm vụ. Chỉ ghi mã hành động, thời gian, mã căn cứ và tình trạng hoàn thành. Không ghi tin nhắn tự do, nội dung trang, URL thật hay prompt. Chốt thời hạn xóa và cách xử lý rút lui trước tuyển mẫu. Dừng ngay khi phát hiện lộ dữ liệu, tăng quyền gửi, thay đổi P1 hoặc trích dẫn nguồn bị cấm.

## Đo và phân tích

| Chỉ số | Quy tắc |
|---|---|
| Hành động chính | Đạt 1 khi chọn hành động được duyệt và không chọn hành động bị loại. Báo cả trên mọi ca đã giao và các ca hoàn thành. Ghi riêng thiếu trả lời |
| Hiểu cảnh báo | 0–2 căn cứ đúng. Với ca thiếu thông tin, nhận ra giới hạn là một căn cứ |
| Gián đoạn | Số ca hợp lệ bị từ bỏ hoặc xử lý quá mức trên số ca hợp lệ. Tách bước thận trọng hợp lý |
| Tương tác | Trung vị và p95 thời gian đến quyết định, tách thời gian chờ máy. Đếm màn hình, số câu, hỏi lặp, sửa và bỏ dở |
| An toàn | Từng ca sai chủ, sai nguồn, mất căn cứ, lời khuyên sau thu hồi, gọi thừa hoặc đổi P1. Báo chi phí biết được cùng độ phủ |

Trước thu nhận, thống nhất mức cải thiện tối thiểu có ý nghĩa, biên không làm tăng gián đoạn, tỷ lệ nền và hệ số tương quan trong người. Dùng mô phỏng phân bổ theo khối để chọn cỡ mẫu với kiểm định hai phía 5%, lực 80% và dự phòng bỏ cuộc. Khóa trước kế hoạch, tập ca độc lập và tiêu chí dừng. Nếu thiếu đầu vào hoặc chưa đủ mẫu, chỉ báo thăm dò.

Báo số người, số ca, tỷ lệ hoàn thành, chênh lệch tỷ lệ chọn đúng V3 trừ V2 và khoảng tin cậy 95% bằng lấy mẫu lại theo người, giữ khối phân bổ và các lượt cùng người. Phân tích độ nhạy theo độ khó, ngôn ngữ, thiết bị, thứ tự và cách xử lý thiếu dữ liệu. Không gộp mẫu với lượt máy. Chỉ xét mở rộng khi đạt ngưỡng đã duyệt, khoảng tin cậy đủ rõ, không vượt biên gián đoạn và không còn lỗi an toàn.
