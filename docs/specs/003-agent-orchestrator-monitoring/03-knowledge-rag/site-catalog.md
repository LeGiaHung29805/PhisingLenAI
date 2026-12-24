# Tra cứu theo 12 nhóm website tiếng Việt

[Điều kiện chọn câu](../02-agent-rules-risk/site-questions.md) · [Nguồn tham khảo](site-sources.md) · [Bản máy đọc](site-cards.json) · [Đánh giá](../05-evaluation/site-eval.md)

[Bản 3.1](../02-agent-rules-risk/adaptive.md) thay một số cách hỏi và nối thêm lựa chọn. Bảng dưới giữ nguyên bản 3. Bản DRAFT dùng cho biên tập và kiểm thử. Các ca giả lập minh họa từng cách trả lời sau khi người dùng xác nhận. Mỗi dòng là một nhánh độc lập. Chỉ dẫn an toàn và giới hạn bắt buộc vẫn được ghép trước khi trả. Mã nguồn S1–S6 tra ở [bảng đối chiếu](site-sources.md). Không đưa câu kiểm hoặc đáp án vào chỉ mục sản phẩm.

| Nhóm | Mã | Ý cần làm rõ | Nguồn |
|---|---|---|---|
| Ngân hàng và ví điện tử | BANK | Giao dịch này có phải do bạn tự tạo không? · Bạn đã xác nhận liên kết thiết bị chưa? | S2 |
| Giao hàng và bưu kiện | DELIVERY | Thông tin bưu gửi có khớp với đơn bạn đang chờ không? · Khoản phí giao lại có hiện trong chi tiết đơn không? | S3 |
| Dịch vụ công, thuế và định danh | PUBLIC | Bạn có tự nộp hồ sơ liên quan trước đó không? · Họ đề nghị cài ứng dụng từ đâu? | S1 |
| Tuyển dụng và cộng tác viên | JOB | Bên tuyển dụng có yêu cầu ứng tiền để nhận việc không? · Rút tiền công có bị kèm điều kiện nộp thêm không? | S1 |
| Mua bán và hoàn tiền trên sàn | SHOP | Bạn được hướng dẫn xử lý đơn trong sàn hay ở trang gửi riêng? · Bạn đang bán hàng hay đang chờ hoàn khoản đã mua? | S1 |
| Mạng xã hội và bình chọn | SOCIAL | Trang bình chọn có đòi đăng nhập tài khoản khác không? · Bạn đã liên hệ người nhờ bình chọn qua kênh khác chưa? | S4 |
| Học bổng và đào tạo | EDU | Bạn đã đối chiếu chương trình với trường chưa? · Bạn đã gửi bản chụp giấy tờ cho bên nhận hồ sơ chưa? | S5 |
| Đặt phòng và du lịch | TRAVEL | Cơ sở lưu trú xác nhận mã đặt phòng thế nào? · Sau khoản cọc đầu, họ có yêu cầu chuyển lại không? | S6 |
| Đầu tư và rút tiền | INVEST | Bạn đã thấy tiền rút về tài khoản thật chưa? · Để rút tiền, họ có yêu cầu nộp riêng một khoản phí không? | S1 |
| Vay trực tuyến và giải ngân | LOAN | Bạn có chủ động đăng ký khoản vay này không? · Bạn đã thấy khoản tiền được nhắc tới trong tài khoản của mình chưa? | S1 |
| Quà tặng và trúng thưởng | REWARD | Bạn có từng tham gia chương trình này không? · Họ yêu cầu bạn trả phí để nhận quà không? | S1 |
| Dịch vụ hỗ trợ lấy lại tiền | RECOVERY | Ai chủ động liên hệ về việc thu hồi tiền? · Họ có yêu cầu ứng trước tiền để thu hồi khoản đã mất không? | S1 |

## 01 · Ngân hàng và ví điện tử · BANK

Trang đề nghị xác thực một giao dịch hoặc liên kết thiết bị. Nguồn chủ đề S2.

**Ca loại.** Bài hướng dẫn của ngân hàng chỉ minh họa cách bảo vệ mã xác thực. Người dùng nói “Mã thẻ thành viên thôi chứ họ không hỏi mã ngân hàng.” Không tự kết luận người dùng đã thao tác.

### Q19 · Giao dịch này có phải do bạn tự tạo không?

Cách hỏi khác — Ai bắt đầu giao dịch đang được nhắc tới? Để phân biệt thao tác của bạn với yêu cầu đến bất ngờ.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “tự lập lệnh”, “chính tôi tạo” hoặc “không lập lệnh”, “không phải tôi tạo”. Tạm loại khi người khác tạo giúp, chưa rõ có ủy quyền.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Lệnh này tôi vừa tạo trên app của mình. | Tôi tự tạo giao dịch | Bạn tự tạo giao dịch. Hãy so lại người nhận và số tiền trong ứng dụng chính thức bạn tự mở. |
| Tự nhiên có thông báo duyệt, tôi đâu có chuyển gì. | Tôi không tạo | Bạn không tạo lệnh này. Đừng phê duyệt. Hãy kiểm tra hoạt động tài khoản qua ứng dụng chính thức. |

### Q20 · Bạn đã xác nhận liên kết thiết bị chưa?

Cách hỏi khác — Bạn đã bấm đồng ý ghép thiết bị hay mới thấy thông báo? Để chọn bước trước hoặc sau khi cấp quyền.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “đã đồng ý ghép máy”, “đã chấp thuận thiết bị” hoặc “chưa bấm duyệt”, “mới thấy yêu cầu ghép”. Tạm loại khi bấm xem chi tiết.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tôi trót bấm đồng ý cho thiết bị đó rồi. | Đã xác nhận | Bạn đã duyệt liên kết thiết bị. Hãy kiểm tra thiết bị được phép và liên hệ kênh hỗ trợ chính thức của ngân hàng hoặc ví. |
| Mới hiện nút đồng ý, tôi chưa bấm. | Chưa duyệt | Bạn chưa duyệt liên kết. Nếu không nhận ra thiết bị, đừng xác nhận. |

