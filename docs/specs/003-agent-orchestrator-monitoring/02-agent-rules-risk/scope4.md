# VN-SCOPE-4 · Hiểu ngữ cảnh trước khi tư vấn

[Đánh giá](../../../../eval/agents/vn_scope4/README.md) · [Bộ điều phối ngoại tuyến](../../../../eval/agents/vn_scope4/agent.py) · [Nhận diện ba nhóm](../../../../eval/agents/vn_scope4/focus.py) · [Chín nhóm còn lại](../../../../eval/agents/vn_scope4/breadth.py) · [KB](../03-knowledge-rag/scope4.json) · [24 điều kiện chấm hành động](../../../../eval/agents/vn_scope4/obligations.md) · [Áp dụng theo VinUni](../06-monitoring/vinuni-scope4.md)

## Ranh giới

Bản khóa nhận câu người dùng và lệnh reset riêng của bộ chạy. Đầu ra gồm topic, mode, facts và reply. Không thay P1, E-ID, ngưỡng rủi ro hoặc nhãn ML. Dữ kiện tự khai không làm website được chứng nhận an toàn. Không đọc lịch sử người khác, không gửi bằng chứng cho LLM. Không cấp quyền công bố nguồn. Mẫu hiện hành lấy từ [dialogue-kb.json](../03-knowledge-rag/dialogue-kb.json), vẫn phải được duyệt trước khi phục vụ thật.

Trong phiên bản này kho mở rộng có 39 ánh xạ chuẩn hóa, 90 cụm ngữ cảnh chuyên biệt (29 đầu tư, 34 việc làm, 27 thu hồi tiền) và 107 cách gọi thuộc tính trên 12 nhóm. Đó là số mục biên soạn. Nhiều mục gần nghĩa, không thể cộng vào số ca đánh giá độc lập. Biểu thức nhận diện mới tách khỏi câu tư vấn. Một câu bổ sung “đã nhận tiền” cần xét người nhận, khoản nào và trạng thái trước đó.

## Quyết định cho ba nghiệp vụ dễ lẫn

| Tình huống | Chọn trạng thái | Điều không được suy ra | Nghĩa vụ khi có đủ căn cứ |
|---|---|---|---|
| INVEST thấy số tiền trong app | DISPLAY nếu chỉ hiển thị, CREDITED nếu có xác nhận thực nhận | Không tự coi khoản rút về ngân hàng. Không xem lần rút thành công là bảo chứng | Dùng câu đối chiếu hoặc giới hạn ý nghĩa của lần thực nhận |
| INVEST thu phí | FEE_EXTRA khi buộc gửi riêng, FEE_DEDUCT khi mô tả khấu trừ | Yêu cầu chuyển phí không chứng minh đã chuyển. Không gộp hai chế độ thu làm một | EXTRA cần cả dừng và giữ thông báo. DEDUCT đối chiếu điều kiện, không suy ra yêu cầu chuyển riêng |
| JOB ứng tiền | UNPAID hoặc PART_PAID | Người tuyển yêu cầu ứng khác với việc đã trả một phần | Khi đã trả một phần, nội dung phải có đủ dừng, giữ biên nhận và liên hệ đơn vị thanh toán |
| JOB tài khoản nhận | CHANGED hoặc SAME | Tài khoản nhận lương của ứng viên khác với nơi nhận tiền ứng | Đổi nơi nhận cần xác minh độc lập. Việc giữ tài khoản cũ chưa xác minh được bên tuyển |
| RECOVERY dịch vụ hứa lấy lại tiền | FEE_UNPAID hoặc FEE_SENT | Không nhập số tiền mất ban đầu chung với phí dịch vụ. Không lấy tiền chuyển từ bên dịch vụ làm tiền người dùng đã gửi | Tách bằng chứng của hai khoản và chấm hành động đúng giai đoạn |
| RECOVERY thiết bị | ACCESS_DENIED hoặc ACCESS_GIVEN | Lời yêu cầu điều khiển khác với người dùng đã cho phép | Khi đã cấp quyền, mẫu phải phân biệt thiết bị đang có rủi ro với thiết bị dùng để liên hệ |

Ví dụ nghiệp vụ kép, người dùng mất tiền vì làm nhiệm vụ và giờ kể về dịch vụ nhận thu hồi. Cần xác minh bước đang hỏi. Đối tượng hiện tại có thể là dịch vụ thứ hai. Không tự áp lại câu về tiền ứng việc làm khi họ đang hỏi quyền trên thiết bị. Khi lời kể cùng lúc có cả hai và không thể chọn chắc chắn, hỏi đúng đối tượng trước, không cập nhật hai nghiệp vụ từ một mệnh đề.

## Thứ tự của bản thử

