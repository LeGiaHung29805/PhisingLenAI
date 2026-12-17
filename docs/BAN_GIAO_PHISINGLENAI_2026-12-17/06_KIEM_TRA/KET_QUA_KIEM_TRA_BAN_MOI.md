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