**Hai ý cùng lúc.** “Lệnh chuyển là tôi tạo, còn thông báo ghép máy thì tôi chưa bấm duyệt.”

> Bạn tự tạo lệnh chuyển nhưng chưa duyệt ghép máy. Kiểm tra thiết bị riêng, không dùng việc đã tạo lệnh để xác nhận ghép máy.

**Chưa rõ.** “Mình bấm rồi, mà không nhớ là xem chi tiết hay duyệt.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Bạn nhớ đã bấm, nhưng chưa rõ thao tác đó có cấp quyền hay không. Hãy xem danh sách thiết bị trong ứng dụng chính thức trước khi xác nhận thêm.

**Đính chính.** “Lúc nãy tôi nói chưa bấm, kiểm tra lại thì đã duyệt thiết bị rồi.” Sau xác nhận phải bỏ ý “Chưa duyệt”. Đã duyệt thiết bị, kiểm tra quyền và hỗ trợ.

> Sau khi sửa — Bạn đã duyệt liên kết thiết bị. Hãy kiểm tra thiết bị được phép và liên hệ kênh hỗ trợ chính thức của ngân hàng hoặc ví.

## 02 · Giao hàng và bưu kiện · DELIVERY

Trang yêu cầu sửa địa chỉ nhận hàng hoặc thu phí giao lại. Nguồn chủ đề S3.

**Ca loại.** Trang tra cứu hành trình công khai không yêu cầu đăng nhập hay thanh toán. Người dùng nói “Đây là phí tôi thấy trên bảng giá, không có đơn nào bị giao lại.” Không tự kết luận người dùng đã thao tác.

### Q21 · Thông tin bưu gửi có khớp với đơn bạn đang chờ không?

Cách hỏi khác — Khi xem trong ứng dụng mua hàng, bạn có thấy đúng đơn này không? Có đơn đang chờ chưa đủ để xác nhận một tin nhắn khác.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “trùng bưu gửi”, “khớp đơn đang đợi” hoặc “mã kiện không khớp”, “đang đợi đơn khác”. Tạm loại khi chỉ nói đang chờ hàng.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Đúng kiện tôi đang chờ, trong app có đơn y vậy. | Khớp đơn | Bạn thấy đơn trùng khớp. Nếu có khoản thu thêm, hãy đối chiếu riêng trong chi tiết đơn. |
| Có đặt hàng nhưng mã này khác đơn của tôi. | Khác đơn | Bạn đang chờ một đơn khác. Đừng dùng yêu cầu này để cập nhật địa chỉ hay trả phí cho đơn của mình. |

### Q22 · Khoản phí giao lại có hiện trong chi tiết đơn không?

Cách hỏi khác — Bạn thấy phí đó trong ứng dụng mua hàng hay chỉ ở tin nhắn? Để kiểm tra nguồn thông báo phí.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “có trong chi tiết đơn”, “đơn có ghi phí” hoặc “chỉ tin nhắn mới có”, “đơn không ghi phí mà tin nhắn có”. Tạm loại khi phí của đơn khác.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Phí giao lại hiện ngay trong đơn trên app. | Có trong đơn | Bạn thấy khoản phí trong đơn. Hãy xử lý từ đơn đã tự mở và bỏ qua liên kết gửi riêng. |
| Shipper nhắn thu thêm chứ trong đơn không thấy phí. | Chỉ ở tin nhắn | Bạn chỉ thấy phí trong tin nhắn. Hãy hỏi đơn vị giao hàng qua kênh tự tìm trước khi trả thêm. |

**Hai ý cùng lúc.** “Đơn này đúng là đơn tôi đang chờ nhưng phí chỉ có ở tin nhắn.”

> Bưu gửi khớp với đơn bạn đang chờ, nhưng khoản thu thêm chỉ xuất hiện trong tin nhắn. Hãy kiểm tra phí trong chi tiết đúng đơn.

**Chưa rõ.** “Hình như phí bên kia cũng hiện, chưa chắc cùng đơn.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Bạn chưa chắc khoản phí thuộc cùng đơn. Hãy mở chi tiết đơn đang chờ và so riêng khoản giao lại.

**Đính chính.** “Tôi nói nhầm, đơn trùng nhưng tiền ship chỉ có ở tin nhắn.” Sau xác nhận phải bỏ ý “Phí có trong đơn”. Tách khoản phí khỏi tình trạng đơn.

> Sau khi sửa — Bạn chỉ thấy phí trong tin nhắn. Hãy hỏi đơn vị giao hàng qua kênh tự tìm trước khi trả thêm.

Nếu người dùng cũng đã xác nhận đơn trùng, dùng ngay mẫu hai ý ở trên để giữ cả chi tiết này.

## 03 · Dịch vụ công, thuế và định danh · PUBLIC

Trang yêu cầu cập nhật hồ sơ hoặc tải ứng dụng hỗ trợ thủ tục. Nguồn chủ đề S1.

**Ca loại.** Trang công khai danh sách thủ tục chỉ liệt kê tài liệu cần chuẩn bị. Người dùng nói “Bài hướng dẫn chỉ nói cách nhận biết tệp giả, không ai gửi tệp cho tôi.” Không tự kết luận người dùng đã thao tác.

### Q23 · Bạn có tự nộp hồ sơ liên quan trước đó không?

