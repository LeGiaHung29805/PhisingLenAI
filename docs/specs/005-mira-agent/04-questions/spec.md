# 04 · Ngân hàng câu hỏi của Mira

[Thuật toán chọn và chống trùng](selector.md) · Điểm nối là [dịch vụ xác minh](../../../../src/phisinglenai/verification/service.py). Chạy A06–A12 trên cả hai đường nhập.

[Đặc tả](../spec.md) · [Bản dữ liệu](../questions.json) · [Điều kiện dùng thẻ](../05-knowledge/02-claims/cards.md)

MIRA-QB-1 là bản thiết kế độc lập. 18 câu nền Q01–18, 24 câu chuyên đề Q19–42, bốn câu đi sâu Q43–46 và ba câu dùng chung Q47–49. 194 lựa chọn gồm 49 “Tôi chưa rõ”. Mỗi câu có từ ba đến sáu lựa chọn. Số câu trong kho không phải số câu phải trả lời.

## Cách chọn một câu

1. Dừng trước nếu [luật khẩn](../03-rules/spec.md) đã đủ điều kiện hoặc [phiên](../01-flow/spec.md) hết lượt. Chỉ xét sự việc hiện hành. Gắn lựa chọn với mã việc do phiên cấp. Chọn đúng việc khi nhập là thao tác xác nhận phạm vi, không phát câu hỏi ngoài ngân sách. Tín hiệu trong trang được dùng để chọn chủ đề, không tự trả lời thay người dùng. Nếu hai chủ đề cùng hợp lý, chỉ dùng câu chung đến khi người dùng xác định được việc đang xét.
2. Lọc theo điều kiện từng câu bên dưới. Phải có ít nhất hai đáp án thực làm khác hành động, cách đối chiếu hoặc thẻ có thể dùng. Không hỏi chỉ để tăng điểm hay thu thập thêm thông tin. Bỏ câu đã phát, trường đã rõ hoặc đã từ chối, kể cả câu tương đương.
3. Ưu tiên phân biệt hậu quả đã xảy ra (Q14, Q47, Q46, Q15, Q43, Q45, Q13), tiếp đến phát hiện yêu cầu phải dừng, tiếp đến xác định nơi kiểm tra và kết quả. Cùng mức thì chọn câu đúng nhóm trước câu chung, nhiều hướng xử lý phân biệt hơn trước, cuối cùng mã nhỏ hơn. Nếu chưa rõ thao tác và lời nhắn gồm nhiều việc, Q49 là bước phân loại trước khi xét câu chi tiết.
4. Q05 đã rõ kênh thì bỏ Q11. Q12 chỉ sau OFFICIAL, KNOWN hoặc INDEPENDENT của đúng yêu cầu. Q43 hoặc Q45 thay Q13, Q44 thay Q18 trong cùng khoản. Q24 không hỏi lại cách lấy tệp đã rõ ở Q06. Không đồng nhất việc đã nói với ai, được yêu cầu gì và đã làm gì.
5. Sau mỗi xác nhận, tính lại từ dữ kiện còn hiệu lực. Sửa căn cứ làm mất điều kiện thì ẩn kết luận liên quan, không xóa dữ kiện độc lập. Ví dụ đã trả phí là tự khai riêng, giữ lại cả khi người dùng sửa thông tin ai đã liên hệ trước.

## Tương tác và ý nghĩa đáp án

- Chọn một, riêng Q49 chọn từ một đến bốn. Chọn NONE hoặc UNKNOWN thay cả tập sau khi xem trước. Chọn lại một thao tác loại ý độc quyền. Không chấp nhận tập rỗng, trùng mã, mã của câu khác hoặc tổ hợp mâu thuẫn.
- “Tôi chưa rõ” lưu trạng thái chưa biết. “Không có lựa chọn phù hợp” mở ô diễn đạt tùy ý và có thể ghi khoảng trống sau đồng ý. “Bỏ qua” đóng câu không ghi dữ kiện. “Dừng hỏi” chốt toàn phiên. Ba thao tác sau nằm ngoài 194 lựa chọn. Không biến bất kỳ thao tác nào thành NO.
- Giữ nguyên mã chi tiết. Cột cuối chỉ là phép chiếu nghiên cứu. Ví dụ Q03.PAGE chưa chứng minh đã đưa mã cho người khác. Q47.PAGE là đã nhập. Mã NONE của Q49 chỉ phủ định bốn ý được liệt kê.
- Nếu có nhiều yêu cầu trong cùng tin mà không có lựa chọn bao quát, dùng ô nhập để tách từng việc. Không buộc chọn đáp án gần nhất. Không cần gõ số tài khoản, mã giao dịch, mật khẩu hoặc OTP.

