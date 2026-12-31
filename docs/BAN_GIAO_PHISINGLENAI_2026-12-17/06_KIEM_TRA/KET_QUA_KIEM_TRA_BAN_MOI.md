> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Kết quả kiểm tra bản thử mới

Ngày 17/12/2026. File dùng để trình bày: **ENG02_Workbench_Demo_2026-12-17.html**, cùng thư mục với Workbench cũ.

## Đã thử trực tiếp trên trình duyệt

| Phần đã thử | Kết quả quan sát |
|---|---|
| Mở bản mới và nút Các phần mới | Mở được, có danh sách những thay đổi dễ xem |
| Tùy chọn ghi nhớ và đóng góp | Bật riêng từng lựa chọn được; không buộc bật cùng nhau |
| Mẫu phí giao hàng | Đi hết 3 câu rồi tới lời khuyên |
| Mẫu yêu cầu mã xác nhận | Có cảnh báo ngay, không hỏi thêm |
| Mẫu việc làm | Đi hết 2 câu rồi tới lời khuyên |
| Mẫu trang hướng dẫn hợp lệ | Cho làm rõ thêm 1 câu khi chủ động chọn |
| Mẫu đường dẫn ngắn | Đi hết 3 câu; nói rõ chưa đọc nội dung trang đích |
| Mẫu nhận quà | Đi hết 2 câu rồi tới lời khuyên |
| Trả lời bằng lời của mình | Câu “Tôi chưa rõ” được đề nghị xác nhận là Không rõ; chưa tự ghi câu trả lời |
| Sửa câu cuối | Sửa từ Không rõ thành Không được, quay lại màn xem lại trước khi hoàn tất |
| Góp ý vào căn cứ E02 | Quản trị thấy đúng mã lượt, loại góp ý và E02; tiếp nhận được |
| Lịch sử và tiếp tục | Lượt đang ở câu thứ hai quay lại đúng câu thứ hai, không hỏi lại câu đã trả lời |
| Xóa một lượt | Đã mở lời nhắc, kiểm tra nội dung và bấm Hủy; lượt vẫn còn. Chưa bấm xóa thật trên trình duyệt |
| Địa chỉ sai | Báo lỗi tại ô nhập, không tạo kết quả giả |
| Tắt lời mời trả lời | Lượt mới không mời hỏi thêm, vẫn xem được lời khuyên |
| Đủ tám khu vực quản trị | Tất cả mở được, có nội dung |
| Tìm kiếm tên miền | Trả đúng các lượt chứa tên miền cần tìm |
| Lọc cách kiểm tra đơn giản hơn | Có các lượt phù hợp, không hỏng bộ lọc sau khi đổi câu chữ |
| Danh sách người dùng | Mở được lịch sử từ mã người dùng mẫu |
| Duyệt mẫu hướng dẫn | Yêu cầu lý do; bỏ trống bị chặn; đổi đúng người duyệt mới đi tiếp |
| Phát hành và dùng lại mẫu | Lượt mới tìm thấy mẫu đã duyệt; không thêm lượt soạn lời khuyên |
| Thu hồi mẫu | Khi quay lại kết quả cũ, không dùng tiếp hướng dẫn đã thu hồi |
| Nguồn cảnh báo | Xem chi tiết và duyệt nguồn mẫu được |
| Đọc nguồn theo lịch | Quét thử hai lần phát hiện trùng; bật và dừng lịch được |
| Soạn bản hướng dẫn mới | Gửi duyệt → người khác duyệt → người phát hành phát hành được |
| Trở lại bản hướng dẫn trước | Trở lại được bản cũ, có lịch sử thay đổi |
| Mở thử các cách đánh giá bổ sung | Trước khi xác nhận điều kiện thì bị khóa; sau khi xác nhận thì mở lần lượt được; dừng thử được |
| Chờ quá lâu khi soạn lời khuyên | Chuyển sang hướng dẫn có sẵn; ghi một lượt, không tự thử lại |
| Nhật ký, các trang theo dõi và lỗi mẫu | Mở được các trang nhỏ và chi tiết lỗi; trường hợp lỗi không bị hiển thị thành nguy cơ thấp |
| Danh sách 18 điều về trải nghiệm | Mở đủ đến điều 18; có nhắc chưa đánh giá với người dùng thật |
| Thông báo lỗi chạy trang | Không ghi nhận lỗi chạy trang trong các lần kiểm tra trên |