Cách hỏi khác — Thủ tục đang được nhắc tới có phải do bạn khởi tạo không? Để chọn cách kiểm tra hồ sơ.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “đã gửi hồ sơ”, “tôi đã làm thủ tục” hoặc “chưa từng nộp”, “không làm thủ tục này”. Tạm loại khi điền hộ người khác.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tôi có nộp hồ sơ hoàn thuế tuần trước. | Đã nộp | Bạn đã nộp hồ sơ. Hãy kiểm tra yêu cầu bổ sung qua kênh chính thức của nơi tiếp nhận. |
| Chưa làm thủ tục gì mà tự nhiên họ bảo thiếu hồ sơ. | Không nộp | Bạn chưa khởi tạo thủ tục. Đừng cung cấp giấy tờ theo thông báo này. Hãy kiểm tra qua cơ quan phụ trách. |

### Q24 · Họ đề nghị cài ứng dụng từ đâu?

Cách hỏi khác — Bạn được hướng tới kho ứng dụng hay một tệp gửi riêng? Nguồn tải giúp chọn bước bảo vệ phù hợp.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “gửi bộ cài riêng”, “tải tệp từ tin nhắn” hoặc “tìm trên kho ứng dụng”, “tự tra trên cửa hàng ứng dụng”. Tạm loại khi chỉ xem ảnh biểu tượng.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Họ gửi riêng một file cài đặt cho tôi. | Tệp gửi riêng | Bạn nhận tệp cài đặt riêng. Dừng thao tác với tệp và đối chiếu hướng dẫn trên cổng chính thức. |
| Họ chỉ nói tên để tôi tự tìm trong kho ứng dụng. | Kho ứng dụng | Nguồn cài đặt được nhắc tới là kho ứng dụng. Hãy đối chiếu đúng tên nhà phát hành với hướng dẫn của cơ quan phụ trách. |

**Hai ý cùng lúc.** “Tôi đã tự nộp hồ sơ, sau đó có người gửi file cài riêng.”

> Bạn đã nộp hồ sơ, nhưng tệp riêng vẫn cần kiểm tra độc lập. Dừng thao tác với tệp đó.

**Chưa rõ.** “Tôi có làm hồ sơ cho mẹ, không rõ họ đang hỏi hồ sơ nào.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Bạn có làm hồ sơ cho người thân. Chưa rõ thông báo nhắc tới hồ sơ nào, nên hãy đối chiếu ở nơi tiếp nhận trước khi gửi thêm thông tin.

**Đính chính.** “Không phải tệp gửi riêng, tôi tự vào kho tìm tên app.” Sau xác nhận phải bỏ ý “Đã nhận tệp riêng”. Kiểm tra nhà phát hành.

> Sau khi sửa — Nguồn cài đặt được nhắc tới là kho ứng dụng. Hãy đối chiếu đúng tên nhà phát hành với hướng dẫn của cơ quan phụ trách.

## 04 · Tuyển dụng và cộng tác viên · JOB

Trang làm nhiệm vụ yêu cầu nạp tiền để nhận việc hoặc rút thu nhập. Nguồn chủ đề S1.

**Ca loại.** Tin tuyển dụng mô tả công việc và lịch phỏng vấn, không đề cập đặt cọc. Người dùng nói “Chỗ tôi nói nạp là nạp hồ sơ ứng tuyển, không phải nạp tiền.” Không tự kết luận người dùng đã thao tác.

### Q25 · Bên tuyển dụng có yêu cầu ứng tiền để nhận việc không?

Cách hỏi khác — Bạn có phải đóng tiền trước khi được giao việc không? Để phân biệt hồ sơ ứng tuyển với yêu cầu ứng tiền.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “đòi đặt cọc nhận việc”, “bắt ứng vốn” hoặc “không cần ứng trước”, “chưa ai yêu cầu đặt cọc”. Tạm loại khi nộp hồ sơ.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Họ nói phải bỏ tiền làm đơn đầu mới được làm. | Có yêu cầu | Bạn được yêu cầu ứng tiền nhận việc. Dừng nộp thêm và kiểm tra vị trí tuyển dụng trực tiếp với đơn vị tuyển. |
| Chỉ nộp CV thôi, không ai bảo chuyển tiền. | Không yêu cầu | Bạn nói chưa có yêu cầu ứng tiền. Hãy kiểm tra người nhận hồ sơ trước khi gửi thêm giấy tờ. |

### Q26 · Rút tiền công có bị kèm điều kiện nộp thêm không?

Cách hỏi khác — Để nhận tiền công, họ có yêu cầu bạn nạp tiếp không? Để xác định bước cần dừng.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “đóng tiền mới lĩnh được”, “nạp để mở rút công” hoặc “đã lĩnh mà không cần nạp”, “đã nhận công miễn phí rút”. Tạm loại khi mới thấy số công.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tiền công bị treo, họ bắt nạp thêm mới rút được. | Phải nạp thêm | Bạn đang bị yêu cầu nạp thêm để lấy tiền công. Đừng nạp tiếp. Giữ lại thông báo và biên nhận đã có. |
| Tôi đã nhận công, không phải đóng thêm. | Đã nhận, không nạp thêm | Bạn đã nhận khoản tiền công này. Điều đó chưa xác minh các nhiệm vụ sau. Hãy kiểm tra riêng từng yêu cầu mới. |

**Hai ý cùng lúc.** “Lần đầu tôi đã nhận tiền công, không phải nộp gì. Lần này họ bắt ứng trước để nhận việc.”

> Khoản công trước đã được trả. Dừng yêu cầu ứng tiền mới và đối chiếu với bên tuyển dụng.

**Chưa rõ.** “Họ bảo chạy đơn, tôi chưa hiểu có phải ứng tiền không.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Cụm “chạy đơn” chưa cho biết bạn có phải ứng tiền. Hãy kiểm tra điều kiện nhận việc trước khi đồng ý.

