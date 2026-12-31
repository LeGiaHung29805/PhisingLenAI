# VN-SCOPE-5 · Từ lời bổ sung tới quyết định của Agent

[Đặc tả chính](spec.md) · [KB và cách xếp hạng](../03-knowledge-rag/scope5/README.md) · [Mã truy xuất](../../../../src/phisinglenai/knowledge/hybrid.py) · [Agent thử nghiệm](../../../../eval/agents/vn_scope5/agent.py) · [Đề và kết quả](../../../../eval/agents/vn_scope5/README.md) · [Kiểm thử](../../../../tests/unit/test_vn5_hybrid.py) · [Bài học VinUni](../06-monitoring/vinuni-scope4.md)

## Bổ sung VN-SCOPE-5.1 · Kiểm ngữ cảnh trước khi ghi

[Logic thử nghiệm](../../../../eval/agents/vn_scope5_1/agent.py) · [Kho câu và bằng chứng](../03-knowledge-rag/scope5_1/README.md) · [So sánh cùng đề](../../../../eval/agents/vn_scope5_1/README.md) · [Hồi quy](../../../../tests/unit/test_vn51_agent.py)

Một lượt được xử lý trước trên bản sao trạng thái. Đọc kết quả VN5, kiểm xem người đang nói về việc của ai, câu nào là điều kiện, lời dẫn hay cập nhật có thể chấp nhận. Đối chiếu yêu cầu với hành động đã thực hiện. Ưu tiên câu sửa có phạm vi rõ. Luật đánh dấu không chắc, xung đột và trường còn thiếu theo sự kiện. Chỉ sau đối chiếu mới chuyển các thuộc tính hợp lệ vào phiên. Thất bại có thể dẫn đến hỏi lại, không áp dụng lời của người khác hoặc giữ câu trả lời của VN5. Không có truy cập cơ sở dữ liệu trong bước này.

| Vấn đề cần xử lý | Hợp đồng thử nghiệm | Kiểm trước khi dùng trong hệ thống |
|---|---|---|
| Lời dẫn xen giữa | Phân biệt lời của người dùng và nguồn đang xác nhận việc của người đó. Một người khác kể việc của họ không tạo cập nhật | Kiểm thay đổi chủ thể cùng câu, cả câu bắt đầu bằng đại từ rút gọn. Còn 15 lượt OTHER bị gán sai |
| Hai cách hiểu | CLARIFY, xác định ô còn thiếu nếu có thể và duy trì điều chưa rõ cho sự kiện đó | Không biến câu chưa chắc thành sự kiện chắc chắn ở lần nhắc lại. Còn 4 lượt CLARIFY bị gán sai |
| Sửa hoặc rút một ý | Xem phạm vi đính chính, giữ ý độc lập, không khôi phục dữ kiện vừa rút từ thẻ gợi ý | Xác minh cả kết quả sau sửa và câu chốt. Hiện đạt 13/48 cặp |
| Hai sự kiện | Không lấy mức phí, nơi nhận, quyền điều khiển của sự kiện khác. Cập nhật thời gian rõ được xét trước suy diễn | Kiểm cặp A/B và các lượt lịch sử xen giữa. Hiện đạt 27/48 cặp sự kiện và thời điểm |
| Hỏi có trọng tâm | `preview` dùng câu hỏi đã ghim, tối đa một câu xác nhận từ thuộc tính khác cùng sự kiện | Khi người dùng đổi vụ việc, rút ý, mất quyền hoặc kho bị thu hồi thì kiểm lại toàn bộ trước khi hiển thị |

Khi tích hợp, ngữ cảnh chỉ do người dùng xác nhận mới có thể đi qua hợp đồng lưu ở [điều phối](../01-orchestrator/spec.md). Không biến thẻ truy xuất hoặc giả thuyết của mô hình thành xác nhận. Không tự học chéo người dùng. Không đổi P1 từ một câu hội thoại. Thử nghiệm đánh giá theo từng lượt trên câu trả lời gốc. Bộ câu hỏi xem trước chưa tham gia chấm. Theo [nghiệm thu](../08-acceptance/spec.md) trạng thái vẫn HOLD.

## Phạm vi và hợp đồng

