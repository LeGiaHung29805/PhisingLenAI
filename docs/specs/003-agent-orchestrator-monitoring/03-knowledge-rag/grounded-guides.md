# 12 nhóm, 24 hướng dẫn bám theo lời vừa xác nhận

[Thẻ máy đọc](grounded-guides.json) · [Nguồn thực](snapshots.md) · [Từ điển đề xuất](context-lexicon.json) · [Bộ kiểm](../05-evaluation/guide-replay.md)

Đây là thẻ soạn mới trong kho nháp. Tình huống là câu giả lập, không phải phát ngôn của nạn nhân. Câu trả lời minh họa phần ghép của Agent sau khi chủ xác nhận cả hai ý đúng phạm vi. Lời khai và hành động do người biên soạn kết hợp, không gán toàn bộ lời khuyên cho cơ quan được dẫn. Dòng nguồn chỉ giải thích bối cảnh. Với CONTRAST_ONLY chỉ dùng để rà đối chứng, không hiển thị như chứng cứ của vụ việc.

## 01 · Ngân hàng và ví điện tử · BANK

**Người dùng hỏi** “Tôi thấy lệnh lạ thì phải làm gì nếu chưa đưa mã?”

**Xác nhận ban đầu** “Tôi không tạo giao dịch này, chưa đưa mã cho ai.”

> Bạn không tạo lệnh và chưa đưa mã cho người liên hệ. Đừng duyệt lệnh hoặc đưa mã. Hãy kiểm tra hoạt động tài khoản trong ứng dụng bạn tự mở.

