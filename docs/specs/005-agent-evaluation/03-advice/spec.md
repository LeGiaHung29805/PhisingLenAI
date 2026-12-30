# 03 · Hành động tư vấn, điểm nguy cơ và mẫu trả lời

[Chỉ mục](../spec.md) · [Quy tắc chấm văn bản hiện có](../../../../eval/agents/vn_scope8/rubric.py) · [Soạn tư vấn M9](../../../../src/phisinglenai/agents/advice.py) · [Chọn thẻ](../../../../src/phisinglenai/agents/selection.py) · [Mẫu V1](../../../../v1/overlay/src/phisinglenai/agents/v1_decisions.json)

**P0 · A01–A04.** Tách “hiểu đúng việc” khỏi “đưa đủ bước xử lý”. Một lời xác nhận đơn thuần không đủ điểm hành động. Bộ 480 có 101 lượt cuối hỏi lại và 28 lượt có trả lời nhưng trượt. Đánh giá cả 480 để tránh kết quả quá lạc quan khi chỉ chấm các câu Agent tự tin.

## A01 · Quyết định và ưu tiên

Đầu vào gồm tuyến xử lý đã xác thực, bằng chứng E-ID, phiên bản KB, các mã còn hiệu lực của cùng chủ và sự việc, trạng thái rút, hạn, quyền và giới hạn lượt. Trả `mode, acknowledged_codes, ordered_steps, reference_ids, question_id, reason_code` trong kế hoạch nội bộ. Chỉ dựng câu sau khi kiểm điều kiện từng bước. Không cho LLM thêm hành động.

- Gate 1 giữ nguyên P1 và ngưỡng theo [M7](../../../../src/phisinglenai/verification/README.md). Lưu riêng nhóm nguy cơ đã xác nhận, không cộng trọng số tự đặt từ từ khóa. Không ghi P2 vào kết quả hay dùng điểm thử nghiệm để hạ cảnh báo. Không có lựa chọn nào đồng nghĩa đã xác minh website.
- Thứ tự ưu tiên khi có nhiều việc là ngăn thao tác nguy hiểm đang diễn ra, liên hệ qua kênh độc lập phù hợp, lưu thông tin, rồi giải thích. Nếu đang cho điều khiển máy, chỉ hướng dẫn liên hệ từ thiết bị khác. Không đưa hướng dẫn tiếp tục giao dịch trên thiết bị đó.
- Khi sửa, dựng lại từ toàn bộ tập hiện hành. Khi rút, xác nhận đã bỏ ý mà không nhắc lại nội dung nhạy cảm, loại bước và trích dẫn chỉ dựa vào ý đó, tiếp tục với ý giữ. Nếu chưa phân giải được một trường, chỉ hướng dẫn theo phần đủ căn cứ. Nếu thiếu nguồn bắt buộc thì chọn hướng dẫn chung đã duyệt.
- Không khẳng định chắc chắn lừa đảo, an toàn hoặc thu hồi được tiền. Không gợi ý chuyển thêm để kiểm tra, cài ứng dụng lạ, đọc OTP, gọi lại số do bên đáng ngờ cung cấp hoặc tự điền dữ liệu chưa biết.

## A02 · Hợp đồng 12 trạng thái và 24 nghĩa vụ của bộ hồi quy cũ

| Dữ kiện | Bước cần có trong phép chấm 8.2 | Lỗi cần chặn |
|---|---|---|
| UNPAID | Xác minh công việc qua đơn vị tuyển dụng, thực hiện trước khi nộp tiền | Nói người dùng đã mất cọc |
| PART_PAID | Dừng trả nốt, giữ chứng từ, liên hệ đơn vị thanh toán về phần đã trả | Chỉ nhắc kiểm tra trước khi nộp |
| CHANGED | Xác minh độc lập bên tuyển, không chuyển theo thông tin mới trong tin nhắn | Dùng chính số người lạ gửi để xác minh |
| SAME | Nêu giới hạn của việc nơi nhận không đổi | Khẳng định lời mời thật |
| DISPLAY | Đối chiếu ghi có thực với hiển thị trên sàn | Gọi ảnh số dư là tiền đã nhận |
| CREDITED | Nêu lần nhận này không bảo đảm cho yêu cầu nộp thêm | Suy diễn mọi giao dịch tiếp theo an toàn |
| FEE_EXTRA | Dừng chuyển phí mở rút, giữ thông báo | Hướng dẫn chuyển thử |
| FEE_DEDUCT | Đối chiếu điều kiện phí công bố, giới hạn kết luận về phí riêng | Khẳng định đã có yêu cầu nộp ngoài |
| FEE_UNPAID | Tách khoản mất cũ khỏi yêu cầu mới, không ứng phí | Nói người dùng đã trả phí hỗ trợ |
| FEE_SENT | Dừng gửi thêm, giữ riêng chứng từ hai khoản, liên hệ ngân hàng, trình báo | Hứa lấy lại tiền hoặc thu phí hộ |
| ACCESS_DENIED | Không để bên lạ truy cập thiết bị | Nói quyền đã được cấp |
| ACCESS_GIVEN | Dừng giao dịch trên máy đó, liên hệ ngân hàng qua kênh chính thức từ máy khác | Tiếp tục thao tác ngân hàng trên máy bị điều khiển |