Trong lúc thử đã phát hiện và sửa hai vấn đề ở bản câu chữ mới: đổi tên mục lọc có thể làm mất giá trị lọc gốc; thay chữ viết tắt có thể làm sai chữ HTML. Đã sửa và kiểm tra lại. Các đoạn trích làm căn cứ được giữ nguyên, không đổi câu chữ trong trích dẫn.

## Có kiểm tra bằng chương trình, chưa thay thế việc bấm trên trình duyệt

- Bản cũ và bản mới cùng qua kiểm tra sáu luồng, khóa sửa sau khi hoàn tất, chặn góp ý trùng, đúng vai/lý do, giữ nguyên điểm ban đầu và không vượt lượt soạn lời khuyên.
- Đã kiểm riêng việc đổi câu chữ không làm hỏng giá trị lọc và không đổi nội dung trích dẫn.
- Việc xóa hẳn một lượt/xóa tất cả được kiểm bằng dữ liệu giả trong chương trình; trên trình duyệt chỉ thử mở lời nhắc rồi hủy.

## Những gì chưa thể kết luận từ lần thử này

Đây vẫn là bản dùng dữ liệu giả. Chưa kiểm tra đăng nhập thật, lưu dữ liệu qua lần tải lại, đánh giá website thật, nhiều người dùng đồng thời hay việc gọi dịch vụ bên ngoài. Chưa kết luận đạt đủ 18 điều về trải nghiệm với người sử dụng thật.

Hai hướng dẫn riêng: [Chức năng người dùng](../02_CHUC_NANG/CHUC_NANG_NGUOI_DUNG.md) và [Chức năng quản trị](../02_CHUC_NANG/CHUC_NANG_QUAN_TRI.md).

Đã xem trực quan và chụp giao diện trang người dùng, trang tổng quan quản trị trên trình duyệt. Đã giữ hai trang mở sẵn: một trang người dùng ở cửa sổ “Các phần vừa sửa”, một trang quản trị. Chưa kiểm tra đầy đủ mọi kích thước màn hình hoặc công cụ đọc màn hình.

## Rà soát frontend redesign v13

Phạm vi: trang Workbench người dùng và dashboard quản trị độc lập, đối chiếu hai tài liệu chức năng trong bộ bàn giao và [18 hướng dẫn Microsoft HAX](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/).

### Kiểm tra chức năng

| Khu vực | Kết quả |
|---|---|
| Nhập URL, HTML, sáu mẫu và phân loại | Hồi quy sáu mẫu đạt. Trình duyệt báo URL sai, đọc được HTML tĩnh và giữ trạng thái chưa xác định với dữ liệu tự nhập. |
| Căn cứ và hướng dẫn | Căn cứ E01–E04 của HTML thử được hiển thị đúng; mức đánh giá ban đầu giữ nguyên khi trả lời. |
| Xác minh, hỏi đáp, sửa, bỏ qua | Các luồng và giới hạn câu hỏi qua kiểm tra hồi quy; đã thử hoàn tất ba câu của mẫu đường dẫn ngắn. |
| Tùy chọn | Đủ năm công tắc độc lập trong một trang; tùy chọn bị đặt lại khi di chuyển sang trang khác và quay về. |
| Lịch sử | Xem lại và tiếp tục trong cùng trang. Hai lượt thử trở thành không lượt sau khi chuyển sang quản trị và quay lại. |
| Góp ý và đóng góp mẫu | Người dùng thấy thông báo đã gửi; quản trị không nhận được phản hồi hoặc mẫu chờ duyệt sau khi chuyển trang. |
| Quản trị | Cả tám khu vực và các màn hình con qua kiểm thử hàm; dashboard, bộ lọc, bảng, vai phụ trách, nhật ký và menu responsive hoạt động với dữ liệu mẫu trong các lần kiểm tra giao diện. |
| Quản lý hướng dẫn | Kiểm tra vai, lý do duyệt, phát hành, thu hồi, dùng lại mẫu và thông báo phiên bản đạt trong cùng một runtime JavaScript; luồng liên trang còn thiếu trạng thái chung. |
| Nền tảng thực | API hiện chỉ có endpoint health; chưa nối các màn hình với backend đánh giá, lưu dữ liệu và xác thực. |