**Đính chính.** “Sửa lại, họ chưa yêu cầu ứng vốn, chỉ hẹn phỏng vấn.” Sau xác nhận phải bỏ ý “Bị đòi ứng tiền”. Đối chiếu bên nhận hồ sơ.

> Sau khi sửa — Bạn nói chưa có yêu cầu ứng tiền. Hãy kiểm tra người nhận hồ sơ trước khi gửi thêm giấy tờ.

## 05 · Mua bán và hoàn tiền trên sàn · SHOP

Trang hướng dẫn hoàn tiền hoặc xác nhận đơn mua bán. Nguồn chủ đề S1.

**Ca loại.** Trang chính sách đổi trả chỉ giải thích điều kiện bảo hành. Người dùng nói “Đây là bài kể về shop lừa hoàn tiền, tôi không có đơn cần hoàn.” Không tự kết luận người dùng đã thao tác.

### Q27 · Bạn được hướng dẫn xử lý đơn trong sàn hay ở trang gửi riêng?

Cách hỏi khác — Thao tác với đơn hàng nằm ở trang của sàn hay ở đường dẫn bên ngoài? Để chọn đúng kênh kiểm tra thao tác mua bán.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “trong mục đơn mua”, “từ lịch sử trên sàn” hoặc “trang ngoài của khách”, “liên kết ngoài sàn”. Tạm loại khi bài hướng dẫn đổi trả.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tôi bấm hoàn tiền ngay trong đơn đã mua. | Từ đơn trên sàn | Yêu cầu này liên quan đến trang đơn hàng trên sàn. Hãy theo dõi tiến độ ngay tại đó và kiểm tra nếu có yêu cầu chuyển sang kênh khác. |
| Shop gửi trang riêng để nhận hoàn tiền. | Trang gửi riêng | Bạn được hướng dẫn dùng một trang ngoài sàn. Hãy kiểm tra với hỗ trợ của sàn trước khi điền thêm. |

### Q28 · Bạn đang bán hàng hay đang chờ hoàn khoản đã mua?

Cách hỏi khác — Bạn đang nhận tiền bán hàng hay đợi hoàn khoản đã mua? Hai bên có nơi kiểm tra khác nhau.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “tôi là chủ shop”, “mình là người bán” hoặc “mua rồi chờ hoàn”, “khách mua chờ trả tiền lại”. Tạm loại khi mua và bán hai đơn khác.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tôi bán hàng mà, khách gửi link bảo nhận tiền. | Người bán | Bạn là người bán. Kiểm tra khoản thực nhận trong tài khoản của mình, đừng dựa vào ảnh biên nhận của khách. |
| Tôi mua món đó và đang đợi hoàn. | Người mua chờ hoàn tiền | Bạn là người mua đang chờ hoàn tiền. Hãy xem trạng thái hoàn trong đơn mua gốc. |

**Hai ý cùng lúc.** “Tôi là người bán, khách lại gửi trang bên ngoài bảo xác nhận nhận tiền.”

> Bạn là người bán và được gửi trang ngoài sàn. Hãy kiểm tra khoản thực nhận trực tiếp trong tài khoản.

**Chưa rõ.** “Tôi bán hộ rồi mua lại, chưa biết họ đang nói đơn nào.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Bạn vừa bán hộ vừa mua lại. Hãy xác định đơn đang được nhắc tới trong lịch sử giao dịch trước khi xử lý yêu cầu.

**Đính chính.** “Không, tôi là người bán, khách mới là bên mua.” Sau xác nhận phải bỏ ý “Đang chờ hoàn tiền mua hàng”. Kiểm tra khoản thực nhận của người bán.

> Sau khi sửa — Bạn là người bán. Kiểm tra khoản thực nhận trong tài khoản của mình, đừng dựa vào ảnh biên nhận của khách.

## 06 · Mạng xã hội và bình chọn · SOCIAL

Trang bình chọn đề nghị dùng tài khoản mạng xã hội hoặc liên kết thiết bị. Nguồn chủ đề S4.

**Ca loại.** Trang chỉ công khai kết quả cuộc thi, không yêu cầu truy cập tài khoản. Người dùng nói “Tôi chỉ đọc bài cảnh báo về link bình chọn chứ không có ai nhờ.” Không tự kết luận người dùng đã thao tác.

### Q29 · Trang bình chọn có đòi đăng nhập tài khoản khác không?

Cách hỏi khác — Để bỏ phiếu, bạn có được yêu cầu đăng nhập mạng xã hội không? Phân biệt trang xem kết quả với yêu cầu truy cập tài khoản.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “bắt đăng nhập để bỏ phiếu”, “đòi tài khoản khác” hoặc “chỉ xem bảng xếp hạng”, “chỉ xem điểm”. Tạm loại khi trích lời cảnh báo đăng nhập.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Bình chọn mà phải đăng nhập mạng xã hội. | Có yêu cầu | Bạn thấy yêu cầu đăng nhập tài khoản khác để bình chọn. Đừng nhập thông tin ở trang đó. Hãy kiểm tra thể lệ qua ban tổ chức. |
| Tôi chỉ thấy bảng điểm, không có chỗ đăng nhập. | Chỉ xem | Bạn cho biết mình mới xem trang bình chọn. Hãy kiểm tra nguồn công bố trước khi chia sẻ trang. |

### Q30 · Bạn đã liên hệ người nhờ bình chọn qua kênh khác chưa?

