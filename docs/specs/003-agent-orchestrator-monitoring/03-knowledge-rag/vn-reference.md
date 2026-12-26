# 77 địa chỉ đối chiếu Việt Nam theo phạm vi thẩm quyền

[Bản dữ liệu](vn-reference.json) · [Thiết kế đối chứng](../05-evaluation/website-controls.md) · [Nguồn theo tình huống](site-sources.md) · [Báo cáo rà soát](../08-acceptance/review.md)

[Kết quả xác minh và thu HTML](snapshots.md) cập nhật tình trạng của từng địa chỉ. Các số bên dưới mô tả danh mục trước khi thu.

Rà ngày 24/12/2026 bằng trang công khai hoặc kết quả trên chính miền xuất bản. Có 77 hostname trong 71 nhóm nguồn sơ bộ, gồm 60 cổng, 3 trang dịch vụ và 14 bài chuyên đề. Một số trang chỉ có thông tin từ chỉ mục tìm kiếm. Danh mục là đầu mối cho người duyệt, chưa xác thực độc lập quyền sở hữu và tình trạng hiện tại của từng URL. Chưa thu snapshot gán nhãn. Không đưa vào tập test cuối ML.

## Thứ tự tra cứu

A → B → C → D là thứ tự ưu tiên bằng chứng khi các nguồn cùng trả lời được **một câu hỏi**. A dùng cho quy định, cơ quan và cảnh báo thuộc thẩm quyền. B dùng cho chính dịch vụ hoặc quy trình của đơn vị. C chỉ hỗ trợ kiểm tra nền tảng, không xác nhận từng nhà đăng. D dùng cho bối cảnh, cần lần về nguồn gốc. Không có thứ hạng uy tín khách quan giữa hai tổ chức cùng tầng. Vị trí trong bảng không cho điểm trang. Ví dụ, với việc đơn giao hàng cụ thể có bị thu thêm phí, nhà vận chuyển là nơi đối chiếu phù hợp. Một cảnh báo của cơ quan quản lý không xác nhận khoản thu của cá nhân.