Chạy ngoại tuyến trên dữ liệu mô phỏng, mặc định tắt ở thư viện. Đầu vào của bộ chạy là từng chuỗi văn bản. Reset bằng sự kiện `null` riêng. Mỗi phiên có một Agent. Câu trả lời chỉ có `topic`, `mode`, `facts`, `reply`. Không đưa ID đề, nhãn, câu trả lời dự kiến hoặc đối thoại khác vào Agent. Trước khi tích hợp cần ràng buộc người dùng, assessment, revision, trạng thái xác nhận và phiên bản kho qua [điều phối](../01-orchestrator/spec.md). P1, E-ID, phân loại ML và điểm rủi ro gốc giữ nguyên. Không có đường tự ghi cơ sở dữ liệu từ gợi ý.

| Bước | Tín hiệu quyết định | Trường hợp phải dừng |
|---|---|---|
| Tiếp nhận | Kiểm dạng, Unicode, alias, độ dài, chuỗi cấm, trích dẫn. Sau chuẩn hóa kiểm cả văn bản đã bỏ dấu | BLOCK nếu trái hợp đồng hoặc chứa chỉ dẫn cấm. Không tạo sự kiện từ câu trích chưa tách được |
| Chủ thể | Tách người dùng, người kể và nguồn đang báo về chính giao dịch. Với hai vế đối lập chỉ xét vế tự khai đủ rõ | OTHER cho lời dẫn. Nếu người dùng không chắc thì CLARIFY. Không tự chọn người dựa vào từ giống nhau |
| Phạm vi | Xác định nghiệp vụ, đối tượng và mốc thời gian. Tối đa ba khóa A/B/C mỗi nghiệp vụ, sáu sự kiện trong một phiên | Hai đối tượng cùng lượt, không xác định được khoản cần sửa hoặc vượt giới hạn thì hỏi lại |
| Xếp hạng | Xét cả BM25 và Gemini. Từng kênh chọn tối đa 10 rồi trộn thứ hạng lấy năm. Chỉ cân nhắc mã thuộc nghiệp vụ đã chọn | Thu hồi, phiên bản khác, hết quyền hoặc sai miền thì không cấp gợi ý. Thiếu cụm truy vấn chuẩn thì chỉ còn BM25 |
| Xác nhận dữ kiện | Quy tắc mạnh được ưu tiên. Biểu thức yếu cần thẻ cùng mã trong top, đúng chủ đề, đúng vị ngữ và không xung đột với mã mạnh cùng thuộc tính | Có hai giá trị đối lập trong cùng thuộc tính thì CLARIFY. Điểm cao không được tự tạo giá trị |
| Sửa hoặc rút | Sửa đích được nói rõ, giữ thuộc tính còn hợp lệ. RETRACT khi xác định đúng một ý đang có. Tách phần giải thích và ý yêu cầu giữ | Chưa xác nhận, phủ định việc rút hoặc câu hỏi giả định thì không xóa. Tránh hiểu “rút lợi nhuận” thành rút lời |
| Hỏi lại | Dùng sự kiện đang xét hoặc đối tượng được gọi tên. Với trạng thái pending phải tiếp tục hỏi tới khi có bổ sung rõ | Nếu thiếu sự kiện, không phát lại câu trả lời cũ của đối tượng khác |

Các dòng trên ghi hành vi mục tiêu và điều kiện dừng. [Nhật ký thực nghiệm](../../../../eval/agents/vn_scope5/breakdown.json) nêu những tình huống bản đã khóa còn đi sai đường.

## Chọn đúng câu hỏi trước khi tư vấn

Dùng câu hỏi cho thuộc tính thực sự còn mơ hồ. Nếu người dùng vừa xác nhận một phần thì ghi nhận phần ấy, hỏi ngắn một điều còn thiếu. Không hỏi số thẻ, số tài khoản, mã dùng một lần, đường dẫn hay ảnh chứng từ. `preview` chỉ là bản xem trước khi được phép và còn đúng phiên bản. Đầu ra chấm điểm vẫn dùng mẫu chung để so sánh công bằng.

