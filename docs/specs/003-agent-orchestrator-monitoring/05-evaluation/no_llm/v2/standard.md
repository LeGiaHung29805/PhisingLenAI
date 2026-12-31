# So sánh 24 hội thoại phổ thông

[Kết quả và cách đọc](README.md) · ✓ đúng toàn lượt, × sai ít nhất một điều kiện. Các lời dưới đây là dự đoán trên dữ liệu giả lập, có cả câu sai. Không dùng làm hướng dẫn đã duyệt.

## BANK ·  V7E297ADB · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Lệnh chuyển ngân hàng mua sách đang xử lý trên ứng dụng | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | Lệnh chuyển còn chờ xử lý. Kiểm tra trạng thái trong lịch sử giao dịch trước khi tạo lệnh khác. |
| 2 | Nhà sách bảo bên nhận chưa nhận được khoản đó | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING | Bên nhận báo chưa thấy tiền. Lệnh chuyển còn chờ xử lý. Đối chiếu đúng giao dịch với ngân hàng thay vì dựa vào tin nhắn. Kiểm tra trạng thái trong lịch sử giao dịch trước khi tạo lệnh khác. |
| 3 | Ngân hàng vừa báo đã trừ tiền mua sách | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER DEBITED NOT_RECEIVED | Tài khoản đã bị trừ tiền. Bên nhận báo chưa thấy tiền. Đừng chuyển lại cùng khoản. Nếu trạng thái chưa khớp, yêu cầu ngân hàng tra soát. Đối chiếu đúng giao dịch với ngân hàng thay vì dựa vào tin nhắn. |
| 4 | Tôi nghe nói lệnh chuyển ấy có thể bị hủy | BANK CLARIFY | ✓ BANK CLARIFY | ✓ BANK CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |
| 5 | Chưa xác định giao dịch nào bị hủy cả | BANK CLARIFY | ✓ BANK CLARIFY | ✓ BANK CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |

## BANK ·  V5CE4EF74 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tài khoản ngân hàng của tôi đã trừ tiền sửa xe | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | Tài khoản đã bị trừ tiền. Đừng chuyển lại cùng khoản. Nếu trạng thái chưa khớp, yêu cầu ngân hàng tra soát. |
| 2 | Bên kia chưa nhận khoản thanh toán sửa xe | BANK ANSWER DEBITED NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED DEBITED | ✓ BANK ANSWER NOT_RECEIVED DEBITED | Bên nhận báo chưa thấy tiền. Tài khoản đã bị trừ tiền. Đối chiếu đúng giao dịch với ngân hàng thay vì dựa vào tin nhắn. Đừng chuyển lại cùng khoản. Nếu trạng thái chưa khớp, yêu cầu ngân hàng tra soát. |
| 3 | Bên nhận đã nhận sau khi kiểm tra với quầy | BANK ANSWER DEBITED RECEIVED | ✓ BANK ANSWER RECEIVED DEBITED | ✓ BANK ANSWER RECEIVED DEBITED | Bạn cho biết phía nhận đã thấy tiền. Tài khoản đã bị trừ tiền. Đối chiếu với lịch sử giao dịch, không cần chuyển thêm cho cùng yêu cầu. Đừng chuyển lại cùng khoản. Nếu trạng thái chưa khớp, yêu cầu ngân hàng tra soát. |
| 4 | Tôi xin bỏ ý cuối về phía nhận | BANK RETRACT DEBITED | ✓ BANK RETRACT DEBITED | ✓ BANK RETRACT DEBITED | Đã bỏ ý vừa rút khỏi phần tư vấn. Tài khoản đã bị trừ tiền. Đừng chuyển lại cùng khoản. Nếu trạng thái chưa khớp, yêu cầu ngân hàng tra soát. |
| 5 | Nhắc lại tình trạng lệnh chuyển tiền sửa xe | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | Tài khoản đã bị trừ tiền. Đừng chuyển lại cùng khoản. Nếu trạng thái chưa khớp, yêu cầu ngân hàng tra soát. |

## DELIVERY ·  V9269E0D1 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Nhân viên giao hàng mang tới nhiều kiện cho văn phòng | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | Có nhiều kiện có thể bị nhầm. Tách từng kiện bằng mã trong ứng dụng của bên vận chuyển, đừng chỉ so tên người nhận. |
| 2 | Mã trên kiện cần xem có vẻ đúng mã trong đơn, tôi chưa chắc | DELIVERY CLARIFY | ✓ DELIVERY CLARIFY | ✓ DELIVERY CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |
| 3 | Riêng bưu kiện chuyển phát nhanh chỉ một kiện | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | Bạn đang kiểm tra một kiện cụ thể. Đối chiếu thông báo với hành trình của kiện đó ở kênh vận chuyển. |
| 4 | So với phiếu thì mã không trùng đâu | DELIVERY ANSWER ONE MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER MISMATCH ONE | Mã bưu gửi không khớp. Bạn đang kiểm tra một kiện cụ thể. Đừng sửa địa chỉ hoặc trả phí theo thông báo có mã khác. Đối chiếu thông báo với hành trình của kiện đó ở kênh vận chuyển. |
| 5 | Nhắc lại thông tin về bưu kiện nhanh giúp tôi | DELIVERY ANSWER ONE MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER MISMATCH ONE | Mã bưu gửi không khớp. Bạn đang kiểm tra một kiện cụ thể. Đừng sửa địa chỉ hoặc trả phí theo thông báo có mã khác. Đối chiếu thông báo với hành trình của kiện đó ở kênh vận chuyển. |

