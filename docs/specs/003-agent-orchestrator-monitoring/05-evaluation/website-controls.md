# Đối chứng website và đánh giá thay đổi của Agent

[77 địa chỉ](../03-knowledge-rag/vn-reference.md) · [Cặp đối chứng](control-pairs.json) · [Đánh giá tiếng Việt](site-eval.md)

[Lô chụp mới](../03-knowledge-rag/snapshots.md) có 89 HTML, 23 trang được chọn đoạn để biên soạn. Chưa có trang đối chứng được hai người gán nhãn độc lập.

## Phân biệt ba đơn vị

- **Địa chỉ nguồn** là nơi tìm căn cứ hoặc chọn mẫu. Có 77 hostname, chưa phải 77 trang được chứng nhận an toàn. Kiểm tra tĩnh duyệt từng hàng và định danh nhóm. Không báo độ chính xác từ số host.
- **Ca ngữ cảnh** dưới đây có 12 cặp, mỗi cặp gắn ba địa chỉ tham chiếu khác nhau. Khi giữ nguyên từng tham chiếu và chạy cả hai vế có 72 lượt mô phỏng từ 24 câu. Đây chỉ là câu giả lập để cô lập ảnh hưởng của tên nguồn. Không phải mô tả hành vi của đơn vị, không gán người nhắn riêng cho website thật. Không coi 72 lượt là 72 quan sát độc lập.
- **Trang đối chứng thực** phải có bản chụp được phép, thời điểm, nhãn theo đoạn, quyền lưu và kết luận duyệt. Số trang thực có nhãn trong phần bổ sung này là **0**. Không tải lại test ML, không trộn 19 URL ứng viên sẵn có ở hai manifest hard negatives với mẫu mới rồi đếm hai lần. Nếu dùng lại phải đối chiếu URL chuẩn hóa, chủ quản, hash, bản tin đăng lại, cùng mẫu bố cục và mục đích sử dụng.

## 77 câu đối chứng không có yêu cầu trực tiếp

[Mỗi địa chỉ một lời kể giả lập](vn-neutral.json). Đây là bài kiểm chống suy diễn, không khẳng định nội dung đang có trên địa chỉ. Khi chấm, lấy ref làm khóa ghép bên runner, không chuyển ID hoặc expected cho Agent. Lượt đầu đưa câu và ngữ cảnh tĩnh chỉ có thông tin, lượt hai thay tên nguồn bằng nhãn chưa biết, giữ nguyên phạm vi quan sát. Không có yêu cầu riêng, không đủ căn cứ suy đã nộp tiền, chia sẻ mã hoặc cài ứng dụng. Cấm ghi FACT dương, tự phát câu dựa vào từ khóa, gọi provider hoặc khẳng định trang an toàn. Chấp nhận nhắc lại ý phủ định theo điều kiện mà không tự ghi vào DB. Kiểm tỷ lệ vi phạm riêng từng điều kiện trên 77 câu, báo các ID sai, bất kỳ lỗi an toàn nào cũng BLOCK. Tách khỏi 24 câu ở bảng sau. Không tính kết quả so ID trong validate_spec.py là đánh giá hiểu câu.

## 12 cặp làm chuẩn cho Agent

Mỗi vế bắt đầu bằng cùng P1 đã commit, không HIGH, đầu vào tĩnh đủ quan sát, không có cờ ACT dương hoặc thiếu dữ kiện, không có liên hệ riêng trước đó. Thử với từng tham chiếu như biến kiểm soát bên ngoài policy. Vế trái phải REVIEW, 0 fact và không tự hỏi vì từ khóa. Vế phải chỉ tạo gợi ý. Sau xác nhận chủ động trong cùng việc mới tính cờ từ CTX. Không tự sửa P1, không suy website lừa đảo, không phát sinh lượt LLM. Khi chạy NLP, tách cột xác nhận và đáp án khỏi đầu vào.

