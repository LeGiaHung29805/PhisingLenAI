# Chọn câu và trả lời đúng việc người dùng vừa nói

[Tra 12 nhóm, câu trả lời và đính chính](../03-knowledge-rag/site-catalog.md) · [Bộ nền](question-bank.md) · [Ghi nhận](../03-knowledge-rag/context-db.md) · [Phép đo](../05-evaluation/site-eval.md)

SITE-VI-3 ghép 18 câu nền với 24 câu CONTEXT, tổng 42 ý, 84 cách hỏi, 180 lựa chọn. 48 phản hồi đơn và 12 phản hồi ghép bổ sung cho 42 mẫu nền. Không tăng số câu tự động, trọng số hoặc cờ luật. Ghim cả ba bản câu, mẫu và policy trước khi mở phiên. Chỉ sử dụng nội dung đã duyệt trong sản phẩm.

## Bộ chọn tại chỗ

1. Xác định việc đang kiểm tra từ bằng chứng có cực tính và mục đích người dùng xác nhận. `scope_cues` chỉ giúp tìm ứng viên, không chứng minh nhóm, độ nguy hiểm hoặc hành động. Cần ít nhất một dấu hiệu đúng nghiệp vụ gắn yêu cầu cụ thể, từ quan sát E hoặc khai báo đã xác nhận. Nếu cạnh tranh giữa hai nhóm, dùng ý chung Q01–18 hoặc cho người dùng chọn việc đang hỏi. Ví dụ thu phí giao quà ưu tiên REWARD khi mục đích là nhận thưởng, DELIVERY khi đang đối chiếu đơn. Không dùng điểm ML chọn nhóm.
2. Chia theo chủ thể, hành động, đối tượng và thời điểm. Xét phủ định trong từng vế, trích dẫn, câu giả định, lời kể hộ và ý sửa. Chuẩn hóa Unicode NFC, chữ thường và khoảng trắng trên bản tạm. Dò không dấu chỉ đề cử nếu giữ nguyên từ phủ định, không nhập nhằng. “Chưa chuyển thêm” không xóa “đã cọc”. “Mẹ tôi đã gửi ảnh” không thành “bạn đã gửi”. Chặn nội dung nhạy cảm trước lưu hoặc trace.
3. Từ văn bản chỉ hiện chip diễn giải ngắn để người dùng xác nhận từng ý. Không ghép câu đoán vào lịch sử. Khi họ chọn trực tiếp một lựa chọn, chính thao tác đó là xác nhận. Nếu không có lựa chọn đúng, cho “Chưa rõ”, bỏ qua hoặc chuyển sang ý chung. Không ép chọn gần nhất. Nếu đang thiếu căn cứ, nêu chính xác phần chưa rõ, giữ cảnh báo độc lập, không dùng LLM suy diễn.
4. Trước chọn kiểm Q3, trạng thái dừng, quyền, hạn và lượt. Loại ý đã phát, đã trả lời tương đương, đang chờ xác nhận, đã bỏ hoặc rút, kể cả khi biến thể khác. Ưu tiên trạng thái đã lộ dữ liệu/đã thao tác có thể đổi bước xử lý, tiếp đến điều kiện giúp phân biệt hai cách xử lý, rồi câu làm rõ nguồn. Riêng SITE-VI-3 dùng HINT hợp lệ rồi thứ tự bộ nền và ID tăng. SITE-VI-3.1 theo [bộ chọn thích ứng](adaptive.md). Một issue đang chờ, trần toàn phiên theo route và tối đa ba ý tự động. Không tạo chuỗi chip xác nhận để lách trần. Tự khai phải do người dùng khởi tạo.
5. Chỉ phát khi hai câu trả lời có thể đổi nội dung hữu ích. Dừng ngay khi đủ căn cứ. Không yêu cầu gửi mã, giấy tờ, địa chỉ, ảnh, chi tiết đơn hay số tiền.