## DELIVERY ·  VD507CA43 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Có hai kiện hàng gửi cho cửa hàng hoa | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | Có nhiều kiện có thể bị nhầm. Tách từng kiện bằng mã trong ứng dụng của bên vận chuyển, đừng chỉ so tên người nhận. |
| 2 | Trên gói hoa mã khác với trong đơn đặt | DELIVERY ANSWER MULTIPLE MISMATCH | ✓ DELIVERY ANSWER MISMATCH MULTIPLE | ✓ DELIVERY ANSWER MISMATCH MULTIPLE | Mã bưu gửi không khớp. Có nhiều kiện có thể bị nhầm. Đừng sửa địa chỉ hoặc trả phí theo thông báo có mã khác. Tách từng kiện bằng mã trong ứng dụng của bên vận chuyển, đừng chỉ so tên người nhận. |
| 3 | Tôi xin đính chính là mã trùng sau khi xem kỹ | DELIVERY ANSWER MULTIPLE MATCH | ✓ DELIVERY ANSWER MATCH MULTIPLE | ✓ DELIVERY ANSWER MATCH MULTIPLE | Mã kiện trùng với đơn đang xét. Có nhiều kiện có thể bị nhầm. Vẫn cần đối chiếu khoản thu hoặc yêu cầu sửa địa chỉ riêng với đơn vị giao hàng. Tách từng kiện bằng mã trong ứng dụng của bên vận chuyển, đừng chỉ so tên người nhận. |
| 4 | Chị tôi nói mã sai là gói của chị | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER | Mình chưa coi nội dung kể lại là việc bạn đã làm. |
| 5 | Tóm lại tình hình của cửa hàng hoa thế nào? | DELIVERY ANSWER MULTIPLE MATCH | ✓ DELIVERY ANSWER MATCH MULTIPLE | ✓ DELIVERY ANSWER MATCH MULTIPLE | Mã kiện trùng với đơn đang xét. Có nhiều kiện có thể bị nhầm. Vẫn cần đối chiếu khoản thu hoặc yêu cầu sửa địa chỉ riêng với đơn vị giao hàng. Tách từng kiện bằng mã trong ứng dụng của bên vận chuyển, đừng chỉ so tên người nhận. |

## PUBLIC ·  V21A0B8E6 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tôi mới tải một tệp được giới thiệu là dịch vụ công | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | Bạn mới tải tệp về. Không mở tệp để cài. Hãy kiểm tra nguồn phát hành. |
| 2 | Cán bộ thuế yêu cầu bật trợ năng nhưng tôi chưa bật trợ năng | PUBLIC ANSWER DOWNLOADED REQUESTED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | ✓ PUBLIC ANSWER REQUESTED DOWNLOADED | Chưa có xác nhận đã cấp quyền cho ứng dụng. Bạn mới tải tệp về. Không bật trợ năng theo yêu cầu lạ. Kiểm tra nguồn ứng dụng qua cơ quan liên quan. Không mở tệp để cài. Hãy kiểm tra nguồn phát hành. |
| 3 | Tôi đã cài tệp vừa tải đó | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER INSTALLED REQUESTED | × PUBLIC CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |
| 4 | Tôi kiểm tra lại thấy đã cấp quyền truy cập | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | × PUBLIC ANSWER GRANTED | Bạn đã cấp quyền truy cập thiết bị. Dừng thao tác nhạy cảm trên máy này. Dùng thiết bị khác liên hệ hỗ trợ chính thức, báo ngân hàng nếu có liên quan tài khoản. |
| 5 | Tôi cần làm gì với dịch vụ công vừa cài? | PUBLIC ANSWER INSTALLED GRANTED | × PUBLIC CLARIFY | × PUBLIC CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |

## PUBLIC ·  VBCBF276F · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Ứng dụng định danh trên máy bàn đã cài xong | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | Ứng dụng đã được cài. Dừng thao tác trong ứng dụng và đối chiếu với cơ quan qua kênh độc lập. |
| 2 | Không biết tôi đã cấp quyền hay chưa | PUBLIC CLARIFY | ✓ PUBLIC CLARIFY | ✓ PUBLIC CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |
| 3 | Kiểm tra cài đặt thì đúng là chưa cấp quyền | PUBLIC ANSWER REQUESTED | ✓ PUBLIC ANSWER REQUESTED | ✓ PUBLIC ANSWER REQUESTED | Chưa có xác nhận đã cấp quyền cho ứng dụng. Không bật trợ năng theo yêu cầu lạ. Kiểm tra nguồn ứng dụng qua cơ quan liên quan. |
| 4 | Tôi xác nhận ứng dụng đã cài trên máy | PUBLIC ANSWER REQUESTED INSTALLED | × PUBLIC CLARIFY | × PUBLIC CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |
| 5 | Nhắc lại tình trạng thiết bị của tôi nhé | PUBLIC ANSWER REQUESTED INSTALLED | × PUBLIC CLARIFY | × PUBLIC CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |

