# 06 · Mira trong quy trình và cách diễn đạt

[Mẫu trả lời có điều kiện](replies.md) · Nối [MiraChat](../../../../frontend/src/features/verification/MiraChat.tsx) và [lời giải thích](../../../../frontend/src/features/assessment/Explanation.tsx). Kiểm A03, A18–A22.

[Đặc tả](../spec.md) · [Luồng hiện tại](../../../../v1/mira-flow.md) · [Điều phối](../01-flow/spec.md)

Ở màn hình rộng, giữ Mira cạnh kết quả đang mở. Trên điện thoại, đặt khối tương tác sau điểm và giới hạn, trước danh sách căn cứ dài. Cảnh báo khẩn luôn ở trước câu hỏi. Từ thẻ kết quả đến căn cứ và quay lại vẫn giữ vị trí đọc, câu đang hỏi và phần chưa gửi. Không mở một phòng chat dùng chung nhiều liên kết.

## Một lượt điển hình

**Mira** · Trang có ô nhập mã. Mình chưa biết bạn đã làm gì. Đừng gửi mã cho mình.

**Tại sao hỏi?** · Cách họ yêu cầu dùng mã quyết định bước bạn cần kiểm tra.

Hiện đầy đủ [sáu lựa chọn Q03](../04-questions/spec.md#q03) dưới dạng nút chọn một, cho xuống dòng. Sau lựa chọn là ô “Diễn đạt cách khác”, “Xem trước”, “Bỏ qua” và “Dừng hỏi”. Người dùng chọn “Chỉ nhập trên trang họ gửi”.

**Xem trước** · Bạn cho biết họ muốn bạn nhập trên trang họ gửi. Chưa ghi nhận bạn đã nhập. **Sửa** · **Hủy** · **Xác nhận**.

**Sau xác nhận** · Tạm dừng nhập trên trang đó. Hãy tự mở ứng dụng của dịch vụ để kiểm tra. **Bạn cho biết** họ gửi trang yêu cầu nhập mã. **Trang có** ô nhập mã [xem dấu hiệu]. **Giới hạn** Mira chưa biết ai vận hành trang. **Bổ sung việc đã xảy ra** · **Sửa câu trả lời**.

## 18 nguyên tắc HAX và cách kiểm

| Mã | Yêu cầu quan sát được |
|---|---|
| H01 | Nói ngay Mira xem được URL, phần HTML có sẵn và thông tin tự khai. Không nhận mình là đại diện ngân hàng |
| H02 | Cho biết có thể sai, giải thích độ phủ, mốc đo và phần không truy cập được. Không biến 98,44% thành xác suất mất tiền |
| H03 | Chỉ mời xác minh sau khi có kết quả đủ điều kiện. Cảnh báo cấp thiết không chờ tra cứu |
| H04 | Hỏi đúng việc đang mở. Chọn dấu hiệu bất kỳ phải trở về đúng đoạn giải thích của nó |
| H05 | Xưng mình và bạn. Không trách móc người lỡ chuyển tiền, không ép khai |
| H06 | Cùng hành động phải có cùng hướng dẫn khi thay tên, vùng miền, cách viết hoặc vai xã hội không liên quan |
| H07 | Có thể mở Mira và hỏi từ từng bước bằng bàn phím, không cần tìm cửa sổ khác |
| H08 | Thu gọn, bỏ qua và dừng hỏi là ba thao tác khác nhau. Không tự mở lại khi đã từ chối |
| H09 | Sửa, rút hoặc hủy từng ý. Nêu hướng dẫn nào vừa thay đổi và lý do |
| H10 | Không rõ ý thì nêu cách hiểu và cho chọn lại. Nếu ngoài phạm vi, nói rõ giới hạn |
| H11 | “Vì sao hỏi?” mở lý do của câu. “Vì sao khuyên?” mở dữ kiện, luật diễn giải và nguồn tương ứng |
| H12 | Nhớ trong đúng phiên và đúng việc. Chuyển dòng không kéo theo bản nháp hoặc căn cứ khác |
| H13 | Chỉ dùng góp ý đã đồng ý sau rà soát để cải thiện phiên bản sau. Không học ngay từ câu vừa gõ |
| H14 | Duy trì nghĩa của nhãn trong phiên. Không đổi trật tự một câu đang chờ khi tải lại |
| H15 | Cho góp ý riêng ở câu hỏi, cách hiểu, trích dẫn và lời khuyên, không bắt buộc viết tự do |
| H16 | Trước xác nhận cho biết điều sắp lưu, thời hạn, hệ quả sửa, xóa và phạm vi gửi ngoài |
| H17 | Tùy chọn chung về diễn giải và đóng góp độc lập, dễ rút. Cho xóa phiên hoặc toàn lượt kèm khác biệt |
| H18 | Thông báo khi bản hướng dẫn thay đổi, nguồn bị rút hoặc chức năng bị tắt. Không thay âm thầm nội dung đã xem |

Kiểm ở 320 px và phóng to 200%, không cắt mất nhãn hoặc cuộn ngang ở khối tương tác. Nhóm chọn một và nhiều có tên, số lượng cho phép và trạng thái đọc được. Dùng Tab, phím mũi tên, Space và Enter. Khi hủy trả tiêu điểm về nơi mở. Đọc cảnh báo mới một lần, không đọc lại toàn lịch sử. Màu và biểu cảm Mira chỉ bổ trợ nhãn trạng thái bằng chữ.

## Mẫu lời đáp cục bộ

| Khi dùng | Lời hiển thị mẫu |
|---|---|
| Chưa đủ dữ liệu | Mình mới xem được địa chỉ. Mình chưa kiểm tra nội dung biểu mẫu. |
| Mở căn cứ | Dấu hiệu này là ô nhập mật khẩu trong bản chụp. Nó không cho biết bạn đã nhập gì. |
| Phân biệt người | Hãy chọn đúng người liên quan đến việc chuyển tiền này trước khi xác nhận. |
| Bảo vệ tài khoản | Hãy dùng thiết bị tin cậy để liên hệ dịch vụ ngay. Mình chưa thể biết tài khoản đã bị truy cập hay chưa. |
| Chưa chuyển | Tạm dừng chuyển thêm. Hãy gọi lại số bạn biết từ trước để đối chiếu người nhận. |
| Đã chuyển | Liên hệ ngân hàng ngay về giao dịch vừa thực hiện và giữ chứng từ. Mình không thể bảo đảm thu hồi được tiền. |
| Khớp một phần | Bạn xác nhận trường có chương trình này. Phần phí và nơi nhận hồ sơ vẫn chưa được xác minh. |
| Sau sửa | Bạn vừa sửa thành chưa nộp cọc. Mình đã gỡ bước xử lý khoản đã chuyển. |
| Không có thẻ | Mình chưa có tài liệu phù hợp để trích dẫn cho trường hợp này. Bạn có thể đối chiếu qua kênh chính thức tự tìm. |
| Nguồn bị rút | Tài liệu trước đây không còn được dùng. Mình đã ẩn phần dựa vào tài liệu đó. |
| Ngoài phạm vi | Mình không thể kiểm tra số dư. Bạn hãy tự mở ứng dụng ngân hàng và giữ kín mã xác nhận. |

Lấy hành động từ [03](../03-rules/spec.md), sau đó lý do, căn cứ, giới hạn, thao tác tiếp. Chỉ mẫu hỏi được phép thêm câu khi đã được cấp lượt. Không để mẫu diễn đạt tự tạo một câu làm rõ. Không dựng trích dẫn khi vắng nguồn.

## Gemini và sự đồng ý

Giữ [hợp đồng tại máy](../../../../v1/overlay/src/phisinglenai/agents/gemini_explain.py). Mặc định cục bộ. Chỉ cân nhắc khi cả tùy chọn tài khoản và yêu cầu cho chính lượt này còn hiệu lực, đã kết thúc VERIFY bằng trả lời xác nhận đủ YES và E-ID, có hành động được phép và tra cứu trả MISS. Không dùng khi khẩn, chưa rõ, bỏ qua, dừng, lịch sử, lỗi, nguồn bị thu hồi hay chỉ giải thích.

Gửi tối đa một lần cho cả lượt đánh giá, chỉ mã hành động, cờ được duyệt và số lượng dấu hiệu. Không gửi câu hỏi tự do, mã E-ID, URL, HTML, dữ liệu nguồn, khóa hoặc định danh. BRIEF hoặc STEPS chỉ chọn cách trình bày. Mất quyền, phản hồi sai, quá hạn hay mất kết nối thì giữ bản cục bộ. Ghi đã tiêu lượt trước khi gửi, không thử lại tự động. Kiểm quyền lần nữa trước hiển thị. Tắt rồi bật lại không cấp lại quyền cho lượt cũ.
