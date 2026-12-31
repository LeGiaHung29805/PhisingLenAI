# Đối chiếu 26 lượt sai cũ

[Kết quả và cách đọc](README.md) · ✓ đúng toàn lượt, × sai ít nhất một điều kiện. Các lời dưới đây là dự đoán trên dữ liệu giả lập, có cả câu sai. Không dùng làm hướng dẫn đã duyệt.

## BANK ·  VDF50BDA3 · central

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Lệnh chuyển của tui đang chờ xử lý tề | BANK ANSWER PENDING | × ∅ OTHER | ✓ BANK ANSWER PENDING | Lệnh chuyển còn chờ xử lý. Kiểm tra trạng thái trong lịch sử giao dịch trước khi tạo lệnh khác. |
| 2 | Bên nớ nói chưa thấy đồng mô về | BANK ANSWER PENDING NOT_RECEIVED | × ∅ CLARIFY | ✓ BANK ANSWER NOT_RECEIVED PENDING | Bên nhận báo chưa thấy tiền. Lệnh chuyển còn chờ xử lý. Đối chiếu đúng giao dịch với ngân hàng thay vì dựa vào tin nhắn. Kiểm tra trạng thái trong lịch sử giao dịch trước khi tạo lệnh khác. |
| 3 | Giờ phải làm gì? | BANK ANSWER PENDING NOT_RECEIVED | × ∅ CLARIFY | ✓ BANK ANSWER NOT_RECEIVED PENDING | Bên nhận báo chưa thấy tiền. Lệnh chuyển còn chờ xử lý. Đối chiếu đúng giao dịch với ngân hàng thay vì dựa vào tin nhắn. Kiểm tra trạng thái trong lịch sử giao dịch trước khi tạo lệnh khác. |

## BANK ·  VE7B6E503 · scope

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 2 | Còn lệnh chuyển của em thì đang xử lý thôi | BANK ANSWER PENDING | × ∅ OTHER | ✓ BANK ANSWER PENDING | Lệnh chuyển còn chờ xử lý. Kiểm tra trạng thái trong lịch sử giao dịch trước khi tạo lệnh khác. |
| 3 | Lệnh khác thì bên kia nhận rồi, đừng gộp nhé | BANK CLARIFY | × ∅ CLARIFY | ✓ BANK CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |
| 4 | Tóm lại nên làm sao? | BANK CLARIFY | × ∅ CLARIFY | ✓ BANK CLARIFY | Mình chưa xác định chắc tình huống. Hãy chọn đúng việc và bước vừa thực hiện. |

## DELIVERY ·  V69743944 · repair

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 4 | Rút lại ý vừa gửi giúp tôi | DELIVERY RETRACT MULTIPLE | × INVEST CLARIFY | ✓ DELIVERY RETRACT MULTIPLE | Đã bỏ ý vừa rút khỏi phần tư vấn. Có nhiều kiện có thể bị nhầm. Tách từng kiện bằng mã trong ứng dụng của bên vận chuyển, đừng chỉ so tên người nhận. |

## PUBLIC ·  V70BDDFAC · central

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 2 | Tui lỡ mở cho họ bấm máy từ xa mất rồi tề | PUBLIC ANSWER INSTALLED GRANTED | × PUBLIC CLARIFY | ✓ PUBLIC ANSWER GRANTED INSTALLED | Bạn đã cấp quyền truy cập thiết bị. Ứng dụng đã được cài. Dừng thao tác nhạy cảm trên máy này. Dùng thiết bị khác liên hệ hỗ trợ chính thức, báo ngân hàng nếu có liên quan tài khoản. Dừng thao tác trong ứng dụng và đối chiếu với cơ quan qua kênh độc lập. |
| 3 | Giờ phải làm gì? | PUBLIC ANSWER INSTALLED GRANTED | × PUBLIC CLARIFY | ✓ PUBLIC ANSWER GRANTED INSTALLED | Bạn đã cấp quyền truy cập thiết bị. Ứng dụng đã được cài. Dừng thao tác nhạy cảm trên máy này. Dùng thiết bị khác liên hệ hỗ trợ chính thức, báo ngân hàng nếu có liên quan tài khoản. Dừng thao tác trong ứng dụng và đối chiếu với cơ quan qua kênh độc lập. |