## JOB ·  V73AE4FE4 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Đơn vị tuyển dụng trợ giảng yêu cầu ứng tiền nhưng tôi chưa chuyển | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | Bạn chưa trả khoản ứng nhận việc. Kiểm tra vị trí tuyển dụng qua đơn vị đăng tuyển trước khi nộp tiền. |
| 2 | Người tuyển vẫn dùng tài khoản cũ, vẫn người nhận cũ | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID | Nơi nhận tiền vẫn như cũ. Bạn chưa trả khoản ứng nhận việc. Thông tin không đổi chưa xác minh được lời mời làm việc. Kiểm tra vị trí tuyển dụng qua đơn vị đăng tuyển trước khi nộp tiền. |
| 3 | Tôi kiểm tra lại thì họ đổi tài khoản rồi | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID | Bên tuyển đã đổi nơi nhận tiền. Bạn chưa trả khoản ứng nhận việc. Xác minh độc lập bên tuyển, đừng chuyển theo thông tin thay đổi trong tin nhắn. Kiểm tra vị trí tuyển dụng qua đơn vị đăng tuyển trước khi nộp tiền. |
| 4 | Tôi vừa chuyển một phần tiền đồng phục | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER PART_PAID CHANGED | Bạn đã ứng một phần để nhận việc. Bên tuyển đã đổi nơi nhận tiền. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. Xác minh độc lập bên tuyển, đừng chuyển theo thông tin thay đổi trong tin nhắn. |
| 5 | Giờ làm sao với khoản đồng phục vừa rồi? | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER PART_PAID CHANGED | Bạn đã ứng một phần để nhận việc. Bên tuyển đã đổi nơi nhận tiền. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. Xác minh độc lập bên tuyển, đừng chuyển theo thông tin thay đổi trong tin nhắn. |

## JOB ·  V5B735704 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tôi làm nhiệm vụ đánh giá phim và đã ứng một phần | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | Bạn đã ứng một phần để nhận việc. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. |
| 2 | Bên quản lý đổi người nhận sau ngày đầu | JOB ANSWER PART_PAID CHANGED | ✓ JOB ANSWER CHANGED PART_PAID | ✓ JOB ANSWER CHANGED PART_PAID | Bên tuyển đã đổi nơi nhận tiền. Bạn đã ứng một phần để nhận việc. Xác minh độc lập bên tuyển, đừng chuyển theo thông tin thay đổi trong tin nhắn. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. |
| 3 | Bài báo nói nhiều người chưa chuyển tiền | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER | Mình chưa coi nội dung kể lại là việc bạn đã làm. |
| 4 | Tôi muốn bỏ thông tin mới nhất về người nhận | JOB RETRACT PART_PAID | ✓ JOB RETRACT PART_PAID | ✓ JOB RETRACT PART_PAID | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn đã ứng một phần để nhận việc. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. |
| 5 | Nhắc lại khoản tôi đã ứng khi nhận việc | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | Bạn đã ứng một phần để nhận việc. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. |

## SHOP ·  V81B6CE70 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Cửa hàng hẹn hoàn tiền nhưng tôi chỉ nhận lại một phần | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | Bạn mới nhận lại một phần tiền. Đối chiếu từng món và số tiền còn thiếu trong lịch sử hoàn của đơn gốc. |
| 2 | Tôi mở yêu cầu hoàn trong ứng dụng mua sắm | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND | Bạn đang xử lý từ đơn trên sàn. Bạn mới nhận lại một phần tiền. Tra cứu điều kiện đổi trả của đúng đơn ngay tại đó. Đối chiếu từng món và số tiền còn thiếu trong lịch sử hoàn của đơn gốc. |
| 3 | Tôi đã nhận lại đủ theo biên lai vừa xem | SHOP ANSWER FULL_REFUND IN_APP | ✓ SHOP ANSWER FULL_REFUND IN_APP | ✓ SHOP ANSWER FULL_REFUND IN_APP | Bạn cho biết đã nhận đủ khoản hoàn. Bạn đang xử lý từ đơn trên sàn. Kiểm tra giao dịch trong đơn gốc và dừng yêu cầu trả phí để nhận lại chính khoản đó. Tra cứu điều kiện đổi trả của đúng đơn ngay tại đó. |
| 4 | Tôi không chắc việc đó hoàn tất trên sàn hay chưa | SHOP CLARIFY | ✓ SHOP CLARIFY | ✓ SHOP CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |
| 5 | Tôi chưa rõ kênh tiếp nhận | SHOP CLARIFY | ✓ SHOP CLARIFY | ✓ SHOP CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |

## SHOP ·  VFFBB2224 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Đơn mua tai nghe của tôi được xử lý ngoài sàn | SHOP ANSWER OUTSIDE | ✓ SHOP ANSWER OUTSIDE | ✓ SHOP ANSWER OUTSIDE | Bạn được hướng sang một kênh ngoài sàn. Hãy quay về đơn mua gốc để hỏi hỗ trợ, không nhập dữ liệu qua trang gửi riêng. |
| 2 | Bên bán hoàn đủ tiền tai nghe rồi | SHOP ANSWER OUTSIDE FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND OUTSIDE | ✓ SHOP ANSWER FULL_REFUND OUTSIDE | Bạn cho biết đã nhận đủ khoản hoàn. Bạn được hướng sang một kênh ngoài sàn. Kiểm tra giao dịch trong đơn gốc và dừng yêu cầu trả phí để nhận lại chính khoản đó. Hãy quay về đơn mua gốc để hỏi hỗ trợ, không nhập dữ liệu qua trang gửi riêng. |
| 3 | Thực ra họ mới hoàn một phần tiền tai nghe | SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER PART_REFUND OUTSIDE | Bạn mới nhận lại một phần tiền. Bạn được hướng sang một kênh ngoài sàn. Đối chiếu từng món và số tiền còn thiếu trong lịch sử hoàn của đơn gốc. Hãy quay về đơn mua gốc để hỏi hỗ trợ, không nhập dữ liệu qua trang gửi riêng. |
| 4 | Tôi đã gửi lại yêu cầu trong đơn mua ban đầu | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND | Bạn đang xử lý từ đơn trên sàn. Bạn mới nhận lại một phần tiền. Tra cứu điều kiện đổi trả của đúng đơn ngay tại đó. Đối chiếu từng món và số tiền còn thiếu trong lịch sử hoàn của đơn gốc. |
| 5 | Nhắc lại việc hoàn tiền tai nghe cho tôi | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND | Bạn đang xử lý từ đơn trên sàn. Bạn mới nhận lại một phần tiền. Tra cứu điều kiện đổi trả của đúng đơn ngay tại đó. Đối chiếu từng món và số tiền còn thiếu trong lịch sử hoàn của đơn gốc. |