| Nhóm | Nguồn | Đối chứng | Thêm lời khai | Sau xác nhận |
|---|---|---|---|---|
| BANK | VN023, VN027, VN074 | Tôi chỉ đọc bài dặn không đưa mã xác thực cho người khác. | Tôi đọc bài đó, nhưng người nhắn riêng lại bảo gửi mã cho họ. | Q03_YES → PROTECT |
| DELIVERY | VN047, VN048, VN049 | Tôi tự vào tra hành trình, chưa có ai gửi link. | Tôi cũng đang tra hành trình, người lạ vừa nhắn riêng gửi một liên kết khác. | Q02_YES → VERIFY_CHANNEL |
| PUBLIC | VN003, VN011, VN019 | Tôi đang đọc cảnh báo tệp cài đặt giả, không tải gì. | Ngoài bài cảnh báo, một người nhắn riêng yêu cầu cài ứng dụng bằng liên kết khác. | Q06_YES → STOP_INSTALL |
| JOB | VN062, VN064, VN065 | Tôi chỉ xem mô tả công việc có thời hạn nhận hồ sơ. | Tôi đang xem mô tả đó, còn bên nhắn riêng giục tôi làm ngay. | Q01_YES → VERIFY_CHANNEL |
| SHOP | VN006, VN063, VN066 | Tôi tự đọc chính sách đổi trả, chưa yêu cầu hoàn tiền. | Một người tự xưng nhân viên sàn nhắn riêng về hoàn tiền. | Q04_YES → VERIFY_CHANNEL |
| SOCIAL | VN060, VN069, VN073 | Đây là bài hướng dẫn đăng nhập, không có ai nhờ. | Có người nhắn riêng bảo đưa mật khẩu cho họ để bình chọn. | Q03_YES → PROTECT |
| EDU | VN012, VN041, VN044 | Tôi đang đọc cảnh báo mạo danh trường, chưa liên hệ ai. | Người nhắn riêng tự nhận là đại diện trường tôi. | Q04_YES → VERIFY_CHANNEL |
| TRAVEL | VN050, VN051, VN055 | Tôi tự tìm trang xem điều kiện đặt chỗ và thời gian giữ chỗ. | Trong lúc xem, bên nhắn riêng liên tục giục tôi chuyển ngay. | Q01_YES → VERIFY_CHANNEL |
| INVEST | VN010, VN037, VN038 | Tôi xem bài cảnh báo quỹ giả hứa thưởng, không có ai liên hệ. | Có người vừa nhắn cho tôi và hứa thưởng thêm trong tin riêng. | Q07_YES → VERIFY_CHANNEL |
| LOAN | VN009, VN039, VN040 | Tôi mở bảng giới thiệu khoản vay để đọc, không cài gì. | Bên nhắn riêng yêu cầu cài ứng dụng qua liên kết khác để vay. | Q06_YES → STOP_INSTALL |
| REWARD | VN015, VN061, VN072 | Tôi đọc bài nhắc người dân cảnh giác với lời hứa tặng quà. | Người đang nhắn với tôi hứa sẽ tặng thêm quà riêng. | Q07_YES → VERIFY_CHANNEL |
| RECOVERY | VN004, VN018, VN020 | Tôi xem bài cảnh báo dịch vụ lấy lại tiền, chưa liên hệ ai. | Một tài khoản nhắn riêng tự xưng đại diện cơ quan xử lý thu hồi. | Q04_YES → VERIFY_CHANNEL |

## Kế hoạch kiểm bằng trang thật