### Các điểm phát hiện

1. **Đã sửa:** tiêu đề “Kiểm tra trước khi tin.” đồng màu; tên miền được giữ nguyên khi hiển thị trong lịch sử, hộp xác nhận xóa, danh sách và nhật ký quản trị; cảnh báo URL không hợp lệ được bỏ khi người dùng sửa ô nhập.
2. **Ưu tiên cao:** hai URL giao diện đang khởi tạo mảng records, feedback, cards và tùy chọn riêng. Cần một nguồn trạng thái chung để lịch sử, phản hồi, mẫu đã duyệt, phiên bản và thông báo đi đúng giữa hai phía. Cần kiểm lại toàn tuyến sau khi nối.
3. **Ưu tiên cao trước khi sử dụng thật:** xác thực, phân quyền máy chủ, owner của lượt kiểm tra, bộ nhớ dữ liệu và API nghiệp vụ. Vai phụ trách hiện là lựa chọn mô phỏng.
4. **Ưu tiên giao diện:** đặt thông tin ngắn về phạm vi và giới hạn ngay cạnh ô nhập; làm rõ thời điểm có hiệu lực của từng tùy chọn (một số điều kiện đang đọc biến toàn cục khi xử lý kết quả). Kiểm tra thêm độ tương phản, bàn phím, công cụ đọc màn hình và độ dài tên miền.

### Đối chiếu 18 HAX

“Có ở prototype” chỉ xác nhận biểu hiện thiết kế hoặc luồng thử; không phải xác nhận đáp ứng trong sản phẩm thực.

