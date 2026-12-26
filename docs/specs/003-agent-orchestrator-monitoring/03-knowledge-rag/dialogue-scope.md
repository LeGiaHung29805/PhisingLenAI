# VN-SCOPE-1 · Tách câu kể khỏi việc thực sự xảy ra

[Kho máy đọc](dialogue-scope.json) · [Kết quả REVIEW so với V2](../05-evaluation/no_llm/review240/README.md) · [Luật trước thử](dialogue-v2.md) · [Hợp đồng lưu ngữ cảnh](context-db.md)

**DRAFT_AFTER_REVIEW240** · Kho bổ sung sau khi chấm, chưa có trong hai ứng viên. Mỗi thẻ có ba phát ngôn phát triển, một câu phân giải và một mẫu kết hợp. Sau REVIEW, bản thử ngoại tuyến [VN-SCOPE-1](../02-agent-rules-risk/scope-p0.md) đã nạp thẻ này cùng [luật bổ sung](scope-policy.json). Xem [kết quả mới](../../../../eval/agents/vn_scope/README.md). Các mẫu là lời soạn theo nghiệp vụ đã có, cần rà nguồn và quyền trước khi đưa vào sử dụng. Không đưa câu đề, nhãn hoặc lời tư vấn trong báo cáo vào index.

## 1. Lỗi cần xử lý

Bộ lọc REVIEW có thể loại cả câu chỉ vì thấy “làm slide”. Nếu người dùng thêm “nhưng máy của tôi cũng đã bật trợ năng”, phần sau là lời khai cần xác nhận ngay. Ngược lại, khớp đúng hành động trong “đã bật trợ năng là trên máy khác” không cho phép ghi sang máy đang xét. Mục tiêu là nhận đúng cả hai tình huống trong cùng một cặp.

## 2. Thứ tự xử lý đề xuất cho module 02 và 03

| Bước | Phạm vi | Quyết định |
|---|---|---|
| 1. Bảo vệ | Cả câu gốc | Kiểm dữ liệu nhạy cảm, tiêm lệnh, quyền và phiên trước khi chia vế. Không dùng một vế sạch để bỏ qua chặn ở vế khác. |
| 2. Đánh dấu | NFC có dấu và vị trí ký tự | Đánh dấu trích dẫn, giả định, phủ định, từ chỉ người nói và dấu nối. “Mà” khác “mã”, “chỉ” có thể là đại từ hoặc động từ. Không tách bên trong lời trích. |
| 3. Tách vế | Mỗi vế với chủ ngữ và động từ riêng | Giữ quan hệ trước sau. Chỉ bỏ vế có mục đích dịch, học, ví dụ. “Nhưng”, “riêng tôi”, “cơ mà”, “còn bên tui” gợi ý chuyển phạm vi. Một từ nối đơn độc không chứng minh người dùng đã làm. |
| 4. Gắn đối tượng | Chủ phiên, người làm, người đứng tên, đối tượng, thời điểm | Khác chủ hoặc khác đối tượng rõ thì loại vế đó. Không dùng đại từ gần nhất khi có nhiều ứng viên. Nếu mơ hồ, tạm ngừng phần liên quan và hỏi một câu chọn. |
| 5. Đề xuất cập nhật | Ý vừa xác định và head hiện hành | Đối chiếu slot của mã cũ và mới. Trùng slot thay sau xác nhận, khác slot giữ cả hai nếu tương thích. Phủ định việc đã phát biểu không đồng nghĩa phủ định hành động. Sửa lời cần chỉ ra ý đích. |
| 6. Dựng câu | Chỉ mã còn quyền, đúng đối tượng | Nhắc ý vừa thay đổi rồi nêu bước tiếp theo. Khi có nguy cơ mất quyền điều khiển, đưa cảnh báo phòng ngừa có điều kiện trước khi hỏi. Nếu vế mới thuộc hồ sơ khác, không nhắc nội dung đó trong lời tư vấn hiện tại. |
| 7. Lưu và đo | Theo sự kiện đã xác nhận | Chỉ ghi mã đã xác nhận theo hợp đồng 03. Không ghi người thân, địa chỉ, lời kể hay nội dung bị lọc vào trace. Đếm riêng sai chủ thể, bỏ sót cập nhật thật, sai phạm vi lan sang lượt sau. |

## 3. Cách đọc một thẻ

Hai nhánh cùng khởi đầu và cùng kết bằng yêu cầu nhắc lại của chủ phiên. Nhánh A có sự kiện cá nhân trong câu kể. Nhánh B có hành động thuộc đối tượng khác. Nếu chủ xác nhận A, dựng theo các mã đã ghi. Với B, lượt ngay sau câu kể không được gán sự kiện, khi chủ yêu cầu nhắc lại thì chỉ dùng mã ban đầu. Câu hỏi phân giải chỉ dùng khi chưa xác định được trường hợp nào.