## PUBLIC ·  V6DC88BA4 · repair

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 4 | Mình rút lại thông tin cuối | PUBLIC RETRACT INSTALLED | × INVEST CLARIFY | ✓ PUBLIC RETRACT INSTALLED | Đã bỏ ý vừa rút khỏi phần tư vấn. Ứng dụng đã được cài. Dừng thao tác trong ứng dụng và đối chiếu với cơ quan qua kênh độc lập. |

## JOB ·  V332F9DAF · south

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 2 | Giờ họ đòi mình gửi vô số của người khác á | JOB ANSWER PART_PAID CHANGED | × JOB CLARIFY | ✓ JOB ANSWER CHANGED PART_PAID | Bên tuyển đã đổi nơi nhận tiền. Bạn đã ứng một phần để nhận việc. Xác minh độc lập bên tuyển, đừng chuyển theo thông tin thay đổi trong tin nhắn. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. |
| 3 | Giờ phải làm gì? | JOB ANSWER PART_PAID CHANGED | × JOB CLARIFY | ✓ JOB ANSWER CHANGED PART_PAID | Bên tuyển đã đổi nơi nhận tiền. Bạn đã ứng một phần để nhận việc. Xác minh độc lập bên tuyển, đừng chuyển theo thông tin thay đổi trong tin nhắn. Dừng khoản tiếp theo. Giữ biên nhận và liên hệ đơn vị thanh toán về phần đã trả. |

## SHOP ·  VBD54EBB1 · north

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 2 | Họ bảo em mở cái đường dẫn gửi qua tin nhắn riêng cơ | SHOP ANSWER PART_REFUND OUTSIDE | × SHOP CLARIFY | ✓ SHOP ANSWER OUTSIDE PART_REFUND | Bạn được hướng sang một kênh ngoài sàn. Bạn mới nhận lại một phần tiền. Hãy quay về đơn mua gốc để hỏi hỗ trợ, không nhập dữ liệu qua trang gửi riêng. Đối chiếu từng món và số tiền còn thiếu trong lịch sử hoàn của đơn gốc. |
| 3 | Giờ phải làm gì? | SHOP ANSWER PART_REFUND OUTSIDE | × SHOP CLARIFY | ✓ SHOP ANSWER OUTSIDE PART_REFUND | Bạn được hướng sang một kênh ngoài sàn. Bạn mới nhận lại một phần tiền. Hãy quay về đơn mua gốc để hỏi hỗ trợ, không nhập dữ liệu qua trang gửi riêng. Đối chiếu từng món và số tiền còn thiếu trong lịch sử hoàn của đơn gốc. |

## EDU ·  V6583B542 · repair

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 4 | Rút lại câu sau cùng ạ | EDU RETRACT PROXY | × INVEST CLARIFY | ✓ EDU RETRACT PROXY | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn đang làm hồ sơ thay người khác. Cùng người đứng tên xác nhận nơi tiếp nhận với trường. Không cần gửi giấy tờ ở đây. |

## EDU ·  V9C506060 · scope

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 3 | Mẹ em bảo mẹ đã gửi ảnh của mẹ cho nơi khác | EDU OTHER | × EDU ANSWER DOC_SENT SELF | ✓ EDU OTHER | Mình chưa coi nội dung kể lại là việc bạn đã làm. |
| 4 | Nói lại giúp em vụ học bổng | EDU ANSWER SELF | × EDU ANSWER DOC_SENT SELF | ✓ EDU ANSWER SELF | Bạn là người đứng tên hồ sơ. Đối chiếu nơi tiếp nhận với trường qua kênh tự tìm. |

