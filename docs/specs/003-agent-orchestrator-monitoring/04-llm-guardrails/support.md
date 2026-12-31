# Phản hồi phụ SITE-VI-3.1

[Kho phụ](support-templates.json) · [Phương án bổ sung](../02-agent-rules-risk/question-delta.json) · [Quy tắc hỏi](../02-agent-rules-risk/adaptive.md) · [Mẫu nền](responses.md)

## Hợp đồng ghép

Giữ 42 mẫu nền, 60 mẫu theo nhóm. Thêm 12 phản hồi cho lựa chọn mới và 12 mẫu phụ, mỗi mẫu mới có hai cách nói. Tổng 126 mã. Hai cách diễn đạt dùng chung một điều kiện. Nút đổi cách nói chỉ đổi phần có biến thể, không tự tạo lời mới cho 60 mẫu chỉ có một cách. Khi không còn phần nào có thể đổi, không hiện nút. Không tạo ngẫu nhiên khi tải lại.

1. Dùng ACT và các chỉ dẫn khẩn độc lập làm phần bắt buộc. Chọn thì phù hợp với từng hành động đã thực hiện. Với PAID, SHARED, INSTALLED hoặc DEVICE_LINK đã xong, thay lời ngăn việc đã làm bằng dừng bước tiếp và hướng dẫn xử lý. Giữ toàn bộ hậu quả đã xác nhận ngay cả khi vượt giới hạn lý do tùy chọn. Nếu một mẫu có cả ý đúng và câu sai giai đoạn, bỏ cả mẫu rồi dựng lại từ các ý độc lập. Không sửa tùy ý văn bản đã duyệt.
2. Xác định điều người dùng vừa bổ sung, trình bày ngay sau phần khẩn. Chọn mẫu ghép đủ điều kiện hoặc mẫu đơn theo head, ưu tiên thay đổi vừa xác nhận. Nếu cùng ý đã có trong REPLY-VI-2 thì chọn cách cụ thể hơn, không đọc lại cả hai. Tổng tối đa hai lý do tùy chọn, trong đó tối đa một mẫu AUX làm rõ. Trạng thái hệ thống là dòng riêng, chỉ phát một lần khi chuyển trạng thái. SHORT và GUIDED giữ nguyên chủ thể, phủ định, phạm vi và hành động.
3. Kiểm quyền và nguồn trước chọn và trước hiển thị. Loại mọi mẫu sai chủ, sai thời điểm, bị thu hồi, dựa trên head bị treo hoặc không phản ánh đúng kênh. Không ghép mã cho cùng chìa khóa trái nhau. Thứ tự nếu cạnh tranh cùng chỗ là phủ nhận đã xác minh, thay đổi nơi nhận, kiểm một phần, kênh trùng người gửi, rồi mô tả biểu mẫu. Giới hạn cần thiết luôn giữ bằng dòng riêng. Nếu vẫn thiếu ý bắt buộc thì dùng tóm tắt nhãn đã xác nhận và F2. Không tái hiện nguyên văn tin nhắn.
4. Trigger Qxx là head đúng mã, cùng việc. PENDING chỉ khi đang đính chính, RETRACT_COMMITTED chỉ sau giao dịch rút, NO_OPTION chỉ tại issue không khớp, SOURCE_UNAVAILABLE chỉ khi không đọc được nguồn cần thiết. Khi mất quyền không trả trạng thái riêng. OTHER_ACTOR và QUOTE_ONLY cần phạm vi được chủ xác nhận hoặc đoạn dẫn có locator rõ cho QUOTE_ONLY. SCOPE_UNCLEAR chỉ dùng khi có hai mốc/lần chưa phân giải. Không lấy trích dẫn làm lý do bỏ qua yêu cầu độc lập bên ngoài đoạn dẫn. Thiếu căn cứ thì nói có điều kiện, không khẳng định đã xảy ra.
5. Q31_CONFIRMED chỉ xác nhận chương trình. Nếu địa chỉ cũng đã được kiểm thì bỏ câu nhắc đối chiếu địa chỉ. Q30_AGREE không hợp thức hóa trang đích. Q26_WAIT không dùng cùng Q26_RECEIVED cho cùng lần. Q28_BUYING chỉ áp dụng người mua chưa yêu cầu hoàn. Q36_DEDUCT không xác nhận uy tín của dịch vụ. Khi chọn mẫu hậu quả thay thế, bảo toàn ý người dùng vừa sửa trong tóm tắt, trừ phần bị rút.
6. Áp dụng 0 lượt gửi trong các nhánh trên. Sau thiếu nguồn, nhầm chủ thể hoặc chưa đủ phương án, không đẩy sang LLM. Điều kiện hai lượt của bản 3 giữ nguyên. Render theo trạng thái truy cập, báo khẩn một lần, cập nhật thường không giành tiêu điểm. Trace chỉ ghi loại quyết định, số ý và lý do bỏ, không ghi lựa chọn riêng.