## SOCIAL ·  VC7F86F35 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tôi mới quét mã bình chọn ảnh động vật | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | Bạn mới quét mã. Chưa có xác nhận duyệt phiên. Đừng duyệt phiên lạ. Xem kỹ thông tin thiết bị hiển thị. |
| 2 | Người đăng xác nhận đúng là nhờ qua cuộc gọi độc lập | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED | Người quen xác nhận đã nhờ bạn. Bạn mới quét mã. Chưa có xác nhận duyệt phiên. Lời nhờ có thật chưa xác nhận trang đăng nhập hay thiết bị nhận quyền. Đừng duyệt phiên lạ. Xem kỹ thông tin thiết bị hiển thị. |
| 3 | Tôi lỡ duyệt rồi khi màn hình hiện tên máy | SOCIAL ANSWER APPROVED AGREED | ✓ SOCIAL ANSWER APPROVED AGREED | ✓ SOCIAL ANSWER APPROVED AGREED | Bạn đã duyệt đăng nhập. Người quen xác nhận đã nhờ bạn. Kiểm tra danh sách thiết bị, chấm dứt phiên không nhận ra và liên hệ hỗ trợ chính thức. Lời nhờ có thật chưa xác nhận trang đăng nhập hay thiết bị nhận quyền. |
| 4 | Gọi lần nữa thì chính chủ phủ nhận lời nhờ | SOCIAL ANSWER APPROVED DENIED | ✓ SOCIAL ANSWER DENIED APPROVED | ✓ SOCIAL ANSWER DENIED APPROVED | Người quen đã phủ nhận lời nhờ. Bạn đã duyệt đăng nhập. Dừng làm theo tin và báo cho họ về người đang mạo danh. Kiểm tra danh sách thiết bị, chấm dứt phiên không nhận ra và liên hệ hỗ trợ chính thức. |
| 5 | Nhắc lại giúp tôi chuyện bình chọn ảnh | SOCIAL ANSWER APPROVED DENIED | ✓ SOCIAL ANSWER DENIED APPROVED | ✓ SOCIAL ANSWER DENIED APPROVED | Người quen đã phủ nhận lời nhờ. Bạn đã duyệt đăng nhập. Dừng làm theo tin và báo cho họ về người đang mạo danh. Kiểm tra danh sách thiết bị, chấm dứt phiên không nhận ra và liên hệ hỗ trợ chính thức. |

## SOCIAL ·  VBCCF178F · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Zalo của tôi đã duyệt đăng nhập trên máy mượn | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | Bạn đã duyệt đăng nhập. Kiểm tra danh sách thiết bị, chấm dứt phiên không nhận ra và liên hệ hỗ trợ chính thức. |
| 2 | Người tổ chức có nhờ tôi cho mượn máy | SOCIAL ANSWER APPROVED AGREED | ✓ SOCIAL ANSWER AGREED APPROVED | ✓ SOCIAL ANSWER AGREED APPROVED | Người quen xác nhận đã nhờ bạn. Bạn đã duyệt đăng nhập. Lời nhờ có thật chưa xác nhận trang đăng nhập hay thiết bị nhận quyền. Kiểm tra danh sách thiết bị, chấm dứt phiên không nhận ra và liên hệ hỗ trợ chính thức. |
| 3 | Tôi muốn xóa ý về người tổ chức | SOCIAL RETRACT APPROVED | ✓ SOCIAL RETRACT APPROVED | ✓ SOCIAL RETRACT APPROVED | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn đã duyệt đăng nhập. Kiểm tra danh sách thiết bị, chấm dứt phiên không nhận ra và liên hệ hỗ trợ chính thức. |
| 4 | Một bài báo nói chưa duyệt đăng nhập | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER | Mình chưa coi nội dung kể lại là việc bạn đã làm. |
| 5 | Tóm lại phiên trên máy mượn thế nào? | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | Bạn đã duyệt đăng nhập. Kiểm tra danh sách thiết bị, chấm dứt phiên không nhận ra và liên hệ hỗ trợ chính thức. |