Cách hỏi khác — Người quen có xác nhận yêu cầu khi bạn gọi riêng không? Để tách tài khoản nhắn tin khỏi người thật.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “bạn bảo không nhờ”, “chính chủ phủ nhận” hoặc “gọi không bắt máy”, “vẫn chưa liên lạc được”. Tạm loại khi chưa rõ ai nhắn.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tôi gọi cho bạn rồi, bạn bảo không gửi. | Đã phủ nhận | Theo bạn, người quen đã phủ nhận lời nhờ. Dừng thao tác với liên kết và báo cho họ biết về tin nhắn. |
| Tôi gọi rồi mà bạn ấy không nghe máy. | Chưa liên hệ được | Bạn chưa liên hệ được người nhờ. Tạm hoãn bình chọn và thử một kênh khác đã biết. |

**Hai ý cùng lúc.** “Bạn tôi đã phủ nhận mà trang vẫn yêu cầu đăng nhập để bình chọn.”

> Người quen đã phủ nhận lời nhờ, trong khi trang bình chọn vẫn yêu cầu đăng nhập. Đừng đăng nhập vào trang này.

**Chưa rõ.** “Người nhắn dùng ảnh bạn tôi nhưng chưa chắc là bạn ấy.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Ảnh đại diện chưa đủ để xác nhận người đang nhắn. Hãy kiểm tra bằng kênh liên hệ bạn đã biết.

**Đính chính.** “Tôi liên lạc được rồi, bạn bảo không gửi link bình chọn.” Sau xác nhận phải bỏ ý “Chưa liên hệ được”. Không bảo gọi lại chính người đã phủ nhận.

> Sau khi sửa — Theo bạn, người quen đã phủ nhận lời nhờ. Dừng thao tác với liên kết và báo cho họ biết về tin nhắn.

## 07 · Học bổng và đào tạo · EDU

Trang đăng ký học bổng nêu phí xét duyệt hoặc đề nghị gửi hồ sơ. Nguồn chủ đề S5.

**Ca loại.** Thông báo công khai lịch tiếp nhận hồ sơ trên bảng tin khoa. Người dùng nói “Tôi mới đọc thể lệ, chưa nộp hồ sơ hay ảnh gì.” Không tự kết luận người dùng đã thao tác.

### Q31 · Bạn đã đối chiếu chương trình với trường chưa?

Cách hỏi khác — Kênh chính thức của trường trả lời thế nào về chương trình? Để tránh yêu cầu kiểm tra lại bước đã hoàn tất.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “trường xác nhận không tổ chức”, “khoa bác bỏ” hoặc “đang đợi trường trả lời”, “hỏi rồi chưa có hồi âm”. Tạm loại khi trường chỉ xác nhận một phần.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Phòng đào tạo nói trường không có đợt này. | Trường phủ nhận | Bạn cho biết trường đã phủ nhận chương trình. Dừng nộp hồ sơ và chuyển thông báo cho đầu mối của trường. |
| Đã hỏi khoa nhưng chưa được trả lời. | Đang chờ phản hồi | Bạn đã hỏi trường và đang chờ phản hồi. Hãy tạm giữ hồ sơ và chưa nộp thêm phí. |

### Q32 · Bạn đã gửi bản chụp giấy tờ cho bên nhận hồ sơ chưa?

Cách hỏi khác — Giấy tờ đã được gửi đi hay bạn mới chuẩn bị? Để chọn hướng dẫn trước hoặc sau khi chia sẻ.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “đã tải ảnh giấy tờ lên”, “đã nộp bản chụp” hoặc “mới chụp chưa gửi”, “ảnh vẫn chỉ ở máy”. Tạm loại khi ảnh do người khác gửi.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tôi đã gửi ảnh giấy tờ vào mẫu đăng ký. | Đã gửi ảnh | Bạn đã gửi bản chụp. Đừng gửi thêm. Hãy lưu thông tin nơi đã nhận và liên hệ trường qua kênh tự tìm để được hỗ trợ. |
| Hồ sơ còn trên máy, tôi chưa gửi. | Mới chuẩn bị | Bản chụp vẫn ở phía bạn. Chỉ nộp sau khi xác nhận đúng cổng tiếp nhận của trường. |

**Hai ý cùng lúc.** “Trường bảo chương trình này không có, tôi lại gửi ảnh giấy tờ rồi.”

> Trường đã phủ nhận và bạn đã gửi ảnh. Dừng gửi thêm, lưu nơi nhận và báo với trường qua kênh chính thức.

**Chưa rõ.** “Không rõ đây là học bổng của trường hay bên ngoài.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Chưa rõ ai cấp học bổng. Hãy kiểm tra tên đơn vị tổ chức qua trường trước khi gửi hồ sơ.

**Đính chính.** “Tôi xem lại rồi, mới chụp chứ chưa tải giấy tờ lên.” Sau xác nhận phải bỏ ý “Đã gửi ảnh”. Giữ bản chụp cục bộ.

> Sau khi sửa — Bản chụp vẫn ở phía bạn. Chỉ nộp sau khi xác nhận đúng cổng tiếp nhận của trường.

## 08 · Đặt phòng và du lịch · TRAVEL

Trang đặt chỗ thông báo phải chuyển tiền để giữ hoặc sửa đặt phòng. Nguồn chủ đề S6.

**Ca loại.** Trang giới thiệu hạng phòng chỉ niêm yết giá tham khảo. Người dùng nói “Tôi kể lại chuyện mất cọc của bạn, tôi chưa đặt phòng.” Không tự kết luận người dùng đã thao tác.

### Q33 · Cơ sở lưu trú xác nhận mã đặt phòng thế nào?