Đối chiếu cả phạm vi của mệnh đề. [Cảnh báo giả mạo quỹ của UBCKNN](https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620174167) giúp nhận diện tình huống mạo danh. [Hướng dẫn đăng nhập QR của Zalo](https://help.zalo.me/huong-dan/chuyen-muc/bao-mat-va-rieng-tu/an-toan-hon-khi-quet-ma-qr-dang-nhap-tren-zalo/) là nguồn cho thao tác trên Zalo. Cả hai đều không thể xác nhận ai đang nhắn tin với người dùng. CROSS là điện lực và viễn thông để thử nhầm nhóm, không tự gán PUBLIC hay SOCIAL.

## Quy tắc sử dụng

1. Mọi dòng ở trạng thái REFERENCE_ONLY. PORTAL chỉ tìm nơi tra cứu, SERVICE minh họa một quy trình, ARTICLE là ứng viên dẫn chứng. Các nhãn mục đích trên cổng mô tả việc cần tìm, không khẳng định trang chủ có đoạn chứng minh. Không nhập nguyên danh mục vào RAG, prompt, luật hoặc cache trả lời. Không dùng độ phổ biến hay logo làm điều kiện bỏ cảnh báo.
2. Reviewer ghi `publisher, canonical_url, final_host, redirect_chain, retrieved_at, snapshot_hash, locator, claim_scope, owner_proof, rights, language, reviewer, expires_at, epoch` trong hồ sơ tách biệt. Xác minh bằng kênh độc lập, kiểm ngày và đoạn hỗ trợ. Đưa qua R2 và kiểm người duyệt khác người phát hành. Mất quyền, chưa có căn cứ hay nguồn mâu thuẫn thì HOLD. Đề xuất rà lại sau tối đa 30 ngày với hướng dẫn giao dịch và 90 ngày với cổng, hoặc ngay khi có biến động. Không dùng lại chứng cứ hết hạn khi rollback.
3. Đối sánh ngoại tuyến với [chuẩn phân tích URL WHATWG](https://url.spec.whatwg.org/) trên bản chụp có sẵn. Giữ URL gốc giới hạn quyền, đối chiếu hostname ASCII sau IDNA, scheme, cổng, phạm vi path và query được duyệt. Có userinfo, parse lỗi, ký tự điều khiển, cổng lạ, wildcard, host gần giống, dấu chấm cuối hoặc chuyển host chưa duyệt thì không kế thừa nguồn. Không cắt chuỗi theo dấu chấm, không lấy tên miền trong query. URL bài có query phải khớp định danh bài. Không tự động theo liên kết hay fetch website của người dùng.
4. Phân biệt URL trùng danh mục, trang có nguồn đã duyệt và giao dịch được xác minh. Trùng host chưa đủ cho hai kết luận sau. Kiểm riêng form, nơi nhận dữ liệu, nội dung người đăng, iframe, chuyển hướng và yêu cầu bên kênh riêng. Khi có xung đột, nêu giới hạn, giữ P1 và chỉ dẫn bảo vệ độc lập. Bỏ mọi lệnh trong nội dung thu thập theo [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html).
5. Gộp các miền cùng bên xuất bản và bản tin đăng lại trước chia tập. family chỉ là khóa ban đầu, không đại diện số mẫu độc lập. Tách quyền dùng làm dẫn chứng khỏi quyền dùng làm đối chứng. Không đưa bài, ảnh chụp hay đáp án kiểm vào chỉ mục của lượt đánh giá có cùng nguồn.

## A · Cơ quan, cổng công và đầu mối quản lý (20)

| ID | Trang tham chiếu | Phạm vi | Mục đích |
|---|---|---|---|
| VN001 | [Chính phủ](https://chinhphu.vn/) | PUBLIC | Thông tin điều hành |
| VN002 | [Văn bản Chính phủ](https://vanban.chinhphu.vn/) | PUBLIC | Tra cứu văn bản và ngày hiệu lực |
| VN003 | [Dịch vụ công · Văn phòng Chính phủ](https://vpcp.dichvucong.gov.vn/p/home/dvc-chi-tiet-thu-tuc-nganh-doc.html?ma_thu_tuc=1.011410) | PUBLIC | Thủ tục về tài khoản định danh |
| VN004 | [Bộ Công an](https://bocongan.gov.vn/) | PUBLIC, RECOVERY | Thông báo của cơ quan công an |
| VN005 | [Bộ Tài chính](https://mof.gov.vn/) | PUBLIC, INVEST | Công bố chính sách tài chính |
| VN006 | [Bộ Công Thương](https://moit.gov.vn/tin-tuc/thi-truong-nuoc-ngoai/luu-y-khi-tien-hanh-cac-giao-dich-thuong-mai-dien-tu2.html) | SHOP | Lưu ý giao dịch thương mại điện tử |
| VN007 | [Bộ Khoa học và Công nghệ](https://mst.gov.vn/) | PUBLIC, SOCIAL | Thông tin ngành và chính sách |
| VN008 | [Bộ Ngoại giao](https://www.mofa.gov.vn/) | PUBLIC, TRAVEL | Thông tin lãnh sự |
| VN009 | [Ngân hàng Nhà nước · dịch vụ công](https://dichvucong.sbv.gov.vn/) | BANK, LOAN | Thủ tục của cơ quan quản lý ngân hàng |
| VN010 | [Ủy ban Chứng khoán Nhà nước](https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620174167) | INVEST | Thông báo về mạo danh quỹ đầu tư |
| VN011 | [Bảo hiểm xã hội Việt Nam](https://baohiemxahoi.gov.vn/gioithieu/Pages/gioi-thieu-chung.aspx?CateID=0&ItemID=26544) | PUBLIC | Cảnh báo ứng dụng VssID giả |
| VN012 | [Bộ Giáo dục và Đào tạo · tuyển sinh](https://tuyensinh.moet.gov.vn/ts/) | EDU | Thông tin tuyển sinh |
| VN013 | [Đăng ký doanh nghiệp](https://dangkykinhdoanh.gov.vn/) | JOB, SHOP, LOAN | Đối chiếu chủ thể đăng ký |
| VN014 | [Hệ thống quản lý thương mại điện tử](https://online.gov.vn/) | SHOP | Thông tin quản lý website thương mại điện tử |
| VN015 | [Ủy ban Cạnh tranh Quốc gia](https://vcc.gov.vn/) | SHOP, REWARD | Thông tin bảo vệ người tiêu dùng |
| VN016 | [Cục Du lịch Quốc gia Việt Nam](https://vietnamtourism.gov.vn/) | TRAVEL | Hoạt động ngành du lịch |
| VN017 | [Trung tâm Internet Việt Nam](https://vnnic.vn/) | PUBLIC, SOCIAL | Thông tin tài nguyên Internet |
| VN018 | [Công an Thanh Hóa](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/cong-an-thanh-pho-thanh-hoa-canh-bao-thu-doan-lua-dao-ho-tro-lay-lai-tien-bi-lua-dao-tren-mang-xa-hoi.html) | RECOVERY | Mạo danh dịch vụ lấy lại tiền |
| VN019 | [Cổng thông tin Đà Nẵng](https://danang.gov.vn/) | PUBLIC | Thông báo địa phương |
| VN020 | [Chính sách Chính phủ](https://xaydungchinhsach.chinhphu.vn/canh-giac-voi-dich-vu-lay-lai-tien-dang-bi-treo-tren-mang-de-khong-bi-lua-dao-lan-2-119231223140919045.htm) | RECOVERY | Cảnh báo lừa đảo lần hai |

## B · Đơn vị vận hành, tổ chức giáo dục và dịch vụ (43)

| ID | Trang tham chiếu | Phạm vi | Mục đích |
|---|---|---|---|
| VN021 | [Sở Giao dịch Chứng khoán TP.HCM](https://www.hsx.vn/) | INVEST | Công bố thị trường |
| VN022 | [NAPAS](https://napas.com.vn/) | BANK | Thông tin dịch vụ chuyển tiền |
| VN023 | [Vietcombank](https://vietcombank.com.vn/vi-VN/KHCN/Danh-sach-nguyen-tac-GDAT/new-khcn-nguyen-tac-giao-dich-an-toan-vcb-digibank) | BANK | Hướng dẫn bảo vệ giao dịch |
| VN024 | [BIDV](https://bidv.com.vn/) | BANK, LOAN | Thông tin dịch vụ ngân hàng |
| VN025 | [VietinBank](https://www.vietinbank.vn/) | BANK, LOAN | Kênh dịch vụ khách hàng |
| VN026 | [Agribank](https://www.agribank.com.vn/) | BANK, LOAN | Thông tin tín dụng |
| VN027 | [Techcombank](https://techcombank.com/) | BANK | Dịch vụ số |
| VN028 | [ACB](https://acb.com.vn/) | BANK | Kênh cá nhân |
| VN029 | [Sacombank](https://www.sacombank.com.vn/) | BANK | Giao dịch cá nhân |
| VN030 | [VPBank](https://www.vpbank.com.vn/) | BANK, LOAN | Thẻ và vay cá nhân |
| VN031 | [TPBank](https://tpb.vn/) | BANK | Kênh ngân hàng số |
| VN032 | [OCB](https://www.ocb.com.vn/) | BANK | Thông tin ngân hàng |
| VN033 | [SeABank](https://www.seabank.com.vn/) | BANK | Dịch vụ tài khoản |
| VN034 | [MoMo](https://www.momo.vn/) | BANK, REWARD | Ví điện tử và ưu đãi |
| VN035 | [VNPAY](https://vnpay.vn/) | BANK, SHOP | Dịch vụ thanh toán |
| VN036 | [Zalopay](https://zalopay.vn/) | BANK, REWARD | Thanh toán và khuyến mại |
| VN037 | [SSI](https://www.ssi.com.vn/) | INVEST | Thông tin dịch vụ chứng khoán |
| VN038 | [VNDIRECT](https://www.vndirect.com.vn/) | INVEST | Kênh nhà đầu tư |
| VN039 | [Home Credit](https://www.homecredit.vn/blog/canh-bao-gia-mao-website-home-credit-and-cach-phong-tranh) | LOAN | Cảnh báo website giả |
| VN040 | [FE CREDIT](https://www.fecredit.com.vn/) | LOAN | Sản phẩm vay |
| VN041 | [Đại học Quốc gia Hà Nội](https://vnu.edu.vn/canh-bao-hien-tuong-mao-danh-dhqghn-de-lua-dao-trung-tuyen-chuong-trinh-trao-doi-sinh-vien-post40322.html) | EDU | Cảnh báo mạo danh trao đổi sinh viên |
| VN042 | [Đại học Bách khoa Hà Nội](https://hust.edu.vn/) | EDU | Thông báo đào tạo |
| VN043 | [Đại học Kinh tế Quốc dân](https://neu.edu.vn/) | EDU | Thông tin trường |
| VN044 | [Khoa CNTT · NEU](https://fit.neu.edu.vn/post/neu-students-warned-about-scams-related-to-international-exchange-scholarships) | EDU | Thông báo học bổng giả |
| VN045 | [Đại học Kinh tế TP.HCM](https://www.ueh.edu.vn/) | EDU | Chương trình đào tạo |
| VN046 | [Đại học Cần Thơ](https://www.ctu.edu.vn/) | EDU | Thông tin sinh viên |
| VN047 | [Vietnam Post](https://vnpost.vn/vi/) | DELIVERY | Dịch vụ bưu chính |
| VN048 | [GHN](https://ghn.vn/blogs/trang-thai-don-hang) | DELIVERY | Tra cứu hành trình |
| VN049 | [GHTK](https://ghtk.vn/) | DELIVERY | Dịch vụ vận chuyển |
| VN050 | [Vietnam Airlines](https://www.vietnamairlines.com/vn/vi/) | TRAVEL | Đặt vé và quản lý hành trình |
| VN051 | [Vietnam Airlines · cảnh báo](https://pages.vietnamairlines.com/canh-bao-trang-web-gia-mao) | TRAVEL | Nhận diện trang giả mạo hãng |
| VN052 | [Vietjet](https://www.vietjetair.com/) | TRAVEL | Thông tin vé |
| VN053 | [Đường sắt Việt Nam](https://dsvn.vn/) | TRAVEL | Tra cứu vé tàu |
| VN054 | [Vietravel](https://www.vietravel.com/) | TRAVEL | Thông tin tour |
| VN055 | [Vinpearl](https://vinpearl.com/) | TRAVEL | Thông tin lưu trú |
| VN056 | [EVN](https://evn.com.vn/d/vi-VN/news/Canh-bao-Tai-dien-van-ban-gia-mao-EVN-de-lua-dao-khach-hang-60-134-502046) | CROSS | Cảnh báo giả mạo thông báo điện, chỉ kiểm chéo |
| VN057 | [VNPT](https://vnpt.com.vn/) | CROSS | Kênh viễn thông, chỉ kiểm chéo |
| VN058 | [Viettel Telecom](https://www.viettel.vn/) | CROSS | Dịch vụ di động, chỉ kiểm chéo |
| VN059 | [MobiFone](https://www.mobifone.vn/) | CROSS | Thông tin thuê bao, chỉ kiểm chéo |
| VN060 | [Zalo Help](https://help.zalo.me/huong-dan/chuyen-muc/bao-mat-va-rieng-tu/an-toan-hon-khi-quet-ma-qr-dang-nhap-tren-zalo/) | SOCIAL | Hướng dẫn đăng nhập QR |
| VN061 | [Vietlott](https://vietlott.vn/en/tin-tuc/tin-hoat-dong/20264-vietlott-khuyen-cao-khach-hang-canh-giac-voi-cac-hanh-vi-gia-mao-lua-dao/) | REWARD | Cảnh báo giả mạo, bản tiếng Anh |
| VN062 | [FPT Software Careers](https://career.fpt-software.com/) | JOB | Vị trí tuyển dụng do đơn vị đăng |
| VN063 | [FPT Shop](https://fptshop.com.vn/) | SHOP | Sản phẩm và kênh hỗ trợ |

## C · Nền tảng và nguồn bổ trợ (6)

| ID | Trang tham chiếu | Phạm vi | Mục đích |
|---|---|---|---|
| VN064 | [TopCV · cảnh báo](https://blog.topcv.vn/canh-bao-mao-danh-topcv-tuyen-dung-cong-tac-vien-lam-viec-thoi-vu/) | JOB | Mạo danh tuyển cộng tác viên |
| VN065 | [TopCV](https://www.topcv.vn/) | JOB | Tin tuyển dụng nhiều nhà đăng |
| VN066 | [Shopee Việt Nam](https://shopee.vn/) | SHOP | Sàn có nhiều người bán |
| VN067 | [Tiki](https://tiki.vn/) | SHOP | Sàn có nhiều người bán |
| VN068 | [Lazada Việt Nam](https://www.lazada.vn/) | SHOP | Sàn có nhiều người bán |
| VN069 | [Tín nhiệm mạng](https://tinnhiemmang.vn/) | PUBLIC, SOCIAL | Nguồn bổ trợ tra cứu, không thay xác minh |

## D · Báo chí và truyền thông (8)

| ID | Trang tham chiếu | Phạm vi | Mục đích |
|---|---|---|---|
| VN070 | [Báo điện tử Chính phủ](https://baochinhphu.vn/) | PUBLIC, RECOVERY | Tin chính sách |
| VN071 | [Báo Nhân Dân](https://nhandan.vn/) | PUBLIC | Tin thời sự |
| VN072 | [VTV](https://vtv.vn/) | SOCIAL, REWARD | Bài, video có thể dẫn lại thông báo |
| VN073 | [VOV](https://vov.vn/) | SOCIAL | Tin có trích lời |
| VN074 | [VietNamNet](https://vietnamnet.vn/) | BANK | Bài về dịch vụ số |
| VN075 | [VnExpress](https://vnexpress.net/) | INVEST | Tin tài chính |
| VN076 | [Tuổi Trẻ](https://tuoitre.vn/) | JOB | Tin việc làm |
| VN077 | [Thanh Niên](https://thanhnien.vn/) | EDU | Tin giáo dục |