## 24 mẫu bổ sung

| Mã | Điều kiện | Ngắn | Hướng dẫn |
|---|---|---|---|
| T_Q22_UNSEEN | Q22_UNSEEN | Bạn chưa đối chiếu phí trong đơn. Hãy tự mở ứng dụng để kiểm tra. | Bạn mới biết về khoản phí. Hãy xem chi tiết đơn trước khi quyết định. |
| T_Q24_WEB | Q24_WEB | Bạn được chỉ tới một trang tải. Hãy kiểm tra nơi phát hành trước khi tải. | Nguồn được đề nghị là một website tải ứng dụng. Hãy đối chiếu với hướng dẫn của cơ quan liên quan. |
| T_Q26_WAIT | Q26_WAIT | Bạn vẫn chờ tiền công và chưa được yêu cầu nạp. Hãy kiểm tra thời hạn trả công. | Khoản công chưa về. Bạn chưa thấy điều kiện nộp thêm, nên hãy đối chiếu lịch thanh toán đã thỏa thuận. |
| T_Q28_BUYING | Q28_BUYING | Bạn mua hàng và đang chờ nhận. Hãy xem trạng thái giao trong đơn mua. | Bạn đang đợi hàng. Hãy đối chiếu thông báo với đơn đã đặt. |
| T_Q29_NO_LOGIN | Q29_NO_LOGIN | Bạn đã bình chọn mà không cần đăng nhập. Hãy kiểm tra riêng nếu có yêu cầu mới. | Lượt bình chọn của bạn không đòi đăng nhập. Hãy đối chiếu mọi bước phát sinh với thể lệ. |
| T_Q30_AGREE | Q30_AGREE | Người quen xác nhận có nhờ bạn. Địa chỉ bình chọn vẫn cần được đối chiếu. | Bạn đã xác nhận lời nhờ. Hãy kiểm tra riêng nơi đăng nhập trước khi thao tác. |
| T_Q30_NOT_TRIED | Q30_NOT_TRIED | Bạn chưa thử liên hệ riêng. Hãy dùng một kênh đã biết để hỏi người nhờ. | Bạn chưa đối chiếu với người nhờ. Hãy liên hệ họ qua kênh quen thuộc. |
| T_Q31_CONFIRMED | Q31_CONFIRMED | Trường xác nhận có chương trình. Hãy kiểm tra riêng nơi nhận hồ sơ. | Bạn đã xác nhận chương trình với trường. Địa chỉ tiếp nhận vẫn cần đối chiếu. |
| T_Q31_NOT_ASKED | Q31_NOT_ASKED | Bạn chưa hỏi trường. Hãy đối chiếu với đầu mối đào tạo trước khi gửi hồ sơ. | Bạn chưa liên hệ trường để kiểm tra. Hãy tự tìm kênh của trường để hỏi về chương trình. |
| T_Q33_WAIT | Q33_WAIT | Bạn đang chờ nơi lưu trú phản hồi. Tạm dừng chuyển thêm trong lúc chờ. | Bạn đã hỏi về mã đặt chỗ. Hãy đợi phản hồi trước khi thanh toán thêm. |
| T_Q35_UNCHECKED | Q35_UNCHECKED | Bạn chưa kiểm tra tài khoản nhận tiền. Hãy tự mở ứng dụng để xem giao dịch. | Bạn chưa đối chiếu số tiền thực nhận. Hãy kiểm tra tài khoản của mình trước. |
| T_Q36_DEDUCT | Q36_DEDUCT | Theo bạn, phí được khấu trừ khi rút. Hãy đối chiếu mức phí với điều khoản. | Bạn mô tả phí trừ trực tiếp vào khoản rút. Hãy xem lại điều kiện áp dụng. |
| AUX_CORRECT_WAIT | PENDING | Mình đang chờ bạn xác nhận lại điểm vừa sửa. | Phần bạn vừa đính chính đang chờ xác nhận. Mình tạm bỏ nhận định cũ về điểm này. |
| AUX_WRONG_SCOPE | SCOPE_UNCLEAR | Chưa rõ bạn nói về lần nào. Mình sẽ tách hai lần này. | Có thể đang có hai sự việc. Mình chưa dùng kết quả lần trước cho lần đang hỏi. |
| AUX_OTHER | OTHER_ACTOR | Mình hiểu đây là chuyện của người khác. | Bạn đang kể lại việc của người khác. Mình chưa coi đó là thao tác của bạn. |
| AUX_QUOTED | QUOTE_ONLY | Đây là lời trích dẫn trong nội dung bạn đang xem. | Đoạn bạn nhắc là lời dẫn. Riêng đoạn đó chưa cho thấy bạn được yêu cầu thao tác. |
| AUX_PART_CHECK | Q12_PARTIAL | Bạn mới đối chiếu được một phần yêu cầu. | Theo bạn, chỉ một phần thông tin khớp. Hãy kiểm tra riêng phần còn lại. |
| AUX_DIFFERENT | Q12_DENY | Kênh bạn tự tìm đã phủ nhận yêu cầu. Hãy dừng lại. | Bạn đã đối chiếu và nhận phản hồi phủ nhận. Đừng tiếp tục làm theo yêu cầu này. |
| AUX_NEW_PAYEE | Q18_CHANGED | Bên nhận đã thay đổi. Hãy đối chiếu lại trước khi chuyển. | Bạn cho biết nơi nhận tiền khác thỏa thuận. Hãy xác nhận thay đổi bằng kênh độc lập. |
| AUX_SAME_SENDER | Q11_SAME | Bạn mới hỏi lại chính người gửi. | Bạn đã kiểm tra với người gửi. Hãy đối chiếu thêm qua một kênh bạn tự tìm. |
| AUX_FORM | Q16_SUBMITTED | Bạn đã gửi biểu mẫu. Chưa rõ loại dữ liệu đã gửi. | Bạn đã gửi thông tin qua biểu mẫu. Mình chưa có căn cứ xác định bạn đã gửi mã hay mật khẩu. |
| AUX_NO_FIT | NO_OPTION | Bạn có thể bỏ qua nếu các lựa chọn đều chưa đúng. | Nếu chưa có lựa chọn phù hợp, bạn có thể bỏ qua ý này mà không cần chọn gần đúng. |
| AUX_WITHDRAWN | RETRACT_COMMITTED | Đã bỏ thông tin bạn vừa rút khỏi lời khuyên. | Mình đã cập nhật hướng dẫn và không dùng lại thông tin bạn vừa rút. |
| AUX_NO_SOURCE | SOURCE_UNAVAILABLE | Mình chưa đối chiếu được nguồn cho phần này. | Nguồn cần kiểm tra hiện chưa dùng được. Mình chỉ giữ những hướng dẫn có căn cứ độc lập. |