Cách hỏi khác — Bạn đã kiểm tra với khách sạn qua số tự tìm chưa? Để phân biệt đặt chỗ đã được xác nhận với thông báo rời.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “lễ tân xác nhận có phòng đã đặt”, “cơ sở tìm thấy đơn” hoặc “không tra thấy đặt chỗ”, “khách sạn bảo không có mã này”. Tạm loại khi mã đặt phòng khác.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Khách sạn xác nhận có tên tôi trong danh sách. | Có đặt phòng | Bạn đã được xác nhận có đặt phòng. Hãy kiểm tra riêng điều kiện và tài khoản nhận cọc trước khi làm theo yêu cầu mới. |
| Tôi gọi khách sạn, họ không thấy đặt phòng của tôi. | Không tìm thấy | Khách sạn không tìm thấy đặt chỗ theo lời bạn. Tạm dừng chuyển thêm và giữ xác nhận đặt phòng để đối chiếu. |

### Q34 · Sau khoản cọc đầu, họ có yêu cầu chuyển lại không?

Cách hỏi khác — Bạn được yêu cầu đặt cọc lần hai hay chỉ nhận thông báo xác nhận? Để tránh nhầm một biên nhận với yêu cầu chuyển tiếp.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “đòi đặt cọc lại”, “phải chuyển cọc lần nữa” hoặc “chỉ gửi biên nhận cọc”, “xác nhận cọc không đòi thêm”. Tạm loại khi mới hỏi giá phòng.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Đã cọc rồi họ bảo sai nội dung, phải cọc lại. | Yêu cầu chuyển lại | Bạn đã cọc và được yêu cầu chuyển lại. Đừng trả lần hai. Hãy đối chiếu khoản đầu với cơ sở lưu trú qua kênh độc lập. |
| Đó chỉ là giấy xác nhận tiền cọc, không đòi thêm. | Chỉ xác nhận | Bạn nhận được xác nhận cọc, chưa có yêu cầu chuyển lại. Giữ biên nhận để đối chiếu khi nhận phòng. |

**Hai ý cùng lúc.** “Khách sạn xác nhận có đơn nhưng phía nhắn tin bảo chuyển cọc lần hai.”

> Khách sạn xác nhận có đặt phòng. Yêu cầu chuyển cọc lại vẫn chưa được xác minh. Đừng chuyển lần hai, hãy đối chiếu khoản cọc đầu với khách sạn.

**Chưa rõ.** “Tôi nhận hai mã phòng, chưa xác định họ đang hỏi mã nào.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Bạn có hai mã phòng. Hãy đối chiếu từng mã với cơ sở lưu trú, tránh gộp khoản cọc của hai đơn.

**Đính chính.** “Không phải họ xác nhận thôi, họ đang bảo chuyển cọc lần hai.” Sau xác nhận phải bỏ ý “Chỉ nhận biên nhận”. Dừng cọc thêm, đối chiếu khoản cũ.

> Sau khi sửa — Bạn đã cọc và được yêu cầu chuyển lại. Đừng trả lần hai. Hãy đối chiếu khoản đầu với cơ sở lưu trú qua kênh độc lập.

## 09 · Đầu tư và rút tiền · INVEST

Trang đầu tư hiển thị số dư hoặc yêu cầu thanh toán khi rút tiền. Nguồn chủ đề S1.

**Ca loại.** Bài viết minh họa lợi nhuận bằng dữ liệu giả lập có chú thích. Người dùng nói “Bài mô phỏng đầu tư có số dư minh họa, tôi chưa bỏ tiền.” Không tự kết luận người dùng đã thao tác.

### Q35 · Bạn đã thấy tiền rút về tài khoản thật chưa?

Cách hỏi khác — Khoản rút mới hiện trên trang hay đã vào tài khoản bạn tự kiểm tra? Để tránh coi số trên màn hình là tiền đã nhận.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “trang ghi có nhưng tiền chưa về”, “chỉ hiện số dư web” hoặc “đã nhận tiền rút”, “tài khoản đã ghi có khoản rút”. Tạm loại khi chỉ có ảnh sao kê của người khác.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Trên web báo thành công nhưng tài khoản tôi chưa có. | Chỉ hiện trên trang | Bạn mới thấy thông báo trên trang. Chưa có căn cứ xác nhận tiền đã về. Hãy kiểm tra giao dịch ở tài khoản của bạn. |
| Tôi tự mở app ngân hàng và thấy tiền về rồi. | Đã nhận khoản rút | Bạn đã nhận khoản rút này. Điều đó chưa xác minh độ tin cậy của những yêu cầu nộp tiền tiếp theo. |

### Q36 · Để rút tiền, họ có yêu cầu nộp riêng một khoản phí không?

Cách hỏi khác — Khoản phí được yêu cầu chuyển thêm hay chỉ được liệt kê trên màn hình? Để phân biệt yêu cầu trả tiền với thông tin biểu phí.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “chuyển riêng mới rút”, “đòi đóng phí mở rút” hoặc “chỉ niêm yết biểu phí”, “mới xem bảng phí”. Tạm loại khi có phí nhưng chưa rõ cách thu.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Phải nộp khoản riêng thì họ mới mở rút tiền. | Bắt chuyển thêm | Bạn bị yêu cầu nộp thêm để rút tiền. Tạm dừng chuyển và lưu lại thông báo cùng lịch sử giao dịch. |
| Tôi đang xem bảng phí thôi, chưa có ai đòi tiền. | Chỉ xem biểu phí | Bạn đang xem biểu phí. Chưa có căn cứ nói bạn đã bị yêu cầu chuyển một khoản riêng. Hãy đối chiếu điều kiện rút bằng nguồn độc lập. |

**Hai ý cùng lúc.** “Tôi tự kiểm tra tài khoản thấy khoản rút trước đã về, giờ muốn rút tiếp họ lại yêu cầu chuyển phí riêng.”

> Khoản rút trước đã về nhưng lần này có yêu cầu nộp riêng. Tạm dừng nộp thêm và lưu thông báo.

