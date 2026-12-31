# 40 thẻ hướng dẫn ứng viên

[Kho và quy trình duyệt](../spec.md) · [Tra câu](../../04-questions/spec.md) · [Luật](../../03-rules/spec.md)

**MIRA-CARDS-1 · DRAFT_ONLY · 0 thẻ được duyệt phát hành.** Xem [kết quả thẩm định mới theo mệnh đề](review.md) trước khi biên tập. Mỗi hàng là một giả thuyết nội dung cần kiểm chứng. Không nạp vào kho đang chạy. Cột nguồn chỉ đề xuất nơi bắt đầu rà, chưa chứng minh mệnh đề. Cần tìm thêm nguồn chuyên ngành cho hành động sau sự cố.

Điều kiện tối thiểu là đáp án đã xác nhận của đúng người, việc và thời điểm. Với Q49 xét tư cách thành viên trong tập. Cột đối chứng thay đáp án cùng câu, phải loại thẻ. Cột loại trừ bổ sung chặn cả khi điều kiện dương vẫn còn. Không dùng lời khuyên phòng ngừa như thể sự cố chưa xảy ra. Khi đã xảy ra, ưu tiên luật bảo vệ và thẻ hậu quả. Không có thẻ phù hợp vẫn nhận được hướng dẫn từ luật.