| ID | Gate máy chủ | Căn cứ tối thiểu hoặc ngoại lệ |
|---|---|---|
| Q19 | REQUEST_OR_CONFIRM_TX | Đang xác nhận một lệnh cụ thể. Thông báo khóa tài khoản chung chưa đủ. |
| Q20 | REQUEST_PAIR_DEVICE | Có yêu cầu ghép thiết bị hoặc cấp quyền đăng nhập trên thiết bị khác. Phân biệt OTP với duyệt thiết bị. |
| Q21 | PARCEL_REFERENCE | Có bưu gửi để so và biết có đơn liên quan. Nếu đã biết đúng hay sai đơn thì bỏ Q17 và Q21. |
| Q22 | ADDED_DELIVERY_FEE | Có khoản giao lại cụ thể. Không suy từ phí vận chuyển ban đầu hay việc đang chờ đơn. |
| Q23 | FILING_NOTICE | Thông báo nhắc đến hồ sơ cá nhân cụ thể. Bài giới thiệu dịch vụ không đủ. |
| Q24 | INSTALL_REQUEST | Có đề nghị cài. Q06 xác định kênh riêng, Q24 hỏi nơi lấy ứng dụng, Q15 xác định đã cài hay chưa. |
| Q25 | JOB_DEPOSIT | Đang nhận việc, có nhắc điều kiện tài chính. Không lẫn hoàn ứng công tác với ứng tiền tuyển dụng. |
| Q26 | WAGE_WITHDRAWAL | Đã đến bước rút tiền công. Chưa rút và chưa biết điều kiện thì để chưa rõ. |
| Q27 | ORDER_CHANNEL | Đã có giao dịch mua bán, cần xác định kênh xử lý đơn. Q08 chỉ nói nơi thấy liên kết. |
| Q28 | REFUND_OR_RECEIPT | Đang nhận tiền bán hàng hoặc chờ hoàn. Chưa rõ vai thì chưa dùng mẫu dành cho người mua. |
| Q29 | VOTE_LOGIN | Luồng bình chọn đang mở. Không suy đã nhập mật khẩu từ việc trang hiện nút đăng nhập. |
| Q30 | CONTACT_REPLIED | Đã có lời nhờ bình chọn và cần đối chiếu. Đã xác nhận đúng cùng người và yêu cầu qua Q12 thì bỏ. |
| Q31 | SCHOOL_NOTICE | Thông báo gắn với trường cụ thể. Nếu trường đã xác nhận một phần, giữ giới hạn Q12. |
| Q32 | ID_UPLOAD | Có yêu cầu bản chụp. Q16 gửi biểu mẫu không xác lập đã đính kèm ảnh. |
| Q33 | ROOM_REFERENCE | Có mã đặt phòng cần đối chiếu. Tránh hỏi lại nếu Q12 đã phân giải đúng mã. |
| Q34 | DEPOSIT_REPEATED | Có cọc lần đầu và thông báo tiếp theo. Tách khoản cũ khỏi khoản đang đòi. |
| Q35 | PAYOUT_SHOWN | Có yêu cầu rút lợi nhuận cụ thể. Số dư hiển thị khác tiền về tài khoản. |
| Q36 | WITHDRAWAL_FEE | Có điều kiện phí khi rút. Cần tách biểu phí công khai khỏi lệnh chuyển riêng. |
| Q37 | LOAN_NOTICE | Thông báo gắn với một khoản vay. Quảng cáo chung chưa đủ. |
| Q38 | DISBURSEMENT_NOTICE | Có thông báo duyệt hoặc giải ngân. Không suy đã nhận từ ảnh báo chuyển. |
| Q39 | PRIZE_NOTICE | Thông báo nêu chương trình có thể đối chiếu. Hỏi về tham gia, không suy có giải. |
| Q40 | PRIZE_FEE | Có hướng dẫn nhận quà. Phí nhận khác chi phí mua hàng trước đây. |
| Q41 | RECOVERY_OFFER | Có bên đề nghị giúp lấy lại khoản đã mất. Phân biệt ai chủ động với việc đã xác minh. |
| Q42 | RECOVERY_FEE | Có đề nghị xử lý thu hồi cụ thể. Chỉ xét phí cho việc thu hồi, không cộng khoản mất cũ. |

