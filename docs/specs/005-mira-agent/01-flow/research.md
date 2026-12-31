# Bằng chứng chọn kiến trúc cho Mira

[Đường xử lý](pipeline.md) · [Nền dự án](../research.md) · [Quy tắc truy hồi](../05-knowledge/03-retrieval/spec.md)

Các tác giả dùng từ *agent* theo những nghĩa khác nhau. Với Mira, kết quả cần lặp lại được và người dùng quyết định việc xác nhận. Chúng tôi chọn luồng có thứ tự do ứng dụng điều khiển. Mô hình chỉ có quyền diễn giải hẹp. Dưới đây là cách áp dụng vào dự án, không phải một tiêu chuẩn chung của ngành. Các bài kỹ thuật không phải nguồn để khuyên người bị lừa chuyển tiền.

## Điều đã kiểm tra trực tiếp

| Tài liệu và phần đã đọc | Quyết định cho Mira | Phép thử có thể bác bỏ lựa chọn |
|---|---|---|
| [Harrison Chase, nhà sáng lập kiêm CEO LangChain, phỏng vấn Training Data](https://sequoiacap.com/podcast/training-data-harrison-chase) · đoạn bàn về vòng lặp, lưu trạng thái, LangSmith. [Bài viết LangChain](https://www.langchain.com/blog/how-to-think-about-agent-frameworks) · Short term memory và Human-in-the-loop | Lưu điểm tiếp tục dưới quyền chủ lượt. Để người dùng duyệt thay đổi trước khi chuyển bước. Chưa cần thêm framework | Dừng ứng dụng sau commit và trước hồi đáp. Phát lại đúng một biên nhận, không thêm câu hoặc gửi mạng |
| [Anthropic, Building effective agents](https://www.anthropic.com/research/building-effective-agents) · phân biệt workflow với agent và phần Routing | Tách hiểu, xác nhận, quyết định, giải thích. Không cấp công cụ ghi DB hoặc mở URL cho mô hình | Tắt hẳn mô hình. Bước bảo vệ, số câu và P1 vẫn như cũ |
| [Chip Huyen, Agents](https://huyenchip.com/2025/01/07/agents.html) · tools, planning | Xác định quyền từng công cụ trước khi nghĩ đến kế hoạch nhiều bước. Chỉ bộ điều phối được phát lệnh ghi có cấu trúc | Chèn tên công cụ vào dữ kiện nhập. Số lệnh ghi độc lập vẫn bằng số xác nhận hợp lệ |
| [Lilian Weng, LLM Powered Autonomous Agents](https://lilianweng.github.io/posts/2023-06-23-agent/) · planning, memory, tool use | Sự việc trong phiên, từ điển và kiến thức dùng chung có vòng đời riêng. Không đưa lịch sử nguyên văn vào kho dùng chung | Xóa phiên rồi truy hồi ở tài khoản khác, không có dấu vết riêng tư |
| [Simon Willison, The lethal trifecta for AI agents](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) · ba năng lực tạo rủi ro khi kết hợp | Tách dữ liệu riêng, văn bản không đáng tin và quyền gửi ra ngoài. Kiểm bằng danh sách trường cho phép ở điểm gửi | Thêm câu yêu cầu tiết lộ vào nguồn thử. Không có URL hoặc nội dung nguồn đi ra |
| [Anthropic, Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval) · BM25 và embeddings | Giữ mã chính xác, thử từ đồng nghĩa và vector trên nội dung được phép, so theo từng nhóm. Không áp số cải thiện của bài báo cho Mira | Tắt vector, kiểm các mã đối nghịch Q36 và độ trễ. Chỉ giữ nhánh mới nếu đo được lợi ích |
| [Hamel Husain, Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) · ba tầng đánh giá. [Anthropic, Demystifying evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) · grader, outcome và trial | Kiểm riêng lệnh, trạng thái cuối, phán xét của người và thử nghiệm có kiểm soát. Ghi nhiều lỗi trong một ca | Lời đáp nói “đã rút” nhưng DB vẫn còn sự kiện thì trượt. Thử nghiệm người dùng chỉ sau các chốt quyền và an toàn |

## Phần đối chiếu trực tiếp với Vetra

Bản đọc là [VetraDeepfake 5d769d0](https://github.com/LeGiaHung29805/VetraDeepfake/tree/5d769d0cf06cb9fff14cc15f03f2285e1dcaf614/specs/agent). Giữ bản tham khảo cũ trong [nhật ký nghiên cứu](../research.md) để tái hiện kết quả 006. Đây là bằng chứng về cách thiết kế, không phải chứng nhận Vetra đã chạy đầy đủ.

| Hợp đồng Vetra | Phần chuyển vào Mira | Điểm khác phải giữ |
|---|---|---|
| [001 phiên](https://github.com/LeGiaHung29805/VetraDeepfake/blob/5d769d0cf06cb9fff14cc15f03f2285e1dcaf614/specs/agent/001-agent-orchestration/contracts/session.schema.json), [002 sự kiện](https://github.com/LeGiaHung29805/VetraDeepfake/blob/5d769d0cf06cb9fff14cc15f03f2285e1dcaf614/specs/agent/002-agent-data-foundation/contracts/events.schema.json) | Phiên có phiên bản và sự kiện có phạm vi | Mira tách khoản gốc và phí thu hồi. P1 của mỗi liên kết bất biến |
| [003 quy tắc](https://github.com/LeGiaHung29805/VetraDeepfake/blob/5d769d0cf06cb9fff14cc15f03f2285e1dcaf614/specs/agent/003-agent-rule-base/contracts/rules.schema.json), [004 câu hỏi](https://github.com/LeGiaHung29805/VetraDeepfake/blob/5d769d0cf06cb9fff14cc15f03f2285e1dcaf614/specs/agent/004-agent-question-bank/contracts/questions.schema.json) | Lý do hỏi và thử đáp án trước khi phát | Dùng ý nghĩa 194 lựa chọn và Q49 nhiều ý. Không chuyển mọi câu về đúng hoặc sai |
| [005 nguồn, thẻ, gợi ý, thu hồi](https://github.com/LeGiaHung29805/VetraDeepfake/blob/5d769d0cf06cb9fff14cc15f03f2285e1dcaf614/specs/agent/005-agent-knowledge-base/data-model.md) | Kiểm điều cấm trước xếp hạng, HINT còn thiếu đúng một ý, không lấy HINT làm dẫn chứng. Hai bản thử để diễn tập thu hồi | Không lấy thẻ deepfake, độ ưu tiên K06 hay luật YES của Vee làm luật Mira. Mira dùng tối đa hai nhận định và các mã cụ thể |
| [006 mẫu](https://github.com/LeGiaHung29805/VetraDeepfake/blob/5d769d0cf06cb9fff14cc15f03f2285e1dcaf614/specs/agent/006-agent-response-templates/contracts/templates.schema.json), [007 chấm điểm](https://github.com/LeGiaHung29805/VetraDeepfake/blob/5d769d0cf06cb9fff14cc15f03f2285e1dcaf614/specs/agent/007-agent-evaluation/contracts/scorecard.schema.json) | Tách mẫu với dữ liệu kiểm thử và nhãn chấm | Dùng người Việt, P1, B1/B3 và mẫu cần nguồn riêng. Không nhập kết quả Vetra vào bảng điểm Mira |