| Thẻ | Nhóm | Cần | Đối chứng | Loại trừ | Lời gợi ý để biên tập | Đầu mối |
|---|---|---|---|---|---|---|
| K01 | BANK | Q19.UNSOLICITED | Q19.SELF | Lệnh do chính bạn tạo | Không duyệt lệnh bạn không tạo. Tự mở ứng dụng ngân hàng để kiểm tra hoạt động. | S2 |
| K02 | BANK | Q20.APPROVED | Q20.PENDING | Mới nhận lời mời | Kiểm tra danh sách thiết bị liên kết. Nếu có thiết bị lạ, liên hệ ngân hàng qua kênh đã biết. | S2 |
| K03 | DELIVERY | Q21.DIFFERENT | Q21.MATCH | Mã bưu gửi trùng | Tra đơn trong lịch sử mua hàng trước khi sửa địa chỉ nhận. | S3 |
| K04 | DELIVERY | Q22.MESSAGE_ONLY | Q22.IN_APP | Phí có trong đơn | Đối chiếu phí giao lại với đơn vị vận chuyển bằng thông tin trên đơn gốc. | S3 |
| K05 | PUBLIC | Q23.NONE | Q23.OPENED | Có hồ sơ đã nộp | Tự vào cổng dịch vụ công để xem có hồ sơ đứng tên bạn hay không. | S1 |
| K06 | PUBLIC | Q24.FILE | Q24.STORE | Đã cài hoặc tự tìm trong kho | Nếu chưa cài, đừng mở tệp gửi riêng. Tìm hướng dẫn cài đặt của cơ quan cung cấp dịch vụ. | S1 |
| K07 | JOB | Q25.REQUIRED | Q25.NO_FEE | Ứng tuyển miễn phí | Kiểm tra điều kiện ứng tiền với bộ phận tuyển dụng qua địa chỉ do bạn tự tìm. | S1 |
| K08 | JOB | Q26.LOCKED | Q26.WAIT | Chỉ đang chờ ngày trả | Không nạp thêm để nhận lương. Giữ lại thỏa thuận trả công và liên hệ đơn vị tuyển dụng độc lập. | S1 |
| K09 | SHOP | Q27.OUTSIDE | Q27.ORDER_PAGE | Xử lý trong đơn | Quay về mục đơn hàng trong ứng dụng mua bán để kiểm tra yêu cầu. | S1 |
| K10 | SHOP | Q28.SELLER | Q28.BUYER | Người mua đợi hoàn | Kiểm tra khoản thực nhận trong phần doanh thu của người bán trước khi giao hàng. | S1 |
| K11 | SOCIAL | Q29.REQUIRED | Q29.NO_LOGIN | Đã bình chọn không cần đăng nhập | Trước khi đăng nhập tài khoản khác để bình chọn, kiểm tra thể lệ trên kênh của ban tổ chức. | S4 |
| K12 | SOCIAL | Q30.DENIED | Q30.UNREACHED | Chưa liên hệ được | Dừng làm theo lời nhờ. Báo cho người quen qua kênh bạn vừa dùng để đối chiếu. | S4 |
| K13 | EDU | Q31.DENIED | Q31.PENDING | Trường chưa trả lời | Dừng nộp hồ sơ qua trang này. Hỏi trường cách báo cáo lời mời mạo danh. | S5 |
| K14 | EDU | Q32.SENT | Q32.LOCAL | Ảnh còn ở máy | Liên hệ trường qua đầu mối chính thức để xác minh nơi nhận và đề nghị xử lý bản giấy tờ đã gửi. | S5 |
| K15 | TRAVEL | Q33.ABSENT | Q33.WAIT | Cơ sở chưa trả lời | Tạm dừng thanh toán. Đối chiếu biên nhận với nơi đặt phòng qua kênh đặt ban đầu. | S6 |
| K16 | TRAVEL | Q34.REPEAT | Q34.RECEIPT | Chỉ xác nhận cọc lần đầu | Kiểm tra giao dịch cọc đầu với ngân hàng và cơ sở lưu trú trước khi trả lần nữa. | S6 |
| K17 | INVEST | Q35.DISPLAY | Q35.UNCHECKED | Chưa kiểm tra hoặc đã ghi có | Thông báo trên trang chưa thay cho chứng từ ghi có. Đối chiếu lịch sử tài khoản nhận. | S1 |
| K18 | INVEST | Q36.TRANSFER | Q36.DEDUCT | Chỉ công bố phí hoặc khấu trừ | Tạm dừng khoản chuyển riêng để mở rút. Đối chiếu điều kiện rút với hợp đồng ban đầu. | S1 |
| K19 | LOAN | Q37.NOT_MINE | Q37.MY_REQUEST | Chính bạn đăng ký | Liên hệ đơn vị cho vay qua kênh độc lập để kiểm tra hồ sơ ngoài ý muốn. | S1 |
| K20 | LOAN | Q38.NOTICE | Q38.RECEIVED | Đã thấy tiền vào | Đối chiếu thông báo giải ngân với tài khoản nhận trước khi xử lý yêu cầu hoàn tiền. | S1 |
| K21 | REWARD | Q39.NO_ENTRY | Q39.ENTERED | Có tham gia chương trình | Tìm thể lệ và đơn vị tổ chức trước khi cung cấp thông tin nhận thưởng. | S1 |
| K22 | REWARD | Q40.PAY_FIRST | Q40.FREE | Không đòi phí | Dừng khoản phí nhận quà. Tra điều kiện nhận thưởng tại kênh của đơn vị tổ chức. | S1 |
| K23 | RECOVERY | Q41.INBOUND | Q41.SELF | Tự liên hệ trước | Xác minh tư cách bên chủ động đề nghị lấy lại tiền trước khi giao tài liệu. | S1 |
| K24 | RECOVERY | Q42.ASKED | Q42.NOT_ASKED | Không yêu cầu ứng trước | Không chuyển thêm phí thu hồi theo lời hứa. Liên hệ trực tiếp ngân hàng đã xử lý giao dịch gốc. | S1 |
| K25 | JOB | Q43.PART_PAID | Q43.UNPAID | Chưa nộp hoặc đã nộp đủ | Giữ chứng từ phần cọc đã chuyển. Đối chiếu điều khoản trước khi trả phần còn lại. | S1 |
| K26 | JOB | Q43.FULL | Q43.PART_PAID | Chỉ trả một phần | Giữ chứng từ nộp đủ và yêu cầu biên nhận qua đầu mối tuyển dụng đã xác minh. | S1 |
| K27 | JOB | Q44.CHANGED | Q44.SAME | Chưa có người nhận ban đầu | Xác minh lại việc đổi người nhận cọc qua đầu mối đã biết từ trước. | S1 |
| K28 | RECOVERY | Q45.FEE_SENT | Q45.FEE_UNPAID | Chỉ mất tiền trong vụ đầu | Lưu riêng chứng từ phí thu hồi. Hỏi ngân hàng về khả năng hỗ trợ giao dịch này. | S1 |
| K29 | RECOVERY | Q46.VIEW | Q46.ACCESS_GIVEN | Đã cho điều khiển | Dừng chia sẻ màn hình. Kiểm tra xem thông tin nhạy cảm nào đã hiển thị. | S1 |
| K30 | RECOVERY | Q46.ACCESS_GIVEN | Q46.VIEW | Chỉ cho xem màn hình | Ngắt phiên điều khiển. Dùng thiết bị tin cậy để liên hệ nơi quản lý tài khoản. | S1 |
| K31 | BASE | Q03.READ | Q03.SELF | Chỉ tự nhập hoặc đã tiết lộ | Không đọc mã cho người gọi. Tự tìm nơi liên hệ của dịch vụ để kiểm tra yêu cầu. | S2 |
| K32 | BASE | Q03.SEND | Q03.NONE | Không yêu cầu hoặc đã gửi | Không gửi ảnh có mã. Kiểm tra yêu cầu trong ứng dụng chính thức bạn tự mở. | S2 |
| K33 | BASE | Q03.PAGE | Q03.SELF | Đã nhập hoặc tự mở ứng dụng | Tạm dừng nhập thông tin tại trang họ gửi. Tự tìm đường đăng nhập của dịch vụ. | S2 |
| K34 | BASE | Q14.DONE | Q14.NOT_DONE | Mới bị hỏi | Dùng kênh chính thức để bảo vệ tài khoản ngay. Kiểm tra các phiên đăng nhập và giao dịch lạ. | S2 |
| K35 | BASE | Q47.PAGE | Q47.NONE | Chưa nhập hoặc tự mở ứng dụng | Từ thiết bị tin cậy, mở dịch vụ chính thức để đổi mật khẩu nếu đã nhập mật khẩu và báo sự cố. | S2 |
| K36 | BASE | Q15.DONE | Q15.DOWNLOADED | Chỉ tải tệp | Xem lại quyền của ứng dụng vừa cài và nhờ kênh hỗ trợ chính thức kiểm tra nếu có quyền lạ. | S1 |
| K37 | BASE | Q12.PARTIAL | Q12.AGREE | Tất cả chi tiết đã khớp | Đối chiếu riêng phần còn thiếu, nhất là bên nhận và điều kiện thanh toán. | S1 |
| K38 | BASE | Q18.CHANGED | Q18.NO_PRIOR | Chưa từng thỏa thuận | Gọi lại qua số đã biết để xác minh người nhận mới trước khi chuyển. | S1 |
| K39 | BASE | Q13.PARTIAL | Q13.NOT_DONE | Chưa trả hoặc trả đủ | Đối chiếu phần đã trả và số còn lại với chứng từ gốc trước khi thanh toán tiếp. | S1 |
| K40 | BASE | Q49.SHARE | Q49.NONE | Đã chia sẻ hoặc cho điều khiển | Không chia sẻ màn hình để nhận hoàn tiền từ người lạ. Tự xác minh qua nơi cung cấp dịch vụ. | S1 |