| Mục | Trạng thái | Bằng chứng hoặc việc còn lại |
|---|---|---|
| G1 · Phạm vi khả năng | Một phần | Có hướng dẫn URL/HTML, giới hạn tại kết quả; nên hiển thị rõ trước khi nhập. |
| G2 · Mức độ tin cậy | Một phần | Phân biệt chưa xác định với ít dấu hiệu; chưa đo chất lượng mô hình thật. |
| G3 · Thời điểm hỗ trợ | Có ở prototype | Hỏi sau đánh giá; mức nghiêm trọng dừng hỏi thêm. |
| G4 · Nội dung phù hợp | Có ở prototype | Lý do hỏi, câu hỏi và lời khuyên theo mẫu/ngữ cảnh. |
| G5 · Chuẩn mực xã hội | Có ở prototype | Lời văn tôn trọng, hạn chế quy kết; cần nghiên cứu người dùng thực. |
| G6 · Giảm thiên lệch | Chưa kiểm chứng | Có quy tắc hạn chế suy diễn, chưa có tập đánh giá thiên lệch và nghiên cứu người dùng. |
| G7 · Chủ động gọi hỗ trợ | Có ở prototype | Người dùng nhập, chọn mẫu và mở xác minh/căn cứ. |
| G8 · Dừng hỗ trợ | Có ở prototype | Bỏ qua câu hỏi, tắt lời mời, xem lời khuyên. |
| G9 · Sửa sai | Có ở prototype | Xác nhận câu gõ tự do, sửa từng câu trước khi hoàn tất. |
| G10 · Giới hạn khi thiếu dữ liệu | Có ở prototype | Không gán mức rủi ro thấp khi không có điểm, giải thích phần thiếu. |
| G11 · Giải thích | Có ở prototype | Căn cứ trích xuất, lý do hỏi, mức phân loại và màn hình kỹ thuật quản trị. Thiếu dữ liệu mô hình và phân quyền thật. |
| G12 · Ghi nhớ tương tác | Một phần | Lịch sử trong cùng trang, mất khi đổi trang/tải lại. |
| G13 · Thích nghi theo phản hồi | Một phần | Tùy chọn ghi nhớ và giải thích ngắn hoạt động cục bộ; chưa duy trì qua trang. |
| G14 · Cập nhật thận trọng | Một phần | Có khóa điểm, vai và quy trình phiên bản; chưa kiểm chứng đồng bộ liên trang. |
| G15 · Phản hồi chi tiết | Một phần | Chọn loại và căn cứ; quản trị chưa thấy phản hồi từ trang người dùng. |
| G16 · Hệ quả thao tác | Một phần | Có nhắc khi xóa và duyệt; cần làm rõ hệ quả chuyển trang và phạm vi hiệu lực tùy chọn. |
| G17 · Điều khiển toàn cục | Một phần | Có năm công tắc và xóa lịch sử; chưa dùng chung giá trị qua hai trang. |
| G18 · Thông báo thay đổi | Một phần | Có cờ thông báo phiên bản và xử lý mẫu thu hồi cùng runtime; chưa chuyển được thông báo quản trị tới người dùng. |

Kết luận: đủ 18 mục để đối chiếu thiết kế, chưa đủ căn cứ nghiệm thu 18/18. Cần hoàn thiện đồng bộ trạng thái và backend, sau đó thử toàn tuyến và đánh giá trải nghiệm với người dùng thực.

## Rà soát frontend redesign v14

Bản v14 thay trạng thái tách biệt bằng bộ dữ liệu dùng chung trong phiên trình duyệt (`sessionStorage` khi tải lại hoặc chuyển trang, `BroadcastChannel` giữa các tab đang mở từ cùng máy chủ). Hai trang vẫn có đường dẫn riêng. Lịch sử lưu tên miền, phần căn cứ đã trích xuất và lựa chọn đã xác nhận. HTML thô, văn bản trả lời tự do và nội dung chưa xác nhận không được ghi vào bộ dữ liệu chung. Phản hồi và mẫu hướng dẫn đã tách vẫn còn sau thao tác xóa lịch sử, đúng chức năng mô tả.

### Kết quả kiểm tra v14

| Kịch bản | Kết quả |
|---|---|
| Tùy chọn, lịch sử, lượt đang mở khi tải lại hoặc đổi trang | Đạt kiểm thử độc lập hai trang; đã tải lại và kiểm tra trên trình duyệt |
| Góp ý E01 và tiếp nhận ở quản trị | Đạt trên trình duyệt; người dùng thấy Đã tiếp nhận |
| Đóng góp mẫu, duyệt và phát hành | Đạt trên trình duyệt, từ lượt người dùng sang quản trị |
| Mở tab mới khi tab quản trị đang mở | Nhận lịch sử, tùy chọn, phản hồi và thông báo phiên bản qua đồng bộ trực tiếp |
| Lượt mới lấy mẫu phát hành, thu hồi ở quản trị và xem lại kết quả cũ | Đạt kiểm thử hai runtime độc lập; điểm ban đầu giữ nguyên, mẫu thu hồi bị thay bằng hướng dẫn chung |
| Xóa lịch sử | Đạt kiểm thử đồng bộ; góp ý và mẫu đã tách được giữ |
| HTML tĩnh tự nhập | Hai ca với tên và tên miền khác nhau nhưng cùng yêu cầu nạp tiền cho cùng nhóm dấu hiệu và cùng trạng thái Chưa xác định; không có điểm ML giả cho dữ liệu tự nhập |
| Responsive | Đã kiểm tra kết quả phân tích, tổng quan quản trị và năm công tắc tùy chọn ở viewport 390 px, không tràn ngang toàn trang |
| Hồi quy | Hai nguồn Workbench, trang quản trị sinh tự động, kiểm thử trình bày và kiểm thử đồng bộ đều đạt; `npm run build` thành công |