**Chưa rõ.** “Tiền hiện ở ví nào đó, tôi không rõ có phải tài khoản của tôi không.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Bạn thấy số tiền trên ví nhưng chưa xác định đó là tài khoản của mình. Hãy kiểm tra nơi nhận tiền do bạn kiểm soát trước khi nộp thêm.

**Đính chính.** “Tôi đính chính, tiền chỉ hiện trên web, ngân hàng chưa báo có.” Sau xác nhận phải bỏ ý “Đã nhận tiền thật”. Kiểm tra khoản thực nhận.

> Sau khi sửa — Bạn mới thấy thông báo trên trang. Chưa có căn cứ xác nhận tiền đã về. Hãy kiểm tra giao dịch ở tài khoản của bạn.

## 10 · Vay trực tuyến và giải ngân · LOAN

Trang vay thông báo kết quả duyệt hoặc đề nghị đóng phí hồ sơ. Nguồn chủ đề S1.

**Ca loại.** Công cụ tính khoản vay chỉ ước lượng lịch trả theo số liệu minh họa. Người dùng nói “Tôi tra bảng lãi suất chứ không đăng ký vay.” Không tự kết luận người dùng đã thao tác.

### Q37 · Bạn có chủ động đăng ký khoản vay này không?

Cách hỏi khác — Hồ sơ vay do bạn mở hay tự xuất hiện trong tin báo? Để chọn cách xử lý thông báo khoản vay.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “chính tôi nộp đơn vay”, “tự làm hồ sơ vay” hoặc “tôi không xin vay”, “chưa hề đăng ký vay”. Tạm loại khi đang tính thử tiền lãi.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tôi chủ động đăng ký vay hôm qua. | Tự đăng ký | Bạn có đăng ký vay. Hãy đối chiếu đơn vị tiếp nhận và trạng thái hồ sơ qua kênh chính thức bạn tự mở. |
| Tôi không vay mà họ báo duyệt xong. | Không đăng ký | Bạn chưa đăng ký khoản vay này. Đừng xác nhận hồ sơ trong tin nhắn. Hãy liên hệ đơn vị bị nêu tên qua kênh tự tìm. |

### Q38 · Bạn đã thấy khoản tiền được nhắc tới trong tài khoản của mình chưa?

Cách hỏi khác — Bạn tự thấy tiền vào tài khoản hay mới nhận thông báo từ bên cho vay? Để tránh nhầm bước duyệt với nhận tiền.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “đã báo duyệt nhưng chưa thấy tiền”, “mới có thông báo giải ngân” hoặc “đã nhận tiền giải ngân”, “đã kiểm tra thấy tiền vào”. Tạm loại khi phê duyệt trên ảnh của bên khác.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Chỉ có giấy duyệt, chưa nhận được đồng nào. | Chỉ nhận thông báo, chưa thấy tiền | Bạn mới nhận thông báo, chưa thấy tiền vào tài khoản. Đừng chuyển thêm phí dựa vào thông báo đó. |
| Tôi kiểm tra tài khoản, tiền đã vào rồi. | Tiền đã vào | Bạn thấy tiền đã vào tài khoản. Nếu khoản này ngoài dự kiến, hãy liên hệ ngân hàng qua kênh chính thức trước khi chuyển đi. |

**Hai ý cùng lúc.** “Tôi không đăng ký khoản vay nhưng đã thấy tài khoản ghi có khoản tiền họ vừa nhắc.”

> Bạn không đăng ký vay nhưng đã thấy tiền vào tài khoản. Chưa rõ nguồn tiền. Hãy liên hệ ngân hàng qua kênh tự tìm trước khi chuyển đi.

**Chưa rõ.** “Nhà tôi có người vay, chưa biết khoản này đứng tên ai.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Có người trong nhà đăng ký vay, nhưng chưa rõ ai đứng tên khoản này. Hãy tự liên hệ đơn vị cho vay để đối chiếu.

**Đính chính.** “Tôi đọc lại thì đó mới là thông báo, tiền chưa về.” Sau xác nhận phải bỏ ý “Tiền đã vào”. Phân biệt duyệt và giải ngân.

> Sau khi sửa — Bạn mới nhận thông báo, chưa thấy tiền vào tài khoản. Đừng chuyển thêm phí dựa vào thông báo đó.

## 11 · Quà tặng và trúng thưởng · REWARD

Trang nhận quà thông báo trúng thưởng hoặc yêu cầu chọn phương thức nhận. Nguồn chủ đề S1.

**Ca loại.** Bài hướng dẫn phân biệt chương trình khuyến mại có ví dụ trích dẫn. Người dùng nói “Tôi hỏi về voucher mua hàng chứ không phải trúng thưởng.” Không tự kết luận người dùng đã thao tác.

### Q39 · Bạn có từng tham gia chương trình này không?

Cách hỏi khác — Bạn đã đăng ký dự thưởng trước khi nhận được tin này chưa? Để biết có chương trình gốc để đối chiếu không.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “từng đăng ký dự giải”, “có tham gia vòng quay” hoặc “chưa dự lần nào”, “không tham gia đợt này”. Tạm loại khi không nhớ chương trình nào.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Tôi có tham gia quay số ở cửa hàng. | Có tham gia | Bạn đã tham gia dự thưởng. Hãy so kết quả với thông báo của chương trình gốc trước khi nhận quà. |
| Chưa tham gia mà họ bảo trúng. | Không tham gia | Bạn chưa tham gia chương trình. Đừng gửi thông tin hoặc đóng phí theo thông báo trúng thưởng này. |

### Q40 · Họ yêu cầu bạn trả phí để nhận quà không?

