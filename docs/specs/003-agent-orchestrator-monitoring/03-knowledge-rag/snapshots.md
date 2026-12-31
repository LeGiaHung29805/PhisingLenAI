# Nhật ký thu bản chụp VN-20261226

[Chỉ mục và dấu SHA-256](snapshot-index.json) · [24 thẻ đã biên soạn](grounded-guides.md) · [Danh mục đầu vào](vn-reference.md) · [Kiểm tra ngoại tuyến](../05-evaluation/guide-replay.md)

## Kết quả đã quan sát

Thu HTML công khai từ 13:00:36 đến 13:02:43 UTC ngày 26/12/2026 theo đồng hồ máy thu. Không đăng nhập, không chạy JavaScript hoặc gửi biểu mẫu. Chỉ lấy địa chỉ đã chọn trước, không dò liên kết trong trang. 77 URL gốc và 21 URL bổ sung là 98 đích. Bốn lượt thử lại có mã RT riêng. Số dưới đây tính một lần theo trạng thái cuối của mỗi đích. Đây là lượt thu ngoại tuyến của nhóm biên soạn, không phải job phát hành R2.

| Phạm vi | URL | HTML có bản chụp | Văn bản để rà | Ít chữ | Rà ngôn ngữ | Không lấy được |
|---|---:|---:|---:|---:|---:|---:|
| Danh mục gốc | 77 | 68 | 54 | 12 | 2 | 9 |
| Bổ sung | 21 | 21 | 21 | 0 | 0 | 0 |
| Tổng | 98 | 89 | 75 | 12 | 2 | 9 |

89 nội dung HTML có hash khác nhau trên 77 hostname tải được. Nhiều trang cùng một đơn vị hoặc trích chung một cơ quan. Không coi đây là 89 quan sát độc lập. Đã kiểm nội dung theo đoạn cho 23 bản dùng trong thẻ. Với 52 ứng viên văn bản còn lại, đã chọn [một khối đối chứng mỗi trang](../05-evaluation/block-controls.json) và gán vai trò sơ bộ. Các khối này nằm ngoài nguồn của 24 thẻ. Không có nhãn toàn trang được hai người duyệt. Chưa có quyền phát hành hoặc đưa toàn văn vào RAG.

- TEXT_CANDIDATE có tối thiểu 400 ký tự sau khi loại một số khối phi nội dung và có chữ tiếng Việt trong bản trích. Đây là ngưỡng sàng lọc của lượt này. Menu và chân trang có thể chiếm phần lớn. Chỉ chọn đoạn sau đối chiếu thủ công. THIN không đủ nội dung tĩnh. LANGUAGE_REVIEW cần kiểm lại ngôn ngữ bài chính, đặc biệt VN044 chuyển tới bài tiếng Anh.
- HOLD gồm VN003 lỗi kết nối, VN010 và VN069 hết thời gian, VN038 bị từ chối, VN057 lỗi TLS, VN059 vượt 2 MiB, VN061 trả 404. VN008 và VN055 dừng ở chuyển hướng chưa được phép. EX016 và EX017 là địa chỉ khác đã xem xét riêng, không thay nhãn hay quyền nguồn cũ. VN015 lấy được ở lần sau, file thực mang mã RT015. Không tắt kiểm chứng TLS hoặc tìm cách vượt chặn.
- Lưu cục bộ ở `data/raw/agent-vn/20261226/` ngoài Git. Mỗi `snapshot.id` ánh xạ đến `<id>.html.gz` là HTML sau giải nén HTTP rồi nén gzip để cách ly. Không mở trực tiếp bằng trình duyệt. SHA-256 tính trên byte HTML trước nén lưu trữ. `.blocks.json` là bản tạm trích đoạn, có thể chứa nội dung riêng tư, không xuất hoặc làm prompt. Chỉ mục lưu URL công khai, HTTP, thời điểm, byte, hash, số form tĩnh và thống kê. Không lưu header xác thực hay cookie trong Git. HTML khác ảnh chụp màn hình hoặc DOM sau khi chạy script.
- Kiểm quyền lưu và sử dụng riêng trước mọi tái sử dụng. Cô lập bản thô, chỉ người rà có quyền được đọc. Nếu không được phép giữ, xóa bản cục bộ và bản trích liên quan, đánh dấu mất căn cứ ở thẻ. Không tự động nhập bản thô vào sản phẩm hoặc test ML. Không sửa bản ghi cũ khi thu mới. Tạo lô mới và so lại hash, locator, hạn, phạm vi, trạng thái nguồn.
- Kiểm tĩnh xác minh URL đầu vào, kết quả giao vận và nội dung lấy được. Không xác thực pháp nhân sở hữu tên miền, không chứng nhận tên miền an toàn, không khẳng định dịch vụ còn hoạt động ở thời điểm khác. Cột URL là liên kết công khai để người có quyền rà nguồn, không phải khuyến nghị thực hiện giao dịch.

