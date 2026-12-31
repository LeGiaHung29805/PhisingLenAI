# Quyết định biên tập cho từng thẻ

[Quy tắc xét duyệt](spec.md) · [Bản thẻ gốc](cards.md) · [Căn cứ](../01-sources/review.md)

**4 ý có căn cứ trực tiếp, 29 ý được hỗ trợ một phần, 7 khoảng trống.** Mọi thẻ là bản nháp. “Đã đọc” chỉ giúp người biên tập tìm đúng chỗ. Các đầu mối chưa đủ không được tính vào số họ nguồn.

| Nhóm | Mở từng quyết định |
|---|---|
| JOB | [K07](#k07) · [K08](#k08) · [K25](#k25) · [K26](#k26) · [K27](#k27) |
| INVEST | [K17](#k17) · [K18](#k18) |
| RECOVERY | [K23](#k23) · [K24](#k24) · [K28](#k28) · [K29](#k29) · [K30](#k30) |
| BANK | [K01](#k01) · [K02](#k02) |
| DELIVERY | [K03](#k03) · [K04](#k04) |
| PUBLIC | [K05](#k05) · [K06](#k06) |
| SHOP | [K09](#k09) · [K10](#k10) |
| SOCIAL | [K11](#k11) · [K12](#k12) |
| EDU | [K13](#k13) · [K14](#k14) |
| TRAVEL | [K15](#k15) · [K16](#k16) |
| LOAN | [K19](#k19) · [K20](#k20) |
| REWARD | [K21](#k21) · [K22](#k22) |
| BASE | [K31](#k31) · [K32](#k32) · [K33](#k33) · [K34](#k34) · [K35](#k35) · [K36](#k36) · [K37](#k37) · [K38](#k38) · [K39](#k39) · [K40](#k40) |

## K01

**BANK · PARTIAL** · [Q19.UNSOLICITED](../../04-questions/spec.md#q19) · Loại khi Q19.SELF · Lệnh do chính bạn tạo

Từ chối duyệt giao dịch theo cuộc gọi hỗ trợ bất ngờ. Cần quy trình ngân hàng cho lệnh tự xuất hiện khi không có cuộc gọi.

Nguồn cho phần có căn cứ · [G09](../01-sources/review.md#g09)

Đầu mối chưa đủ · [S2](../01-sources/review.md#s2)

## K02

**BANK · GAP** · [Q20.APPROVED](../../04-questions/spec.md#q20) · Loại khi Q20.PENDING · Mới nhận lời mời

Chưa có căn cứ về thiết bị liên kết trong ứng dụng ngân hàng. G12 chỉ hướng dẫn Tài khoản Google. Cần tài liệu đúng ngân hàng và cách hủy thiết bị.

Nguồn cho phần có căn cứ · —

Đầu mối chưa đủ · [S2](../01-sources/review.md#s2) · [G12](../01-sources/review.md#g12)

## K03

**DELIVERY · PARTIAL** · [Q21.DIFFERENT](../../04-questions/spec.md#q21) · Loại khi Q21.MATCH · Mã bưu gửi trùng

Tra cứu bưu gửi qua kênh chính thức. Thiếu chỉ dẫn kiểm lịch sử mua cụ thể khi mã không trùng.

Nguồn cho phần có căn cứ · [S3](../01-sources/review.md#s3)

Đầu mối chưa đủ · [V02](../01-sources/review.md#v02)

## K04

**DELIVERY · PARTIAL** · [Q22.MESSAGE_ONLY](../../04-questions/spec.md#q22) · Loại khi Q22.IN_APP · Phí có trong đơn

Thận trọng khi thông báo đơn đã chốt phát sinh phí qua tin nhắn. S3 chỉ hỗ trợ kiểm bưu gửi. Thiếu quy định giao lại và cách đối chiếu trên đơn gốc.

Nguồn cho phần có căn cứ · [G06](../01-sources/review.md#g06) · [V02](../01-sources/review.md#v02)

Đầu mối chưa đủ · [S3](../01-sources/review.md#s3)

## K05

**PUBLIC · GAP** · [Q23.NONE](../../04-questions/spec.md#q23) · Loại khi Q23.OPENED · Có hồ sơ đã nộp

Chưa có quy trình xem hồ sơ chưa từng mở. Cần hướng dẫn có vị trí tra cứu của cổng dịch vụ công cụ thể, không dùng trang chủ.

Nguồn cho phần có căn cứ · —

Đầu mối chưa đủ · [V01](../01-sources/review.md#v01)

## K06

**PUBLIC · PARTIAL** · [Q24.FILE](../../04-questions/spec.md#q24) · Loại khi Q24.STORE · Đã cài hoặc tự tìm trong kho

Không cài phần mềm từ đường dẫn lạ do người gọi gửi. Cần tài liệu cài đặt đúng dịch vụ. Không dùng khi đã cài.

Nguồn cho phần có căn cứ · [V01](../01-sources/review.md#v01)

Đầu mối chưa đủ · [S2](../01-sources/review.md#s2)

## K07

**JOB · DIRECT** · [Q25.REQUIRED](../../04-questions/spec.md#q25) · Loại khi Q25.NO_FEE · Ứng tuyển miễn phí

Kiểm tra trực tiếp với đơn vị tuyển dụng và qua nguồn độc lập khi phải ứng tiền. Không cam đoan công ty tồn tại hoặc điều khoản hợp pháp.

Nguồn cho phần có căn cứ · [V04](../01-sources/review.md#v04) · [G05](../01-sources/review.md#g05)

Đầu mối chưa đủ · [G01](../01-sources/review.md#g01)

## K08

**JOB · PARTIAL** · [Q26.LOCKED](../../04-questions/spec.md#q26) · Loại khi Q26.WAIT · Chỉ đang chờ ngày trả

Cảnh giác với việc phải nạp tiền của mình để hoàn thành nhiệm vụ nhận công. Thiếu hướng dẫn lưu thỏa thuận, xử lý trường hợp đã nộp. Tách cọc và tiền nhiệm vụ.

Nguồn cho phần có căn cứ · [G05](../01-sources/review.md#g05) · [G01](../01-sources/review.md#g01)

Đầu mối chưa đủ · [V04](../01-sources/review.md#v04)

## K09

**SHOP · PARTIAL** · [Q27.OUTSIDE](../../04-questions/spec.md#q27) · Loại khi Q27.ORDER_PAGE · Xử lý trong đơn

Ưu tiên kênh thanh toán bảo vệ của sàn. Cần tài liệu của sàn về đường dẫn xem đúng đơn.

Nguồn cho phần có căn cứ · [G06](../01-sources/review.md#g06)

Đầu mối chưa đủ · [V02](../01-sources/review.md#v02)

## K10

**SHOP · DIRECT** · [Q28.SELLER](../../04-questions/spec.md#q28) · Loại khi Q28.BUYER · Người mua đợi hoàn

Kiểm tra khoản tiền thực nhận trước khi giao hàng. Chỉ áp dụng người bán. Không suy là đã nhận tiền từ biên lai. Không đặt tên màn hình doanh thu nếu chưa biết sàn.

Nguồn cho phần có căn cứ · [G06](../01-sources/review.md#g06)

Đầu mối chưa đủ · [V09](../01-sources/review.md#v09)

## K11

**SOCIAL · PARTIAL** · [Q29.REQUIRED](../../04-questions/spec.md#q29) · Loại khi Q29.NO_LOGIN · Đã bình chọn không cần đăng nhập

Không nhập thông tin qua đường dẫn bình chọn lạ. Cần bằng chứng về thể lệ và kênh kiểm của ban tổ chức.

Nguồn cho phần có căn cứ · [S4](../01-sources/review.md#s4)

Đầu mối chưa đủ · [G14](../01-sources/review.md#g14)

## K12

**SOCIAL · PARTIAL** · [Q30.DENIED](../../04-questions/spec.md#q30) · Loại khi Q30.UNREACHED · Chưa liên hệ được

Đối chiếu người nhờ qua số đã biết. Hai nguồn nói về xác minh. Phần thông báo sau khi họ phủ nhận cần kiểm riêng.

Nguồn cho phần có căn cứ · [S4](../01-sources/review.md#s4) · [G11](../01-sources/review.md#g11)

Đầu mối chưa đủ · —

## K13

**EDU · PARTIAL** · [Q31.DENIED](../../04-questions/spec.md#q31) · Loại khi Q31.PENDING · Trường chưa trả lời

Báo nghi vấn học bổng cho trường nếu là NEU. Không áp đầu mối của NEU cho trường khác. Thiếu chứng cứ về giai đoạn sau phủ nhận.

Nguồn cho phần có căn cứ · [S5](../01-sources/review.md#s5)

Đầu mối chưa đủ · —

## K14

**EDU · PARTIAL** · [Q32.SENT](../../04-questions/spec.md#q32) · Loại khi Q32.LOCAL · Ảnh còn ở máy

Liên hệ trường về chương trình và nghi vấn thu thập hồ sơ. Cần quy trình xử lý giấy tờ đã gửi. Không hứa xóa hoặc thu hồi được ảnh.

Nguồn cho phần có căn cứ · [S5](../01-sources/review.md#s5)

Đầu mối chưa đủ · —

## K15

**TRAVEL · PARTIAL** · [Q33.ABSENT](../../04-questions/spec.md#q33) · Loại khi Q33.WAIT · Cơ sở chưa trả lời

Kiểm lại qua nơi lưu trú hoặc nền tảng đặt tin cậy. Chưa chứng minh cách tra biên nhận khi nơi đặt phủ nhận.

Nguồn cho phần có căn cứ · [S6](../01-sources/review.md#s6) · [V03](../01-sources/review.md#v03)

Đầu mối chưa đủ · —

## K16

**TRAVEL · PARTIAL** · [Q34.REPEAT](../../04-questions/spec.md#q34) · Loại khi Q34.RECEIPT · Chỉ xác nhận cọc lần đầu

Cảnh giác khi được báo lỗi và yêu cầu thao tác lại sau đặt cọc. Thiếu quy trình đối soát cọc lần đầu của ngân hàng và cơ sở lưu trú.

Nguồn cho phần có căn cứ · [V03](../01-sources/review.md#v03)

Đầu mối chưa đủ · [S6](../01-sources/review.md#s6) · [G10](../01-sources/review.md#g10)

## K17

**INVEST · PARTIAL** · [Q35.DISPLAY](../../04-questions/spec.md#q35) · Loại khi Q35.UNCHECKED · Chưa kiểm tra hoặc đã ghi có

Số dư hiển thị và các lần nhận lãi thử chưa chứng minh rút được tiền. Cần nguồn hướng dẫn kiểm chứng tiền vào đúng tài khoản, không dùng ảnh thay ngân hàng.

Nguồn cho phần có căn cứ · [G04](../01-sources/review.md#g04) · [G07](../01-sources/review.md#g07)

Đầu mối chưa đủ · [V12](../01-sources/review.md#v12)

## K18

**INVEST · PARTIAL** · [Q36.TRANSFER](../../04-questions/spec.md#q36) · Loại khi Q36.DEDUCT · Chỉ công bố phí hoặc khấu trừ

Nhận diện đòi nộp thêm tiền riêng để mở rút. G02 và G04 cùng họ FBI. Cần nguồn độc lập và căn cứ đối chiếu điều khoản. Loại thông báo hoặc khấu trừ.

Nguồn cho phần có căn cứ · [G02](../01-sources/review.md#g02) · [G04](../01-sources/review.md#g04)

Đầu mối chưa đủ · [G07](../01-sources/review.md#g07) · [V12](../01-sources/review.md#v12)

## K19

**LOAN · PARTIAL** · [Q37.NOT_MINE](../../04-questions/spec.md#q37) · Loại khi Q37.MY_REQUEST · Chính bạn đăng ký

Tự liên hệ Techcombank nếu đề nghị vay mạo danh ngân hàng này. Chưa có quy trình cho hồ sơ do người khác lập hay ngân hàng khác.

Nguồn cho phần có căn cứ · [V08](../01-sources/review.md#v08)

Đầu mối chưa đủ · [G08](../01-sources/review.md#g08)

## K20

**LOAN · GAP** · [Q38.NOTICE](../../04-questions/spec.md#q38) · Loại khi Q38.RECEIVED · Đã thấy tiền vào

Chưa có căn cứ trực tiếp cho thông báo giải ngân và đòi hoàn khoản chưa nhận. Biên lai bán hàng và phí vay trước giải ngân đều sai phạm vi. Cần nghiệp vụ bên cho vay.

Nguồn cho phần có căn cứ · —

Đầu mối chưa đủ · [V09](../01-sources/review.md#v09) · [G08](../01-sources/review.md#g08)

## K21

**REWARD · PARTIAL** · [Q39.NO_ENTRY](../../04-questions/spec.md#q39) · Loại khi Q39.ENTERED · Có tham gia chương trình

Kiểm lại việc tham gia và danh tính bên trao trước khi cung cấp thông tin. Cần thể lệ của chương trình cụ thể, không sao chép mức tiền hoặc kết luận pháp lý cũ.

Nguồn cho phần có căn cứ · [V11](../01-sources/review.md#v11)

Đầu mối chưa đủ · [V07](../01-sources/review.md#v07)

## K22

**REWARD · PARTIAL** · [Q40.PAY_FIRST](../../04-questions/spec.md#q40) · Loại khi Q40.FREE · Không đòi phí

Không chuyển phí nhận quà khi chưa xác minh. Thiếu thể lệ nơi trao. Không coi đơn vị cấp thưởng đã được xác minh.

Nguồn cho phần có căn cứ · [V07](../01-sources/review.md#v07) · [V11](../01-sources/review.md#v11)

Đầu mối chưa đủ · —

## K23

**RECOVERY · PARTIAL** · [Q41.INBOUND](../../04-questions/spec.md#q41) · Loại khi Q41.SELF · Tự liên hệ trước

Cảnh giác với tiếp cận chủ động tự nhận cơ quan hoặc người thu hồi tài sản số. Hai bối cảnh khác nhau. Không kết luận mọi người gọi là giả.

Nguồn cho phần có căn cứ · [V06](../01-sources/review.md#v06) · [G03](../01-sources/review.md#g03)

Đầu mối chưa đủ · [V05](../01-sources/review.md#v05)

## K24

**RECOVERY · PARTIAL** · [Q42.ASKED](../../04-questions/spec.md#q42) · Loại khi Q42.NOT_ASKED · Không yêu cầu ứng trước

Không ứng tiền cho người lạ hứa thu hồi tài sản số, cảnh giác lời chào thu phí. G10 chỉ cho sự cố ngân hàng. Cần hướng dẫn tại Việt Nam cho giao dịch gốc và tách hai vụ.

Nguồn cho phần có căn cứ · [V05](../01-sources/review.md#v05) · [G03](../01-sources/review.md#g03)

Đầu mối chưa đủ · [G10](../01-sources/review.md#g10)

## K25

**JOB · GAP** · [Q43.PART_PAID](../../04-questions/spec.md#q43) · Loại khi Q43.UNPAID · Chưa nộp hoặc đã nộp đủ

Chưa có căn cứ trực tiếp cho biên nhận cọc tuyển dụng trả một phần. Cần hướng dẫn bảo toàn chứng từ tại Việt Nam và điều kiện đòi phần còn lại.

Nguồn cho phần có căn cứ · —

Đầu mối chưa đủ · [V04](../01-sources/review.md#v04) · [G05](../01-sources/review.md#g05) · [G10](../01-sources/review.md#g10)

## K26

**JOB · GAP** · [Q43.FULL](../../04-questions/spec.md#q43) · Loại khi Q43.PART_PAID · Chỉ trả một phần

Chưa có căn cứ về yêu cầu biên nhận sau khi đã nộp đủ. Không suy từ nguồn mô tả việc được yêu cầu trả cọc.

Nguồn cho phần có căn cứ · —

Đầu mối chưa đủ · [V04](../01-sources/review.md#v04) · [G05](../01-sources/review.md#g05)

## K27

**JOB · PARTIAL** · [Q44.CHANGED](../../04-questions/spec.md#q44) · Loại khi Q44.SAME · Chưa có người nhận ban đầu

Xác minh thay đổi thông tin thanh toán qua đầu mối biết trước trong bối cảnh đối tác. Cần căn cứ riêng về đổi người nhận cọc tuyển dụng. Không trộn hai đối tượng.

Nguồn cho phần có căn cứ · [V10](../01-sources/review.md#v10)

Đầu mối chưa đủ · [G05](../01-sources/review.md#g05)

## K28

**RECOVERY · PARTIAL** · [Q45.FEE_SENT](../../04-questions/spec.md#q45) · Loại khi Q45.FEE_UNPAID · Chỉ mất tiền trong vụ đầu

Nếu tài khoản ngân hàng bị ảnh hưởng, liên hệ ngân hàng ngay. Cần hướng dẫn đúng nơi về tách chứng từ phí thu hồi, không hứa lấy lại tiền.

Nguồn cho phần có căn cứ · [G10](../01-sources/review.md#g10)

Đầu mối chưa đủ · [V05](../01-sources/review.md#v05) · [G16](../01-sources/review.md#g16)

## K29

**RECOVERY · PARTIAL** · [Q46.VIEW](../../04-questions/spec.md#q46) · Loại khi Q46.ACCESS_GIVEN · Đã cho điều khiển

Không tiếp tục chia sẻ màn hình theo lời mời hoàn tiền. Khuyến cáo phòng ngừa chưa đủ làm hướng dẫn rà dữ liệu sau chia sẻ, không gán quyền điều khiển.

Nguồn cho phần có căn cứ · [V03](../01-sources/review.md#v03)

Đầu mối chưa đủ · [G09](../01-sources/review.md#g09)

## K30

**RECOVERY · PARTIAL** · [Q46.ACCESS_GIVEN](../../04-questions/spec.md#q46) · Loại khi Q46.VIEW · Chỉ cho xem màn hình

Rà thiết bị Windows và tài khoản sau hỗ trợ giả. Cần nguồn về ngắt phiên và dùng thiết bị tin cậy theo từng hệ điều hành.

Nguồn cho phần có căn cứ · [G15](../01-sources/review.md#g15)

Đầu mối chưa đủ · [G09](../01-sources/review.md#g09) · [G10](../01-sources/review.md#g10)

## K31

**BASE · DIRECT** · [Q03.READ](../../04-questions/spec.md#q03) · Loại khi Q03.SELF · Chỉ tự nhập hoặc đã tiết lộ

Giữ kín mã bảo mật, không đọc mã theo yêu cầu của người liên hệ. Chỉ áp phần bảo vệ chung. Không lấy cách khóa của dịch vụ khác.

Nguồn cho phần có căn cứ · [S2](../01-sources/review.md#s2) · [G14](../01-sources/review.md#g14)

Đầu mối chưa đủ · [V02](../01-sources/review.md#v02)

## K32

**BASE · PARTIAL** · [Q03.SEND](../../04-questions/spec.md#q03) · Loại khi Q03.NONE · Không yêu cầu hoặc đã gửi

Không chia sẻ mã bảo mật, kể cả khi nằm trong ảnh. Chưa chứng minh màn hình kiểm yêu cầu trong ứng dụng cụ thể.

Nguồn cho phần có căn cứ · [S2](../01-sources/review.md#s2) · [G14](../01-sources/review.md#g14)

Đầu mối chưa đủ · —

## K33

**BASE · PARTIAL** · [Q03.PAGE](../../04-questions/spec.md#q03) · Loại khi Q03.SELF · Đã nhập hoặc tự mở ứng dụng

Tạm dừng nhập thông tin tại liên kết do người khác chuyển hướng. Không dùng nếu nhập rồi hoặc tự mở app đúng kênh. Kiểm từng đích đăng nhập.

Nguồn cho phần có căn cứ · [S2](../01-sources/review.md#s2) · [G14](../01-sources/review.md#g14)

Đầu mối chưa đủ · —

## K34

**BASE · PARTIAL** · [Q14.DONE](../../04-questions/spec.md#q14) · Loại khi Q14.NOT_DONE · Mới bị hỏi

Bảo vệ tài khoản đã bị ảnh hưởng theo đúng nhà cung cấp. Rẽ nhánh ngân hàng và Google. Ba nguồn khác phạm vi không tự đủ hai họ cho cùng thủ tục.

Nguồn cho phần có căn cứ · [S2](../01-sources/review.md#s2) · [G10](../01-sources/review.md#g10) · [G12](../01-sources/review.md#g12)

Đầu mối chưa đủ · —

## K35

**BASE · PARTIAL** · [Q47.PAGE](../../04-questions/spec.md#q47) · Loại khi Q47.NONE · Chưa nhập hoặc tự mở ứng dụng

Rà soát truy cập lạ hoặc thông tin đã lộ trong phạm vi sản phẩm được hỗ trợ. Thiếu nguồn khớp loại thông tin đã nhập và dịch vụ cụ thể.

Nguồn cho phần có căn cứ · [G12](../01-sources/review.md#g12) · [G15](../01-sources/review.md#g15)

Đầu mối chưa đủ · [G14](../01-sources/review.md#g14)

## K36

**BASE · PARTIAL** · [Q15.DONE](../../04-questions/spec.md#q15) · Loại khi Q15.DOWNLOADED · Chỉ tải tệp

Xem lại quyền ứng dụng trên Android. Cần hỗ trợ đúng thiết bị. Không áp cho trường hợp chỉ tải về.

Nguồn cho phần có căn cứ · [G13](../01-sources/review.md#g13)

Đầu mối chưa đủ · [G15](../01-sources/review.md#g15)

## K37

**BASE · GAP** · [Q12.PARTIAL](../../04-questions/spec.md#q12) · Loại khi Q12.AGREE · Tất cả chi tiết đã khớp

Chưa có căn cứ cho một phần thông tin khớp nói chung. Cần biết phần nào lệch. Không diễn giải thành đã đổi nơi nhận.

Nguồn cho phần có căn cứ · —

Đầu mối chưa đủ · [V10](../01-sources/review.md#v10)

## K38

**BASE · DIRECT** · [Q18.CHANGED](../../04-questions/spec.md#q18) · Loại khi Q18.NO_PRIOR · Chưa từng thỏa thuận

Kiểm lại thay đổi thanh toán với đối tác bằng liên hệ tự xác minh. Chỉ trong phạm vi thay đổi thanh toán với đối tác đã có. Chưa đủ cho mọi yêu cầu cá nhân.

Nguồn cho phần có căn cứ · [V10](../01-sources/review.md#v10)

Đầu mối chưa đủ · [S2](../01-sources/review.md#s2)

## K39

**BASE · GAP** · [Q13.PARTIAL](../../04-questions/spec.md#q13) · Loại khi Q13.NOT_DONE · Chưa trả hoặc trả đủ

Chưa có nguồn phù hợp cho tính phần còn lại sau thanh toán một phần. Không đề xuất trả tiếp. Cần quy trình đối soát chứng từ có thẩm quyền.

Nguồn cho phần có căn cứ · —

Đầu mối chưa đủ · [V10](../01-sources/review.md#v10) · [G10](../01-sources/review.md#g10)

## K40

**BASE · PARTIAL** · [Q49.SHARE](../../04-questions/spec.md#q49) · Loại khi Q49.NONE · Đã chia sẻ hoặc cho điều khiển

Không cho người lạ xem hoặc điều khiển thiết bị theo yêu cầu hoàn tiền hoặc hỗ trợ. Bỏ cách nói có thể hiểu rằng chỉ cần đóng ứng dụng riêng tư là được phép chia sẻ.

Nguồn cho phần có căn cứ · [V03](../01-sources/review.md#v03) · [G09](../01-sources/review.md#g09)

Đầu mối chưa đủ · —