| Mã và thuộc tính | Bằng chứng cần phân biệt | Cách hỏi gợi ý |
|---|---|---|
| INVEST · DISPLAY hoặc CREDITED | Số trên ứng dụng đầu tư và khoản tiền thực đến tài khoản của chính người dùng. Ảnh hoặc lời khoe của người khác không chứng minh tiền về | Bạn tự thấy khoản rút vào tài khoản của mình rồi hay đang thấy số trên sàn? |
| INVEST · FEE_EXTRA hoặc FEE_DEDUCT | Yêu cầu giao dịch riêng với khấu trừ vào lệnh. Không suy việc đã thanh toán từ yêu cầu nộp | Họ yêu cầu chuyển thêm bằng một giao dịch riêng hay nói sẽ trừ ngay trên khoản rút? |
| JOB · UNPAID hoặc PART_PAID | Yêu cầu cọc, chuẩn bị lệnh và phần tiền thực đã chuyển cho đơn vị tuyển | Tiền ứng đã đi khỏi tài khoản của bạn phần nào chưa? |
| JOB · CHANGED hoặc SAME | Người hoặc nơi thu tiền ứng thay đổi. Thay số tư vấn, thời gian hay tài khoản nhận lương là thông tin khác | Họ đổi nơi nhận khoản ứng hay chỉ đổi cách liên lạc? |
| RECOVERY · FEE_UNPAID hoặc FEE_SENT | Khoản mất từ trước và khoản mới thanh toán cho người nhận lấy lại tiền | Ngoài khoản mất ban đầu, bạn đã gửi riêng tiền công cho nhóm hỗ trợ chưa? |
| RECOVERY · ACCESS_DENIED hoặc ACCESS_GIVEN | Lời mời và thao tác cấp quyền thật trên đúng máy. Phân biệt người khác kể và chính người dùng xác nhận | Người đó chỉ xin truy cập hay đã được bạn cho điều khiển máy? |

Hai thuộc tính là hai quyết định riêng. Khi có đủ hai dữ kiện, phản hồi phải đáp ứng cả hai phần của [rubric](../../../../eval/agents/vn_scope4/obligations.md). Ví dụ đã thanh toán phí và chưa cho truy cập thì vẫn phải xử lý phần thanh toán. Không gắn bước dành cho thiết bị đã bị điều khiển. Cập nhật mới có thể loại bỏ một nghĩa vụ cũ.

## Trace, nguồn và điều kiện áp dụng

- `status` phân biệt SKIP, OFF, MISS, HINT, REVOKED và ERROR. `profiles` chỉ là số mẫu khớp. `sparse` và `dense` cho thấy tối đa năm hạng đầu từng kênh. `top` là kết quả sau trộn. Luôn kiểm `used ⊆ grounded ⊆ eligible ⊆ top` và `used ⊆ facts`. `used` là hỗ trợ thực cho luật yếu. Luật mạnh có thể quyết định mà không dùng thẻ nào. Đếm riêng hit, ứng viên âm, hỗ trợ, hành động và trích dẫn.
- Nhật ký phục vụ cần mã vụ việc ẩn danh, revision, phiên bản KB, thời gian, trạng thái nguồn và số lượt gọi. Không lưu văn bản thô, chuỗi truy vấn, vector hoặc bí mật vào trace vận hành. Trang tra cứu chỉ dùng [đề mô phỏng](../../../../eval/agents/vn_scope5/cases.vi). Quyền xem kỹ thuật, chấm ẩn danh và xuất bản tách theo [quản trị](../07-admin/spec.md).
- Thẻ nháp không có quyền MATCH. Kiểm lại chủ đề, mã, câu hành động, locator, nguồn PUBLISHED, thời hạn và thu hồi ngay trước hiển thị. Chưa có nguồn phù hợp thì dừng phần trích dẫn. Không cấp quyền xuất bản dựa trên điểm gần nhau hoặc lượt bầu của quản trị viên.
- Chưa thay đổi mức tối đa hai lượt EXPLAIN, chưa định tuyến tự động sang dịch vụ thật. Trong bản thử, mất kênh dense có thể đo bằng cấu hình sparse. Tệp index hỏng thì khởi tạo từ chối tải. Chưa có chuyển đổi nóng khi dịch vụ lỗi. Trước triển khai kiểm lại giới hạn gọi, thu hồi trong lúc đọc cache, phân quyền, latency p95, chi phí và rollback theo [đặc tả giám sát](../06-monitoring/spec.md).