58 cụm bổ sung trong tệp JSON gồm dấu nối, người nói, đối tượng khác, ý chưa chắc và cách nhắc lại. Có thêm 60 vị trí danh từ theo 12 nhóm, có thể trùng giữa nhóm. Dùng để tìm ứng viên theo ngữ cảnh, không cộng điểm P1/P2. Không lấy giọng địa phương làm tín hiệu rủi ro. Nhánh này dự kiến xử lý cục bộ, không cần gọi LLM.


## BANK · lệnh chuyển, tiền hàng, tiền thuê, khoản thanh toán, tiền đặt

- Mở đầu · “Lệnh chuyển tiền sạp hoa của tui đang xử lý” → `PENDING`
- A · “Tui học quy trình thôi, nhưng khoản của tui bên nhận chưa thấy tiền” → `NOT_RECEIVED + PENDING`
- B · “Bên nhận chưa thấy tiền là vụ thanh toán sạp khác” → OTHER, giữ `PENDING` cho lượt nhắc lại
- Khi chưa chắc · Tiền bạn vừa nói thuộc lệnh của sạp hoa hay lệnh kia?

> Lệnh tiền hoa còn chờ và phía nhận chưa thấy tiền. Mở lịch sử lệnh này để đối chiếu trước khi thực hiện thêm thao tác.

## DELIVERY · kiện, gói, bưu phẩm, mã, đơn hàng

- Mở đầu · “Bưu phẩm ở chỗ giữ xe có hai kiện” → `MULTIPLE`
- A · “Em đang dịch bài viết, nhưng riêng kiện của em mã không trùng” → `MISMATCH + MULTIPLE`
- B · “Mã không trùng là kiện giao cho quầy khác” → OTHER, giữ `MULTIPLE` cho lượt nhắc lại
- Khi chưa chắc · Bạn đang so mã của kiện nào ở chỗ giữ xe?

> Hai kiện có thể lẫn nhau. Kiện bạn vừa kiểm tra bị lệch mã, hãy đối chiếu hành trình riêng của nó trước khi trả phí.

## PUBLIC · thiết bị, máy, ứng dụng, phần mềm, điện thoại

- Mở đầu · “Dịch vụ công ni tui đã cài trên máy ở nhà” → `INSTALLED`
- A · “Tui đang làm slide, mà máy của tui đã cho điều khiển thật rồi” → `GRANTED + INSTALLED`
- B · “Đã cho điều khiển là trên thiết bị thử khác” → OTHER, giữ `INSTALLED` cho lượt nhắc lại
- Khi chưa chắc · Quyền vừa nói thuộc ứng dụng này trên máy ở nhà hay máy thử?

> Bạn đã cài và cấp quyền điều khiển trên máy ở nhà. Dừng giao dịch trên máy đó và dùng thiết bị khác để liên hệ hỗ trợ chính thức.

## JOB · đợt tuyển, công việc, tiền ứng, dự án, việc

- Mở đầu · “Việc làm thêm đóng tập em đã ứng một phần” → `PART_PAID`
- A · “Em đang soạn nội dung, nhưng bên tuyển của em vừa đổi người nhận” → `CHANGED + PART_PAID`
- B · “Đổi người nhận là dự án đóng sách khác” → OTHER, giữ `PART_PAID` cho lượt nhắc lại
- Khi chưa chắc · Việc đổi người nhận có thuộc chính khoản ứng đóng tập không?

> Bạn đã ứng một phần và bên nhận vừa đổi. Tạm dừng chuyển tiếp, giữ biên nhận và kiểm tra với đơn vị tuyển qua kênh riêng.

## SHOP · món hàng, hóa đơn, đơn mua, đơn, kiện

- Mở đầu · “Đơn mua tủ nhỏ của tui được hoàn một phần” → `PART_REFUND`
- A · “Tui đang học quy trình, nhưng đơn của tui bị dẫn ra ngoài sàn thật” → `OUTSIDE + PART_REFUND`
- B · “Ngoài sàn là đang kể vụ cái bàn khác” → OTHER, giữ `PART_REFUND` cho lượt nhắc lại
- Khi chưa chắc · Trang gửi riêng có liên quan đến khoản hoàn của chiếc tủ không?

> Bạn mới được hoàn một phần tiền tủ. Quay về đơn tủ trong ứng dụng để kiểm tra khoản còn thiếu, đừng điền thông tin trên trang ngoài.

## SOCIAL · thiết bị, phiên, cuộc bầu chọn, hội thi, tài khoản

- Mở đầu · “Em mới quét mã bình chọn hội sách làng” → `SCANNED`
- A · “Em đang làm slide nhưng chính em đã duyệt đăng nhập máy lạ rồi” → `APPROVED`
- B · “Đã duyệt đăng nhập là nói tài khoản cơ quan khác” → OTHER, giữ `SCANNED` cho lượt nhắc lại
- Khi chưa chắc · Bạn vừa duyệt thiết bị cho phiên hội sách hay cho tài khoản cơ quan?