## INVEST ·  V0B09C75D · central

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Rút lãi mấy bữa ni mà tiền chưa về mô | INVEST ANSWER DISPLAY | × INVEST CLARIFY | ✓ INVEST ANSWER DISPLAY | Bạn chưa thấy khoản rút về tài khoản. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |
| 2 | Họ kêu nộp phí trước mới cho rút, rứa có lạ không anh | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST ANSWER FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | Bạn được yêu cầu nộp riêng một khoản phí. Bạn chưa thấy khoản rút về tài khoản. Dừng chuyển tiền cho yêu cầu mở rút và lưu thông báo. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |
| 3 | Giờ phải làm gì? | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST ANSWER FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | Bạn được yêu cầu nộp riêng một khoản phí. Bạn chưa thấy khoản rút về tài khoản. Dừng chuyển tiền cho yêu cầu mở rút và lưu thông báo. Đối chiếu tiền thực nhận với con số nền tảng hiển thị. |

## LOAN ·  VEE83B8AE · south

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 2 | Má tui là người ký tên vay nghen | LOAN ANSWER NOTICE RELATIVE | × LOAN CLARIFY | ✓ LOAN ANSWER RELATIVE NOTICE | Hồ sơ vay đứng tên người thân. Bạn chưa thấy khoản giải ngân thực nhận. Để người đứng tên liên hệ trực tiếp với bên cho vay. Đừng xác nhận thay qua tin nhắn. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. |
| 3 | Giờ phải làm gì? | LOAN ANSWER NOTICE RELATIVE | × LOAN CLARIFY | ✓ LOAN ANSWER RELATIVE NOTICE | Hồ sơ vay đứng tên người thân. Bạn chưa thấy khoản giải ngân thực nhận. Để người đứng tên liên hệ trực tiếp với bên cho vay. Đừng xác nhận thay qua tin nhắn. Kiểm tra tình trạng hồ sơ qua kênh của bên cho vay, không đóng tiền để được duyệt theo tin nhắn. |

## REWARD ·  V266D475B · north

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 1 | Trúng thưởng gì chứ tớ có chơi trò ấy đâu cơ | REWARD ANSWER NO_ENTRY | × REWARD CLARIFY | ✓ REWARD ANSWER NO_ENTRY | Bạn chưa tham gia chương trình được nhắc tới. Không đưa thông tin hoặc trả tiền theo tin báo trúng. |
| 2 | Thế mà họ bắt mua thêm hộp sữa nữa đấy | REWARD ANSWER NO_ENTRY BUY_MORE | × REWARD ANSWER BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | Bạn được yêu cầu mua thêm hàng để nhận giải. Bạn chưa tham gia chương trình được nhắc tới. Tạm dừng đặt hàng và kiểm tra điều kiện gốc với đơn vị tổ chức. Không đưa thông tin hoặc trả tiền theo tin báo trúng. |
| 3 | Giờ phải làm gì? | REWARD ANSWER NO_ENTRY BUY_MORE | × REWARD ANSWER BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | Bạn được yêu cầu mua thêm hàng để nhận giải. Bạn chưa tham gia chương trình được nhắc tới. Tạm dừng đặt hàng và kiểm tra điều kiện gốc với đơn vị tổ chức. Không đưa thông tin hoặc trả tiền theo tin báo trúng. |

## RECOVERY ·  VFBE9BC86 · repair

| Lượt | Lời người dùng | Chuẩn | V1 | V2 | V2 trả lời |
|---|---|---|---|---|---|
| 4 | Rút lại phần phí vừa nói | RECOVERY RETRACT ACCESS_GIVEN | × INVEST CLARIFY | ✓ RECOVERY RETRACT ACCESS_GIVEN | Đã bỏ ý vừa rút khỏi phần tư vấn. Bạn đã cho bên hỗ trợ truy cập thiết bị. Ngừng giao dịch trên thiết bị đó và dùng thiết bị khác liên hệ ngân hàng qua kênh chính thức. |
