# Rà 42 ý và chọn câu theo ngữ cảnh

[Bản thay đổi](question-delta.json) · [Câu nền](question-bank.md) · [Điều kiện Q19–42](site-questions.md) · [Mẫu phụ](../04-llm-guardrails/support.md) · [Kiểm đối chứng](../05-evaluation/website-controls.md)

## Hợp đồng SITE-VI-3.1

Bản nháp kế thừa SITE-VI-3. Áp dụng sau khi nạp 18 câu nền và 24 câu theo nhóm. Thay cả cặp A/B theo khóa trong questions, nối mỗi lựa chọn add ngay trước UNKNOWN và SKIP. Giữ nguyên mã và nghĩa các lựa chọn cũ. Với mã mới, ghi CONTEXT theo key của câu cha, giá trị value và time_scope đã xác nhận. Không tạo FACT hay tăng P2. Không lấy câu chữ mới áp lên phiên cũ. Hợp đồng này thay thứ tự hòa ở Q3, question-bank và site-questions cho riêng bản 3.1. V2/V3 là biến thể đánh giá, độc lập với phiên bản dữ liệu.

Bất cập phát hiện khi đọc từng cặp gồm Q08 nhầm lần đầu thấy với lần mở, Q10 lẫn thu và trả, Q26 ngầm coi chưa nạp là đã nhận tiền, Q30 thiếu người quen xác nhận, Q31 thiếu trường xác nhận, Q33 trộn đã gọi với kết quả, Q36 ép giữa hai cách tính phí. Chưa rõ là thiếu thông tin. Nếu người dùng biết rõ nhưng không khớp lựa chọn thì cho “Không có lựa chọn phù hợp”, ghi lý do đóng issue NO_OPTION như bỏ qua, không tạo một giá trị thứ ba cho FACT. Không học thành luật từ một lần bấm.

## Thuật toán chọn, không gọi LLM

1. Xử lý mất quyền, xóa, hết hạn, dừng và bảo vệ khẩn trước. Nếu đã đủ bằng chứng khẩn, trả hướng dẫn ngay, không chờ câu cũ. Kiểm lại issue đang chờ khi có thông tin mới. Nếu đã hết giá trị, đóng SUPERSEDED, không hoàn lượt. Chỉ phát nếu ACTIVE và còn ngân sách O4. Không dùng thông báo phụ để hỏi nối đuôi.
2. Kiểm gate của từng câu từ căn cứ cùng đối tượng, giao dịch và thời điểm. Không có liên hệ riêng thì loại Q01–Q04, Q06, Q07 nếu chỉ dựa vào thương hiệu, bài cảnh báo hay form trên trang. Q05 hỏi khi kiểm độc lập có ích. Q11 thay Q05 nếu người dùng đã nói đã kiểm nhưng chưa rõ kênh. Q12 chỉ xét khi xác lập kênh độc lập. Tên host trong danh mục không tạo gate. Câu tự khai đã xác nhận có thể bổ sung điều kiện ngay khi chưa từng phát issue.
3. Loại ý đã biết, đã phát, đã bỏ, đã rút hoặc chỉ lặp quan sát. Dùng cùng ngữ nghĩa và phạm vi để loại trùng, không chuyển mã. Ví dụ đã biết Q21 khớp đúng kiện thì bỏ Q17. Biết đang chờ một đơn chưa đủ để bỏ Q21. Biết Q31 xác nhận có chương trình vẫn chưa xác nhận tài khoản thu phí. Q12 phủ nhận và đồng ý cùng việc tạo xung đột, đề nghị kiểm tra bản ghi, không chọn theo thứ tự ID.
4. Trong bộ nhớ, thử từng lựa chọn có nghĩa trên bản sao head. Không ghi DB, cache, trace nội dung, quota hoặc provider. Tính dấu hiệu kết quả (cảnh báo bắt buộc, trạng thái đã thực hiện, action_id, bước tiếp, đối tượng cần kiểm, giới hạn). Không tính sự thay đổi thuần câu chữ hoặc P2. Chỉ giữ câu có ít nhất hai kết quả khả thi khác nhau. UNKNOWN, SKIP, NO_OPTION là đường thoát, không tính vào lợi ích. Không lấy số lượng lựa chọn làm điểm.
5. Xếp giảm dần theo bộ (tác động, gắn trực tiếp ý vừa bổ sung, phạm vi đúng việc cụ thể, HINT còn hiệu lực), cuối cùng ID tăng. Tác động cao nhất giữa các nhánh là 5 nếu thay đổi yêu cầu bảo vệ bí mật/cài đặt, 4 nếu đổi bước sau sự cố, 3 nếu đổi hành động chính, 2 nếu thay đổi đối tượng hoặc kênh cần kiểm, 1 nếu chỉ giải quyết giới hạn bắt buộc, 0 thì bỏ. Chỉ so các nhánh còn khả thi, không lấy tổ hợp đã bị phủ định để tăng ưu tiên. HINT không vượt quyền, gate hay mức tác động. Đủ hướng dẫn và không còn mục bắt buộc thì dừng. Thử lại sau mỗi xác nhận.
6. Nếu chưa hiểu, giữ nguyên issue và cho đổi A/B, hiện lý do bằng lời dễ hiểu. Lần tiếp theo cho xem lựa chọn hoặc bỏ qua, không tự lặp. Không cần nhấn xác nhận hai lần khi đã chọn chip. Nếu tự gõ có nhiều ý, xác nhận từng ý, giữ các ý còn lại ở trạng thái đề xuất rồi đánh giá lại. Nếu phiên vừa đóng, xử lý phần còn lại theo O7, không tự xác nhận. Chỉ hiển thị “đã lưu” sau commit.