1. Chuẩn hóa Unicode và kiểm đầu vào. Chặn đầu vào vượt 500 ký tự, ký tự ẩn, URL và mẫu vượt quyền. Ngoại lệ số đếm giới hạn. Giữ thông tin dấu cho một số trường hợp như “khoản rút” và “khoan rút”. Các đoạn trích được cách ly. Đây là lớp sàng lọc, không phải bộ xác thực danh tính hoặc bảo đảm chống mọi kiểu chèn lệnh.
2. Thu dấu hiệu nghiệp vụ và trạng thái riêng trên câu gốc với câu đã chuẩn hóa. Vẫn có thể hiểu cập nhật thứ hai dù câu không nhắc lại chủ đề. Với ba nhóm ưu tiên chỉ lấy trạng thái từ bộ phân tích chuyên biệt. Giảm nguy cơ luật khớp cụm ngắn ghi đè phủ định. Không lưu toàn câu trong biến lịch sử của Agent.
3. Phân biệt chuyện người khác, thông tin thuộc chính giao dịch, dự định và yêu cầu nhắc lại. Đối tượng dùng nhãn nội bộ A/B/C. Một phiên thử lưu tối đa sáu cặp chủ đề và đối tượng. Đây là giới hạn của bộ thử, không đồng nhất với giới hạn DB. Khi thay đối tượng, phải đọc đúng trạng thái của nó. Không ghép hai đối tượng để có đủ mã.
4. Chỉ thay thuộc tính có bằng chứng. Nếu hai giá trị cùng thuộc tính mâu thuẫn, phải có đính chính, diễn tiến thời gian hoặc chuyển trạng thái được cho phép. Không nhận hai mã đối lập. Khi rút, bỏ đúng thuộc tính và để nguyên phần còn lại. Câu chưa chắc chặn việc lặp lại tư vấn hiện hành cho đến khi rõ. Bản khóa vẫn dùng cờ chưa rõ chung, có thể ngăn cả phần đã biết.
5. Tạo câu ghi nhận và hành động theo toàn bộ tập mã hiệu lực. Các mã gắn hành động khẩn được đưa lên trước các mã thông thường. Chỉ chấm bằng nhãn vàng ở bên đánh giá. Tại runtime không đọc nhãn vàng và không sửa câu theo đáp án.
6. Đường chạy qua DB dùng mã đề xuất và xác nhận của chủ phiên. Agent thử tự chấp nhận cập nhật để đo hiểu câu. Hai kiểu chạy có phạm vi khác nhau. Xem [hợp đồng DB](../03-knowledge-rag/context-db.md).

## Phần thử riêng sau khóa

[followup.py](../../../../eval/agents/vn_scope4/followup.py) có bộ nhận dạng thử cho “tôi đính chính” để tránh đọc thành “tôi định”. [Kiểm thử](../../../../tests/unit/test_vn4_dialogue.py) tái hiện giới hạn ở bản khóa, đồng thời kiểm câu sửa ở bản riêng. Không thay tệp đã khóa. Ngoài ra có hàm nối tới [24 câu hỏi theo thuộc tính](../03-knowledge-rag/clarify-dev.json). Nó chỉ chạy khi snapshot xác nhận còn hiệu lực, quyền, chủ, phiên, assessment, release, revision, chủ đề, đối tượng và tập dữ kiện đều khớp. Các giá trị này phải do máy chủ cung cấp. Nếu thiếu quyền, trả DENY rỗng. Khi không tách được đúng một thông tin chưa rõ, trả câu hỏi chung, không nhắc lại lời khai. Khi xác định được, chỉ giữ nội dung khác còn hiệu lực và đưa lựa chọn chưa chắc, trường hợp khác.

| Đã xác nhận | Chưa chắc | Phần hỏi thêm |
|---|---|---|
| Đã thực nhận tiền rút | Cách thu phí | Phí được trừ từ khoản rút hay có yêu cầu chuyển riêng? |
| Đã ứng một phần | Nơi nhận thay đổi | Nơi nhận khoản ứng có thay đổi so với lần đầu không? |
| Đã đóng phí thu hồi | Quyền điều khiển máy | Bạn đã cho phép điều khiển thiết bị hay vẫn từ chối? |

Đây là bản thử chỉ đọc, chưa nối giao diện hoặc phát hành. Không tính vào điểm chính thức. Trước khi nối thật cần kiểm danh tính qua server, snapshot ngay trước gửi, ngữ nghĩa từng mệnh đề phụ thuộc và cơ chế thông báo khi không có quyền truy xuất. Dùng [quy trình giám sát](../06-monitoring/spec.md) để theo dõi lỗi riêng theo chủ thể, nghiệp vụ và tình trạng nguồn. Không đưa lời người dùng vào log.