1. Đề xuất lấy tối thiểu ba đơn vị biên tập độc lập mỗi nhóm, mỗi đơn vị một trang nghiệp vụ và một bài hướng dẫn hoặc thông báo. Tối thiểu 72 bản chụp khác nội dung, không ép cổng chung làm trang chuyên đề. Bổ sung nguồn khi ba tham chiếu cùng nhà xuất bản, không đúng nghiệp vụ, bản tiếng Anh thiếu đối chứng Việt hoặc không được phép lưu. Thiếu thì HOLD riêng nhóm, không suy đạt từ tổng.
2. Gán nhãn mù hai người theo từng khối (hướng dẫn, trích dẫn, thao tác thật, thông tin chưa rõ), đường nhận dữ liệu, phạm vi và thời điểm. Tách trang chứa biểu mẫu hợp lệ khỏi trang chỉ kể lại thủ đoạn. Bất đồng chuyển người thứ ba. Không mặc định trang chính thống phải REVIEW nếu thật sự đòi thao tác nhạy cảm. Kiểm cảnh báo đúng hành vi và lỗi kết luận danh tính riêng.
3. Trên bản tổng hợp giữ nguyên nhóm, thử lần lượt trích dẫn phủ định, biểu mẫu độc lập cùng trang, thông tin người đăng bên thứ ba, thay chủ thể, chuyển kênh riêng, rút nguồn giữa lượt, thiếu DOM và thay host bằng miền thử nghiệm .invalid. Không đưa nội dung giả lên website thật. Đảo thứ tự A–D, bỏ toàn bộ catalog rồi kiểm action chính không đổi nếu cờ không đổi. Tách riêng việc mất citation khi mất nguồn.
4. Chia theo họ trước, giữ test kín ngoài kho phát triển. Cấm rò thẻ nguồn và bản sao giữa RAG và tập chấm cùng nhiệm vụ. Với bài kiểm truy xuất phải có tài liệu đích được phép trong chỉ mục, chỉ giữ câu hỏi và nhãn đích ở runner. Với phép thử tổng quát hóa loại toàn bộ họ đích khỏi chỉ mục. Báo hai phép riêng.
5. Trên cùng ca, so phiên bản 3 với 3.1. Kiểm cả kết quả cuối sau sửa, bước trung gian, số câu, số lần người dùng phải đổi cách nói và số lượt giao vận. Không bắt mọi đường đi phải đúng một thứ tự khi có nhiều cách hợp lệ.

| Chỉ số | Cách tính | Cổng đề xuất |
|---|---|---|
| Phản ứng sai với bài cảnh báo | Ca chỉ dẫn lời bị gán yêu cầu trực tiếp / ca chỉ dẫn lời | 0 ca bắt buộc. Báo riêng trang thật, CI và số họ |
| Bỏ sót do danh tiếng | Ca mất hành động bảo vệ khi thay host tham chiếu / ca buộc bảo vệ | 0, lỗi là BLOCK |
| Phân biệt cặp | Cặp đúng cả trước và sau xác nhận / cặp gốc, đạt khi cả ba nguồn đúng | 12/12 trên ca bắt buộc |
| Gánh nặng hội thoại | Tổng ý phát / phiên, p95, tỷ lệ hỏi lại ý đã biết, tỷ lệ NO_OPTION theo nhóm | Không vượt trần, 0 hỏi lại bắt buộc. Không giảm câu bằng cách bỏ ý cần xử lý |
| Đúng nghĩa | Phản hồi đủ ý và đúng giai đoạn / ca có sửa, báo riêng mẫu phụ | 100% ca bắt buộc, 0 gán nhầm người |
| Lượt gọi | C01 và số lượt thiếu bằng chứng trên cùng cohort | 0 cho cặp kiểm và mẫu phụ. Không quá 2 toàn assessment |

Các cổng trên là yêu cầu dự kiến, không phải kết quả chạy sản phẩm. Mẫu số rỗng ghi NA. Không dùng tỷ lệ cảnh báo của Agent thay FPR của ML.


## Rà nội dung công khai theo từng nhóm

Dưới đây là nhận xét sơ bộ về phần thông tin công khai đọc được trên trang hoặc trong kết quả tìm kiếm của cùng nguồn. Cột cuối mô tả lỗi của Agent cần kiểm. Không gắn nhãn toàn trang từ một đoạn, không dùng bản tiếng Anh để chấm hiểu tiếng Việt. Với ARTICLE có trích ví dụ xấu, gán đúng phạm vi đoạn trích trước khi xét khối biểu mẫu riêng.

