# Hội thoại tiếng Việt theo từng nhóm website

[Kho luật đã khóa](dialogue-kb.json) · [12 hội thoại phát triển](dialogue-dev.json) · [Lưu và sửa dữ kiện](context-db.md) · [Phép thử ngoài kho](../05-evaluation/no_llm/README.md)

**Mục đích** · Bổ sung cho 24 thẻ VN-GUIDE-1 khi người dùng nói thêm một việc làm thay đổi bước xử lý. VN-DIALOGUE-1 có 12 nhóm, 24 câu hỏi phân biệt, 48 trạng thái, 224 cụm gợi ý và 86 phép thay thế chuỗi gốc. Một số cách viết trở thành cùng một chuỗi sau chuẩn hóa. Số cụm không đại diện cho số người nói hoặc độ phủ. Mỗi nhóm dưới đây còn có một câu hỏi phân giải và một cách trả lời gộp soạn riêng sau khi đo. Cả hai tệp đều là bản nháp. Không tự thêm mã vào 42 câu đang có, điểm P1, trọng số P2, danh mục E-ID hoặc chỉ mục trực tuyến.

## Cách đọc và cách ghép câu

- Hai câu hỏi theo thứ tự tương ứng ô 0 và ô 1. Mỗi ô có hai cách diễn đạt trạng thái thường gặp. Thiếu dữ kiện để trống, không lấy phủ định làm mặc định. Đây là mô hình giản lược của phép thử. Hai thuộc tính cùng đúng như lệnh vẫn chờ và tiền đã bị trừ phải được lưu tách trong bản nghiệp vụ. Không buộc người dùng chọn sai một trong hai.
- Chỉ xét sau kiểm quyền, phiên bản, bằng chứng và phạm vi. Khoảng cách chữ chỉ tạo ứng viên. Mỗi ứng viên cần chủ thể, đối tượng, thời điểm, phủ định, quan hệ với ý trước và đoạn khớp trong bộ nhớ tạm. Không khôi phục mã định danh, tự sửa số tài khoản, URL hoặc đưa đoạn gốc vào trace.
- Chủ xác nhận bằng lựa chọn của phiên đang mở. Ghi sự kiện theo [hợp đồng DB](context-db.md) và dựng lại từ head còn hiệu lực. Không đưa dự đoán vào dữ kiện đã duyệt. Tách hồ sơ người được làm thay khỏi người nhắn. Khi chuyển kiện, tài khoản, lần giao dịch hay đợt thưởng chưa rõ, tạm ngừng ghép, hỏi đúng một ý nếu còn ngân sách. Đổi assessment phải xóa liên kết tạm.
- Sửa thay đúng ý được chỉ ra, giữ ý độc lập. Rút ý đã sửa phải gỡ luôn các câu phụ thuộc, không tự hồi sinh giá trị cũ. Rút mơ hồ sau khi xác nhận hai ý cùng lúc cần hỏi chọn ý. Nói lại chỉ dùng bản hiện hành. Hết quyền, hết lượt hỏi, thiếu nguồn hay người dùng bỏ qua thì giữ hướng dẫn độc lập đủ căn cứ và F2. Không trừ lượt LLM cho nhận diện, hỏi lại, sửa, rút, nói gọn hoặc fallback.
- Trả lời theo ý vừa thay đổi, nêu phần liên quan còn đúng, sau đó một hành động ưu tiên. Khi có quyền điều khiển hoặc tiền đã đi, ưu tiên ngăn tổn thất đang tiếp diễn. Gộp hành động trùng. Nếu việc thứ hai chưa rõ, hỏi ngắn sau hướng dẫn khẩn. Không chốt trang an toàn dựa vào mã trùng, khoản tiền về hoặc người quen có nhờ.
- Hai nguồn đọc bổ sung gồm [hỏi đáp BIDV](https://bidv.com.vn/vn/hoi-va-dap) về xử lý giao dịch và [tài liệu hoàn tiền MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/payment-api/refund/) về hoàn toàn phần hoặc một phần. Không suy rộng thời hạn hay điều kiện giữa các nhà cung cấp. Các mã còn lại trỏ tới [bản chụp cách ly](snapshot-index.json) theo số khối từ 0. Đây là bối cảnh biên soạn. Các câu dưới đây do nhóm thiết kế soạn, chưa duyệt phát hành. Chỉ hiển thị trích dẫn sau khi rà từng mệnh đề với phiên bản PUBLISHED, phạm vi và quyền tương ứng.

## Chuẩn hóa cần triển khai sau phép thử

| Trường hợp | Giữ ngữ nghĩa trước khi rút gọn | Khi chưa phân giải |
|---|---|---|
| Rút lại, rút lãi, rut lai | Tách lệnh chỉnh sửa có dấu trước bộ chọn chủ đề. Tìm đối tượng của động từ và ý vừa xác nhận | Hỏi sửa câu hay rút tiền, giữ head |
| Chuyện của, lệnh chuyển của | Nhận dạng cụm có dấu và danh từ đứng trước. Không cho cụm kể hộ cắt ngang danh từ giao dịch | Xác định của ai, chưa gán hành động |
| Không nhờ, không nhớ, khong nho | Phân biệt bác lời nhờ với chưa chắc. Không tự chọn khi mất dấu | Hỏi người quen đã bác hay người kể chưa nhớ |
| Má, mạ, u, tía, ba, ổng, bả, nớ | Xét người nói, chủ giấy tờ, chủ thiết bị và chủ hành động từng vế. Chỉ nối đại từ nếu có một tiền ngữ phù hợp | Hỏi vai trò, không hỏi tên thật |
| Mô, đâu, có … đâu, chưa … mô | Nhận phủ định ở cuối câu và phạm vi của nó. Ví dụ “tui có chuyển mô” khác với “chuyển đi mô” | Không dựa một từ để xác nhận |
| Chừ, bữa ni, rứa, nghen, cơ, đấy | Chuẩn hóa từ chỉ thời điểm, giữ liên hệ với đối tượng. Không suy tỉnh, giọng, danh tính hay rủi ro | Giữ nguyên dấu vết ngữ pháp trong RAM |
| ck, tk, k, chx, r, quyèn, phsi, đăg | Chỉ sửa trong cụm hợp ngữ cảnh. ck có thể là chồng hoặc chuyển khoản, tk có thể là tài khoản hoặc tên khác | Không thay toàn câu hoặc chuỗi định danh |
| Câu hỏi sau lời kể, tin chuyển tiếp, đọc cảnh báo | Tách vế trích, giả định, ý đã làm và câu hỏi. Dấu hỏi ở cuối không phủ nhận vế xác nhận trước đó | Không gán lời người khác cho người dùng |

Các ví dụ vùng miền là lời giả lập, có thể dùng ở nhiều nơi. Các quy tắc trên là yêu cầu cho bản tiếp theo. Bản đã khóa còn nhầm khi bỏ dấu và thay từ toàn cục. 12 kịch bản bên dưới thuộc tập phát triển mới, giả định chủ đã xác nhận đúng nhóm và từng thay đổi. Mã trong ngoặc là toàn bộ ý còn hiệu lực sau lượt đó.

## 01 · Ngân hàng và ví · BANK

**Hỏi khi thiếu** · Trạng thái của lệnh chuyển trên ứng dụng ngân hàng hiện ra sao? Bên nhận đã báo nhận tiền chưa?

**Phân giải** · Cùng khoản vừa rồi hay bạn đang nói tới một lệnh khác? Cần phân biệt “chuyển của em” và “chuyện của em”. Chờ xử lý có thể đồng thời bị trừ tiền. Khi cùng xuất hiện giữ cả hai thuộc tính trong bản mở rộng, không suy ra giao dịch đã hoàn tất.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `PENDING` | đang xử lý / đang chờ xử lý | Lệnh chuyển còn chờ xử lý. Kiểm tra trạng thái trong lịch sử giao dịch trước khi tạo lệnh khác. | `BIDV` |
| 0 · `DEBITED` | đã trừ tiền / bị trừ tiền | Tài khoản đã bị trừ tiền. Đừng chuyển lại cùng khoản. Nếu trạng thái chưa khớp, yêu cầu ngân hàng tra soát. | `BIDV` |
| 1 · `NOT_RECEIVED` | bên kia chưa nhận / người nhận chưa nhận | Bên nhận báo chưa thấy tiền. Đối chiếu đúng giao dịch với ngân hàng thay vì dựa vào tin nhắn. | `BIDV` |
| 1 · `RECEIVED` | bên kia nhận rồi / người nhận đã nhận | Bạn cho biết phía nhận đã thấy tiền. Đối chiếu với lịch sử giao dịch, không cần chuyển thêm cho cùng yêu cầu. | `BIDV` |

1. “Lệnh chuyển tiền trọ nhà tớ còn quay vòng, dòng trạng thái ghi đang chờ” (`PENDING`)
2. “Chủ nhà nhắn chưa thấy báo cộng đồng nào” (`PENDING + NOT_RECEIVED`)
3. “À tiền đi khỏi số dư của tớ rồi cơ, vẫn khoản trọ ấy” (`DEBITED + NOT_RECEIVED`)
4. “Thế có phải gửi bù cho bác ấy không ạ” (`DEBITED + NOT_RECEIVED`)

> Cứ để nguyên khoản vừa chuyển. Bác chủ nhà chưa thấy tiền còn phía bạn đã bị trừ. Hãy nhờ ngân hàng tra soát khoản này, đừng chuyển lần hai.

## 02 · Giao nhận · DELIVERY

**Hỏi khi thiếu** · Bạn đang đối chiếu một kiện cụ thể hay có nhiều kiện dễ lẫn? Mã trên tin có trùng với kiện đang kiểm tra không?

**Phân giải** · Bạn muốn xem kiện sách hay kiện còn lại? Cần phân biệt “một nhà” và “hai đơn”. Đếm theo kiện. Không nối trạng thái mã của kiện sách sang kiện kia.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `MULTIPLE` | hai kiện / nhiều kiện | Có nhiều kiện có thể bị nhầm. Tách từng kiện bằng mã trong ứng dụng của bên vận chuyển, đừng chỉ so tên người nhận. | `EX003:21` |
| 0 · `ONE` | chỉ một kiện / một kiện thôi | Bạn đang kiểm tra một kiện cụ thể. Đối chiếu thông báo với hành trình của kiện đó ở kênh vận chuyển. | `EX003:22` |
| 1 · `MISMATCH` | mã khác / khác mã | Mã bưu gửi không khớp. Đừng sửa địa chỉ hoặc trả phí theo thông báo có mã khác. | `EX013:90` |
| 1 · `MATCH` | mã đúng / đúng mã | Mã kiện trùng với đơn đang xét. Vẫn cần đối chiếu khoản thu hoặc yêu cầu sửa địa chỉ riêng với đơn vị giao hàng. | `EX013:92` |

1. “Bữa ni nhà tui nhận hai bọc hàng cùng tên” (`MULTIPLE`)
2. “Tui đang coi bọc đựng sách, dãy mã lệch mất một chữ” (`MULTIPLE + MISMATCH`)
3. “Khoan, tui nhìn ngược, bọc sách trùng mã trên app đó” (`MULTIPLE + MATCH`)
4. “Họ bảo đóng thêm tiền cho bọc sách thì răng” (`MULTIPLE + MATCH`)

> Nhà bạn có hai kiện. Riêng kiện sách đã trùng mã, khoản thu thêm vẫn cần đối chiếu trong đơn gốc trước khi trả.

## 03 · Dịch vụ công và định danh · PUBLIC

**Hỏi khi thiếu** · Ứng dụng đã được cấp quyền trợ năng hoặc điều khiển máy chưa? Tệp đã cài xong hay mới tải về?

**Phân giải** · Bạn mới thấy màn hình xin quyền hay đã bấm cho phép? Cần phân biệt “tải về” và “cài vào”. Có hiện tượng lạ chưa chứng minh đã cấp quyền. Nếu chưa rõ, ưu tiên hướng dẫn phòng ngừa có điều kiện.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `REQUESTED` | đòi quyền trợ năng / hỏi quyền trợ năng | Chưa có xác nhận đã cấp quyền cho ứng dụng. Không bật trợ năng theo yêu cầu lạ. Kiểm tra nguồn ứng dụng qua cơ quan liên quan. | `EX021:15` |
| 0 · `GRANTED` | đã cấp quyền / đã bật trợ năng | Bạn đã cấp quyền truy cập thiết bị. Dừng thao tác nhạy cảm trên máy này. Dùng thiết bị khác liên hệ hỗ trợ chính thức, báo ngân hàng nếu có liên quan tài khoản. | `EX021:16` |
| 1 · `DOWNLOADED` | mới tải / chỉ tải | Bạn mới tải tệp về. Không mở tệp để cài. Hãy kiểm tra nguồn phát hành. | `EX018:18` |
| 1 · `INSTALLED` | đã cài / cài rồi | Ứng dụng đã được cài. Dừng thao tác trong ứng dụng và đối chiếu với cơ quan qua kênh độc lập. | `EX018:18` |

1. “Máy tui mới tải cái tệp bên tự xưng thuế gửi thui” (`DOWNLOADED`)
2. “Nãy lỡ bấm cài xong mất tiêu” (`INSTALLED`)
3. “Nó hỏi cho bấm thay, tui chưa chịu” (`INSTALLED + REQUESTED`)
4. “Giờ nó tự chạm màn hình được rồi, tui đã bật cái quyền đó” (`INSTALLED + GRANTED`)

> Bạn đã cài ứng dụng và bật quyền điều khiển. Hãy ngừng giao dịch trên máy này và dùng máy khác liên hệ hỗ trợ chính thức ngay.

## 04 · Tuyển dụng và nhiệm vụ · JOB

**Hỏi khi thiếu** · Khoản ứng cho công việc này đã chuyển đến đâu? Người tuyển có chuyển sang tài khoản nhận khác không?

**Phân giải** · Họ đổi tài khoản nhận tiền hay chỉ đổi người nhắn tin? Cần phân biệt “người nhắn” và “người nhận”. Không suy ra đã thanh toán chỉ vì có yêu cầu chuyển.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `UNPAID` | chưa chuyển / chưa đóng | Bạn chưa trả khoản ứng nhận việc. Kiểm tra vị trí tuyển dụng qua đơn vị đăng tuyển trước khi nộp tiền. | `VN064:22` |
| 0 · `PART_PAID` | chuyển một phần / đã ứng một phần | Bạn đã ứng một phần để nhận việc. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. | `EX009:93` |
| 1 · `CHANGED` | đổi tài khoản / đổi số tài khoản | Bên tuyển đã đổi nơi nhận tiền. Xác minh độc lập bên tuyển, đừng chuyển theo thông tin thay đổi trong tin nhắn. | `VN064:15` |
| 1 · `SAME` | vẫn tài khoản cũ / không đổi tài khoản | Nơi nhận tiền vẫn như cũ. Thông tin không đổi chưa xác minh được lời mời làm việc. | `EX009:93` |

1. “Việc nhập liệu ở nhà ni tui chưa ứng đồng mô” (`UNPAID`)
2. “Răng họ chuyển qua nhờ gửi người nhận khác rồi” (`UNPAID + CHANGED`)
3. “Tui coi lại, tiền cọc đã gửi được nửa chừng” (`PART_PAID + CHANGED`)
4. “còn nửa kia mần răng anh” (`PART_PAID + CHANGED`)

> Bạn đã ứng một phần và bên nhận cũng đã đổi. Dừng gửi phần còn lại, giữ biên nhận và hỏi bên thanh toán về khoản đã gửi.

## 05 · Mua sắm và hoàn tiền · SHOP

**Hỏi khi thiếu** · Khoản hoàn thực sự về tài khoản ở mức nào? Bạn yêu cầu hoàn ngay trong đơn hay qua trang gửi riêng?

**Phân giải** · Tiền đã về ví hay bạn mới thấy dòng báo đã hoàn? Cần phân biệt “báo hoàn” và “tiền về”. Phân biệt yêu cầu của shop với kênh khách đang dùng, lưu riêng lịch sử chào mời ngoài sàn.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `PART_REFUND` | hoàn một phần / hoàn một nửa | Bạn mới nhận lại một phần tiền. Đối chiếu từng món và số tiền còn thiếu trong lịch sử hoàn của đơn gốc. | `MOMO` |
| 0 · `FULL_REFUND` | hoàn đủ / hoàn hết | Bạn cho biết đã nhận đủ khoản hoàn. Kiểm tra giao dịch trong đơn gốc và dừng yêu cầu trả phí để nhận lại chính khoản đó. | `MOMO` |
| 1 · `OUTSIDE` | ngoài sàn / link riêng | Bạn được hướng sang một kênh ngoài sàn. Hãy quay về đơn mua gốc để hỏi hỗ trợ, không nhập dữ liệu qua trang gửi riêng. | `EX005:17` |
| 1 · `IN_APP` | trong đơn / trên sàn | Bạn đang xử lý từ đơn trên sàn. Tra cứu điều kiện đổi trả của đúng đơn ngay tại đó. | `VN006:107` |

1. “Tui trả hai món mà ví mới nhận lại tiền một món à” (`PART_REFUND`)
2. “Shop kêu bấm qua trang bên ngoài á” (`PART_REFUND + OUTSIDE`)
3. “Tui đã quay lại yêu cầu trong đơn gốc rùi” (`PART_REFUND + IN_APP`)
4. “Còn món kia chờ ở đâu ta” (`PART_REFUND + IN_APP`)

> Bạn đã về đúng đơn gốc. Mới có tiền của một món, hãy xem trạng thái hoàn riêng của món còn lại ngay trong đơn đó.

## 06 · Mạng xã hội · SOCIAL

**Hỏi khi thiếu** · Bạn mới quét hay đã bấm duyệt đăng nhập trên máy lạ? Người quen trả lời thế nào khi liên hệ qua kênh khác?

**Phân giải** · Người quen xác nhận lời nhờ hay xác nhận cả thiết bị đăng nhập? Cần phân biệt “nhờ bình chọn” và “duyệt phiên”. Không gộp danh tính người nhờ và quyền đăng nhập.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `SCANNED` | mới quét / chỉ quét | Bạn mới quét mã. Chưa có xác nhận duyệt phiên. Đừng duyệt phiên lạ. Xem kỹ thông tin thiết bị hiển thị. | `VN060:147` |
| 0 · `APPROVED` | đã duyệt đăng nhập / đã bấm đăng nhập | Bạn đã duyệt đăng nhập. Kiểm tra danh sách thiết bị, chấm dứt phiên không nhận ra và liên hệ hỗ trợ chính thức. | `VN060:152` |
| 1 · `DENIED` | không hề nhờ / không có nhờ | Người quen đã phủ nhận lời nhờ. Dừng làm theo tin và báo cho họ về người đang mạo danh. | `EX014:22` |
| 1 · `AGREED` | có nhờ / xác nhận đúng là nhờ | Người quen xác nhận đã nhờ bạn. Lời nhờ có thật chưa xác nhận trang đăng nhập hay thiết bị nhận quyền. | `EX014:22` |

1. “Tớ quét mã bầu cho cháu rồi, chưa ấn đồng ý đâu” (`SCANNED`)
2. “Gọi vào số lưu sẵn, bố cháu bảo có nhờ thật” (`SCANNED + AGREED`)
3. “Ơ nhưng tớ vừa trót xác nhận máy tính lạ đăng nhập” (`APPROVED + AGREED`)
4. “Thế có phải thoát máy kia không nhỉ” (`APPROVED + AGREED`)

> Người quen có nhờ bình chọn, nhưng bạn cũng vừa duyệt một máy lạ. Hãy xem danh sách thiết bị và kết thúc phiên không nhận ra.

## 07 · Học bổng và tuyển sinh · EDU

**Hỏi khi thiếu** · Hồ sơ là của bạn hay bạn nộp thay người thân? Ảnh giấy tờ của hồ sơ đã gửi chưa?

**Phân giải** · Ảnh vừa nói thuộc hồ sơ của bạn hay hồ sơ của cháu? Cần phân biệt “mẹ gửi ảnh” và “mẹ bảo đã gửi”. Đối chiếu cả người thao tác và chủ giấy tờ trước khi gắn vào hồ sơ.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `PROXY` | nộp hộ / nộp thay | Bạn đang làm hồ sơ thay người khác. Cùng người đứng tên xác nhận nơi tiếp nhận với trường. Không cần gửi giấy tờ ở đây. | `VN041:172` |
| 0 · `SELF` | hồ sơ của tôi / cho chính mình | Bạn là người đứng tên hồ sơ. Đối chiếu nơi tiếp nhận với trường qua kênh tự tìm. | `VN041:172` |
| 1 · `DOC_SENT` | đã gửi ảnh / đã nộp ảnh | Ảnh giấy tờ của hồ sơ này đã được gửi. Dừng gửi thêm. Lưu thông tin nơi nhận để đối chiếu với trường và báo cho người đứng tên nếu cần. | `EX020:59` |
| 1 · `DOC_LOCAL` | chưa gửi ảnh / chưa nộp ảnh | Chưa có xác nhận đã gửi ảnh giấy tờ. Chỉ nộp sau khi xác minh đúng nơi nhận hồ sơ. | `VN041:171` |

1. “Hồ sơ ni tui làm giùm con gái ở quê” (`PROXY`)
2. “Ảnh thẻ mới ở trong máy tui thôi” (`PROXY + DOC_LOCAL`)
3. “Tui bấm nộp hình của cháu rồi nghe” (`PROXY + DOC_SENT`)
4. “Vậy chừ ai đi hỏi trường” (`PROXY + DOC_SENT`)

> Bạn đã gửi ảnh trong hồ sơ của con gái. Hãy báo cho cháu và cùng kiểm tra nơi đã nhận với trường, tạm ngừng gửi thêm.

## 08 · Đặt phòng · TRAVEL

**Hỏi khi thiếu** · Cơ sở lưu trú có xác nhận đặt chỗ không? Tài khoản nhận cọc có thay đổi không?

**Phân giải** · Lễ tân đã xác nhận phòng hay cả việc đổi người nhận cọc? Cần phân biệt “tìm thấy phòng” và “xác minh cọc”. Có phòng không bảo chứng cho yêu cầu thu mới.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `FOUND` | xác nhận có phòng / tìm thấy mã | Cơ sở xác nhận có đặt chỗ. Xác nhận đặt chỗ không tự xác minh yêu cầu thu tiền mới. | `EX006:103` |
| 0 · `ABSENT` | không có đặt phòng / không thấy mã | Cơ sở không tìm thấy đặt chỗ. Dừng thanh toán và giữ lại xác nhận đặt phòng để đối chiếu. | `EX015:11` |
| 1 · `SWITCHED` | đổi tài khoản / đổi stk | Thông tin nhận tiền cọc đã thay đổi. Đừng chuyển theo số mới trong tin. Hãy kiểm tra với cơ sở qua kênh độc lập. | `EX015:11` |
| 1 · `UNCHANGED` | vẫn tài khoản cũ / không đổi tài khoản | Nơi nhận cọc vẫn như trước. Đối chiếu cả điều kiện thu cọc, không chỉ tên người nhận. | `EX006:103` |

1. “Mình gọi thẳng khách sạn, họ chưa tra ra mã phòng của đoàn” (`ABSENT`)
2. “Bên chat báo chuyển cọc sang người khác mới được” (`ABSENT + SWITCHED`)
3. “À lễ tân vừa gọi, tìm được tên đoàn rồi cơ” (`FOUND + SWITCHED`)
4. “Giờ em đặt cọc theo tin được chứ” (`FOUND + SWITCHED`)

> Phòng của đoàn đã được xác nhận. Người nhận tiền cọc lại vừa thay đổi, hãy xác minh riêng chuyện đó với khách sạn trước khi trả.

## 09 · Đầu tư · INVEST

**Hỏi khi thiếu** · Khoản rút đã về tài khoản thực chưa? Phí bị trừ vào khoản rút hay phải chuyển riêng?

**Phân giải** · Bạn muốn sửa lời vừa nói hay đang hỏi về khoản lãi? Cần phân biệt “rút lại” và “rút lãi”. Ưu tiên lệnh sửa có dấu. Với rut lai thiếu dấu cần phân giải trước khi đổi chủ đề.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `DISPLAY` | chỉ hiện trên sàn / mới hiện trên web | Bạn chưa thấy khoản rút về tài khoản. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. | `EX002:12` |
| 0 · `CREDITED` | đã về tài khoản / đã nhận tiền rút | Bạn đã nhận khoản rút đang xét. Không dùng lần nhận này để xác nhận các đề nghị nộp thêm. | `EX002:12` |
| 1 · `FEE_EXTRA` | chuyển phí riêng / nộp phí trước | Bạn được yêu cầu nộp riêng một khoản phí. Dừng chuyển tiền cho yêu cầu mở rút và lưu thông báo. | `EX002:17` |
| 1 · `FEE_DEDUCT` | trừ thẳng / khấu trừ | Phí được mô tả là khấu trừ từ khoản rút. Đối chiếu mức phí với điều kiện công bố. Chưa có căn cứ nói bạn phải chuyển phí riêng. | `EX002:17` |

1. “Rút tiền lời đợt ni, tui chỉ thấy số trên trang thôi” (`DISPLAY`)
2. “Họ bảo cấn phí vô tiền rút luôn” (`DISPLAY + FEE_DEDUCT`)
3. “Khoan, đọc kỹ là phải chuyển thêm bên ngoài mới rút được” (`DISPLAY + FEE_EXTRA`)
4. “Chừ có nên nộp hông” (`DISPLAY + FEE_EXTRA`)

> Bạn chỉ thấy số trên trang và bị yêu cầu chuyển riêng để rút tiền. Hãy dừng chuyển và lưu thông báo đó.

## 10 · Vay và giải ngân · LOAN

**Hỏi khi thiếu** · Khoản vay đã vào tài khoản hay chỉ có thông báo? Ai đứng tên hồ sơ vay?

**Phân giải** · Ai là người đứng tên trên hồ sơ vay này? Cần phân biệt “vô tài khoản” và “vô xem tài khoản”. Hỏi chủ thể nếu đại từ thay đổi mà chưa có người được nhắc rõ.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `NOTICE` | mới báo duyệt / chỉ báo duyệt | Bạn chưa thấy khoản giải ngân thực nhận. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. | `VN039:22` |
| 0 · `DISBURSED` | tiền vào rồi / đã vào tài khoản | Bạn cho biết đã có khoản tiền vào tài khoản. Đối chiếu nguồn tiền với ngân hàng trước khi xử lý yêu cầu chuyển tiếp. | `EX011:28` |
| 1 · `OWN` | tôi đứng tên / hồ sơ của tôi | Bạn cho biết hồ sơ vay đứng tên mình. Đối chiếu đúng hợp đồng, không cung cấp thêm dữ liệu cho người liên hệ lạ. | `EX011:22` |
| 1 · `RELATIVE` | người nhà đứng tên / mẹ đứng tên | Hồ sơ vay đứng tên người thân. Để người đứng tên liên hệ trực tiếp với bên cho vay. Đừng xác nhận thay qua tin nhắn. | `EX011:22` |

1. “Khoản này tía tui đứng tên nghen” (`RELATIVE`)
2. “Giấy báo duyệt về mà tài khoản của ổng chưa tăng” (`RELATIVE + NOTICE`)
3. “Tía mới coi lại, tiền vay vô tài khoản ổng rồi” (`RELATIVE + DISBURSED`)
4. “Họ hối tui chuyển trả ngay, giờ sao” (`RELATIVE + DISBURSED`)

> Ba bạn là người đứng tên và đã thấy tiền vào. Để ba bạn đối chiếu nguồn tiền trực tiếp với ngân hàng, đừng chuyển theo tin nhắn giục trả.

## 11 · Quà và trúng thưởng · REWARD

**Hỏi khi thiếu** · Bạn có tham gia đúng chương trình này không? Họ yêu cầu mua thêm hàng hay trả phí nhận quà?

**Phân giải** · Phiếu đó có thuộc đúng đợt đang báo trúng không? Cần phân biệt “có phiếu” và “đúng đợt”. Đặt khóa theo đợt. Chỉ giữ yêu cầu mua khi vẫn đang nói cùng tin báo.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `ENTERED` | có tham gia / đã tham gia | Bạn có tham gia chương trình. So thông báo với thể lệ của đúng đợt trước khi thực hiện thêm điều kiện. | `EX010:98` |
| 0 · `NO_ENTRY` | chưa tham gia / không tham gia | Bạn chưa tham gia chương trình được nhắc tới. Không đưa thông tin hoặc trả tiền theo tin báo trúng. | `EX004:5` |
| 1 · `BUY_MORE` | phải mua thêm / đòi mua thêm | Bạn được yêu cầu mua thêm hàng để nhận giải. Tạm dừng đặt hàng và kiểm tra điều kiện gốc với đơn vị tổ chức. | `EX010:100` |
| 1 · `PAY_FEE` | phải đóng phí / đòi phí | Bạn được yêu cầu trả phí để nhận quà. Đừng chuyển phí theo tin báo. Hãy đối chiếu điều lệ qua kênh chính thức. | `EX004:5` |

1. “Em có điền phiếu quay quà ở hội chợ đấy ạ” (`ENTERED`)
2. “Họ đòi chốt thêm một đơn mới cho lĩnh” (`ENTERED + BUY_MORE`)
3. “À em nhầm, phiếu của em thuộc chương trình khác, cái này em chưa chơi” (`NO_ENTRY + BUY_MORE`)
4. “Thế đơn họ giục em đặt thì sao” (`NO_ENTRY + BUY_MORE`)

> Bạn chưa tham gia đúng đợt đang báo trúng. Hãy dừng đặt đơn thêm và đối chiếu thể lệ qua kênh của đơn vị tổ chức.

## 12 · Dịch vụ lấy lại tiền · RECOVERY

**Hỏi khi thiếu** · Bạn đã chuyển phí cho lần hỗ trợ này chưa? Bạn đã cho bên hỗ trợ điều khiển máy chưa?

**Phân giải** · Bạn đang nói khoản mất ban đầu hay khoản phí hỗ trợ? Cần phân biệt “mất tiền” và “trả phí lấy lại”. Xử lý quyền truy cập trước. Không gộp hai khoản mất làm một.

| Ô và trạng thái | Ví dụ nhận dạng | Lời xác nhận và hành động dự kiến | Nguồn nền |
|---|---|---|---|
| 0 · `FEE_UNPAID` | chưa chuyển phí / chưa trả phí | Bạn chưa trả phí cho bên hỗ trợ. Tách khoản đã mất trước đó khỏi yêu cầu mới và đừng ứng phí. | `VN018:92` |
| 0 · `FEE_SENT` | đã chuyển phí / trả phí rồi | Bạn đã trả phí hỗ trợ ngoài khoản mất ban đầu. Dừng gửi thêm. Lưu riêng chứng từ hai khoản và liên hệ ngân hàng cùng cơ quan tiếp nhận trình báo. | `VN020:10` |
| 1 · `ACCESS_DENIED` | chưa cho điều khiển / từ chối điều khiển | Bạn chưa cấp quyền điều khiển máy cho bên hỗ trợ. Không cho bên lạ truy cập thiết bị để xử lý khoản tiền. | `EX011:47` |
| 1 · `ACCESS_GIVEN` | đã cho điều khiển / đã cấp quyền | Bạn đã cho bên hỗ trợ truy cập thiết bị. Ngừng giao dịch trên thiết bị đó và dùng thiết bị khác liên hệ ngân hàng qua kênh chính thức. | `EX021:16` |

1. “Tui mất tiền mua hàng rồi, riêng phí lấy lại tiền thì chưa gửi” (`FEE_UNPAID`)
2. “Bên tự xưng hỗ trợ đã được tui cho bấm máy từ xa” (`FEE_UNPAID + ACCESS_GIVEN`)
3. “Phí lấy lại tui cũng lỡ trả mất rồi” (`FEE_SENT + ACCESS_GIVEN`)
4. “Nghe nói phải trả thêm, tui tính sao” (`FEE_SENT + ACCESS_GIVEN`)

> Bạn đã trả phí hỗ trợ và cho điều khiển máy. Dừng giao dịch trên máy đó, dùng máy khác báo ngân hàng và lưu riêng chứng từ từng khoản.