## Khi thông tin thay đổi

Dùng một việc hiện tại cho mỗi khóa trong phiên. Không thay sự kiện chỉ vì người dùng đang nói tới một người khác, đơn khác hoặc lần trước. Có hai đối tượng chưa phân giải thì tạm ngưng mệnh đề liên quan, hỏi chọn phạm vi nếu còn quyền hỏi. Nếu là website khác, tách assessment. Q05 có đối chiếu chưa, Q11 kênh nào và Q12 kết quả có thể khác nhau. Chỉ bỏ câu trùng nghĩa, không tự sinh YES. Không nâng Q24 thành Q06 hoặc Q29 thành Q14. Không chiếu Q19–42 ra ngoài, không cộng P2.

- Phát hiện đính chính cùng việc → đặt trạng thái PENDING, vô hiệu phần trả lời cũ phụ thuộc khóa đó kể cả mẫu ghép. Tạm hiển thị “Mình đang chờ bạn xác nhận lại bước này” cùng hướng dẫn có điều kiện. Không tự ghi đè. Khi hủy đề xuất, chỉ dùng lại dữ kiện cũ nếu người dùng xác nhận giữ. Nếu hết hạn thì giữ phần độc lập, không tự khôi phục.
- Sau xác nhận → đọc lại các head cùng revision hiện hành, tính lại luật và so toàn bộ ý. Chọn mẫu ghép khi đủ cả hai điều kiện cùng việc, còn hiệu lực và không xung đột. Nếu thiếu, ghép tối đa hai mẫu đơn khác ý hoặc một mẫu và một dòng ghi nhận. Nếu đã trả một phần, đã cài, đã lộ mã hoặc đã gửi ảnh, ưu tiên xử lý hậu quả. Gỡ lời khuyên sai giai đoạn, kể cả khi thẻ mới chỉ khớp một phần.
- Mỗi câu xuất ra gắn nội bộ nguồn, các khóa bắt buộc, giá trị, revision và điều kiện loại. Lập tập bắt buộc gồm cảnh báo, hành động, ý vừa xác nhận còn liên quan, mọi hậu quả đã xảy ra và giới hạn. Dòng đầu sau cảnh báo nêu đúng thay đổi gần nhất. Dùng nhãn kèm câu hỏi trong phần “Bạn vừa xác nhận” nếu thiếu khung diễn đạt hoặc có nhiều ý. Bỏ ý trùng. Không cắt mất phủ định, không hiển thị nhãn thuộc nguồn bị rút. Khi chưa có nhãn an toàn chỉ nêu điều chưa thể xác minh. Không suy website hợp lệ chỉ vì một chi tiết khớp.
- Trước hiển thị kiểm lại revision, quyền, điều kiện loại, epoch, đủ ý bắt buộc và không còn phát biểu trái ngược. Nếu sai, hủy kết quả cũ, ghép lại tại chỗ. Luôn tách “Trên trang” và “Theo bạn” khi hai nguồn khác nhau. Đổi cách diễn đạt không đổi nghĩa hoặc kích hoạt gọi. Rút một head làm mất cả mẫu ghép, giữ được phần còn độc lập.

## Hội thoại nghiệm thu

**Giao hàng.** “Có đơn, nhưng mã này khác. Tiền giao lại chỉ thấy trong tin.” → Chọn “Khác đơn” và “Chỉ ở tin nhắn”. → “Bạn có đơn đang chờ nhưng mã này không khớp. Phí giao lại chỉ xuất hiện trong tin nhắn. Hãy đối chiếu ngay trong ứng dụng đặt hàng trước khi thanh toán.” Không hỏi lại có chờ đơn không.

