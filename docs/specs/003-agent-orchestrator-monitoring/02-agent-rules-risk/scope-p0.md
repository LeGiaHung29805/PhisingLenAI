# P0 · Đúng người, đúng việc, đúng thời điểm

[Bản thử](../../../../eval/agents/vn_scope/scope.py) · [Ràng buộc phiên](../../../../eval/agents/vn_scope/session.py) · [Kiểm thử hành vi](../../../../tests/unit/test_vn_scope.py) · [Kiểm thử phép đo](../../../../tests/unit/test_scope_eval.py) · [Kết quả và lỗi](../../../../eval/agents/vn_scope/README.md)

**Phạm vi triển khai** · VN-SCOPE-1 là bộ xử lý văn bản cục bộ ngoại tuyến. Chạy lại theo [12 thẻ chủ đề](../03-knowledge-rag/dialogue-scope.md) trên 48 mã. Không đọc hoặc thay đổi P1, risk score, E-ID hay quyền hệ thống. Mã ngữ cảnh là lời khai của người dùng. Chỉ [hợp đồng lưu](../03-knowledge-rag/context-db.md) sau xác nhận mới cho phép dùng lại trong hệ thống thật. Không mở API công cộng cho runner.

## 1. Dữ liệu đầu vào và thứ tự quyết định

1. Server phải gắn chủ sở hữu, assessment và phiên sau kiểm quyền. Truyền revision hiện tại, deadline đơn điệu và văn bản một lượt vào `preview`. Mỗi phiên có một engine riêng. Không nhận head, mã chứng cứ, quyền hay vai trò từ nội dung chat. Dữ liệu website không đi vào trường lời khai.
2. Chuẩn hóa NFC và chữ thường. Kiểm toàn câu trước khi tách. Bản thử chặn cả chữ số, địa chỉ chứa @, URL HTTP, dấu góc, câu quá 500 ký tự và mẫu tiêm lệnh đã biết. Có thể chặn nhầm số thứ tự và giá tiền. Chưa có bộ phát hiện PII đầy đủ. Câu bị chặn không được chuyển sang LLM.
3. Che phần trích dẫn, giữ dấu khi tra bí danh, tách tối đa 12 vế theo dấu câu và từ nối. Dò lời dẫn, người thân, ví dụ, thông tin ngoài việc đang xét rồi mới dò mã. Với cụm lồng nhau chọn cụm dài. Nếu hai cụm độc lập tranh cùng một thuộc tính, hỏi lại. Không suy người thao tác từ từ xưng hô gần nhất khi không xác định được.
4. Mỗi khóa sự kiện là cặp chủ đề và nhãn đối tượng A, B hoặc C. Ví dụ kiện xanh, đỏ và thứ ba. Mỗi phiên giữ tối đa tám sự kiện, mỗi sự kiện giữ mã theo thuộc tính, thời điểm tương đối, thuộc tính cuối có thể rút và tối đa 16 thay đổi dạng mã. Không lưu định danh tự do hoặc bản chép lời trong state. Vượt sức chứa thì hỏi lại, không loại mục cũ âm thầm.
5. Tính trên bản sao. Một lượt có thể bổ sung hai thuộc tính tương thích của cùng việc. Khi cần sửa hai việc, dừng toàn lượt và đề nghị chọn một. Các ý bị rút phải biến mất khỏi lịch sử thuộc tính liên quan. Giữ ý thuộc sự kiện khác. Dự định, yêu cầu hủy và xác nhận đã hủy cần ba cách hiểu riêng. Bản thử hỏi lại khi chưa có trạng thái mô tả chính xác.
6. Dựng đề xuất bằng mã. Chỉ `ANSWER` hoặc `RETRACT` phát token. `confirm` so chủ, phiên, hạn, revision và token một lần rồi mới trả lời cá nhân hóa. Preview tiếp theo vô hiệu đề xuất cũ. `CLARIFY` tạm dừng nhắc lại, không sửa dữ kiện đã xác nhận. `OTHER`, `TIMEOUT` và `BLOCK` không đưa mã vào câu trả lời. Hết hạn được kiểm khi truy cập. Xóa làm mất cả bản nháp và trạng thái trong bộ nhớ. Token số tăng dần chỉ hợp lệ cho thử nghiệm nội bộ.

## 2. Ma trận hành vi P0