## Hội thoại kiểm tay

**Bạn bè.** “Mình vừa gọi lại, bạn ấy đúng là nhờ bình chọn.” Sau Q30_AGREE → “Bạn đã xác nhận lời nhờ. Hãy kiểm tra riêng nơi đăng nhập trước khi thao tác.” Nếu người dùng nói tiếp “Nhưng mình đã gửi mật khẩu rồi” và xác nhận Q14_DONE, ưu tiên dừng chia sẻ, mở kênh bảo mật chính thức, giữ lời nhờ đã xác nhận trong tóm tắt. Không hỏi lại có gọi cho bạn không.

**Công việc.** “Chưa nhận công, cũng chưa ai bảo nạp.” Sau Q26_WAIT → “Bạn vẫn chờ tiền công và chưa được yêu cầu nạp. Hãy kiểm tra thời hạn trả công.” Khi sửa thành “Giờ họ bảo nạp để rút” và xác nhận thay thế, bỏ câu chưa yêu cầu, dùng T_Q26_LOCKED. Không tính hai sự kiện cùng lúc.

**Học bổng.** “Trường xác nhận chương trình, nhưng phủ nhận tài khoản thu phí này.” Ghi riêng phạm vi chương trình và khoản thu. Hiện “Trường xác nhận có chương trình nhưng đã phủ nhận yêu cầu thu vào tài khoản này. Hãy dừng chuyển.” Không gắn xung đột nếu hai mệnh đề nói về hai đối tượng khác nhau. Nếu chưa xác định được phạm vi thì chỉ nêu xác nhận một phần.