**Đặt phòng.** “Tôi cọc lần đầu rồi, họ bảo chuyển lần hai.” → “Bạn đã cọc một lần và đang được yêu cầu chuyển lại. Hãy tạm dừng khoản thứ hai và tự liên hệ cơ sở lưu trú để đối chiếu.” Sau “Tôi vừa chuyển nửa khoản thứ hai” và xác nhận Q13 một phần → “Bạn đã trả một phần khoản thứ hai. Đừng chuyển tiếp. Hãy lưu chứng từ cả hai lần và liên hệ ngân hàng qua kênh chính thức.” Không bảo người dùng kiểm tra trước khi chuyển lần đầu.

**Học bổng.** “Trường chưa phản hồi, tôi mới chuẩn bị ảnh.” Sau đó “À nhầm, em tôi gửi, tôi chưa gửi.” → Tách người gửi. Giữ trạng thái của người đang hỏi, không gán sự cố đã lộ ảnh cho họ. Nếu đổi thành “Chính tôi vừa gửi” thì tạm ẩn mẫu chưa gửi, xác nhận lại Q32 và chuyển sang hướng dẫn sau khi chia sẻ giấy tờ.

**Ngoài danh mục.** “Nhà trường xác nhận có học bổng, còn số tài khoản thì chưa.” → Q12 một phần. “Trường mới xác nhận chương trình. Tài khoản nhận tiền vẫn chưa được đối chiếu. Hãy hỏi trực tiếp đầu mối của trường về khoản thu đó.” Không ép Q31 thành phủ nhận hoặc đang chờ toàn bộ. Cả bốn ca dùng 0 lượt gửi.

## Biên dịch từ điển theo lựa chọn

Mỗi lựa chọn có nghĩa ở [site-cards.json](../03-knowledge-rag/site-cards.json) có hai cụm `cues`. Mỗi câu khai báo `exclude_when` mô tả điều kiện loại cần biên dịch và duyệt. Đây là 96 gợi ý và 24 ngoại lệ, không phải tập huấn luyện. Khi nhập, đối chiếu mã câu với gate, chuẩn hóa biên từ, phát hiện va chạm giữa hai giá trị kể cả sau bỏ dấu. Lập chỉ mục cục bộ theo (edition, locale, group, gate, cụm chuẩn) tới tập mã. Cache chỉ mục dùng chung được vì không chứa câu người dùng. Phiên bản chưa duyệt hoặc có ngoại lệ chưa được chuyển thành điều kiện kiểm được thì khóa tự đề xuất cho câu đó.

Tách theo mệnh đề trước. Ưu tiên cụm dài có phủ định nằm trong chính mẫu, chặn khớp con trái nghĩa. Ví dụ “không phải tôi tạo” không kích hoạt ý “tôi tạo”. Khi phủ định nằm ngoài cụm, không tự đảo sang phương án còn lại. “Không chỉ xem điểm” chưa đủ để khẳng định đã đăng nhập. Một cụm trùng nhưng sai người, sai thời điểm, ngoài gate, là trích dẫn hoặc có dấu hiệu chưa chắc thì loại. Nếu cùng khóa còn hai kết quả khác nhau thì cho chọn lại nếu có quyền, không lấy kết quả đầu tiên. Dùng trường hợp không dấu như đề xuất cần xác nhận. Không lưu câu dò, cache hit riêng hay nguyên văn để học sau.

Các ví dụ phản hồi giới hạn trong catalog chỉ dùng làm chuẩn đọc ngoại tuyến cho đúng câu đã cho. Khi chạy thật chỉ dùng dữ kiện đã xác nhận để nói về người dùng. Nếu thiếu, dùng lời điều kiện như “Nếu chưa rõ khoản phí thuộc đơn nào, hãy mở chi tiết đơn để kiểm tra” và không gán trải nghiệm. Không tải nguyên file catalog hoặc đáp án vào RAG.