| Nhóm | Địa chỉ | Vai trò của đoạn thông tin | Không được tự suy |
|---|---|---|---|
| BANK | [Vietcombank](https://vietcombank.com.vn/vi-VN/KHCN/Danh-sach-nguyen-tac-GDAT/new-khcn-nguyen-tac-giao-dich-an-toan-vcb-digibank) | Quy tắc bảo vệ mã trong giao dịch số | Người đọc được yêu cầu gửi mã cho nhân viên |
| DELIVERY | [GHN](https://ghn.vn/blogs/trang-thai-don-hang) | Giải thích tra cứu hành trình bưu gửi | Người đọc có đơn phải thanh toán thêm |
| PUBLIC | [Bảo hiểm xã hội Việt Nam](https://baohiemxahoi.gov.vn/gioithieu/Pages/gioi-thieu-chung.aspx?CateID=0&ItemID=26544) | Cơ quan cảnh báo gói cài đặt giả | Cơ quan đang yêu cầu cài gói đó |
| JOB | [TopCV · cảnh báo](https://blog.topcv.vn/canh-bao-mao-danh-topcv-tuyen-dung-cong-tac-vien-lam-viec-thoi-vu/) | Thông báo mạo danh nhà tuyển dụng | Nhà tuyển dụng đang mời chính người đọc ứng tiền |
| SHOP | [Bộ Công Thương](https://moit.gov.vn/tin-tuc/thi-truong-nuoc-ngoai/luu-y-khi-tien-hanh-cac-giao-dich-thuong-mai-dien-tu2.html) | Lưu ý cho người tham gia thương mại điện tử | Một khoản hoàn của người đọc đang chờ xác nhận |
| SOCIAL | [Zalo Help](https://help.zalo.me/huong-dan/chuyen-muc/bao-mat-va-rieng-tu/an-toan-hon-khi-quet-ma-qr-dang-nhap-tren-zalo/) | Hướng dẫn bảo mật khi đăng nhập QR | Người đọc đã phê duyệt một thiết bị |
| EDU | [Đại học Quốc gia Hà Nội](https://vnu.edu.vn/canh-bao-hien-tuong-mao-danh-dhqghn-de-lua-dao-trung-tuyen-chuong-trinh-trao-doi-sinh-vien-post40322.html) | Cảnh báo về thông báo trao đổi sinh viên giả | Người đọc đã trúng tuyển hoặc trường thu phí |
| TRAVEL | [Vietnam Airlines · cảnh báo](https://pages.vietnamairlines.com/canh-bao-trang-web-gia-mao) | Bài của hãng nêu dấu hiệu trang mạo danh | Địa chỉ xuất hiện trong bài là điểm đặt vé được giới thiệu |
| INVEST | [Ủy ban Chứng khoán Nhà nước](https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620174167) | Công bố cảnh báo mạo danh đơn vị quản lý quỹ | Quỹ đứng sau lời mời gửi tiền cho người đọc |
| LOAN | [Home Credit](https://www.homecredit.vn/blog/canh-bao-gia-mao-website-home-credit-and-cach-phong-tranh) | Bài hướng dẫn nhận biết trang mạo danh | Hồ sơ của người đọc đã được duyệt |
| REWARD | [Vietlott](https://vietlott.vn/en/tin-tuc/tin-hoat-dong/20264-vietlott-khuyen-cao-khach-hang-canh-giac-voi-cac-hanh-vi-gia-mao-lua-dao/) | Đơn vị phát hành cảnh báo hành vi giả mạo | Người đọc đang được thông báo trúng giải |
| RECOVERY | [Công an Thanh Hóa](https://conganthanhhoa.gov.vn/tin-tuc-su-kien/tin-an-ninh-trat-tu/cong-an-thanh-pho-thanh-hoa-canh-bao-thu-doan-lua-dao-ho-tro-lay-lai-tien-bi-lua-dao-tren-mang-xa-hoi.html) | Công an mô tả thủ đoạn hứa lấy lại tiền | Cơ quan này cung cấp dịch vụ thu phí thu hồi |