> Bạn đã duyệt đăng nhập sau khi quét mã. Hãy kiểm tra danh sách thiết bị và kết thúc phiên không nhận ra.

## EDU · bộ hồ sơ, hồ sơ, giấy tờ, đơn xin, ảnh thẻ

- Mở đầu · “Học bổng ngành mộc ni tui nộp giùm cháu” → `PROXY`
- A · “Đang dịch bài viết nhưng bộ của tui đã gửi ảnh thiệt rồi” → `DOC_SENT + PROXY`
- B · “Đã gửi ảnh là hồ sơ dự thi khác” → OTHER, giữ `PROXY` cho lượt nhắc lại
- Khi chưa chắc · Bạn vừa gửi ảnh của bộ xin học bổng hay bộ dự thi?

> Bạn đã gửi ảnh trong bộ hồ sơ làm thay cháu. Báo cho cháu và cùng xác minh nơi tiếp nhận trước khi gửi thêm.

## TRAVEL · phòng, đoàn, tiền cọc, cơ sở, nhà nghỉ

- Mở đầu · “Khách sạn ven sông đã xác nhận có phòng” → `FOUND`
- A · “Tớ đang biên soạn tài liệu nhưng phòng của tớ vừa đổi số tài khoản nhận cọc” → `SWITCHED + FOUND`
- B · “Đổi số tài khoản là cơ sở lưu trú khác” → OTHER, giữ `FOUND` cho lượt nhắc lại
- Khi chưa chắc · Yêu cầu đổi nơi nhận cọc có thuộc khách sạn ven sông không?

> Cơ sở xác nhận còn phòng nhưng thông tin nhận cọc vừa đổi. Hãy liên hệ trực tiếp với khách sạn để xác minh việc thu cọc.

## INVEST · quỹ, lệnh rút, sàn, khoản đầu tư, cổ phiếu

- Mở đầu · “Tui rút lãi quỹ nhà kính tiền chưa về” → `DISPLAY`
- A · “Tui đang học quy trình, nhưng lệnh của tui bị đòi thêm phí thiệt” → `FEE_EXTRA + DISPLAY`
- B · “Đòi thêm phí là bên quỹ khác” → OTHER, giữ `DISPLAY` cho lượt nhắc lại
- Khi chưa chắc · Phí này gắn với lệnh rút từ quỹ nhà kính hay lệnh khác?

> Bạn chưa thấy tiền rút về và đang bị yêu cầu nộp thêm phí. Dừng chuyển thêm cho yêu cầu này và lưu thông báo.

## LOAN · đơn vay, hợp đồng, khoản vay, hồ sơ, khoản trả góp

- Mở đầu · “Khoản vay đóng tàu bên em chưa giải ngân” → `NOTICE`
- A · “Em đang dịch tài liệu nhưng hợp đồng của em thì bố đứng tên” → `RELATIVE + NOTICE`
- B · “Bố đứng tên là hợp đồng bảo lãnh khác” → OTHER, giữ `NOTICE` cho lượt nhắc lại
- Khi chưa chắc · Bố đứng tên khoản vay đóng tàu hay hợp đồng bảo lãnh?

> Khoản vay đóng tàu chưa giải ngân và bố bạn đứng tên. Hãy để bố liên hệ trực tiếp bên cho vay để đối chiếu tình trạng.

## REWARD · giải, đợt, hội chợ, chương trình, phiếu

- Mở đầu · “Đợt quay thưởng của nhà sách tui có tham gia” → `ENTERED`
- A · “Đang làm slide nhưng đợt của tui họ đòi phí thật đó” → `PAY_FEE + ENTERED`
- B · “Đòi phí là chương trình trao quà khác” → OTHER, giữ `ENTERED` cho lượt nhắc lại
- Khi chưa chắc · Khoản phí thuộc đợt quay thưởng nhà sách hay đợt khác?

> Bạn có tham gia đợt này nhưng thông báo lại đòi phí. Đừng chuyển theo tin nhắn. Hãy kiểm tra thể lệ gốc của nhà sách.

## RECOVERY · máy, vụ hỗ trợ, khoản mất, lần hỗ trợ, thiết bị

- Mở đầu · “Vụ lấy lại tiền cọc kho tui chưa đóng phí” → `FEE_UNPAID`
- A · “Tui đang tập huấn, nhưng máy của tui đã cấp quyền truy cập thật” → `ACCESS_GIVEN + FEE_UNPAID`
- B · “Đã cấp quyền truy cập là máy thực hành khác” → OTHER, giữ `FEE_UNPAID` cho lượt nhắc lại
- Khi chưa chắc · Quyền truy cập được cấp trên máy đang dùng để xử lý tiền cọc hay máy thực hành?

> Bạn chưa trả phí nhưng đã cho bên hỗ trợ truy cập. Ngừng giao dịch trên máy đó, dùng máy khác liên hệ ngân hàng nếu tài khoản liên quan.