### Đối chiếu HAX sau chỉnh sửa

| Hướng dẫn | Bằng chứng trong frontend v14 |
|---|---|
| G1 · Nêu khả năng | Thông tin phạm vi đọc URL/HTML ngay dưới trường nhập |
| G2 · Nêu chất lượng và giới hạn | Phân biệt điểm mẫu, chưa xác định và các mức có điểm; cần đo chất lượng mô hình thực |
| G3 · Đúng thời điểm | Mời xác minh sau hiển thị kết quả, dừng sớm với trường hợp nghiêm trọng |
| G4 · Thông tin theo ngữ cảnh | Câu hỏi có lý do và lời khuyên theo tín hiệu |
| G5 · Chuẩn mực xã hội | Lời văn trung tính, không quy kết khi thiếu dữ liệu |
| G6 · Giảm thiên lệch | Kiểm tra cặp đầu vào thay tên/tên miền với cùng hành vi đã qua. Cần tập đánh giá đại diện và kết quả mô hình thực để kiểm chứng thiên lệch toàn diện |
| G7 · Gọi hỗ trợ | Nhập URL, thêm HTML, chọn mẫu, mở xác minh và căn cứ |
| G8 · Dừng hỗ trợ | Bỏ qua xác minh, tắt đề xuất, dừng hỏi trước khi hoàn tất |
| G9 · Sửa sai | Xác nhận lời tự do, sửa từng câu, hủy sửa |
| G10 · Giới hạn khi không chắc chắn | Trạng thái Chưa xác định, giải thích điều chưa biết và hướng dẫn xác minh |
| G11 · Giải thích hành vi | Căn cứ đánh số, lý do hỏi và nhật ký kỹ thuật trong quản trị mô phỏng |
| G12 · Nhớ tương tác gần đây | Lịch sử và lượt đang làm dở được giữ khi đổi trang/tải lại |
| G13 · Học từ hành vi | Góp ý khó hiểu và tùy chọn ghi nhớ được dùng cho cách trình bày; mẫu đã lọc đi qua bước duyệt |
| G14 · Thích nghi thận trọng | Ghim điểm, tùy chọn và phiên bản theo lượt; tắt quyền đóng góp/diễn giải có hiệu lực ngay; thu hồi hướng dẫn có hiệu lực với kết quả đã tạo |
| G15 · Phản hồi chi tiết | Góp ý theo loại và căn cứ, quản trị tiếp nhận, trạng thái trả về người dùng |
| G16 · Nêu hệ quả | Giải thích tác động của trả lời, góp ý, tùy chọn, duyệt, phát hành và xóa |
| G17 · Điều khiển toàn cục | Năm công tắc đồng bộ; xóa một hoặc toàn bộ lịch sử trong phiên |
| G18 · Báo thay đổi | Thông báo phát hành, quay lui và thu hồi hiển thị ở trang người dùng |

Frontend đã có biểu hiện thiết kế và luồng kiểm tra cho đủ 18 mục. Nghiệm thu sản phẩm thực còn cần API nghiệp vụ, xác thực/phân quyền máy chủ, lưu dữ liệu theo tài khoản, xử lý giao dịch đồng thời ở backend, đo chất lượng và thiên lệch mô hình, kiểm thử công cụ đọc màn hình và nghiên cứu người dùng. Đồng bộ hiện giới hạn ở cùng phiên trình duyệt hoặc các tab cùng nguồn đang mở; không cam kết lưu lâu dài sau khi tất cả tab kết thúc.