## Toàn bộ câu hiệu lực

Cột cuối là số phương án có nghĩa, chưa tính Chưa rõ và Bỏ qua. So sánh theo từng hàng khi duyệt độc lập.

| ID | Cách hỏi A | Cách hỏi B | Số | Thay đổi |
|---|---|---|---:|---|
| Q01 | Trong tin riêng, người gửi có giục bạn làm ngay không? | Họ có thúc bạn làm gấp khi nhắn riêng không? | 2 | Sửa A/B |
| Q02 | Bạn có nhận liên kết từ người chưa quen không? | Người gửi đường dẫn có phải là người lạ với bạn không? | 2 | Giữ |
| Q03 | Trong tin riêng, họ có yêu cầu bạn đưa mật khẩu hoặc mã xác nhận không? | Họ có nhắn riêng đòi bạn gửi mật khẩu hoặc mã xác thực cho họ không? | 2 | Sửa A/B |
| Q04 | Trong tin riêng, người gửi có tự nhận đại diện một tổ chức không? | Khi nhắn riêng, họ có nói mình thay mặt một đơn vị không? | 2 | Sửa A/B |
| Q05 | Bạn đã kiểm tra yêu cầu qua kênh độc lập chưa? | Bạn đã tự tìm một kênh khác để đối chiếu yêu cầu này chưa? | 2 | Giữ |
| Q06 | Người gửi có nhắn riêng bảo bạn cài ứng dụng qua liên kết khác không? | Trong tin riêng, họ có đưa đường dẫn khác và yêu cầu bạn dùng nó để cài ứng dụng không? | 2 | Sửa A/B |
| Q07 | Trong tin riêng, họ có hứa bạn sẽ được thêm quà hoặc lợi ích không? | Người gửi có nhắn riêng hứa thưởng thêm cho bạn không? | 2 | Sửa A/B |
| Q08 | Bạn thấy đường dẫn này lần đầu ở đâu? | Lần đầu bạn nhận được đường dẫn này qua kênh nào? | 5 | Sửa A/B |
| Q09 | Người gửi liên hệ với bạn với tư cách nào? | Họ nói họ là ai đối với bạn? | 4 | Giữ |
| Q10 | Trước khi nhận liên kết, bạn có dự kiến khoản phí này không? | Bạn có biết về khoản phí này từ trước khi nhận đường dẫn không? | 2 | Sửa A/B |
| Q11 | Bạn đã đối chiếu bằng cách nào? | Bạn dùng kênh nào để kiểm tra lại? | 4 | Giữ |
| Q12 | Kênh độc lập xác nhận những phần nào của yêu cầu? | Khi tự đối chiếu, bạn thấy yêu cầu khớp toàn bộ, một phần hay bị phủ nhận? | 3 | Sửa A/B |
| Q13 | Bạn đã thực hiện khoản thanh toán này chưa? | Bạn đã chuyển tiền cho yêu cầu đang kiểm tra chưa? | 3 | Giữ |
| Q14 | Bạn đã gửi mã xác nhận hoặc mật khẩu cho người liên hệ chưa? | Bạn đã chia sẻ mật khẩu hoặc mã xác thực với người gửi chưa? | 2 | Sửa A/B |
| Q15 | Bạn đã tải hay cài ứng dụng được giới thiệu đến bước nào? | Ứng dụng họ yêu cầu đã cài xong, mới tải về hay chưa tải? | 3 | Sửa A/B |
| Q16 | Bạn đã làm gì trên trang này? | Bạn đã thao tác đến bước nào trên trang? | 3 | Giữ |
| Q17 | Bạn có đang chờ đơn giao hàng liên quan không? | Bạn có đơn hàng nào đang chờ nhận trong tình huống này không? | 2 | Giữ |
| Q18 | Nơi nhận tiền có khác thỏa thuận trước đây không? | So với thỏa thuận trước, bên nhận tiền có thay đổi không? | 3 | Sửa A/B |
| Q19 | Bạn có tự tạo lệnh giao dịch này không? | Lệnh này có phải do bạn khởi tạo không? | 2 | Sửa A/B |
| Q20 | Bạn đã đồng ý ghép thiết bị này chưa? | Bạn đã duyệt yêu cầu liên kết thiết bị này chưa? | 2 | Sửa A/B |
| Q21 | Bưu gửi này có khớp với đơn bạn đang chờ không? | Khi đối chiếu với đơn đang chờ, bạn thấy thông tin bưu gửi có trùng không? | 2 | Sửa A/B |
| Q22 | Bạn đã đối chiếu khoản phí giao lại trong đơn đến đâu? | Bạn thấy phí trong chi tiết đơn, chỉ trong tin nhắn hay chưa kiểm tra đơn? | 3 | Sửa A/B · Thêm Chưa xem chi tiết đơn |
| Q23 | Bạn đã tự nộp hồ sơ được nhắc tới chưa? | Hồ sơ này có phải do bạn nộp trước đó không? | 2 | Sửa A/B |
| Q24 | Họ đề nghị bạn lấy ứng dụng từ nguồn nào? | Nguồn cài đặt họ đưa là tệp, kho ứng dụng hay trang tải trực tiếp? | 3 | Sửa A/B · Thêm Trang tải trực tiếp |
| Q25 | Bên tuyển dụng có yêu cầu ứng tiền để nhận việc không? | Bạn có phải đóng tiền trước khi được giao việc không? | 2 | Giữ |
| Q26 | Tình trạng nhận tiền công và điều kiện nạp thêm hiện thế nào? | Bạn đã nhận công, còn chờ hay bị yêu cầu nạp tiền để rút? | 3 | Sửa A/B · Thêm Chưa nhận, chưa bị yêu cầu nạp |
| Q27 | Họ hướng dẫn bạn xử lý đơn qua kênh nào? | Bạn được hướng dẫn dùng trang đơn hàng trên sàn hay trang gửi riêng? | 2 | Sửa A/B |
| Q28 | Bạn đang giao dịch với vai trò nào trong đơn này? | Với đơn này, bạn bán hàng, mua hàng hay chờ hoàn tiền mua hàng? | 3 | Sửa A/B · Thêm Người mua đang nhận hàng |
| Q29 | Khi xem hoặc bình chọn, bạn có gặp yêu cầu đăng nhập tài khoản khác không? | Bạn chỉ xem, đã bình chọn không cần đăng nhập hay thấy yêu cầu đăng nhập tài khoản khác? | 3 | Sửa A/B · Thêm Đã bình chọn mà không đăng nhập |
| Q30 | Bạn đã đối chiếu lời nhờ bình chọn qua kênh khác đến bước nào? | Bạn đã thử liên hệ riêng với người nhờ chưa và kết quả thế nào? | 4 | Sửa A/B · Thêm Đã xác nhận có nhờ, Chưa thử liên hệ |
| Q31 | Việc kiểm tra với trường về chương trình này đang ở bước nào? | Bạn đã hỏi trường về chương trình chưa và kết quả thế nào? | 4 | Sửa A/B · Thêm Trường xác nhận có chương trình, Chưa hỏi trường |
| Q32 | Bạn đã gửi ảnh giấy tờ cho bên nhận hồ sơ hay mới chuẩn bị? | Bản chụp giấy tờ đã chuyển cho nơi nhận hồ sơ chưa? | 2 | Sửa A/B |
| Q33 | Cơ sở lưu trú trả lời thế nào về mã đặt phòng? | Khi đối chiếu mã đặt phòng, bạn nhận được phản hồi gì từ nơi lưu trú? | 3 | Sửa A/B · Thêm Đã hỏi, đang chờ |
| Q34 | Sau khoản cọc đầu, họ có yêu cầu chuyển lại không? | Bạn được yêu cầu đặt cọc lần hai hay chỉ nhận thông báo xác nhận? | 2 | Giữ |
| Q35 | Việc kiểm tra khoản rút ở tài khoản nhận tiền đang đến bước nào? | Bạn chưa kiểm tra, thấy tiền về hay chỉ thấy số dư trên trang? | 3 | Sửa A/B · Thêm Chưa kiểm tra tài khoản |
| Q36 | Phí rút tiền được thông báo hoặc thu theo cách nào? | Bạn thấy phí niêm yết, bị trừ khi rút hay được yêu cầu chuyển riêng? | 3 | Sửa A/B · Thêm Khấu trừ khi rút, không chuyển riêng |
| Q37 | Bạn có tự đăng ký khoản vay này không? | Đơn vay đang nhắc tới có phải do bạn chủ động đăng ký không? | 2 | Sửa A/B |
| Q38 | Bạn đã thấy khoản giải ngân trong tài khoản của mình hay mới nhận thông báo? | Bạn chỉ nhận tin báo hay đã kiểm tra thấy khoản vay vào tài khoản? | 2 | Sửa A/B |
| Q39 | Bạn có tham gia chương trình này trước khi nhận thông báo không? | Trước khi được báo trúng, bạn từng dự chương trình này chưa? | 2 | Sửa A/B |
| Q40 | Họ có yêu cầu trả phí trước khi nhận quà không? | Bạn có được yêu cầu chuyển tiền trước khi nhận giải không? | 2 | Sửa A/B |
| Q41 | Ai liên hệ trước về việc lấy lại tiền? | Bạn chủ động liên hệ hay bên hỗ trợ tìm tới trước? | 2 | Sửa A/B |
| Q42 | Họ có yêu cầu ứng trước tiền để thu hồi khoản đã mất không? | Bên hỗ trợ có đòi chuyển phí trước khi xử lý không? | 2 | Giữ |