## Đầu mối ban đầu trước vòng thẩm định

[Quyết định mới](../01-sources/review.md) thay thế cột đầu mối về phạm vi dùng. K40 đã thu hẹp vì chỉ đóng ứng dụng riêng tư chưa đủ bảo vệ người nhận lời mời chia sẻ màn hình.

Kế thừa mã từ sổ nguồn của [003](../../research.md). S1 là cẩm nang 24 hình thức lừa đảo trực tuyến, S2 là nguyên tắc an toàn giao dịch của Vietcombank, S3 là cảnh báo giao hàng của Công an Thanh Hóa, S4 và S6 là cảnh báo bình chọn và đặt phòng của Đà Nẵng, S5 là cảnh báo học bổng của Khoa CNTT NEU. Tất cả là REFERENCE_ONLY. Ví dụ S3 nói về cập nhật địa chỉ, chưa đủ làm căn cứ cho phí giao lại K04. Không coi S1 là nguồn cho mọi nghiệp vụ.

**Ví dụ duyệt K18** · Người soạn phải ghi riêng mệnh đề “đề nghị chuyển phí để mở rút” và hướng dẫn “đối chiếu hợp đồng”. Nếu tài liệu chỉ nói có phí, chưa đủ chấp thuận cả hai. Lưu yêu cầu bổ sung nguồn và giữ bản nháp. K18 không được trả về khi Q36.DEDUCT hoặc INFO dù cùng xuất hiện từ “phí”.
