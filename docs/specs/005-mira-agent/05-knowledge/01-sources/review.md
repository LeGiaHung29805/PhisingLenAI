# Sổ quyết định đối với nguồn Mira

[Cách thẩm định](spec.md) · [Các thẻ liên quan](../02-claims/review.md) · [Dữ liệu Việt Nam](vietnam.json) · [Quốc tế và sản phẩm](international.json)

Ngày đọc 31/12/2026. Mỗi liên kết mở tài liệu đã xem. Kết luận áp dụng cho biên tập theo đúng phạm vi, chưa cấp quyền trích cho người dùng hoặc gửi ra ngoài. Cùng mã họ là cùng một đầu mối khi tính độc lập.

- Việt Nam · [S2](#s2) · [S3](#s3) · [S4](#s4) · [S5](#s5) · [S6](#s6) · [V01](#v01) · [V02](#v02) · [V03](#v03) · [V04](#v04) · [V05](#v05) · [V06](#v06) · [V07](#v07) · [V08](#v08) · [V09](#v09) · [V10](#v10) · [V11](#v11) · [V12](#v12)
- Tham khảo quốc tế · [G01](#g01) · [G02](#g02) · [G03](#g03) · [G04](#g04) · [G05](#g05) · [G06](#g06) · [G07](#g07) · [G08](#g08) · [G09](#g09) · [G10](#g10) · [G11](#g11) · [G12](#g12) · [G13](#g13) · [G14](#g14) · [G15](#g15) · [G16](#g16)
- [Các nguồn bị giữ hoặc loại](#excluded)

## S2

**[Nguyên tắc giao dịch an toàn trên ngân hàng số VCB Digibank & VCB DigiBiz](https://vietcombank.com.vn/vi-VN/KHCN/Danh-sach-nguyen-tac-GDAT/new-khcn-nguyen-tac-giao-dich-an-toan-vcb-digibank)** · Vietcombank · VCB · VI

- **ACCEPT_REFERENCE** · Giữ kín mã, tự kiểm chứng, xử lý khẩn với dịch vụ VCB.
- **Vị trí** · Mục yêu cầu mật khẩu và Khi khẩn cấp.
- **Giới hạn** · Không dùng thủ tục khóa của VCB cho ngân hàng khác.
- Hỗ trợ ý hẹp ở [K31](../02-claims/review.md#k31) · [K32](../02-claims/review.md#k32) · [K33](../02-claims/review.md#k33) · [K34](../02-claims/review.md#k34) · Chỉ là đầu mối ở [K01](../02-claims/review.md#k01) · [K02](../02-claims/review.md#k02) · [K06](../02-claims/review.md#k06) · [K38](../02-claims/review.md#k38)

## S3

**[Cảnh giác thủ đoạn giả mạo Bưu điện Việt Nam yêu cầu cập nhật địa chỉ giao hàng](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/canh-giac-thu-doan-gia-mao-buu-dien-viet-nam-yeu-cau-cap-nhat-dia-chi-giao-hang2.html)** · Công an Thanh Hóa dẫn Bưu điện Việt Nam · VNPOST · VI

- **ACCEPT_REFERENCE** · Đối chiếu tin cập nhật địa chỉ qua kênh bưu điện.
- **Vị trí** · Đoạn khuyến cáo kiểm tra bưu gửi.
- **Giới hạn** · Không chứng minh phí giao lại, sai mã hay trạng thái đơn.
- Hỗ trợ ý hẹp ở [K03](../02-claims/review.md#k03) · Chỉ là đầu mối ở [K04](../02-claims/review.md#k04)

## S4

**[Cảnh giác với lừa đảo mạo danh gửi link bình chọn thi trực tuyến](https://cttdt.danangportal.gov.vn/vi/web/dng/w/canh-giac-voi-lua-dao-mao-danh-gui-link-binh-chon-thi-truc-tuyen-i)** · Cổng Đà Nẵng dẫn Công an thành phố · DN-POLICE · VI

- **ACCEPT_REFERENCE** · Gọi số đã lưu, không nhập thông tin qua link lạ.
- **Vị trí** · Đoạn khuyến cáo sau ví dụ nhờ bình chọn.
- **Giới hạn** · Không chứng nhận ban tổ chức hoặc trang bình chọn.
- Hỗ trợ ý hẹp ở [K11](../02-claims/review.md#k11) · [K12](../02-claims/review.md#k12)

## S5

**[NEU students warned about scams related to international exchange scholarships.](https://fit.neu.edu.vn/en/post/neu-students-warned-about-scams-related-to-international-exchange-scholarships)** · Khoa CNTT, Đại học Kinh tế Quốc dân · NEU · EN

- **ACCEPT_REFERENCE** · Kiểm học bổng NEU và báo nghi vấn cho trường.
- **Vị trí** · Các dòng Verify official information và Report immediately.
- **Giới hạn** · Không suy ra quy trình xóa ảnh hay quy định của mọi trường.
- Hỗ trợ ý hẹp ở [K13](../02-claims/review.md#k13) · [K14](../02-claims/review.md#k14)

## S6

**[Cảnh giác trang đặt phòng giả mạo](https://danangportal.gov.vn/web/dng/luu-tru/-/canh-giac-trang-dat-phong-gia-mao)** · Cổng thông tin Đà Nẵng · DN-PORTAL · VI

- **ACCEPT_REFERENCE** · Chọn kênh cơ sở lưu trú hoặc nơi đặt uy tín và kiểm tra trước chuyển.
- **Vị trí** · Mục kiểm tra thông tin trước khi đặt phòng.
- **Giới hạn** · Không chứng minh tiền đã vào hay có thể hoàn cọc.
- Hỗ trợ ý hẹp ở [K15](../02-claims/review.md#k15) · Chỉ là đầu mối ở [K16](../02-claims/review.md#k16)

## V01

**[Cảnh giác với hình thức lừa đảo cài phần mềm giả “cổng dịch vụ công” để chiếm đoạt tiền](https://cttdt.danangportal.gov.vn/vi/web/dng/w/canh-giac-voi-hinh-thuc-lua-dao-cai-phan-mem-gia-cong-dich-vu-cong-e-chiem-oat-tien)** · Cổng Đà Nẵng dẫn Công an thành phố · DN-POLICE · VI

- **ACCEPT_REFERENCE** · Không cài phần mềm từ liên kết lạ được gửi qua điện thoại.
- **Vị trí** · Khuyến cáo sau kịch bản cổng dịch vụ công.
- **Giới hạn** · Không xác định hồ sơ thật hay giả.
- Hỗ trợ ý hẹp ở [K06](../02-claims/review.md#k06) · Chỉ là đầu mối ở [K05](../02-claims/review.md#k05)

## V02

**[Cảnh báo chiêu trò mạo danh đơn vị vận chuyển “ghi nhầm số điện thoại thanh toán” để chiếm đoạt tài khoản ngân hàng](https://cttdt.danangportal.gov.vn/vi/web/dng/w/canh-bao-chieu-tro-mao-danh-don-vi-van-chuyen-ghi-nham-so-dien-thoai-thanh-toan-de-chiem-doat-tai-khoan-ngan-hang)** · Cổng Đà Nẵng dẫn Công an thành phố · DN-POLICE · VI

- **ACCEPT_REFERENCE** · Cảnh giác khi người tự xưng giao hàng gọi đổi phí hoặc yêu cầu mã.
- **Vị trí** · Khuyến cáo về cuộc gọi nhầm đơn, phí và cọc.
- **Giới hạn** · Không kết luận mọi phụ phí vận chuyển đều gian lận.
- Hỗ trợ ý hẹp ở [K04](../02-claims/review.md#k04) · Chỉ là đầu mối ở [K03](../02-claims/review.md#k03) · [K09](../02-claims/review.md#k09) · [K31](../02-claims/review.md#k31)

## V03

**[Cảnh báo thủ đoạn lừa đảo hoàn tiền dịch vụ, chiếm đoạt tài sản qua chia sẻ màn hình điện thoại](https://cttdt.danangportal.gov.vn/vi/web/dng/w/canh-bao-thu-doan-lua-dao-hoan-tien-dich-vu-chiem-doat-tai-san-qua-chia-se-man-hinh-dien-thoai)** · Cổng Đà Nẵng dẫn Công an thành phố · DN-POLICE · VI

- **ACCEPT_REFERENCE** · Từ chối chia sẻ màn hình nhận hoàn tiền, xác minh độc lập.
- **Vị trí** · Đoạn khuyến cáo về chia sẻ màn hình để hoàn tiền.
- **Giới hạn** · Chia sẻ hình ảnh chưa chứng minh quyền điều khiển.
- Hỗ trợ ý hẹp ở [K15](../02-claims/review.md#k15) · [K16](../02-claims/review.md#k16) · [K29](../02-claims/review.md#k29) · [K40](../02-claims/review.md#k40)

## V04

**[Làm cộng tác viên xử lý đơn hàng online bị lừa 1,2 tỷ đồng](https://baochinhphu.vn/lam-cong-tac-vien-xu-ly-don-hang-online-bi-lua-12-ty-dong-102220713091146734.htm)** · Báo Điện tử Chính phủ dẫn Công an Hà Nội · CA-HN · VI

- **ACCEPT_REFERENCE** · Kiểm tra đơn vị và hàng hóa qua nhiều nguồn trước khi ứng tiền.
- **Vị trí** · Đoạn cuối về cộng tác viên xử lý đơn.
- **Giới hạn** · Không chứng nhận nhà tuyển dụng hay khả năng đòi lại cọc.
- Hỗ trợ ý hẹp ở [K07](../02-claims/review.md#k07) · Chỉ là đầu mối ở [K08](../02-claims/review.md#k08) · [K25](../02-claims/review.md#k25) · [K26](../02-claims/review.md#k26)

## V05

**[Cảnh báo lừa đảo ‘lấy lại tiền bị lừa’](https://baochinhphu.vn/canh-bao-lua-dao-lay-lai-tien-bi-lua-102240803193041702.htm)** · Báo Điện tử Chính phủ dẫn Cục An toàn thông tin · ATTT · VI

- **ACCEPT_REFERENCE** · Nhận diện hứa hoàn đủ, đòi phí rồi khóa rút.
- **Vị trí** · Phần đầu về lời hứa lấy lại tiền và phí dịch vụ.
- **Giới hạn** · Không khẳng định mọi dịch vụ tư vấn có phí là lừa đảo.
- Hỗ trợ ý hẹp ở [K24](../02-claims/review.md#k24) · Chỉ là đầu mối ở [K23](../02-claims/review.md#k23) · [K28](../02-claims/review.md#k28)

## V06

**[Trang thông tin tên cơ quan công an giúp lấy lại tiền lừa đảo đều là mạo danh](https://baochinhphu.vn/trang-thong-tin-ten-co-quan-cong-an-giup-lay-lai-tien-lua-dao-deu-la-mao-danh-102241002142209939.htm)** · Báo Điện tử Chính phủ dẫn Bộ Công an · BCA · VI

- **ACCEPT_REFERENCE** · Cảnh giác mạo danh công an nhận lấy lại tiền.
- **Vị trí** · Phần giải đáp về trang tự xưng cơ quan công an.
- **Giới hạn** · Không nhận dạng cơ quan thật chỉ qua logo hoặc tên.
- Hỗ trợ ý hẹp ở [K23](../02-claims/review.md#k23)

## V07

**[Cảnh báo chiêu trò lừa đảo "Quà tặng 0 đồng"](https://techcombank.com/thong-tin/thong-bao/canh-giac-chieu-tro-lua-dao-qua-tang-0-dong)** · Techcombank · TCB · VI

- **ACCEPT_REFERENCE** · Không nộp tiền nhận quà khi chưa xác minh, giữ kín mã.
- **Vị trí** · Khuyến cáo về quà 0 đồng.
- **Giới hạn** · Không kết luận về chương trình cụ thể.
- Hỗ trợ ý hẹp ở [K22](../02-claims/review.md#k22) · Chỉ là đầu mối ở [K21](../02-claims/review.md#k21)

## V08

**[TECHCOMBANK CẢNH BÁO VỀ HÀNH VI GIẢ MẠO NHÂN VIÊN NGÂN HÀNG ĐỂ LỪA ĐẢO CUNG CẤP KHOẢN VAY](https://techcombank.com/thong-tin/thong-bao/techcombank-canh-bao-ve-hanh-vi-gia-mao-nhan-vien-ngan-hang-de-lua-dao-cung-cap-khoan-vay)** · Techcombank · TCB · VI

- **ACCEPT_REFERENCE** · Kiểm tra đề nghị vay liên quan Techcombank qua kênh độc lập.
- **Vị trí** · Hướng dẫn liên hệ trực tiếp khi có nhu cầu vay.
- **Giới hạn** · Không xác minh có khoản vay hay đã giải ngân.
- Hỗ trợ ý hẹp ở [K19](../02-claims/review.md#k19)

## V09

**[Khuyến nghị cẩn trọng với các chiêu trò lừa đảo qua mạng xã hội](https://techcombank.com/thong-tin/thong-bao/khuyen-nghi-can-trong-voi-cac-chieu-tro-lua-dao-qua-mang-xa-hoi)** · Techcombank · TCB · VI

- **ACCEPT_REFERENCE** · Có kịch bản dùng biên lai giả gửi cho người bán.
- **Vị trí** · Thủ đoạn 3 về biên lai.
- **Giới hạn** · Không xác nhận đã ghi có chỉ từ ảnh chụp.
- Hỗ trợ ý hẹp ở — · Chỉ là đầu mối ở [K10](../02-claims/review.md#k10) · [K20](../02-claims/review.md#k20)

## V10

**[Cảnh giác trước những hành vi lừa đảo qua email doanh nghiệp](https://techcombank.com/thong-tin/thong-bao/canh-giac-truoc-nhung-hanh-vi-lua-dao-qua-email-doanh-nghiep)** · Techcombank · TCB · VI

- **ACCEPT_REFERENCE** · Xác nhận thay đổi thanh toán qua kênh đối tác tự tra cứu.
- **Vị trí** · Khuyến cáo đối với thay đổi thông tin thanh toán.
- **Giới hạn** · Bối cảnh thư doanh nghiệp, không tự động suy ra cọc tuyển dụng.
- Hỗ trợ ý hẹp ở [K27](../02-claims/review.md#k27) · [K38](../02-claims/review.md#k38) · Chỉ là đầu mối ở [K37](../02-claims/review.md#k37) · [K39](../02-claims/review.md#k39)

## V11

**[Cảnh báo lừa đảo trúng thưởng qua điện thoại và mạng xã hội Facebook](https://baochinhphu.vn/canh-bao-lua-dao-trung-thuong-qua-dien-thoai-va-mang-xa-hoi-facebook-102295288.htm)** · Báo Điện tử Chính phủ · GOV-PROMO · VI

- **ACCEPT_REFERENCE** · Cảnh giác khi chưa tham gia mà được báo trúng, tránh đưa dữ liệu.
- **Vị trí** · Nhóm khuyến cáo kiểm tra bên trao và việc tham gia.
- **Giới hạn** · Không nhập nhận định pháp lý hoặc mức tiền đã cũ.
- Hỗ trợ ý hẹp ở [K21](../02-claims/review.md#k21) · [K22](../02-claims/review.md#k22)

## V12

**[“Bánh vẽ” đầu tư lợi nhuận cao trên không gian mạng – tiền mất, tật mang](https://cttdt.danangportal.gov.vn/vi/web/dng/w/banh-ve-dau-tu-loi-nhuan-cao-tren-khong-gian-mang-tien-mat-tat-mang)** · Cổng Đà Nẵng dẫn Công an thành phố · DN-POLICE · VI

- **ACCEPT_REFERENCE** · Cảnh giác với hứa hẹn lợi nhuận cao và lôi kéo nộp vốn.
- **Vị trí** · Hai ví dụ lợi nhuận bất thường.
- **Giới hạn** · Không chứng minh yêu cầu phí rút của từng sàn.
- Hỗ trợ ý hẹp ở — · Chỉ là đầu mối ở [K17](../02-claims/review.md#k17) · [K18](../02-claims/review.md#k18)

## G01

**[Scammers Defraud Individuals via Work-From-Home Scams](https://www.ic3.gov/PSA/2024/PSA240604)** · FBI IC3 · FBI-IC3 · EN

- **LIMIT_PATTERN** · Dấu hiệu nhiệm vụ yêu cầu ứng tiền mã hóa cho bên giao việc.
- **Vị trí** · Red Flags và khuyến cáo việc trực tuyến.
- **Giới hạn** · Không dùng quy định báo án Mỹ cho người ở Việt Nam.
- Hỗ trợ ý hẹp ở [K08](../02-claims/review.md#k08) · Chỉ là đầu mối ở [K07](../02-claims/review.md#k07)

## G02

**[Investment Fraud](https://www.ic3.gov/CrimeInfo/Investment)** · FBI IC3 · FBI-IC3 · EN

- **LIMIT_PATTERN** · Chuyển thêm thuế hoặc phí để mở rút là kịch bản cần dừng.
- **Vị trí** · Taxes, Fees, and the End of the Scheme.
- **Giới hạn** · Không đánh đồng phí khấu trừ hay mọi loại thuế.
- Hỗ trợ ý hẹp ở [K18](../02-claims/review.md#k18)

## G03

**[Increase in Companies Falsely Claiming an Ability to Recover Funds Lost in Cryptocurrency Investment Scams](https://www.ic3.gov/PSA/2023/PSA230811)** · FBI IC3 · FBI-IC3 · EN

- **LIMIT_PATTERN** · Không giao tiền hoặc thông tin cho người lạ tự nhận thu hồi tài sản số.
- **Vị trí** · Khuyến cáo về người lạ hứa thu hồi tiền mã hóa.
- **Giới hạn** · Không áp quy trình tiền mã hóa cho tất cả giao dịch.
- Hỗ trợ ý hẹp ở [K23](../02-claims/review.md#k23) · [K24](../02-claims/review.md#k24)

## G04

**[Cryptocurrency Investment Schemes](https://www.ic3.gov/PSA/2022/PSA221003)** · FBI IC3 · FBI-IC3 · EN

- **LIMIT_PATTERN** · Số dư hiển thị có thể mô phỏng tăng trưởng.
- **Vị trí** · Đoạn mô tả giao diện đầu tư tăng và yêu cầu trả phí.
- **Giới hạn** · Cùng họ G02, không phải chứng từ về ngân hàng.
- Hỗ trợ ý hẹp ở [K17](../02-claims/review.md#k17) · [K18](../02-claims/review.md#k18)

## G05

**[Job Scams](https://www.scamshield.gov.sg/i-want-protection-from-scams/learn-to-recognise-scams/job-scams/)** · ScamShield Singapore · SCAMSHIELD · EN

- **LIMIT_PATTERN** · Xác minh việc với công ty và cảnh giác khi dùng tiền mình làm nhiệm vụ.
- **Vị trí** · Các mục ứng tiền, nhiệm vụ và CHECK.
- **Giới hạn** · Không kết luận việc hợp pháp hay hợp đồng có hiệu lực.
- Hỗ trợ ý hẹp ở [K07](../02-claims/review.md#k07) · [K08](../02-claims/review.md#k08) · Chỉ là đầu mối ở [K25](../02-claims/review.md#k25) · [K26](../02-claims/review.md#k26) · [K27](../02-claims/review.md#k27)

## G06

**[E-Commerce Scams](https://www.scamshield.gov.sg/i-want-protection-from-scams/learn-to-recognise-scams/e-commerce-scams/)** · ScamShield Singapore · SCAMSHIELD · EN

- **LIMIT_PATTERN** · Kiểm nhận tiền trước giao, tránh thanh toán ngoài sàn và link yêu cầu phụ phí.
- **Vị trí** · As sellers và hướng dẫn thanh toán qua nền tảng.
- **Giới hạn** · Không mặc định sàn chịu trách nhiệm hoàn tiền.
- Hỗ trợ ý hẹp ở [K04](../02-claims/review.md#k04) · [K09](../02-claims/review.md#k09) · [K10](../02-claims/review.md#k10)

## G07

**[Investment Scams](https://www.scamshield.gov.sg/i-want-protection-from-scams/learn-to-recognise-scams/investment-scams/)** · ScamShield Singapore · SCAMSHIELD · EN

- **LIMIT_PATTERN** · Nhận lãi nhỏ ban đầu vẫn có thể gặp khó khăn khi rút.
- **Vị trí** · No withdrawals.
- **Giới hạn** · Không chứng minh bản chất từng giao dịch.
- Hỗ trợ ý hẹp ở [K17](../02-claims/review.md#k17) · Chỉ là đầu mối ở [K18](../02-claims/review.md#k18)

## G08

**[Loan Scams](https://www.scamshield.gov.sg/i-want-protection-from-scams/learn-to-recognise-scams/loan-scams/)** · ScamShield Singapore · SCAMSHIELD · EN

- **LIMIT_PATTERN** · Nhận diện đòi tiền trước giải ngân.
- **Vị trí** · Yêu cầu chuyển trước khi cho vay.
- **Giới hạn** · Không dẫn luật tín dụng Singapore như luật Việt Nam.
- Hỗ trợ ý hẹp ở — · Chỉ là đầu mối ở [K19](../02-claims/review.md#k19) · [K20](../02-claims/review.md#k20)

## G09

**[Tech Support Scams](https://www.scamshield.gov.sg/i-want-protection-from-scams/learn-to-recognise-scams/tech-support-scams/)** · ScamShield Singapore · SCAMSHIELD · EN

- **LIMIT_PATTERN** · Không cấp quyền hoặc duyệt giao dịch theo người gọi bất ngờ.
- **Vị trí** · Cảnh báo hỗ trợ giả và điều khiển từ xa.
- **Giới hạn** · Không thay quy trình xử lý thiết bị sau sự cố.
- Hỗ trợ ý hẹp ở [K01](../02-claims/review.md#k01) · [K40](../02-claims/review.md#k40) · Chỉ là đầu mối ở [K29](../02-claims/review.md#k29) · [K30](../02-claims/review.md#k30)

## G10

**[I've been scammed](https://www.scamshield.gov.sg/i-have-been-scammed/)** · ScamShield Singapore · SCAMSHIELD · EN

- **LIMIT_PATTERN** · Liên hệ ngân hàng ngay khi tài khoản bị ảnh hưởng, bảo vệ tài khoản.
- **Vị trí** · Contact your bank immediately và cảnh giác lừa lần hai.
- **Giới hạn** · Không sao chép số điện thoại hoặc nơi báo án nước ngoài.
- Hỗ trợ ý hẹp ở [K28](../02-claims/review.md#k28) · [K34](../02-claims/review.md#k34) · Chỉ là đầu mối ở [K16](../02-claims/review.md#k16) · [K24](../02-claims/review.md#k24) · [K25](../02-claims/review.md#k25) · [K30](../02-claims/review.md#k30) · [K39](../02-claims/review.md#k39)

## G11

**[Fake Friend Call Scams](https://www.scamshield.gov.sg/i-want-protection-from-scams/learn-to-recognise-scams/fake-friend-call-scams/)** · ScamShield Singapore · SCAMSHIELD · EN

- **LIMIT_PATTERN** · Xác minh qua số đã biết khi có người tự xưng quen biết.
- **Vị trí** · CHECK, Caller’s identity.
- **Giới hạn** · Không chứng minh quan hệ chỉ qua cuộc gọi.
- Hỗ trợ ý hẹp ở [K12](../02-claims/review.md#k12)

## G12

**[Bảo vệ Tài khoản Google bị tấn công hoặc bị xâm nhập](https://support.google.com/accounts/answer/6294825?hl=vi)** · Google · GOOGLE · VI

- **LIMIT_PRODUCT** · Rà thiết bị lạ, đổi mật khẩu nếu nghi có người truy cập Tài khoản Google.
- **Vị trí** · Kiểm tra hoạt động và thiết bị lạ, lưu ý đổi mật khẩu.
- **Giới hạn** · Không dùng cho danh sách thiết bị ngân hàng.
- Hỗ trợ ý hẹp ở [K34](../02-claims/review.md#k34) · [K35](../02-claims/review.md#k35) · Chỉ là đầu mối ở [K02](../02-claims/review.md#k02)

## G13

**[Thay đổi quyền cho ứng dụng trên điện thoại Android](https://support.google.com/android/answer/9431959?hl=vi)** · Google · GOOGLE · VI

- **LIMIT_PRODUCT** · Xem và điều chỉnh quyền ứng dụng trên Android.
- **Vị trí** · Thay đổi quyền của ứng dụng.
- **Giới hạn** · Không phải quy trình khôi phục máy hoặc iOS.
- Hỗ trợ ý hẹp ở [K36](../02-claims/review.md#k36)

## G14

**[Nhận ra và tránh các âm mưu lừa đảo phi kỹ thuật bao gồm tin nhắn lừa đảo, cuộc gọi hỗ trợ giả mạo và các hành vi lừa đảo khác](https://support.apple.com/vi-vn/102568)** · Apple · APPLE · VI

- **LIMIT_PRODUCT** · Không chia sẻ mã hoặc nhập mã trên trang do người khác chuyển hướng.
- **Vị trí** · Các bước tránh lừa đảo nhắm vào tài khoản Apple.
- **Giới hạn** · Không suy rằng mọi mã là Apple.
- Hỗ trợ ý hẹp ở [K31](../02-claims/review.md#k31) · [K32](../02-claims/review.md#k32) · [K33](../02-claims/review.md#k33) · Chỉ là đầu mối ở [K11](../02-claims/review.md#k11) · [K35](../02-claims/review.md#k35)

## G15

**[Protect yourself from online scams and attacks](https://support.microsoft.com/en-us/support/protect-yourself-from-online-scams-and-attacks)** · Microsoft · MICROSOFT · EN

- **LIMIT_PRODUCT** · Bảo vệ tài khoản và rà thiết bị Windows sau hỗ trợ giả.
- **Vị trí** · Khuyến cáo khi đã tương tác với hỗ trợ giả.
- **Giới hạn** · Không tự xóa dữ liệu, không áp nguyên quy trình cho điện thoại.
- Hỗ trợ ý hẹp ở [K30](../02-claims/review.md#k30) · [K35](../02-claims/review.md#k35) · Chỉ là đầu mối ở [K36](../02-claims/review.md#k36)

## G16

**[Crypto scams](https://moneysmart.gov.au/financial-scams/crypto-scams)** · Moneysmart, ASIC · ASIC · EN

- **LIMIT_PATTERN** · Cảnh giác tiếp cận lần hai và liên hệ nơi xử lý giao dịch số.
- **Vị trí** · Recovery và Contact your bank or crypto platform.
- **Giới hạn** · Không bảo đảm thu hồi hoặc coi nền tảng là ngân hàng.
- Hỗ trợ ý hẹp ở — · Chỉ là đầu mối ở [K28](../02-claims/review.md#k28)

<a id="excluded"></a>

## Tạm giữ và loại khỏi tham chiếu

| Địa chỉ đã kiểm | Quyết định | Lý do |
|---|---|---|
| [S1 · thads.moj.gov.vn](https://thads.moj.gov.vn/haugiang/noidung/tintuc/Lists/HoatDongCuaCuc/Attachments/190/C%E1%BA%A8M%20NANG%20NH%E1%BA%ACN%20DI%E1%BB%86N%20L%E1%BB%AAA%20%C4%90%E1%BA%A2O%20TR%E1%BB%B0C%20TUY%E1%BA%BEN.pdf#page=5) | HOLD | HEAD 403, không đọc được cẩm nang. Chưa có đoạn nào được dùng. |
| [X01 · consumer.ftc.gov](https://consumer.ftc.gov/consumer-alerts/2024/12/task-scams-create-illusion-making-money) | HOLD | GET 403 khi kiểm bài về nhiệm vụ. Không suy ra nội dung từ tiêu đề. |
| [X02 · www.vietcombank.com.vn](https://www.vietcombank.com.vn/vi-VN/Trang-thong-tin-dien-tu/canh-bao-rui-ro) | REJECT | Chuyển tới Error 404 dù trạng thái cuối 200. Loại địa chỉ này, giữ riêng S2. |
| [X03 · support.google.com](https://support.google.com/accounts/answer/10130420?hl=vi) | REJECT | Nội dung cuối là ứng dụng được liên kết, không chứng minh cách xử lý OTP. |
| [X04 · dichvucong.gov.vn](https://dichvucong.gov.vn/p/home/dvc-trang-chu.html) | REJECT | Trang chủ không có đoạn kiểm được về tra cứu hồ sơ. Không đủ cho K05. |
| [X05 · www.fca.org.uk](https://www.fca.org.uk/consumers/recovery-room-scams) | HOLD | GET 403, trang kiểm tra truy cập. Không dùng làm chứng cứ. |
| [X06 · www.scamwatch.gov.au](https://www.scamwatch.gov.au/what-to-do-if-youve-been-scammed) | HOLD | GET 403. Không ghi nguồn này làm bằng chứng thay nguồn đã đọc. |