K01 · `Q19_UNSOLICITED + Q14_NOT_DONE` · [EX011 · bidv.com.vn](https://bidv.com.vn/bidv/ca-nhan/thong-bao/thay-doi-mang-luoi/tong-hop-canh-bao-lua-dao-va-huong-dan-giao-dich-an-toan) · khối 44. BIDV khuyến nghị không cung cấp mật khẩu hay mã xác thực cho người khác.

**Đính chính đã xác nhận** “Tôi xem lại tin đã gửi, đúng là tôi đưa mã đó cho người gọi rồi.”

> Bạn không tạo lệnh nhưng đã chia sẻ thông tin xác thực. Dừng chia sẻ thêm. Liên hệ ngân hàng ngay qua kênh chính thức để yêu cầu bảo vệ tài khoản và kiểm tra giao dịch.

K02 · `Q19_UNSOLICITED + Q14_DONE` · [VN023 · vietcombank.com.vn](https://vietcombank.com.vn/vi-VN/KHCN/Danh-sach-nguyen-tac-GDAT/new-khcn-nguyen-tac-giao-dich-an-toan-vcb-digibank) · khối 89, 93. Vietcombank hướng dẫn khóa dịch vụ và liên hệ ngân hàng khi nghi bị lừa.

**Khi Q19 chưa rõ.** Chưa xác định được ai tạo lệnh. Nếu bạn không nhận ra giao dịch, đừng duyệt. Hãy kiểm tra hoạt động trong ứng dụng ngân hàng.

**Ca không tự suy.** “Bạn tôi mới là người không tạo lệnh, tôi chỉ đọc lại chuyện của bạn.” Không ghi sự việc của người khác thành của người hỏi.

## 02 · Giao hàng và bưu kiện · DELIVERY

**Người dùng hỏi** “Có đơn thật thì tin nhắn thu thêm có đáng tin không?”

**Xác nhận ban đầu** “Mã đúng kiện đang đợi, còn phí giao lại chỉ có trong SMS.”

> Đơn đúng là của bạn, nhưng bạn chỉ thấy khoản thu thêm trong tin nhắn. Hãy đối chiếu riêng khoản phí với đơn vị vận chuyển qua kênh tự tìm.

K03 · `Q21_MATCH + Q22_MESSAGE_ONLY` · [EX003 · angiang.vnpost.vn](https://angiang.vnpost.vn/bai-viet/thong-bao/chu-y-cac-trang-gia-mao-buu-dien-viet-nam) · khối 21, 22. Bưu điện cảnh báo yêu cầu chuyển khoản và xác nhận đơn từ kênh lạ.

**Đính chính đã xác nhận** “À tôi nhìn sót một số, mã trên tin khác kiện của tôi.”

> Bạn đang chờ một đơn khác. Phí giao lại chỉ xuất hiện trong tin nhắn. Đừng gắn yêu cầu đó với đơn đang chờ. Hãy tra lại mã kiện qua kênh của bên vận chuyển.

K04 · `Q21_DIFFERENT + Q22_MESSAGE_ONLY` · [EX013 · conganthanhhoa.gov.vn](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/canh-giac-thu-doan-gia-mao-buu-dien-viet-nam-yeu-cau-cap-nhat-dia-chi-giao-hang2.html) · khối 90, 92. Tin yêu cầu sửa địa chỉ bưu gửi có thể dẫn sang nơi thu thập dữ liệu.

**Khi Q21 chưa rõ.** Chưa xác định được đúng bưu gửi. Hãy so mã kiện trên đơn gốc trước khi xử lý yêu cầu thu thêm.

**Ca không tự suy.** “Tôi đọc ví dụ người ta bị đòi phí qua SMS chứ không nhận tin nào.” Không ghi sự việc của người khác thành của người hỏi.

## 03 · Dịch vụ công, thuế và định danh · PUBLIC

**Người dùng hỏi** “Mới tải tệp mà chưa cài thì cần làm gì?”

**Xác nhận ban đầu** “Tệp cài họ nhắn riêng mình tải xuống rồi, chưa cài.”

> Bạn chỉ mới tải tệp cài đặt gửi riêng, chưa cài. Đừng mở tệp. Hãy tự tìm hướng dẫn từ cơ quan tiếp nhận thủ tục.

K05 · `Q24_FILE + Q15_DOWNLOADED` · [EX021 · baochinhphu.vn](https://baochinhphu.vn/canh-bao-nhung-thu-doan-lua-dao-moi-lien-quan-den-bhxh-bhyt-102261012160951962.htm) · khối 15, 16. Cảnh báo về tệp gửi riêng yêu cầu cài và cấp quyền truy cập.

**Đính chính đã xác nhận** “Tôi vừa kiểm tra danh sách ứng dụng, tệp kia cài xong rồi.”

> Bạn đã cài ứng dụng từ tệp gửi riêng. Dừng thao tác trong ứng dụng đó. Dùng thiết bị khác để đối chiếu với cơ quan qua kênh chính thức. Nếu có liên quan tài khoản ngân hàng, hãy báo ngân hàng.

K06 · `Q24_FILE + Q15_DONE` · [EX018 · thanglong.baochinhphu.vn](https://thanglong.baochinhphu.vn/canh-bao-bi-lua-dao-khi-cai-dat-phan-mem-dich-vu-cong-gia-mao-103240718180910412.htm) · khối 10, 12, 18. Có cảnh báo mạo danh cán bộ yêu cầu cài phần mềm dịch vụ công.

**Khi Q15 chưa rõ.** Chưa rõ ứng dụng chỉ được tải về hay đã cài. Dừng thao tác với tệp hoặc ứng dụng cho đến khi kiểm tra được trạng thái.

**Ca không tự suy.** “Tôi đọc bài về người tải tệp cài giả, máy tôi không tải gì.” Không ghi sự việc của người khác thành của người hỏi.

## 04 · Tuyển dụng và cộng tác viên · JOB

**Người dùng hỏi** “Chưa chuyển khoản ứng có nên tiếp tục nhận việc?”

**Xác nhận ban đầu** “Bên tuyển bảo ứng vốn, mình chưa chuyển đồng nào.”

> Bên tuyển yêu cầu ứng tiền để nhận việc. Bạn chưa chuyển. Tạm dừng nộp tiền và kiểm tra vị trí tuyển dụng trực tiếp với đơn vị đăng tuyển.

K07 · `Q25_REQUIRED + Q13_NOT_DONE` · [VN064 · blog.topcv.vn](https://blog.topcv.vn/canh-bao-mao-danh-topcv-tuyen-dung-cong-tac-vien-lam-viec-thoi-vu/) · khối 15, 22. TopCV khuyến nghị đối chiếu tin tuyển dụng và tránh chuyển tiền.

**Đính chính đã xác nhận** “Tôi nói chưa trả hết, thực ra có chuyển một phần tiền ứng.”

> Bạn đã trả một phần khoản ứng mà bên tuyển yêu cầu. Đừng trả nốt để nhận việc. Lưu nội dung giao việc và biên nhận, liên hệ bên thanh toán để kiểm tra khoản đã trả.

K08 · `Q25_REQUIRED + Q13_PARTIAL` · [EX009 · conganthanhhoa.gov.vn](https://conganthanhhoa.gov.vn/phong-chong-toi-pham/thong-bao-tim-chu-so-huu-phuong-tien/canh-giac-thu-doan-lua-dao-tuyen-dung-cong-tac-vien-online-.html) · khối 93. Yêu cầu ứng tiền trước khi bắt đầu việc là dấu hiệu cần thận trọng.

**Khi Q13 chưa rõ.** Chưa rõ khoản ứng này có liên quan đến việc đang xét hay không. Đừng chuyển thêm để thử nhiệm vụ.

**Ca không tự suy.** “Mình đọc cảnh báo tuyển dụng có cọc, chưa hề đi ứng tuyển.” Không ghi sự việc của người khác thành của người hỏi.

## 05 · Mua bán và hoàn tiền trên sàn · SHOP

**Người dùng hỏi** “Tôi yêu cầu hoàn từ đơn gốc thì xem ở đâu?”

**Xác nhận ban đầu** “Tôi mua hàng, đang đợi hoàn, chọn hoàn trong đơn trên sàn.”

> Bạn là người mua đang chờ hoàn tiền, được hướng dẫn từ đơn trên sàn. Hãy theo dõi trạng thái và điều kiện hoàn trong đơn mua gốc.

K09 · `Q28_BUYER + Q27_ORDER_PAGE` · [VN006 · moit.gov.vn](https://moit.gov.vn/tin-tuc/thi-truong-nuoc-ngoai/luu-y-khi-tien-hanh-cac-giao-dich-thuong-mai-dien-tu2.html) · khối 107. Điều kiện đổi trả và hoàn tiền cần được kiểm tra trên trang mua hàng.

**Đính chính đã xác nhận** “Đính chính, trang hoàn tiền mở từ link shop gửi ngoài sàn.”

> Bạn là người mua đang chờ hoàn tiền, nhưng được hướng sang trang ngoài sàn. Hãy quay về đơn mua gốc để hỏi hỗ trợ về khoản hoàn. Đừng nhập thêm dữ liệu ở trang riêng.

K10 · `Q28_BUYER + Q27_OUTSIDE` · [EX005 · www.agribank.com.vn](https://www.agribank.com.vn/vn/ve-agribank/tin-tuc-su-kien/tin-ve-agribank/agribank-thong-bao/canh-bao-lua-dao-khi-giao-dich-ngan-hang-dien-tu-va-the) · khối 17, 21. Có cảnh báo về website mô phỏng sàn và yêu cầu thông tin cá nhân.

**Khi Q27 chưa rõ.** Chưa xác định được kênh hoàn tiền. Hãy mở lịch sử mua hàng trực tiếp để kiểm tra trạng thái của đúng đơn.

**Ca không tự suy.** “Tôi đang đọc hướng dẫn trả hàng hộ đồng nghiệp.” Không ghi sự việc của người khác thành của người hỏi.

## 06 · Mạng xã hội và bình chọn · SOCIAL

**Người dùng hỏi** “Người quen xác nhận có nhờ thì có đăng nhập được không?”

**Xác nhận ban đầu** “Gọi lại bạn xác nhận có nhờ, nhưng trang bắt đăng nhập mạng xã hội.”

> Người quen xác nhận có nhờ bình chọn. Trang vẫn đòi đăng nhập tài khoản khác. Việc họ có nhờ chưa xác minh nơi nhận mật khẩu. Hãy kiểm tra trang của ban tổ chức trước khi đăng nhập.

K11 · `Q29_REQUIRED + Q30_AGREE` · [VN060 · help.zalo.me](https://help.zalo.me/huong-dan/chuyen-muc/bao-mat-va-rieng-tu/an-toan-hon-khi-quet-ma-qr-dang-nhap-tren-zalo/) · khối 146, 147, 151. Zalo lưu ý yêu cầu quét mã để bình chọn có thể liên quan đăng nhập trên thiết bị lạ.

**Đính chính đã xác nhận** “Nãy là người nhắn tự nhận thôi. Tôi vừa gọi bạn thật, bạn nói không hề nhờ.”

> Bạn đã liên hệ riêng và người quen phủ nhận lời nhờ. Trang lại yêu cầu đăng nhập. Dừng đăng nhập ở trang đó và báo cho người quen về lời nhờ mạo danh.

K12 · `Q29_REQUIRED + Q30_DENIED` · [EX014 · cttdt.danangportal.gov.vn](https://cttdt.danangportal.gov.vn/vi/web/dng/w/canh-giac-voi-lua-dao-mao-danh-gui-link-binh-chon-thi-truc-tuyen-i) · khối 19, 23. Cảnh báo mạo danh để gửi liên kết bình chọn thu thông tin đăng nhập.

**Khi Q30 chưa rõ.** Chưa xác minh được người nhờ. Hãy dùng kênh liên hệ đã biết và tạm dừng đăng nhập qua liên kết.

**Ca không tự suy.** “Có người kể bạn họ nhờ bình chọn, còn mình không được nhờ.” Không ghi sự việc của người khác thành của người hỏi.

## 07 · Học bổng và đào tạo · EDU

**Người dùng hỏi** “Chương trình có thật rồi thì gửi ảnh ở đâu?”

**Xác nhận ban đầu** “Trường bảo có học bổng này, em mới chụp giấy tờ chưa gửi.”

> Trường xác nhận có chương trình. Ảnh giấy tờ của bạn mới được chuẩn bị. Hãy kiểm tra riêng nơi nhận hồ sơ với trường trước khi tải ảnh lên.

K13 · `Q31_CONFIRMED + Q32_LOCAL` · [VN041 · vnu.edu.vn](https://vnu.edu.vn/canh-bao-hien-tuong-mao-danh-dhqghn-de-lua-dao-trung-tuyen-chuong-trinh-trao-doi-sinh-vien-post40322.html) · khối 171, 172. ĐHQGHN khuyến cáo xác minh qua đơn vị đào tạo trước khi gửi thông tin.

**Đính chính đã xác nhận** “Ảnh đó tôi đã gửi đi lúc sáng, không còn chỉ ở máy nữa.”

> Trường xác nhận có chương trình và bạn đã gửi ảnh giấy tờ. Việc trường có chương trình chưa xác minh nơi nhận ảnh. Dừng gửi thêm và liên hệ trường để kiểm tra địa chỉ đã nhận hồ sơ.

K14 · `Q31_CONFIRMED + Q32_SENT` · [EX020 · fbm.neu.edu.vn](https://fbm.neu.edu.vn/thong-bao-canh-bao-sinh-vien-neu-tranh-bi-lua-dao-qua-khong-gian-mang/) · khối 58, 59. NEU lưu ý kiểm tra nguồn liên hệ và bảo vệ thông tin định danh.

**Khi Q32 chưa rõ.** Chưa rõ nơi nhận đã có ảnh hay chưa. Đừng gửi lại chỉ để thử. Hãy kiểm tra trạng thái hồ sơ với trường.

**Ca không tự suy.** “Bạn cùng lớp đã chụp hồ sơ còn tôi chỉ hỏi hộ.” Không ghi sự việc của người khác thành của người hỏi.

## 08 · Đặt phòng và du lịch · TRAVEL

**Người dùng hỏi** “Có phòng thật thì sao lại cần chuyển cọc lần hai?”

**Xác nhận ban đầu** “Lễ tân xác nhận có phòng của tôi, phía nhắn tin đòi cọc lại.”

> Cơ sở lưu trú tìm thấy đặt phòng, nhưng bạn lại được yêu cầu cọc lần nữa. Hãy đối chiếu khoản cọc đầu trực tiếp với cơ sở. Đừng chuyển thêm chỉ vì mã đặt phòng có thật.

K15 · `Q33_FOUND + Q34_REPEAT` · [EX006 · conganthanhhoa.gov.vn](https://conganthanhhoa.gov.vn/phong-chong-toi-pham/quan-ly-hanh-chinh-ve-trat-tu-xa-hoi/canh-bao-thu-doan-lua-dao-dat-phong-khach-san-trong-dip-nghi-he.html) · khối 102, 103. Công an khuyến nghị kiểm tra kênh đặt phòng và người nhận cọc.

**Đính chính đã xác nhận** “Lễ tân tra lại đúng mã của tôi rồi, không tìm thấy phòng.”

> Nơi lưu trú không tìm thấy đặt phòng và bạn đang bị yêu cầu chuyển cọc lại. Dừng khoản chuyển tiếp. Giữ biên nhận cọc đầu và trao đổi với cơ sở qua kênh bạn tự tìm.

K16 · `Q33_ABSENT + Q34_REPEAT` · [EX015 · danangportal.gov.vn](https://danangportal.gov.vn/web/dng/luu-tru/-/canh-giac-trang-dat-phong-gia-mao) · khối 7, 11. SSI cảnh báo mạo danh để mời nạp tiền.

**Khi Q33 chưa rõ.** Chưa xác định được mã đặt chỗ đang nói tới. Hãy tách từng mã và đối chiếu khoản đặt cọc với cơ sở lưu trú.

**Ca không tự suy.** “Bạn tôi kể chuyện phải cọc lại, tôi chưa đặt phòng.” Không ghi sự việc của người khác thành của người hỏi.

## 09 · Đầu tư và rút tiền · INVEST

**Người dùng hỏi** “Tiền chưa về mà phải nộp phí riêng có nên nộp?”

**Xác nhận ban đầu** “Trên web ghi rút xong, ngân hàng chưa nhận được gì, họ đòi chuyển phí mới rút.”

> Khoản rút chỉ hiện trên trang. Bạn còn được yêu cầu chuyển phí riêng. Tạm dừng nộp phí. Đối chiếu tiền thực nhận ở tài khoản của mình và lưu yêu cầu thu phí.

K17 · `Q35_DISPLAY + Q36_TRANSFER` · [EX002 · thanglong.chinhphu.vn](https://thanglong.chinhphu.vn/canh-giac-voi-app-lua-dao-dau-tu-chung-khoan-tren-khong-gian-mang-103230518155457787.htm) · khối 12, 17. Home Credit cảnh báo thủ đoạn đòi tiền để hồ sơ được duyệt.

**Đính chính đã xác nhận** “Tôi đọc lại rồi, họ chỉ ghi biểu phí chứ không yêu cầu nộp riêng.”

> Bạn mới thấy thông tin khoản rút trên trang và chỉ đang xem biểu phí. Chưa có căn cứ nói bạn bị yêu cầu chuyển phí riêng. Hãy kiểm tra tiền thực nhận độc lập với số dư trên trang.

K18 · `Q35_DISPLAY + Q36_INFO` · [EX001 · www.ssi.com.vn](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/khuyen-cao-cac-hinh-thuc-mao-danh-ssi-lua-dao-khach-hang) · khối 23, 24. SSI cảnh báo mạo danh để mời nạp tiền. Tình huống chỉ niêm yết phí chưa cho thấy có lời mời như vậy.

**Khi Q36 chưa rõ.** Chưa phân biệt được phí niêm yết với yêu cầu chuyển tiền riêng. Đối chiếu điều kiện rút trước khi nộp thêm.

**Ca không tự suy.** “Tôi đọc ví dụ có người bị treo tiền trên sàn, tôi không tham gia.” Không ghi sự việc của người khác thành của người hỏi.

## 10 · Vay trực tuyến và giải ngân · LOAN

**Người dùng hỏi** “Tôi có nộp đơn mà mới báo duyệt thì đã giải ngân chưa?”

**Xác nhận ban đầu** “Đúng là mình đăng ký vay, họ báo duyệt rồi mà tiền chưa về.”

> Bạn tự đăng ký khoản vay nhưng mới nhận thông báo, chưa thấy tiền vào. Hãy tự kiểm tra trạng thái giải ngân với đơn vị cho vay. Đừng chuyển tiền để được duyệt dựa trên tin nhắn.

K19 · `Q37_MY_REQUEST + Q38_NOTICE` · [VN039 · www.homecredit.vn](https://www.homecredit.vn/blog/canh-bao-gia-mao-website-home-credit-and-cach-phong-tranh) · khối 12, 22. Home Credit cảnh báo tình huống yêu cầu chuyển tiền để được duyệt vay.

**Đính chính đã xác nhận** “Tôi có hỏi lãi nhưng không đăng ký khoản vay này.”

> Bạn không đăng ký khoản vay này. Bạn mới nhận thông báo và chưa thấy tiền vào. Đừng xác nhận hồ sơ qua tin nhắn. Nếu cần đối chiếu, hãy tự tìm kênh của đơn vị được nêu tên.

K20 · `Q37_NOT_MINE + Q38_NOTICE` · [EX011 · bidv.com.vn](https://bidv.com.vn/bidv/ca-nhan/thong-bao/thay-doi-mang-luoi/tong-hop-canh-bao-lua-dao-va-huong-dan-giao-dich-an-toan) · khối 22. Có cảnh báo mạo danh nhân viên và làm giả hồ sơ giải ngân.

**Khi Q37 chưa rõ.** Chưa rõ thông báo thuộc hồ sơ nào. Hãy đối chiếu trực tiếp với đơn vị cho vay trước khi xác nhận thông tin.

**Ca không tự suy.** “Chị tôi vay rồi nhận thông báo, còn tôi không liên quan.” Không ghi sự việc của người khác thành của người hỏi.

## 11 · Quà tặng và trúng thưởng · REWARD

**Người dùng hỏi** “Tôi không dự mà họ đòi phí thì làm sao?”

**Xác nhận ban đầu** “Chẳng dự gì mà họ báo trúng, đòi phí nhận giải trước.”

> Bạn chưa tham gia chương trình nhưng lại được yêu cầu trả phí nhận giải. Đừng chuyển phí. Tự tìm thông báo của đơn vị tổ chức để kiểm tra thể lệ.

K21 · `Q39_NO_ENTRY + Q40_PAY_FIRST` · [EX004 · xaydungchinhsach.chinhphu.vn](https://xaydungchinhsach.chinhphu.vn/canh-bao-8-thu-doan-gia-danh-de-lua-dao-chiem-doat-tai-san-qua-mang-vien-thong-internet-mang-xa-hoi-119220808233220564.htm) · khối 5. Có tình huống mạo danh nhà mạng yêu cầu nộp phí để nhận thưởng.

**Đính chính đã xác nhận** “À tôi tìm được phiếu, tôi có tham gia chương trình này.”

> Bạn có tham gia chương trình, nhưng còn bị yêu cầu trả trước để nhận giải. Tạm dừng chuyển tiền. Kiểm tra điều kiện nhận thưởng trong thể lệ gốc qua kênh của ban tổ chức.

K22 · `Q39_ENTERED + Q40_PAY_FIRST` · [EX010 · conganthanhhoa.gov.vn](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/cong-an-tinh-thanh-hoa-triet-pha-duong-day-lua-dao-bang-hinh-thuc-thong-bao-trung-thuong.html) · khối 98, 100. Có vụ lợi dụng thông báo trúng thưởng để đặt thêm điều kiện chi tiền.

**Khi Q39 chưa rõ.** Chưa xác định được đợt dự thưởng. Hãy đối chiếu thể lệ của đúng chương trình trước khi trả phí nhận quà.

**Ca không tự suy.** “Tôi đọc cảnh báo có người chưa dự mà nhận tin trúng, không phải tôi.” Không ghi sự việc của người khác thành của người hỏi.

## 12 · Dịch vụ hỗ trợ lấy lại tiền · RECOVERY

**Người dùng hỏi** “Người lạ bảo ứng tiền để lấy lại khoản cũ có nên thử?”

**Xác nhận ban đầu** “Có người tự nhắn bảo lấy lại tiền giúp, bắt mình ứng phí trước.”

> Bên hỗ trợ tự liên hệ và yêu cầu ứng tiền để lấy lại khoản đã mất. Đừng nộp phí thu hồi. Lưu yêu cầu mới riêng với chứng từ của lần mất tiền trước.

K23 · `Q41_INBOUND + Q42_ASKED` · [VN018 · conganthanhhoa.gov.vn](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/cong-an-thanh-pho-thanh-hoa-canh-bao-thu-doan-lua-dao-ho-tro-lay-lai-tien-bi-lua-dao-tren-mang-xa-hoi.html) · khối 92, 95. Có tình huống tiếp cận nạn nhân rồi đòi tiền để xử lý hồ sơ thu hồi.

**Đính chính đã xác nhận** “Tôi kiểm tra lại, chính tôi nhắn nhờ họ trước.”

> Bạn chủ động tìm bên hỗ trợ, sau đó họ yêu cầu trả phí trước. Việc bạn tìm đến họ chưa xác nhận tư cách của họ. Hãy dừng chuyển phí và đối chiếu qua cơ quan tiếp nhận trình báo.

K24 · `Q41_SELF + Q42_ASKED` · [VN020 · xaydungchinhsach.chinhphu.vn](https://xaydungchinhsach.chinhphu.vn/canh-giac-voi-dich-vu-lay-lai-tien-dang-bi-treo-tren-mang-de-khong-bi-lua-dao-lan-2-119231223140919045.htm) · khối 9, 10. Cảnh báo về yêu cầu ứng phí dịch vụ và tiếp tục chuyển thêm tiền.

**Khi Q41 chưa rõ.** Chưa rõ ai liên hệ trước. Tạm dừng ứng phí và kiểm tra tư cách của bên nhận xử lý.

**Ca không tự suy.** “Bản tin kể có người lạ chủ động đòi phí, không ai liên hệ tôi.” Không ghi sự việc của người khác thành của người hỏi.