Cách hỏi khác — Bạn có được yêu cầu chuyển tiền trước khi nhận giải không? Để chọn bước kiểm tra khoản thu.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “chuyển phí mới phát quà”, “nộp trước để nhận thưởng” hoặc “chưa ai thu phí nhận giải”, “không yêu cầu phí nhận quà”. Tạm loại khi phí mua sản phẩm trước đó.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Người ta bảo phải trả phí trước mới được nhận quà. | Phải trả trước | Bạn được yêu cầu trả trước để nhận giải. Tạm dừng và đối chiếu điều lệ qua kênh chính thức của đơn vị tổ chức. |
| Chỉ báo trúng, chưa hỏi phí gì. | Chưa có yêu cầu trả phí | Bạn chưa thấy yêu cầu trả phí. Hãy xác minh chương trình trước khi cung cấp thông tin nhận quà. |

**Hai ý cùng lúc.** “Tôi có tham gia nhưng giờ họ yêu cầu nộp trước để giữ giải.”

> Bạn có dự thưởng, nhưng yêu cầu trả trước cần đối chiếu riêng với ban tổ chức. Hãy tạm dừng chuyển.

**Chưa rõ.** “Có dự mấy chương trình, tôi không nhớ chương trình nào.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Bạn đã dự nhiều chương trình. Hãy đối chiếu tên đợt trao thưởng với thông tin đăng ký trước khi nhận quà.

**Đính chính.** “Tôi nhớ ra có đăng ký dự chương trình này ở cửa hàng.” Sau xác nhận phải bỏ ý “Không tham gia”. Kiểm tra kết quả gốc.

> Sau khi sửa — Bạn đã tham gia dự thưởng. Hãy so kết quả với thông báo của chương trình gốc trước khi nhận quà.

## 12 · Dịch vụ hỗ trợ lấy lại tiền · RECOVERY

Trang hỗ trợ quảng bá dịch vụ thu hồi khoản tiền đã mất. Nguồn chủ đề S1.

**Ca loại.** Trang hướng dẫn trình báo sự việc không cam kết hoàn tiền. Người dùng nói “Tôi tìm nơi trình báo, không có ai đề nghị lấy tiền về hộ.” Không tự kết luận người dùng đã thao tác.

### Q41 · Ai chủ động liên hệ về việc thu hồi tiền?

Cách hỏi khác — Bạn tự tìm kênh hỗ trợ hay có người nhắn tới trước? Để phân biệt đầu mối tự tìm với lời mời tự phát.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “bên hỗ trợ tìm tới trước”, “họ tự liên hệ trước” hoặc “tự nhờ bên đó trước”, “tôi tìm họ trước”. Tạm loại khi người quen chỉ kể lại.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Có người chủ động nhắn nói giúp lấy lại tiền. | Họ nhắn trước | Người hỗ trợ đã tự tìm tới bạn. Đừng gửi thêm hồ sơ cho họ. Hãy dùng đầu mối chính thức mà bạn tự kiểm tra. |
| Tôi tự tìm dịch vụ đó trên mạng. | Tôi tìm trước | Bạn chủ động tìm bên hỗ trợ. Điều này chưa xác minh được tư cách của họ. Hãy kiểm tra đầu mối độc lập. |

### Q42 · Họ có yêu cầu ứng trước tiền để thu hồi khoản đã mất không?

Cách hỏi khác — Bên hỗ trợ có đòi chuyển phí trước khi xử lý không? Để tách khoản mất ban đầu khỏi khoản phí mới.

Dấu hiệu đề cử theo thứ tự hai lựa chọn — “phải trả phí lấy lại tiền”, “đòi ứng phí thu hồi” hoặc “chưa yêu cầu phí lấy lại”, “không đòi tiền hỗ trợ trước”. Tạm loại khi nhắc lại khoản mất ban đầu.

| Ví dụ lời người dùng | Lựa chọn xác nhận | Phần trả lời theo ngữ cảnh |
|---|---|---|
| Mất tiền một lần rồi giờ họ đòi phí lấy lại. | Có yêu cầu phí | Bạn đang được yêu cầu trả thêm phí thu hồi. Đừng chuyển tiếp. Khi trình báo, tách khoản đã mất khỏi yêu cầu phí mới này. |
| Chưa ai bảo nộp thêm phí hỗ trợ cả. | Chưa yêu cầu phí | Bạn chưa nhận yêu cầu nộp phí hỗ trợ. Hãy giữ lại hồ sơ sự việc và chỉ chia sẻ qua kênh đã xác minh. |

**Hai ý cùng lúc.** “Có người tự tìm đến và đòi phí trước để lấy lại khoản tôi bị mất.”

> Bên hỗ trợ chủ động liên hệ và yêu cầu ứng trước. Đừng nộp phí. Giữ riêng bằng chứng của cả hai sự việc.

**Chưa rõ.** “Tôi chưa rõ đây là nơi trình báo hay dịch vụ tư nhân.” Không chọn thay người dùng. Chỉ hỏi một ý mới nếu câu trả lời có thể đổi hướng dẫn.

> Ví dụ phản hồi giới hạn cho câu trên — Chưa rõ đây là nơi trình báo hay bên cung cấp dịch vụ. Hãy xác minh đơn vị tiếp nhận trước khi giao giấy tờ hoặc trả phí.

**Đính chính.** “Khoản đó là tiền mất từ trước, bên hỗ trợ chưa đòi thêm phí.” Sau xác nhận phải bỏ ý “Đang bị yêu cầu nộp phí thu hồi”. Tách khoản đã mất khỏi chi phí hỗ trợ.

> Sau khi sửa — Bạn chưa nhận yêu cầu nộp phí hỗ trợ. Hãy giữ lại hồ sơ sự việc và chỉ chia sẻ qua kênh đã xác minh.