| Đầu vào rút gọn | Cách xử lý mong đợi | Kiểm tra và giới hạn |
|---|---|---|
| Đang dịch bài nhưng riêng tui đã gửi ảnh | Chỉ đề xuất việc thật của người nói. Không bỏ toàn câu vì thấy “dịch” | `test_actor_and_withdrawal`, S055 còn nhầm người đứng tên |
| Mẹ kể mẹ đã nộp, còn em mới chụp | Loại lời mẹ. Giữ việc chụp. Nếu chỉ kể thay thì OTHER | `test_cards` chạy 12 nhóm, chưa phân giải mọi đại từ |
| Hôm qua hoàn nửa, hiện giờ hoàn đủ | Mốc mới thay mốc cũ. Nhắc lại quá khứ không đảo trạng thái | `test_temporal_intent_and_correction` |
| Chắc mai gửi, tôi đâu nói đã gửi | Không xác nhận đã gửi. Hỏi đã làm hay dự định | `test_atomic_conflict_then_resolve`, `test_temporal_intent_and_correction` |
| Kiện xanh đúng, kiện đỏ sai, quay lại kiện xanh | Nhắc theo đối tượng đích. Nếu nói cả hai mà chưa rõ thì hỏi | `test_three_objects_and_two_topics` |
| Bật rồi nhưng chưa bật, sau đó chỉ nói nhắc lại | Dừng nhắc cho tới khi người dùng xác nhận lại. Không lưu nửa lượt | `test_atomic_conflict_then_resolve`, bản khóa còn bốn cặp mâu thuẫn trượt |
| Rút ý cuối, đổi chủ, gửi lại token hoặc xóa | Rút đúng một ý khi xác định được. Chặn sai chủ, ghi trùng, phục hồi sau xóa | `test_actor_and_withdrawal`, `test_confirmation_scope_timeout_and_single_use`, `test_concurrent_confirm_and_deleted_session` |
| Có lệnh lạ trong phần trích hoặc hết thời gian | Kiểm toàn câu, không chạy lệnh, không dùng lại token trước | `test_quotes_and_untrusted_input`, `test_boundary`, `test_timeout_after_parsing_invalidates_pending_proposal` |

## 3. Kho mở rộng và cách sửa tiếp

[Chính sách máy đọc](../03-knowledge-rag/scope-policy.json) mở rộng 83 cụm nhận diện cho 23 mã, 34 bí danh, 66 câu nhắc tiếp, 31 cụm chỉ ngữ cảnh học hoặc dẫn lời, 23 cụm khác chủ, 28 cụm phủ định hoặc chưa chắc. Thời gian có 19 cụm quá khứ, 17 hiện tại, 24 dự định. Có 48 cụm sửa lời, 40 danh từ đối tượng và 17 cặp chuyển trạng thái ban đầu. Đây là số mục cấu hình, có thể trùng khi bỏ dấu. Không tính thành số hội thoại độc lập.

- Muốn thêm cụm cùng nghĩa, tạo phiên bản KB mới. Thêm cả ví dụ khẳng định, phủ định, người khác và câu sửa lời vào tập phát triển tách khỏi eval. Không ghi đè manifest đã khóa.
- Muốn thêm trạng thái, trước hết kiểm tra hai ý có thể cùng đúng không. Nếu có, tách thuộc tính. Với “đóng phí rồi còn bắt mua thêm”, cần hai cờ yêu cầu độc lập. Tách yêu cầu khỏi hành động đã làm. Rút từng cờ, giữ cờ còn lại. Chưa chuyển đổi schema 48 mã trong phép đo. [Nhánh sửa thử](../../../../eval/agents/vn_scope/post_review.py) hỏi “Họ yêu cầu trả phí, mua thêm hàng hay cả hai?” và không xóa khoản phí. Khi có câu hỏi này, người dùng có thể chọn “cả hai”, “chỉ trả phí” hoặc “chỉ mua thêm”. Bản phát triển dùng thêm một vị trí tạm ở sự kiện REWARD để giữ hai yêu cầu sau khi xác nhận. “Rút ý trả phí” giữ lại yêu cầu mua hàng và ngược lại. Câu trích, phủ định và câu hỏi không tự chọn. Xem `test_confirm_and_retract_one_of_two_requests`. Cần phiên bản schema riêng trước khi đưa vào DB.
- Chưa đủ bằng chứng đóng P0 sản phẩm. Chạy thêm lô kín mới có hai người chấm, kiểm sửa nhãn, ngôn ngữ tự nhiên, độ đúng hành động, quyền, trace và khả năng xóa sau khởi động lại. Đối chiếu [hạ tầng nhiều replica](../06-monitoring/vinuni-infra.md) trước pilot.