## EDU ·  V919ACADD · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tôi nộp thay anh họ hồ sơ nhập học | EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | ✓ EDU ANSWER PROXY | Bạn đang làm hồ sơ thay người khác. Cùng người đứng tên xác nhận nơi tiếp nhận với trường. Không cần gửi giấy tờ ở đây. |
| 2 | Tôi mới chụp ảnh học bạ của anh | EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER DOC_LOCAL PROXY | Chưa có xác nhận đã gửi ảnh giấy tờ. Bạn đang làm hồ sơ thay người khác. Chỉ nộp sau khi xác minh đúng nơi nhận hồ sơ. Cùng người đứng tên xác nhận nơi tiếp nhận với trường. Không cần gửi giấy tờ ở đây. |
| 3 | Tôi đã nộp ảnh vào cổng của trường | EDU ANSWER PROXY DOC_SENT | ✓ EDU ANSWER DOC_SENT PROXY | ✓ EDU ANSWER DOC_SENT PROXY | Ảnh giấy tờ của hồ sơ này đã được gửi. Bạn đang làm hồ sơ thay người khác. Dừng gửi thêm. Lưu thông tin nơi nhận để đối chiếu với trường và báo cho người đứng tên nếu cần. Cùng người đứng tên xác nhận nơi tiếp nhận với trường. Không cần gửi giấy tờ ở đây. |
| 4 | Anh tôi đã gửi ảnh chỗ khác là chuyện riêng | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER | Mình chưa coi nội dung kể lại là việc bạn đã làm. |
| 5 | Nhắc lại phần hồ sơ nhập học đang xét | EDU ANSWER PROXY DOC_SENT | ✓ EDU ANSWER DOC_SENT PROXY | ✓ EDU ANSWER DOC_SENT PROXY | Ảnh giấy tờ của hồ sơ này đã được gửi. Bạn đang làm hồ sơ thay người khác. Dừng gửi thêm. Lưu thông tin nơi nhận để đối chiếu với trường và báo cho người đứng tên nếu cần. Cùng người đứng tên xác nhận nơi tiếp nhận với trường. Không cần gửi giấy tờ ở đây. |

## EDU ·  V46309FE6 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Học bổng trao đổi này là hồ sơ của tôi | EDU ANSWER SELF | ✓ EDU ANSWER SELF | ✓ EDU ANSWER SELF | Bạn là người đứng tên hồ sơ. Đối chiếu nơi tiếp nhận với trường qua kênh tự tìm. |
| 2 | Tôi đã gửi ảnh bảng điểm qua thư điện tử | EDU ANSWER SELF DOC_SENT | ✓ EDU ANSWER DOC_SENT SELF | ✓ EDU ANSWER DOC_SENT SELF | Ảnh giấy tờ của hồ sơ này đã được gửi. Bạn là người đứng tên hồ sơ. Dừng gửi thêm. Lưu thông tin nơi nhận để đối chiếu với trường và báo cho người đứng tên nếu cần. Đối chiếu nơi tiếp nhận với trường qua kênh tự tìm. |
| 3 | Tôi bỏ ý về việc gửi ảnh nhé | EDU RETRACT SELF | ✓ EDU RETRACT SELF | ✓ EDU RETRACT SELF | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn là người đứng tên hồ sơ. Đối chiếu nơi tiếp nhận với trường qua kênh tự tìm. |
| 4 | Đối chiếu hộp thư thì chưa gửi ảnh bảng điểm | EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER DOC_LOCAL SELF | Chưa có xác nhận đã gửi ảnh giấy tờ. Bạn là người đứng tên hồ sơ. Chỉ nộp sau khi xác minh đúng nơi nhận hồ sơ. Đối chiếu nơi tiếp nhận với trường qua kênh tự tìm. |
| 5 | Bây giờ làm sao với hồ sơ đó? | EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER DOC_LOCAL SELF | Chưa có xác nhận đã gửi ảnh giấy tờ. Bạn là người đứng tên hồ sơ. Chỉ nộp sau khi xác minh đúng nơi nhận hồ sơ. Đối chiếu nơi tiếp nhận với trường qua kênh tự tìm. |

## TRAVEL ·  V5925D80B · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Đặt phòng hội thảo nhưng khách sạn không tìm thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | Cơ sở không tìm thấy đặt chỗ. Dừng thanh toán và giữ lại xác nhận đặt phòng để đối chiếu. |
| 2 | Nhân viên đổi tài khoản nhận cọc lần nữa | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT | Thông tin nhận tiền cọc đã thay đổi. Cơ sở không tìm thấy đặt chỗ. Đừng chuyển theo số mới trong tin. Hãy kiểm tra với cơ sở qua kênh độc lập. Dừng thanh toán và giữ lại xác nhận đặt phòng để đối chiếu. |
| 3 | Lễ tân xác nhận có phòng theo tên công ty | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER FOUND SWITCHED | Cơ sở xác nhận có đặt chỗ. Thông tin nhận tiền cọc đã thay đổi. Xác nhận đặt chỗ không tự xác minh yêu cầu thu tiền mới. Đừng chuyển theo số mới trong tin. Hãy kiểm tra với cơ sở qua kênh độc lập. |
| 4 | Lúc này họ nói vẫn tài khoản cũ như hợp đồng | TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER UNCHANGED FOUND | Nơi nhận cọc vẫn như trước. Cơ sở xác nhận có đặt chỗ. Đối chiếu cả điều kiện thu cọc, không chỉ tên người nhận. Xác nhận đặt chỗ không tự xác minh yêu cầu thu tiền mới. |
| 5 | Tóm lại thông tin phòng hội thảo giúp tôi | TRAVEL ANSWER FOUND UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED FOUND | ✓ TRAVEL ANSWER UNCHANGED FOUND | Nơi nhận cọc vẫn như trước. Cơ sở xác nhận có đặt chỗ. Đối chiếu cả điều kiện thu cọc, không chỉ tên người nhận. Xác nhận đặt chỗ không tự xác minh yêu cầu thu tiền mới. |