## Danh sách chi tiết

| Mã | Đích tham khảo | HTTP hoặc lý do dừng | Ký tự tĩnh | Trạng thái | Thẻ |
|---|---|---|---:|---|---|
| VN001 | [Chính phủ](https://chinhphu.vn/) | 200 | 12516 | TEXT_CANDIDATE | — |
| VN002 | [Văn bản Chính phủ](https://vanban.chinhphu.vn/) | 200 | 30003 | TEXT_CANDIDATE | — |
| VN003 | [Dịch vụ công · Văn phòng Chính phủ](https://vpcp.dichvucong.gov.vn/p/home/dvc-chi-tiet-thu-tuc-nganh-doc.html?ma_thu_tuc=1.011410) | ConnectionError | — | HOLD | — |
| VN004 | [Bộ Công an](https://bocongan.gov.vn/) | 200 | 27244 | TEXT_CANDIDATE | — |
| VN005 | [Bộ Tài chính](https://mof.gov.vn/) | 200 | 0 | THIN | — |
| VN006 | [Bộ Công Thương](https://moit.gov.vn/tin-tuc/thi-truong-nuoc-ngoai/luu-y-khi-tien-hanh-cac-giao-dich-thuong-mai-dien-tu2.html) | 200 | 16844 | TEXT_CANDIDATE | K09 |
| VN007 | [Bộ Khoa học và Công nghệ](https://mst.gov.vn/) | 200 | 9358 | TEXT_CANDIDATE | — |
| VN008 | [Bộ Ngoại giao](https://www.mofa.gov.vn/) | REDIRECT_HELD | — | HOLD | — |
| VN009 | [Ngân hàng Nhà nước · dịch vụ công](https://dichvucong.sbv.gov.vn/) | 200 | 0 | THIN | — |
| VN010 | [Ủy ban Chứng khoán Nhà nước](https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620174167) | ReadTimeout | — | HOLD | — |
| VN011 | [Bảo hiểm xã hội Việt Nam](https://baohiemxahoi.gov.vn/gioithieu/Pages/gioi-thieu-chung.aspx?CateID=0&ItemID=26544) | 200 | 3891 | TEXT_CANDIDATE | — |
| VN012 | [Bộ Giáo dục và Đào tạo · tuyển sinh](https://tuyensinh.moet.gov.vn/ts/) | 200 | 4925 | TEXT_CANDIDATE | — |
| VN013 | [Đăng ký doanh nghiệp](https://dangkykinhdoanh.gov.vn/) | 302 → 200 | 4258 | TEXT_CANDIDATE | — |
| VN014 | [Hệ thống quản lý thương mại điện tử](https://online.gov.vn/) | 200 | 0 | THIN | — |
| VN015 | [Ủy ban Cạnh tranh Quốc gia](https://vcc.gov.vn/) | 200 | 7329 | TEXT_CANDIDATE | — |
| VN016 | [Cục Du lịch Quốc gia Việt Nam](https://vietnamtourism.gov.vn/) | 200 | 1 | THIN | — |
| VN017 | [Trung tâm Internet Việt Nam](https://vnnic.vn/) | 200 | 22499 | TEXT_CANDIDATE | — |
| VN018 | [Công an Thanh Hóa](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/cong-an-thanh-pho-thanh-hoa-canh-bao-thu-doan-lua-dao-ho-tro-lay-lai-tien-bi-lua-dao-tren-mang-xa-hoi.html) | 200 | 8672 | TEXT_CANDIDATE | K23 |
| VN019 | [Cổng thông tin Đà Nẵng](https://danang.gov.vn/) | 302 → 302 → 200 | 43683 | TEXT_CANDIDATE | — |
| VN020 | [Chính sách Chính phủ](https://xaydungchinhsach.chinhphu.vn/canh-giac-voi-dich-vu-lay-lai-tien-dang-bi-treo-tren-mang-de-khong-bi-lua-dao-lan-2-119231223140919045.htm) | 200 | 9491 | TEXT_CANDIDATE | K24 |
| VN021 | [Sở Giao dịch Chứng khoán TP.HCM](https://www.hsx.vn/) | 200 | 4 | THIN | — |
| VN022 | [NAPAS](https://napas.com.vn/) | 200 | 10315 | TEXT_CANDIDATE | — |
| VN023 | [Vietcombank](https://vietcombank.com.vn/vi-VN/KHCN/Danh-sach-nguyen-tac-GDAT/new-khcn-nguyen-tac-giao-dich-an-toan-vcb-digibank) | 200 | 8014 | TEXT_CANDIDATE | K02 |
| VN024 | [BIDV](https://bidv.com.vn/) | 200 | 838 | TEXT_CANDIDATE | — |
| VN025 | [VietinBank](https://www.vietinbank.vn/) | 200 | 353 | THIN | — |
| VN026 | [Agribank](https://www.agribank.com.vn/) | 200 | 1859 | TEXT_CANDIDATE | — |
| VN027 | [Techcombank](https://techcombank.com/) | 200 | 872 | TEXT_CANDIDATE | — |
| VN028 | [ACB](https://acb.com.vn/) | 200 | 3801 | TEXT_CANDIDATE | — |
| VN029 | [Sacombank](https://www.sacombank.com.vn/) | 302 → 200 | 11220 | TEXT_CANDIDATE | — |
| VN030 | [VPBank](https://www.vpbank.com.vn/) | 200 | 119 | THIN | — |
| VN031 | [TPBank](https://tpb.vn/) | 200 | 3814 | TEXT_CANDIDATE | — |
| VN032 | [OCB](https://www.ocb.com.vn/) | 301 → 200 | 177 | THIN | — |
| VN033 | [SeABank](https://www.seabank.com.vn/) | 200 | 3822 | TEXT_CANDIDATE | — |
| VN034 | [MoMo](https://www.momo.vn/) | 200 | 8664 | TEXT_CANDIDATE | — |
| VN035 | [VNPAY](https://vnpay.vn/) | 200 | 6143 | TEXT_CANDIDATE | — |
| VN036 | [Zalopay](https://zalopay.vn/) | 200 | 5136 | TEXT_CANDIDATE | — |
| VN037 | [SSI](https://www.ssi.com.vn/) | 200 | 3954 | TEXT_CANDIDATE | — |
| VN038 | [VNDIRECT](https://www.vndirect.com.vn/) | HTTP_403 | — | HOLD | — |
| VN039 | [Home Credit](https://www.homecredit.vn/blog/canh-bao-gia-mao-website-home-credit-and-cach-phong-tranh) | 200 | 5472 | TEXT_CANDIDATE | K19 |
| VN040 | [FE CREDIT](https://www.fecredit.com.vn/) | 200 | 34618 | TEXT_CANDIDATE | — |
| VN041 | [Đại học Quốc gia Hà Nội](https://vnu.edu.vn/canh-bao-hien-tuong-mao-danh-dhqghn-de-lua-dao-trung-tuyen-chuong-trinh-trao-doi-sinh-vien-post40322.html) | 200 | 7676 | TEXT_CANDIDATE | K13 |
| VN042 | [Đại học Bách khoa Hà Nội](https://hust.edu.vn/) | 200 | 8364 | TEXT_CANDIDATE | — |
| VN043 | [Đại học Kinh tế Quốc dân](https://neu.edu.vn/) | 200 | 11706 | TEXT_CANDIDATE | — |
| VN044 | [Khoa CNTT · NEU](https://fit.neu.edu.vn/post/neu-students-warned-about-scams-related-to-international-exchange-scholarships) | 308 → 200 | 5478 | LANGUAGE_REVIEW | — |
| VN045 | [Đại học Kinh tế TP.HCM](https://www.ueh.edu.vn/) | 200 | 5011 | LANGUAGE_REVIEW | — |
| VN046 | [Đại học Cần Thơ](https://www.ctu.edu.vn/) | 200 | 5701 | TEXT_CANDIDATE | — |
| VN047 | [Vietnam Post](https://vnpost.vn/vi/) | 200 | 9844 | TEXT_CANDIDATE | — |
| VN048 | [GHN](https://ghn.vn/blogs/trang-thai-don-hang) | 200 | 4341 | TEXT_CANDIDATE | — |
| VN049 | [GHTK](https://ghtk.vn/) | 200 | 13791 | TEXT_CANDIDATE | — |
| VN050 | [Vietnam Airlines](https://www.vietnamairlines.com/vn/vi/) | 200 | 12915 | TEXT_CANDIDATE | — |
| VN051 | [Vietnam Airlines · cảnh báo](https://pages.vietnamairlines.com/canh-bao-trang-web-gia-mao) | 200 | 7823 | TEXT_CANDIDATE | — |
| VN052 | [Vietjet](https://www.vietjetair.com/) | 200 | 0 | THIN | — |
| VN053 | [Đường sắt Việt Nam](https://dsvn.vn/) | 200 | 3786 | TEXT_CANDIDATE | — |
| VN054 | [Vietravel](https://www.vietravel.com/) | 200 | 2692 | TEXT_CANDIDATE | — |
| VN055 | [Vinpearl](https://vinpearl.com/) | REDIRECT_HELD | — | HOLD | — |
| VN056 | [EVN](https://evn.com.vn/d/vi-VN/news/Canh-bao-Tai-dien-van-ban-gia-mao-EVN-de-lua-dao-khach-hang-60-134-502046) | 200 | 6183 | TEXT_CANDIDATE | — |
| VN057 | [VNPT](https://vnpt.com.vn/) | SSLError | — | HOLD | — |
| VN058 | [Viettel Telecom](https://www.viettel.vn/) | 302 → 200 | 0 | THIN | — |
| VN059 | [MobiFone](https://www.mobifone.vn/) | OVER_2_MIB | — | HOLD | — |
| VN060 | [Zalo Help](https://help.zalo.me/huong-dan/chuyen-muc/bao-mat-va-rieng-tu/an-toan-hon-khi-quet-ma-qr-dang-nhap-tren-zalo/) | 200 | 10015 | TEXT_CANDIDATE | K11 |
| VN061 | [Vietlott](https://vietlott.vn/en/tin-tuc/tin-hoat-dong/20264-vietlott-khuyen-cao-khach-hang-canh-giac-voi-cac-hanh-vi-gia-mao-lua-dao/) | HTTP_404 | — | HOLD | — |
| VN062 | [FPT Software Careers](https://career.fpt-software.com/) | 200 | 0 | THIN | — |
| VN063 | [FPT Shop](https://fptshop.com.vn/) | 200 | 7048 | TEXT_CANDIDATE | — |
| VN064 | [TopCV · cảnh báo](https://blog.topcv.vn/canh-bao-mao-danh-topcv-tuyen-dung-cong-tac-vien-lam-viec-thoi-vu/) | 200 | 4678 | TEXT_CANDIDATE | K07 |
| VN065 | [TopCV](https://www.topcv.vn/) | 200 | 23041 | TEXT_CANDIDATE | — |
| VN066 | [Shopee Việt Nam](https://shopee.vn/) | 200 | 0 | THIN | — |
| VN067 | [Tiki](https://tiki.vn/) | 200 | 8668 | TEXT_CANDIDATE | — |
| VN068 | [Lazada Việt Nam](https://www.lazada.vn/) | 200 | 6205 | TEXT_CANDIDATE | — |
| VN069 | [Tín nhiệm mạng](https://tinnhiemmang.vn/) | ReadTimeout | — | HOLD | — |
| VN070 | [Báo điện tử Chính phủ](https://baochinhphu.vn/) | 200 | 6324 | TEXT_CANDIDATE | — |
| VN071 | [Báo Nhân Dân](https://nhandan.vn/) | 200 | 17660 | TEXT_CANDIDATE | — |
| VN072 | [VTV](https://vtv.vn/) | 200 | 8483 | TEXT_CANDIDATE | — |
| VN073 | [VOV](https://vov.vn/) | 200 | 8851 | TEXT_CANDIDATE | — |
| VN074 | [VietNamNet](https://vietnamnet.vn/) | 200 | 4916 | TEXT_CANDIDATE | — |
| VN075 | [VnExpress](https://vnexpress.net/) | 200 | 5606 | TEXT_CANDIDATE | — |
| VN076 | [Tuổi Trẻ](https://tuoitre.vn/) | 200 | 8882 | TEXT_CANDIDATE | — |
| VN077 | [Thanh Niên](https://thanhnien.vn/) | 200 | 6886 | TEXT_CANDIDATE | — |
| EX001 | [(KHUYẾN CÁO) CÁC HÌNH THỨC MẠO DANH SSI LỪA ĐẢO KHÁCH HÀNG](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/khuyen-cao-cac-hinh-thuc-mao-danh-ssi-lua-dao-khach-hang) | 200 | 5423 | TEXT_CANDIDATE | K18 |
| EX002 | [Cảnh giác với app lừa đảo đầu tư chứng khoán trên không gian mạng](https://thanglong.chinhphu.vn/canh-giac-voi-app-lua-dao-dau-tu-chung-khoan-tren-khong-gian-mang-103230518155457787.htm) | 200 | 3323 | TEXT_CANDIDATE | K17 |
| EX003 | [Cảnh báo giả mạo Bưu điện để lừa đảo - Bưu điện tỉnh An Giang](https://angiang.vnpost.vn/bai-viet/thong-bao/chu-y-cac-trang-gia-mao-buu-dien-viet-nam) | 200 | 3033 | TEXT_CANDIDATE | K03 |
| EX004 | [8 thủ đoạn giả danh để lừa đảo chiếm đoạt tài sản qua mạng](https://xaydungchinhsach.chinhphu.vn/canh-bao-8-thu-doan-gia-danh-de-lua-dao-chiem-doat-tai-san-qua-mang-vien-thong-internet-mang-xa-hoi-119220808233220564.htm) | 200 | 9909 | TEXT_CANDIDATE | K21 |
| EX005 | [CẢNH BÁO LỪA ĐẢO KHI GIAO DỊCH NGÂN HÀNG ĐIỆN TỬ VÀ THẺ](https://www.agribank.com.vn/vn/ve-agribank/tin-tuc-su-kien/tin-ve-agribank/agribank-thong-bao/canh-bao-lua-dao-khi-giao-dich-ngan-hang-dien-tu-va-the) | 200 | 7364 | TEXT_CANDIDATE | K10 |
| EX006 | [Cảnh báo thủ đoạn lừa đảo đặt phòng khách sạn trong dịp nghỉ hè](https://conganthanhhoa.gov.vn/phong-chong-toi-pham/quan-ly-hanh-chinh-ve-trat-tu-xa-hoi/canh-bao-thu-doan-lua-dao-dat-phong-khach-san-trong-dip-nghi-he.html) | 200 | 7701 | TEXT_CANDIDATE | K15 |
| EX007 | [Cảnh báo hoạt động cho vay tiền qua app để lừa đảo](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/canh-bao-hoat-dong-cho-vay-tien-qua-app-de-lua-dao.html) | 200 | 7431 | TEXT_CANDIDATE | — |
| EX008 | [Cảnh báo giả mạo Bộ Công Thương về việc Phê duyệt dự án thanh toán xử lý đơn hàng ](https://moit.gov.vn/tin-tuc/thong-bao/canh-bao-gia-mao-bo-cong-thuong-ve-viec-phe-duyet-du-an-thanh-toan-xu-ly-don-hang-online.html) | 200 | 8457 | TEXT_CANDIDATE | — |
| EX009 | [Cảnh giác thủ đoạn "Lừa đảo tuyển dụng Cộng tác viên online"](https://conganthanhhoa.gov.vn/phong-chong-toi-pham/thong-bao-tim-chu-so-huu-phuong-tien/canh-giac-thu-doan-lua-dao-tuyen-dung-cong-tac-vien-online-.html) | 200 | 8365 | TEXT_CANDIDATE | K08 |
| EX010 | [Công an tỉnh Thanh Hóa: Triệt phá đường dây lừa đảo bằng hình thức thông báo trúng](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/cong-an-tinh-thanh-hoa-triet-pha-duong-day-lua-dao-bang-hinh-thuc-thong-bao-trung-thuong.html) | 200 | 14829 | TEXT_CANDIDATE | K22 |
| EX011 | [Cảnh báo lừa đảo và hướng dẫn giao dịch an toàn](https://bidv.com.vn/bidv/ca-nhan/thong-bao/thay-doi-mang-luoi/tong-hop-canh-bao-lua-dao-va-huong-dan-giao-dich-an-toan) | 200 | 24184 | TEXT_CANDIDATE | K01, K20 |
| EX012 | [Cảnh giác với các thủ đoạn lừa đảo mua bán tiền ảo](https://tphcm.chinhphu.vn/canh-giac-voi-cac-thu-doan-lua-dao-mua-ban-tien-ao-101220307194144828.htm) | 200 | 7247 | TEXT_CANDIDATE | — |
| EX013 | [Cảnh giác thủ đoạn giả mạo Bưu điện Việt Nam yêu cầu cập nhật địa chỉ giao hàng](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/canh-giac-thu-doan-gia-mao-buu-dien-viet-nam-yeu-cau-cap-nhat-dia-chi-giao-hang2.html) | 200 | 8259 | TEXT_CANDIDATE | K04 |
| EX014 | [Cảnh giác với lừa đảo mạo danh gửi link bình chọn thi trực tuyến - Cổng Thông tin ](https://cttdt.danangportal.gov.vn/vi/web/dng/w/canh-giac-voi-lua-dao-mao-danh-gui-link-binh-chon-thi-truc-tuyen-i) | 200 | 63157 | TEXT_CANDIDATE | K12 |
| EX015 | [Cảnh giác trang đặt phòng giả mạo · Cổng TTĐT thành phố Đà Nẵng](https://danangportal.gov.vn/web/dng/luu-tru/-/canh-giac-trang-dat-phong-gia-mao) | 200 | 7842 | TEXT_CANDIDATE | K16 |
| EX016 | [Trang chủ - Cổng thông tin Bộ Ngoại Giao](https://mofa.gov.vn/) | 200 | 8941 | TEXT_CANDIDATE | — |
| EX017 | [Vinpearl · Website chính thức](https://vinpearl.com/vi) | 200 | 11863 | TEXT_CANDIDATE | — |
| EX018 | [Cảnh báo bị lừa đảo khi cài đặt phần mềm Dịch vụ công "giả mạo"](https://thanglong.baochinhphu.vn/canh-bao-bi-lua-dao-khi-cai-dat-phan-mem-dich-vu-cong-gia-mao-103240718180910412.htm) | 200 | 3514 | TEXT_CANDIDATE | K06 |
| EX019 | [Cảnh giác trước thủ đoạn lừa đảo vay tiền qua các trang mạng](https://thanglong.chinhphu.vn/canh-giac-truoc-thu-doan-lua-dao-vay-tien-qua-cac-trang-mang-103230516142316873.htm) | 200 | 4729 | TEXT_CANDIDATE | — |
| EX020 | [Thông báo: Cảnh báo sinh viên NEU tránh bị lừa đảo qua không gian mạng - Khoa Quản](https://fbm.neu.edu.vn/thong-bao-canh-bao-sinh-vien-neu-tranh-bi-lua-dao-qua-khong-gian-mang/) | 200 | 5951 | TEXT_CANDIDATE | K14 |
| EX021 | [Cảnh báo những thủ đoạn lừa đảo mới liên quan đến BHXH, BHYT](https://baochinhphu.vn/canh-bao-nhung-thu-doan-lua-dao-moi-lien-quan-den-bhxh-bhyt-102261012160951962.htm) | 200 | 6990 | TEXT_CANDIDATE | K05 |