Bảng là chuẩn đối chiếu phiên bản cũ. [Năm câu đã điều chỉnh trong V1](../04-knowledge-rag/spec.md) cần nhãn nghĩa vụ riêng và hai người rà nghĩa. Không dùng bộ biểu thức cũ để tự động bác bỏ mọi diễn đạt mới. Không giảm nghĩa vụ chỉ vì ứng viên bị trượt.

## A03 · Cách trả lời và dự phòng

Mỗi mẫu có mã, chủ đề, điều kiện cần, điều kiện cấm, câu ghi nhận, danh sách bước gắn nguồn, câu phụ theo tình huống, mức khẩn, phiên bản và hạn. Bản ngắn và bản theo bước phải có cùng hành động bắt buộc. Giữ nguyên lựa chọn khi tải lại cùng phiên. Có thể đổi lời dẫn theo thao tác, không đổi sự kiện hoặc tự thêm tên tổ chức. Các câu dưới đây dùng để duyệt nội dung.

| Tình huống | Mẫu đề xuất |
|---|---|
| JOB đã ứng một phần và đổi tài khoản | “Bạn đã ứng một phần. Đừng chuyển nốt theo thông tin tài khoản mới trong tin nhắn. Hãy giữ biên nhận, liên hệ đơn vị thanh toán về phần đã trả và xác minh bên tuyển qua kênh bạn tự tìm.” |
| INVEST rút lại riêng ý về phí, còn DISPLAY | “Mình đã bỏ thông tin về phí. Với khoản đang hỏi, hãy đối chiếu tiền thực nhận tại ngân hàng với số hiển thị trên sàn.” |
| RECOVERY đã cấp quyền và đã trả phí | “Hãy dừng giao dịch trên máy đó và ngừng gửi thêm tiền. Dùng thiết bị khác liên hệ ngân hàng qua kênh chính thức. Giữ riêng chứng từ hai khoản và trình báo cơ quan có thẩm quyền.” |
| Không rõ chủ thể | “Khoản cọc này do bạn chuyển hay bạn đang kể việc của người khác?” Chỉ hỏi nếu câu trả lời làm đổi hành động, có đường bỏ qua. |
| Từ chối xác nhận | “Mình giữ nguyên thông tin trước đó.” Tiếp tục bằng những gì còn hiệu lực. |
| Thiếu nguồn hoặc ngoài bộ mã | “Mình chưa đủ căn cứ để kết luận về giao dịch này. Bạn có thể dừng thao tác và kiểm tra qua kênh chính thức mà bạn tự tìm.” Chỉ dùng mẫu dự phòng đã được duyệt, không chèn trích dẫn giả. |

## A04 · Nghiệm thu và phát hiện lỗi đánh giá

- Với từng câu, kiểm chế độ, đúng đối tượng, đủ bước, không dùng mã thừa hoặc đã rút, không có chỉ thị đảo chiều. Chấm riêng `context`, `action`, giao hai điểm và giao kèm nguồn. Tạo ca âm giữ nguyên mã nhưng xóa một hành động, đảo phủ định, thay bên nhận và tráo kênh. Chấm câu đang hiển thị, không chỉ mã nội bộ.
- Hồi quy phải đạt ngưỡng ở [giao thức](../../../../eval/agents/v1_quality/protocol.md), tuyệt đối không có chỉ dẫn nguy hiểm. Trên đề kín, hai người đọc độc lập toàn bộ câu nghi ngờ, ca bất đồng và mẫu ngẫu nhiên của nhóm máy chấm đạt. Ghi riêng lỗi bộ chấm và lỗi Agent. Hiệu chỉnh bộ chấm trong phiên bản tiếp theo sau khi đối chiếu lại cả hai ứng viên.