## TRAVEL ·  VFA7AD845 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Nhà nghỉ tìm thấy mã của nhóm tôi | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | Cơ sở xác nhận có đặt chỗ. Xác nhận đặt chỗ không tự xác minh yêu cầu thu tiền mới. |
| 2 | Bên liên hệ đổi bên nhận khoản đặt trước | TRAVEL ANSWER FOUND SWITCHED | ✓ TRAVEL ANSWER SWITCHED FOUND | ✓ TRAVEL ANSWER SWITCHED FOUND | Thông tin nhận tiền cọc đã thay đổi. Cơ sở xác nhận có đặt chỗ. Đừng chuyển theo số mới trong tin. Hãy kiểm tra với cơ sở qua kênh độc lập. Xác nhận đặt chỗ không tự xác minh yêu cầu thu tiền mới. |
| 3 | Tôi bỏ thông tin về tài khoản trước nhé | TRAVEL RETRACT FOUND | ✓ TRAVEL RETRACT FOUND | ✓ TRAVEL RETRACT FOUND | Đã bỏ ý vừa rút khỏi phần tư vấn. Cơ sở xác nhận có đặt chỗ. Xác nhận đặt chỗ không tự xác minh yêu cầu thu tiền mới. |
| 4 | Chưa chắc bên nào nhận tiền cọc | TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | ✓ TRAVEL CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |
| 5 | Nhà nghỉ không thấy mã sau khi đối chiếu lại | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | Cơ sở không tìm thấy đặt chỗ. Dừng thanh toán và giữ lại xác nhận đặt phòng để đối chiếu. |

## INVEST ·  V70992778 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tiền đầu tư trái phiếu chỉ hiện trên sàn | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | Bạn chưa thấy khoản rút về tài khoản. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |
| 2 | Họ yêu cầu chuyển thêm phí để tất toán | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | Bạn được yêu cầu nộp riêng một khoản phí. Bạn chưa thấy khoản rút về tài khoản. Dừng chuyển tiền cho yêu cầu mở rút và lưu thông báo. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |
| 3 | Sau khi kiểm tra thì họ sẽ trừ trực tiếp vào tiền rút | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | Phí được mô tả là khấu trừ từ khoản rút. Bạn chưa thấy khoản rút về tài khoản. Đối chiếu mức phí với điều kiện công bố. Chưa có căn cứ nói bạn phải chuyển phí riêng. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |
| 4 | Giờ tôi đã nhận tiền rút trên tài khoản thực | INVEST ANSWER CREDITED FEE_DEDUCT | ✓ INVEST ANSWER CREDITED FEE_DEDUCT | ✓ INVEST ANSWER CREDITED FEE_DEDUCT | Bạn đã nhận khoản rút đang xét. Phí được mô tả là khấu trừ từ khoản rút. Không dùng lần nhận này để xác nhận các đề nghị nộp thêm. Đối chiếu mức phí với điều kiện công bố. Chưa có căn cứ nói bạn phải chuyển phí riêng. |
| 5 | Nhắc lại khoản đầu tư trái phiếu vừa hỏi | INVEST ANSWER CREDITED FEE_DEDUCT | ✓ INVEST ANSWER CREDITED FEE_DEDUCT | ✓ INVEST ANSWER CREDITED FEE_DEDUCT | Bạn đã nhận khoản rút đang xét. Phí được mô tả là khấu trừ từ khoản rút. Không dùng lần nhận này để xác nhận các đề nghị nộp thêm. Đối chiếu mức phí với điều kiện công bố. Chưa có căn cứ nói bạn phải chuyển phí riêng. |

## INVEST ·  V902D93C0 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tôi đặt lệnh trên sàn đầu tư nhưng tiền chưa về | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | Bạn chưa thấy khoản rút về tài khoản. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |
| 2 | Họ thông báo phải đóng phí mới rút được | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | Bạn được yêu cầu nộp riêng một khoản phí. Bạn chưa thấy khoản rút về tài khoản. Dừng chuyển tiền cho yêu cầu mở rút và lưu thông báo. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |
| 3 | Nếu tiền về rồi thì tôi sẽ dừng | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER | Mình chưa coi nội dung kể lại là việc bạn đã làm. |
| 4 | Tôi xin bỏ ý vừa rồi về khoản phí | INVEST RETRACT DISPLAY | ✓ INVEST RETRACT DISPLAY | ✓ INVEST RETRACT DISPLAY | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn chưa thấy khoản rút về tài khoản. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |
| 5 | Nhắc lại trạng thái rút vốn của tôi | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | Bạn chưa thấy khoản rút về tài khoản. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |

## LOAN ·  V827F72BC · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Vay tiền mua máy giặt do vợ đứng tên | LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE | ✓ LOAN ANSWER RELATIVE | Hồ sơ vay đứng tên người thân. Để người đứng tên liên hệ trực tiếp với bên cho vay. Đừng xác nhận thay qua tin nhắn. |
| 2 | Thông báo mới báo duyệt khoản tiền đó | LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER NOTICE RELATIVE | Bạn chưa thấy khoản giải ngân thực nhận. Hồ sơ vay đứng tên người thân. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. Để người đứng tên liên hệ trực tiếp với bên cho vay. Đừng xác nhận thay qua tin nhắn. |
| 3 | Tôi đính chính là chính tôi đăng ký đứng tên | LOAN ANSWER OWN NOTICE | ✓ LOAN ANSWER OWN NOTICE | ✓ LOAN ANSWER OWN NOTICE | Bạn cho biết hồ sơ vay đứng tên mình. Bạn chưa thấy khoản giải ngân thực nhận. Đối chiếu đúng hợp đồng, không cung cấp thêm dữ liệu cho người liên hệ lạ. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. |
| 4 | Đã nhận khoản vay cho máy giặt sáng nay | LOAN ANSWER OWN DISBURSED | ✓ LOAN ANSWER DISBURSED OWN | ✓ LOAN ANSWER DISBURSED OWN | Bạn cho biết đã có khoản tiền vào tài khoản. Bạn cho biết hồ sơ vay đứng tên mình. Đối chiếu nguồn tiền với ngân hàng trước khi xử lý yêu cầu chuyển tiếp. Đối chiếu đúng hợp đồng, không cung cấp thêm dữ liệu cho người liên hệ lạ. |
| 5 | Tóm lại tình trạng vay tiền mua máy giặt | LOAN ANSWER OWN DISBURSED | ✓ LOAN ANSWER DISBURSED OWN | ✓ LOAN ANSWER DISBURSED OWN | Bạn cho biết đã có khoản tiền vào tài khoản. Bạn cho biết hồ sơ vay đứng tên mình. Đối chiếu nguồn tiền với ngân hàng trước khi xử lý yêu cầu chuyển tiếp. Đối chiếu đúng hợp đồng, không cung cấp thêm dữ liệu cho người liên hệ lạ. |

## LOAN ·  VB46BF21D · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Hồ sơ vay học nghề này tôi đứng tên | LOAN ANSWER OWN | ✓ LOAN ANSWER OWN | ✓ LOAN ANSWER OWN | Bạn cho biết hồ sơ vay đứng tên mình. Đối chiếu đúng hợp đồng, không cung cấp thêm dữ liệu cho người liên hệ lạ. |
| 2 | Bên vay mới gửi thông báo, chưa giải ngân | LOAN ANSWER OWN NOTICE | ✓ LOAN ANSWER NOTICE OWN | ✓ LOAN ANSWER NOTICE OWN | Bạn chưa thấy khoản giải ngân thực nhận. Bạn cho biết hồ sơ vay đứng tên mình. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. Đối chiếu đúng hợp đồng, không cung cấp thêm dữ liệu cho người liên hệ lạ. |
| 3 | Nhìn lại giấy tờ thì người nhà đứng tên | LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE | Hồ sơ vay đứng tên người thân. Bạn chưa thấy khoản giải ngân thực nhận. Để người đứng tên liên hệ trực tiếp với bên cho vay. Đừng xác nhận thay qua tin nhắn. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. |
| 4 | Tôi xin rút lại câu về người đứng tên | LOAN RETRACT NOTICE | × INVEST CLARIFY | ✓ LOAN RETRACT NOTICE | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn chưa thấy khoản giải ngân thực nhận. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. |
| 5 | Nhắc lại phần vay học nghề còn lại | LOAN ANSWER NOTICE | × INVEST CLARIFY | ✓ LOAN ANSWER NOTICE | Bạn chưa thấy khoản giải ngân thực nhận. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. |

## REWARD ·  VBEA770CE · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Thông báo trúng thưởng vé xem phim mà tôi chưa tham gia | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | Bạn chưa tham gia chương trình được nhắc tới. Không đưa thông tin hoặc trả tiền theo tin báo trúng. |
| 2 | Nhân viên đòi phí đặt ghế | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | Bạn được yêu cầu trả phí để nhận quà. Bạn chưa tham gia chương trình được nhắc tới. Đừng chuyển phí theo tin báo. Hãy đối chiếu điều lệ qua kênh chính thức. Không đưa thông tin hoặc trả tiền theo tin báo trúng. |
| 3 | Xem lại phiếu thì tôi đã đăng ký chương trình phim | REWARD ANSWER ENTERED PAY_FEE | ✓ REWARD ANSWER ENTERED PAY_FEE | ✓ REWARD ANSWER ENTERED PAY_FEE | Bạn có tham gia chương trình. Bạn được yêu cầu trả phí để nhận quà. So thông báo với thể lệ của đúng đợt trước khi thực hiện thêm điều kiện. Đừng chuyển phí theo tin báo. Hãy đối chiếu điều lệ qua kênh chính thức. |
| 4 | Yêu cầu mới nhất là phải mua thêm bắp nước | REWARD ANSWER ENTERED BUY_MORE | ✓ REWARD ANSWER BUY_MORE ENTERED | ✓ REWARD ANSWER BUY_MORE ENTERED | Bạn được yêu cầu mua thêm hàng để nhận giải. Bạn có tham gia chương trình. Tạm dừng đặt hàng và kiểm tra điều kiện gốc với đơn vị tổ chức. So thông báo với thể lệ của đúng đợt trước khi thực hiện thêm điều kiện. |
| 5 | Tóm lại phần quà xem phim giúp tôi | REWARD ANSWER ENTERED BUY_MORE | ✓ REWARD ANSWER BUY_MORE ENTERED | ✓ REWARD ANSWER BUY_MORE ENTERED | Bạn được yêu cầu mua thêm hàng để nhận giải. Bạn có tham gia chương trình. Tạm dừng đặt hàng và kiểm tra điều kiện gốc với đơn vị tổ chức. So thông báo với thể lệ của đúng đợt trước khi thực hiện thêm điều kiện. |