## Đề xuất lựa chọn mới từ lời gõ

Giữ gate và phạm vi của câu gốc. Bổ sung 24 cụm gợi ý sau. Mỗi dòng có phản ví dụ để thử tách hai trạng thái gần nhau. Chỉ đề xuất khi đủ toàn bộ nghĩa của nhãn. Nếu chỉ thấy “chưa nhận”, không suy “chưa bị đòi nạp”. Nếu chỉ có “bạn xác nhận” thì chưa rõ đó có phải kênh độc lập, phải làm rõ trước khi dùng kết quả. Không cho một cụm từ lấn lời phủ định ở vế sau. Tên mã không được đưa vào gói LLM.

| Mã | Hai cách nói gợi ý | Tình huống loại |
|---|---|---|
| Q22_UNSEEN | chưa mở đơn kiểm tra · chưa coi phí trong đơn | Nói đơn không có phí sau khi đã xem |
| Q24_WEB | tải thẳng từ website · trang web để tải app | Trang giới thiệu trỏ sang kho ứng dụng |
| Q26_WAIT | chưa được trả và chưa ai đòi nạp · đang chờ công không phải nộp thêm | Đã nhận công đợt trước |
| Q28_BUYING | mua rồi chờ giao · bên mua đang đợi nhận | Đang chờ hoàn tiền |
| Q29_NO_LOGIN | đã bỏ phiếu không cần đăng nhập · bình chọn xong không phải đăng nhập | Chỉ xem kết quả |
| Q30_AGREE | bạn xác nhận có nhờ · gọi lại bạn bảo đúng là có nhờ | Người nhắn tự xác nhận trong cùng cuộc trò chuyện |
| Q30_NOT_TRIED | chưa thử gọi bạn · chưa hỏi lại người nhờ | Đã gọi nhưng không nghe máy |
| Q31_CONFIRMED | trường trả lời có chương trình · khoa xác nhận có đợt này | Chỉ người gửi tự xưng là trường |
| Q31_NOT_ASKED | chưa hỏi trường · chưa liên hệ khoa | Đã hỏi và đang chờ |
| Q33_WAIT | đã hỏi lễ tân đang đợi · khách sạn chưa trả lời sau khi hỏi | Đã trả lời không có phòng |
| Q35_UNCHECKED | chưa vào xem tài khoản nhận · chưa kiểm tra tiền về | Đã kiểm tra nhưng tiền chưa về |
| Q36_DEDUCT | phí tự trừ khi rút · trừ thẳng vào tiền rút | Yêu cầu chuyển một khoản riêng |