## Ví dụ hội thoại

**Việc làm** · Với ba lượt và chưa có bằng chứng khẩn, Q25 REQUIRED làm rõ điều kiện cọc. Hỏi Q43 trước Q44. PART_PAID rồi CHANGED dẫn đến L03. Sửa thành UNPAID thì gỡ hướng dẫn về khoản đã chuyển. Vẫn giữ thông tin đổi người nhận.

**Đầu tư** · “Họ cho xem phí, tôi chưa rút” có thể xác nhận Q36.INFO. Không gợi ý đã bị đòi tiền. “Họ bắt chuyển thêm để mở rút” là TRANSFER, dừng theo L07, không hỏi tiếp Q35.

**Bảo mật** · Q03.READ thì dừng hỏi và khuyên không đọc mã. Nếu sau đó người dùng tự bổ sung “Tôi lỡ đọc rồi”, cho xác nhận Q14.DONE và thay ưu tiên bằng L01.

## Tra theo nhóm

| Nhóm | Câu |
|---|---|
| BASE · Dùng chung | [Q01](#q01) · [Q02](#q02) · [Q03](#q03) · [Q04](#q04) · [Q05](#q05) · [Q06](#q06) · [Q07](#q07) · [Q08](#q08) · [Q09](#q09) · [Q10](#q10) · [Q11](#q11) · [Q12](#q12) · [Q13](#q13) · [Q14](#q14) · [Q15](#q15) · [Q16](#q16) · [Q17](#q17) · [Q18](#q18) · [Q47](#q47) · [Q48](#q48) · [Q49](#q49) |
| BANK · Ngân hàng và ví điện tử | [Q19](#q19) · [Q20](#q20) |
| DELIVERY · Giao hàng và bưu kiện | [Q21](#q21) · [Q22](#q22) |
| PUBLIC · Dịch vụ công, thuế và định danh | [Q23](#q23) · [Q24](#q24) |
| JOB · Tuyển dụng và cộng tác viên | [Q25](#q25) · [Q26](#q26) · [Q43](#q43) · [Q44](#q44) |
| SHOP · Mua bán và hoàn tiền trên sàn | [Q27](#q27) · [Q28](#q28) |
| SOCIAL · Mạng xã hội và bình chọn | [Q29](#q29) · [Q30](#q30) |
| EDU · Học bổng và đào tạo | [Q31](#q31) · [Q32](#q32) |
| TRAVEL · Đặt phòng và du lịch | [Q33](#q33) · [Q34](#q34) |
| INVEST · Đầu tư và rút tiền | [Q35](#q35) · [Q36](#q36) |
| LOAN · Vay trực tuyến và giải ngân | [Q37](#q37) · [Q38](#q38) |
| REWARD · Quà tặng và trúng thưởng | [Q39](#q39) · [Q40](#q40) |
| RECOVERY · Dịch vụ hỗ trợ lấy lại tiền | [Q41](#q41) · [Q42](#q42) · [Q45](#q45) · [Q46](#q46) |

## Q01

**Người gửi nhắn riêng thế nào về thời hạn?**

BASE · `CTX_R01` · Có liên hệ riêng và thời hạn cần làm rõ. Phân biệt lời giục với thời hạn đã công bố.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| THREAT | Đe dọa hậu quả nếu không làm ngay | YES |
| RUSH | Giục làm ngay, không đe dọa | YES |
| REMIND | Chỉ nhắc thời hạn đã có | NO |
| NONE | Không hối thúc | NO |
| UNKNOWN | Tôi chưa rõ | UNKNOWN |

## Q02

**Trước khi nhận đường dẫn, bạn biết người gửi đến đâu?**

BASE · `CTX_R02` · Đường dẫn do người gửi chuyển tới. Tách mức quen biết khỏi danh tính người đang dùng tài khoản.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| NEW | Lần đầu liên hệ, trước đó không quen | YES |
| KNOWN | Đã biết người này từ trước | NO |
| UNSURE | Quen tên tài khoản nhưng chưa rõ ai đang dùng | UNKNOWN |
| UNKNOWN | Tôi chưa rõ | UNKNOWN |

## Q03

**Trong tin riêng, họ yêu cầu bạn dùng mật khẩu hoặc mã xác nhận thế nào?**

BASE · `CTX_R03` · Có liên hệ riêng và dấu hiệu cần xác thực. Để phân biệt yêu cầu tiết lộ với tự nhập. Đừng gõ mã vào đây. Nếu vừa đọc vừa gửi, chọn đọc.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| READ | Đọc cho họ, kể cả khi họ cũng bảo gửi | YES |
| SEND | Chỉ gửi qua tin nhắn hoặc ảnh | YES |
| PAGE | Chỉ nhập trên trang họ gửi | UNKNOWN |
| SELF | Chỉ tự nhập trong ứng dụng chính thức, không chia sẻ | NO |
| NONE | Không có yêu cầu dùng mã hoặc mật khẩu | NO |
| UNKNOWN | Tôi chưa rõ | UNKNOWN |

## Q04

**Người gửi tự giới thiệu là ai trong tin riêng?**

BASE · `CTX_R04` · Có người gửi tự xưng hoặc nhắc tên tổ chức. Chỉ ghi nhận lời tự xưng. Danh tính vẫn cần kiểm tra.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| BANK | Đại diện ngân hàng hoặc ví | YES |
| OFFICE | Đại diện cơ quan nhà nước | YES |
| ORG | Đại diện tổ chức khác | YES |
| PERSONAL | Cá nhân, không xưng đại diện | NO |
| UNKNOWN | Tôi chưa rõ | UNKNOWN |

## Q05

**Bạn đã kiểm tra đúng yêu cầu này qua kênh nào?**

BASE · `CTX_R05` · Cần đối chiếu độc lập, chưa biết đã kiểm chưa. Để biết có kênh đối chiếu độc lập hay chưa.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| OFFICIAL | Đã đối chiếu qua kênh chính thức tự tìm | YES |
| KNOWN | Đã gọi lại số quen biết từ trước để đối chiếu | YES |
| SAME | Chỉ hỏi lại trong cuộc trò chuyện cũ | NO |
| WAIT | Đã liên hệ, chưa được trả lời | NO |
| NONE | Chưa kiểm tra | NO |
| UNKNOWN | Tôi chưa rõ | UNKNOWN |

## Q06

**Họ nhắn riêng hướng dẫn cài ứng dụng bằng cách nào?**

BASE · `CTX_R06` · Có tin riêng về cài ứng dụng. Để phân biệt đường dẫn khác với thao tác trên trang này.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| OTHER | Đưa đường dẫn khác và bảo cài | YES |
| HERE | Chỉ bảo cài từ chính trang đang xét | NO |
| STORE | Chỉ bảo tự tìm trong kho ứng dụng | NO |
| NONE | Không yêu cầu cài | NO |
| UNKNOWN | Tôi chưa rõ | UNKNOWN |

## Q07

**Ngoài thông tin trên trang, họ nhắn riêng hứa thêm điều gì?**

BASE · `CTX_R07` · Có lời nhắn riêng về quyền lợi. Chỉ tính lợi ích hứa thêm ngoài nội dung đã thấy.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| CASH | Hứa thêm tiền | YES |
| GIFT | Hứa thêm quà hoặc quyền lợi khác | YES |
| SAME | Chỉ nhắc lại thông tin trên trang | NO |
| NONE | Không hứa gì thêm | NO |
| UNKNOWN | Tôi chưa rõ | UNKNOWN |

## Q08

**Bạn thấy đường dẫn này lần đầu ở đâu?**

BASE · `ORIGIN` · Chưa rõ nguồn lần đầu thấy liên kết. Để chọn nơi đối chiếu phù hợp.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| MESSAGE | Tin nhắn | — |
| EMAIL | Email | — |
| AD | Quảng cáo | — |
| SEARCH | Tự tìm | — |
| QR | Quét mã | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q09

**Người gửi liên hệ với bạn với tư cách nào?**

BASE · `RELATION` · Có người liên hệ, chưa rõ vai trò. Chỉ cần chọn nhóm, không cần nêu tên.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| PERSONAL | Người quen | — |
| SERVICE | Đơn vị dịch vụ | — |
| EMPLOYER | Bên tuyển dụng | — |
| OTHER | Trường hợp khác | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q10

**Trước khi nhận liên kết, bạn có dự kiến khoản phí này không?**

BASE · `EXPECTATION` · Có khoản phí cụ thể. Để đối chiếu với yêu cầu bạn đã biết.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| EXPECTED | Có dự kiến | — |
| UNEXPECTED | Không dự kiến | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q11

**Bạn đã đối chiếu bằng cách nào?**

BASE · `CHECK_PATH` · Đã nói có kiểm tra, chưa rõ kênh. Hỏi lại chính người gửi có thể chưa đủ để đối chiếu.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| SAME | Hỏi lại người gửi | — |
| INDEPENDENT | Kênh tự tìm | — |
| NONE | Chưa kiểm tra | — |
| UNREACHABLE | Không liên hệ được | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q12

**Kênh độc lập xác nhận những phần nào của yêu cầu?**

BASE · `CHECK_RESULT` · Đã đối chiếu độc lập, chưa rõ kết quả. Để xử lý trường hợp có thông tin trái nhau.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| AGREE | Trùng khớp | — |
| DENY | Phủ nhận | — |
| PARTIAL | Chỉ xác nhận một phần | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q13

**Bạn đã thực hiện khoản thanh toán này chưa?**

BASE · `PAID` · Đã xác định khoản phải trả. Không cần nhập số tiền hoặc thông tin tài khoản.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| DONE | Đã thanh toán | — |
| PARTIAL | Đã trả một phần | — |
| NOT_DONE | Chưa thanh toán | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q14

**Bạn đã gửi mã xác nhận hoặc mật khẩu cho người liên hệ chưa?**

BASE · `SHARED` · Đã nhắc tới việc chia sẻ bí mật. Chỉ chọn trạng thái, tuyệt đối không điền giá trị.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| DONE | Đã chia sẻ | — |
| NOT_DONE | Chưa chia sẻ | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q15

**Bạn đã tải hay cài ứng dụng được giới thiệu đến bước nào?**

BASE · `INSTALLED` · Có yêu cầu tải ứng dụng. Để hướng dẫn đúng bước hiện tại.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| DONE | Đã cài | — |
| DOWNLOADED | Chỉ tải | — |
| NOT_DONE | Chưa tải | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q16

**Bạn đã làm gì trên trang này?**

BASE · `VISIT` · Cần phân biệt xem với gửi dữ liệu. Để phân biệt mở trang với gửi thông tin.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| NOT_OPENED | Chưa mở | — |
| VIEWED | Chỉ xem | — |
| SUBMITTED | Đã gửi biểu mẫu | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q17

**Bạn có đang chờ đơn giao hàng liên quan không?**

BASE · `ORDER` · Nhắc đến giao hàng, chưa rõ có đơn. Để chọn cách đối chiếu đơn, không cần mã đơn.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| PENDING | Có đơn đang chờ | — |
| NONE | Không có đơn | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q18

**Nơi nhận tiền có khác thỏa thuận trước đây không?**

BASE · `CHANGE` · Đã có thỏa thuận nhận tiền. Chỉ chọn tình trạng, không nhập số tài khoản.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| CHANGED | Đã thay đổi | — |
| SAME | Không đổi | — |
| NO_PRIOR | Chưa từng thỏa thuận | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q19

**Bạn có tự tạo lệnh giao dịch này không?**

BANK · `TX_START` · Có yêu cầu xác nhận giao dịch. Để phân biệt thao tác của bạn với yêu cầu đến bất ngờ.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| SELF | Tôi tự tạo giao dịch | — |
| UNSOLICITED | Tôi không tạo | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q20

**Bạn đã đồng ý ghép thiết bị này chưa?**

BANK · `DEVICE_LINK` · Có yêu cầu ghép thiết bị. Để chọn bước trước hoặc sau khi cấp quyền.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| APPROVED | Đã xác nhận | — |
| PENDING | Chưa duyệt | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q21

**Bưu gửi này có khớp với đơn bạn đang chờ không?**

DELIVERY · `PARCEL_MATCH` · Có mã đơn để so với kiện đang chờ. Có đơn đang chờ chưa đủ để xác nhận một tin nhắn khác.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| MATCH | Khớp đơn | — |
| DIFFERENT | Khác đơn | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q22

**Bạn đã đối chiếu khoản phí giao lại trong đơn đến đâu?**

DELIVERY · `PARCEL_FEE` · Có phí giao lại. Để kiểm tra nguồn thông báo phí.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| IN_APP | Có trong đơn | — |
| MESSAGE_ONLY | Chỉ ở tin nhắn | — |
| UNSEEN | Chưa xem chi tiết đơn | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q23

**Bạn đã tự nộp hồ sơ được nhắc tới chưa?**

PUBLIC · `PUBLIC_FILE` · Nhận thông báo xử lý hồ sơ. Để chọn cách kiểm tra hồ sơ.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| OPENED | Đã nộp | — |
| NONE | Không nộp | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q24

**Họ đề nghị bạn lấy ứng dụng từ nguồn nào?**

PUBLIC · `PUBLIC_APP` · Có đề nghị lấy ứng dụng. Nguồn tải giúp chọn bước bảo vệ phù hợp.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| FILE | Tệp gửi riêng | — |
| STORE | Kho ứng dụng | — |
| WEB | Trang tải trực tiếp | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q25

**Bên tuyển dụng có yêu cầu ứng tiền để nhận việc không?**

JOB · `JOB_FEE` · Đang nhận việc có điều kiện tài chính. Để phân biệt hồ sơ ứng tuyển với yêu cầu ứng tiền.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| REQUIRED | Có yêu cầu | — |
| NO_FEE | Không yêu cầu | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q26

**Tình trạng nhận tiền công và điều kiện nạp thêm hiện thế nào?**

JOB · `JOB_PAYOUT` · Đến bước nhận tiền công. Để xác định bước cần dừng.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| LOCKED | Phải nạp thêm | — |
| RECEIVED | Đã nhận, không nạp thêm | — |
| WAIT | Chưa nhận, chưa bị yêu cầu nạp | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q27

**Họ hướng dẫn bạn xử lý đơn qua kênh nào?**

SHOP · `SHOP_PATH` · Có đơn mua bán. Để chọn đúng kênh kiểm tra thao tác mua bán.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| ORDER_PAGE | Từ đơn trên sàn | — |
| OUTSIDE | Trang gửi riêng | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q28

**Bạn đang giao dịch với vai trò nào trong đơn này?**

SHOP · `SHOP_ROLE` · Nhận tiền hoặc hoàn đơn. Hai bên có nơi kiểm tra khác nhau.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| SELLER | Người bán | — |
| BUYER | Người mua chờ hoàn tiền | — |
| BUYING | Người mua đang nhận hàng | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q29

**Khi xem hoặc bình chọn, bạn có gặp yêu cầu đăng nhập tài khoản khác không?**

SOCIAL · `VOTE_AUTH` · Có trang bình chọn. Phân biệt trang xem kết quả với yêu cầu truy cập tài khoản.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| REQUIRED | Có yêu cầu | — |
| VIEW_ONLY | Chỉ xem | — |
| NO_LOGIN | Đã bình chọn mà không đăng nhập | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q30

**Bạn đã đối chiếu lời nhờ bình chọn qua kênh khác đến bước nào?**

SOCIAL · `CONTACT_CHECK` · Có lời nhờ bình chọn. Để tách tài khoản nhắn tin khỏi người thật.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| DENIED | Đã phủ nhận | — |
| UNREACHED | Chưa liên hệ được | — |
| AGREE | Đã xác nhận có nhờ | — |
| NOT_TRIED | Chưa thử liên hệ | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q31

**Việc kiểm tra với trường về chương trình này đang ở bước nào?**

EDU · `SCHOOL_CHECK` · Có chương trình của trường. Để tránh yêu cầu kiểm tra lại bước đã hoàn tất.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| DENIED | Trường phủ nhận | — |
| PENDING | Đang chờ phản hồi | — |
| CONFIRMED | Trường xác nhận có chương trình | — |
| NOT_ASKED | Chưa hỏi trường | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q32

**Bạn đã gửi ảnh giấy tờ cho bên nhận hồ sơ hay mới chuẩn bị?**

EDU · `DOC_STAGE` · Có yêu cầu gửi giấy tờ. Để chọn hướng dẫn trước hoặc sau khi chia sẻ.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| SENT | Đã gửi ảnh | — |
| LOCAL | Mới chuẩn bị | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q33

**Cơ sở lưu trú trả lời thế nào về mã đặt phòng?**

TRAVEL · `BOOKING_CHECK` · Có mã đặt chỗ cần đối chiếu. Để phân biệt đặt chỗ đã được xác nhận với thông báo rời.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| FOUND | Có đặt phòng | — |
| ABSENT | Không tìm thấy | — |
| WAIT | Đã hỏi, đang chờ | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q34

**Sau khoản cọc đầu, họ có yêu cầu chuyển lại không?**

TRAVEL · `DEPOSIT_AGAIN` · Đã trả cọc phòng một lần. Để tránh nhầm một biên nhận với yêu cầu chuyển tiếp.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| REPEAT | Yêu cầu chuyển lại | — |
| RECEIPT | Chỉ xác nhận | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q35

**Việc kiểm tra khoản rút ở tài khoản nhận tiền đang đến bước nào?**

INVEST · `WITHDRAW_STATUS` · Có thông báo rút tiền. Để tránh coi số trên màn hình là tiền đã nhận.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| DISPLAY | Chỉ hiện trên trang | — |
| CREDITED | Đã nhận khoản rút | — |
| UNCHECKED | Chưa kiểm tra tài khoản | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q36

**Phí rút tiền được thông báo hoặc thu theo cách nào?**

INVEST · `UNLOCK_FEE` · Có nhắc phí rút. Để phân biệt yêu cầu trả tiền với thông tin biểu phí.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| TRANSFER | Bắt chuyển thêm | — |
| INFO | Chỉ xem biểu phí | — |
| DEDUCT | Khấu trừ khi rút, không chuyển riêng | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q37

**Bạn có tự đăng ký khoản vay này không?**

LOAN · `LOAN_REQUEST` · Nhận thông báo khoản vay. Để chọn cách xử lý thông báo khoản vay.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| MY_REQUEST | Tự đăng ký | — |
| NOT_MINE | Không đăng ký | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q38

**Bạn đã thấy khoản giải ngân trong tài khoản của mình hay mới nhận thông báo?**

LOAN · `LOAN_RELEASE` · Có thông báo giải ngân. Để tránh nhầm bước duyệt với nhận tiền.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| NOTICE | Chỉ nhận thông báo, chưa thấy tiền | — |
| RECEIVED | Tiền đã vào | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q39

**Bạn có tham gia chương trình này trước khi nhận thông báo không?**

REWARD · `ENTRY` · Có thông báo trúng thưởng. Để biết có chương trình gốc để đối chiếu không.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| ENTERED | Có tham gia | — |
| NO_ENTRY | Không tham gia | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q40

**Họ có yêu cầu trả phí trước khi nhận quà không?**

REWARD · `GIFT_FEE` · Được yêu cầu nhận quà. Để chọn bước kiểm tra khoản thu.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| PAY_FIRST | Phải trả trước | — |
| FREE | Chưa có yêu cầu trả phí | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q41

**Ai liên hệ trước về việc lấy lại tiền?**

RECOVERY · `RECOVERY_CONTACT` · Có bên nhận hỗ trợ lấy lại tiền. Để phân biệt đầu mối tự tìm với lời mời tự phát.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| INBOUND | Họ nhắn trước | — |
| SELF | Tôi tìm trước | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q42

**Họ có yêu cầu ứng trước tiền để thu hồi khoản đã mất không?**

RECOVERY · `RECOVERY_PREPAY` · Có lời đề nghị thu hồi tiền. Để tách khoản mất ban đầu khỏi khoản phí mới.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| ASKED | Có yêu cầu phí | — |
| NOT_ASKED | Chưa yêu cầu phí | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q43

**Bạn đã nộp tiền cọc nhận việc đến đâu?**

JOB · `JOB_PAYMENT` · Đã nhắc đến cọc nhận việc. Chọn đúng phần bạn đã trả.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| UNPAID | Chưa nộp | — |
| PART_PAID | Đã nộp một phần | — |
| FULL | Đã nộp đủ | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q44

**Bên nhận cọc có thay đổi không?**

JOB · `JOB_RECIPIENT` · Có nơi nhận cọc ban đầu. Để kiểm tra thay đổi ngay cả khi chưa chuyển.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| SAME | Vẫn như cũ | — |
| CHANGED | Đã đổi | — |
| NO_BASE | Chưa có thông tin ban đầu | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q45

**Bạn đã trả phí cho dịch vụ này đến đâu?**

RECOVERY · `RECOVERY_PAID` · Có dịch vụ hứa lấy lại tiền. Tách phí dịch vụ khỏi khoản đã mất.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| FEE_UNPAID | Chưa trả | — |
| FEE_SENT | Đã trả một phần hoặc toàn bộ | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q46

**Bạn đã cho họ quyền gì trên thiết bị?**

RECOVERY · `DEVICE_ACCESS` · Có hỗ trợ từ xa. Lời đề nghị chưa chứng minh đã cấp quyền. Nếu đã cho điều khiển, chọn điều khiển.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| ACCESS_DENIED | Chưa cấp quyền nào | — |
| VIEW | Chỉ chia sẻ màn hình | — |
| ACCESS_GIVEN | Đã cho điều khiển | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q47

**Bạn đã nhập thông tin ở đâu?**

BASE · `SECRET_ENTRY` · Đang xét đăng nhập hoặc xác thực. Để chọn bước bảo vệ sau khi nhập. Không gửi nội dung đã nhập.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| NONE | Chưa nhập | — |
| PAGE | Đã nhập vào trang họ gửi | — |
| SELF | Chỉ nhập trong ứng dụng chính thức tự mở | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q48

**Họ đề nghị bạn làm gì với khoản tiền này?**

BASE · `PAY_REQUEST` · Có đề nghị liên quan đến tiền. Phân biệt lệnh chuyển với nhận tiền và chỉ xem thông tin.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| SEND | Chuyển tiền | — |
| RECEIVE | Nhận hoặc hoàn tiền | — |
| VIEW | Chỉ xem thông tin | — |
| UNKNOWN | Tôi chưa rõ | — |

## Q49

**Trong lời nhắn đó, họ đề nghị bạn làm những gì?**

BASE · `REQUESTS` · Chưa rõ các thao tác trong cùng một lời nhắn. Chọn tất cả ý đúng. Chỉ ghi nhận đề nghị, chưa kết luận bạn đã làm.

| Mã | Lựa chọn | Chiếu |
|---|---|---|
| PAY | Thanh toán | — |
| LOGIN | Đăng nhập | — |
| INSTALL | Cài ứng dụng | — |
| SHARE | Chia sẻ màn hình | — |
| NONE | Không có thao tác nào trong bốn ý trên | — |
| UNKNOWN | Tôi chưa rõ | — |