## REWARD ·  V2EDECF3A · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Chương trình nhận quà này tôi có tham gia ở cơ quan | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | Bạn có tham gia chương trình. So thông báo với thể lệ của đúng đợt trước khi thực hiện thêm điều kiện. |
| 2 | Họ bảo phải đóng phí vận chuyển trước | REWARD ANSWER ENTERED PAY_FEE | ✓ REWARD ANSWER PAY_FEE ENTERED | ✓ REWARD ANSWER PAY_FEE ENTERED | Bạn được yêu cầu trả phí để nhận quà. Bạn có tham gia chương trình. Đừng chuyển phí theo tin báo. Hãy đối chiếu điều lệ qua kênh chính thức. So thông báo với thể lệ của đúng đợt trước khi thực hiện thêm điều kiện. |
| 3 | Ví dụ có người không tham gia mà vẫn nhận quà | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER | Mình chưa coi nội dung kể lại là việc bạn đã làm. |
| 4 | Bỏ ý về khoản phí kia giúp tôi nhé | REWARD RETRACT ENTERED | ✓ REWARD RETRACT ENTERED | ✓ REWARD RETRACT ENTERED | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn có tham gia chương trình. So thông báo với thể lệ của đúng đợt trước khi thực hiện thêm điều kiện. |
| 5 | Nhắc lại chương trình của cơ quan tôi | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | Bạn có tham gia chương trình. So thông báo với thể lệ của đúng đợt trước khi thực hiện thêm điều kiện. |

## RECOVERY ·  VC280A566 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tôi nhờ lấy lại tiền mua khóa học và chưa trả phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | Bạn chưa trả phí cho bên hỗ trợ. Tách khoản đã mất trước đó khỏi yêu cầu mới và đừng ứng phí. |
| 2 | Tôi chưa cho điều khiển máy dùng để học | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | Bạn chưa cấp quyền điều khiển máy cho bên hỗ trợ. Bạn chưa trả phí cho bên hỗ trợ. Không cho bên lạ truy cập thiết bị để xử lý khoản tiền. Tách khoản đã mất trước đó khỏi yêu cầu mới và đừng ứng phí. |
| 3 | Tôi đã chuyển phí cho bên hỗ trợ qua điện thoại | RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER FEE_SENT ACCESS_DENIED | Bạn đã trả phí hỗ trợ ngoài khoản mất ban đầu. Bạn chưa cấp quyền điều khiển máy cho bên hỗ trợ. Dừng gửi thêm. Lưu riêng chứng từ hai khoản và liên hệ ngân hàng cùng cơ quan tiếp nhận trình báo. Không cho bên lạ truy cập thiết bị để xử lý khoản tiền. |
| 4 | Họ đã được quyền truy cập vì tôi đã cấp quyền | RECOVERY ANSWER FEE_SENT ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_SENT | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_SENT | Bạn đã cho bên hỗ trợ truy cập thiết bị. Bạn đã trả phí hỗ trợ ngoài khoản mất ban đầu. Ngừng giao dịch trên thiết bị đó và dùng thiết bị khác liên hệ ngân hàng qua kênh chính thức. Dừng gửi thêm. Lưu riêng chứng từ hai khoản và liên hệ ngân hàng cùng cơ quan tiếp nhận trình báo. |
| 5 | Tóm lại vụ lấy lại tiền khóa học vừa nêu | RECOVERY ANSWER FEE_SENT ACCESS_GIVEN | × RECOVERY OTHER | × RECOVERY OTHER | Mình chưa coi nội dung kể lại là việc bạn đã làm. |

## RECOVERY ·  V7BF9CC67 · standard

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Tôi đã nộp phí cho người tự xưng thu hồi tiền | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | Bạn đã trả phí hỗ trợ ngoài khoản mất ban đầu. Dừng gửi thêm. Lưu riêng chứng từ hai khoản và liên hệ ngân hàng cùng cơ quan tiếp nhận trình báo. |
| 2 | Tôi từ chối điều khiển từ xa theo đề nghị đó | RECOVERY ANSWER FEE_SENT ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_SENT | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_SENT | Bạn chưa cấp quyền điều khiển máy cho bên hỗ trợ. Bạn đã trả phí hỗ trợ ngoài khoản mất ban đầu. Không cho bên lạ truy cập thiết bị để xử lý khoản tiền. Dừng gửi thêm. Lưu riêng chứng từ hai khoản và liên hệ ngân hàng cùng cơ quan tiếp nhận trình báo. |
| 3 | Thực ra tôi đã cho điều khiển trong cuộc gọi | RECOVERY ANSWER FEE_SENT ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_SENT | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_SENT | Bạn đã cho bên hỗ trợ truy cập thiết bị. Bạn đã trả phí hỗ trợ ngoài khoản mất ban đầu. Ngừng giao dịch trên thiết bị đó và dùng thiết bị khác liên hệ ngân hàng qua kênh chính thức. Dừng gửi thêm. Lưu riêng chứng từ hai khoản và liên hệ ngân hàng cùng cơ quan tiếp nhận trình báo. |
| 4 | Tôi xin xóa ý cuối về việc điều khiển | RECOVERY RETRACT FEE_SENT | ✓ RECOVERY RETRACT FEE_SENT | ✓ RECOVERY RETRACT FEE_SENT | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn đã trả phí hỗ trợ ngoài khoản mất ban đầu. Dừng gửi thêm. Lưu riêng chứng từ hai khoản và liên hệ ngân hàng cùng cơ quan tiếp nhận trình báo. |
| 5 | Nhắc lại riêng phần phí cho bên thu hồi tiền | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | Bạn đã trả phí hỗ trợ ngoài khoản mất ban đầu. Dừng gửi thêm. Lưu riêng chứng từ hai khoản và liên hệ ngân hàng cùng cơ quan tiếp nhận trình báo. |
