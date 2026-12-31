# 02 · Dữ kiện, tiếng Việt và phạm vi

[Lưu, sửa, rút và hội thoại mẫu](session.md) · Nối [dịch vụ xác minh](../../../../src/phisinglenai/verification/service.py), kiểm A10–A13 bằng hai chủ và hai cửa sổ.

[Đặc tả](../spec.md) · [Ngân hàng câu hỏi](../04-questions/spec.md) · [VN-SCOPE-8.2](../../vn-scope82/spec.md)

## Bốn loại căn cứ

| Loại | Được dùng | Không được suy ra |
|---|---|---|
| Quan sát trong bản chụp | Đặc trưng, vị trí, E-ID, nguồn URL hoặc HTML, độ phủ | Có ô mật khẩu không chứng minh người dùng đã gõ. HTTPS không chứng minh chủ thể |
| Dự đoán của mô hình | P1, mức, giới hạn, chiều đóng góp so với mốc | Một đóng góp không chứng minh ý đồ hoặc xác suất mất tiền |
| Tự khai đã xác nhận | Hành động, người liên hệ, kênh, tình trạng của đúng sự việc | Không nâng thành sự thật đã được tổ chức xác minh. Lời người khác không ghi cho chủ tài khoản |
| Kiến thức đã duyệt | Mệnh đề có phạm vi và vị trí trích dẫn | Thẻ giống tình huống không chứng minh website đã lừa đảo |

Mọi dữ kiện gắn chủ, lượt, phiên, đối tượng, hành động, giai đoạn, trường, nguồn, phiên bản và mốc thay đổi. Tách yêu cầu, dự định, đã thực hiện và hậu quả. Một câu có thể nhắc hai việc. Nếu chưa rõ việc nào, chỉ cho người dùng chọn việc đang nói đến, không gắn mặc định vào bên nhận gần nhất. Xác định sai đối tượng là lỗi chặn nghiệm thu.

## Năm tập dùng để hiểu tiếng Việt

| Tập | Nội dung cần quản lý | Ví dụ và đối chứng |
|---|---|---|
| Từ điển sự kiện | Mã, định nghĩa, đối tượng, giá trị hợp lệ, điều kiện rút | Đề nghị nộp cọc Q25 khác mức đã nộp Q43 |
| Từ vựng | Biến thể vùng miền, dấu, từ viết tắt, cụm đồng nghĩa và ngoại lệ | “cọc”, “ứng trước” có thể là đặt phòng hoặc nhận việc |
| Mẫu câu | Chủ ngữ, phủ định, trích dẫn, điều kiện, thời gian, đính chính | “Họ bảo đừng đọc mã” khác “họ bảo đọc mã” |
| Mẫu phân loại | Câu tổng hợp, nhãn đề xuất, đoạn chứng minh, nhãn xung đột, người rà | “Đã chuyển đợt đầu, chưa chuyển nốt” → PART_PAID |
| Tập đánh giá | Cặp thay đổi một yếu tố, nhãn độc lập, bộ chia nhóm và lịch sử sử dụng | Cùng câu nhưng đổi “tôi” thành “bạn tôi” phải đổi phạm vi |

Mỗi tập có phiên bản, tác giả, căn cứ sử dụng và lịch thay đổi. Không đưa câu đánh giá hay nhãn đóng vào kho truy hồi. Tách gia đình nguồn, người viết, khuôn tình huống và cặp đính chính giữa các phân vùng. Chỉ dùng câu tổng hợp hoặc dữ liệu được phép, loại tên, tài khoản, mã xác nhận, thông tin định danh và liên kết cá nhân trước khi lưu mẫu.

## Trình tự xử lý trên thiết bị

1. Giới hạn 500 ký tự. Chặn bí mật có vẻ là giá trị thật, không lặp lại, không ghi lịch sử, không gửi. Lời nhắc “không chia sẻ OTP” vẫn hợp lệ.
2. Giữ dấu câu để tách mệnh đề. Chuẩn hóa viết hoa và đối sánh không dấu song song với bản có dấu. Không ép “chua” thành một lời phủ định khi còn mơ hồ. Giữ phạm vi của “nếu”, “chưa”, “không còn”, “họ nói” và “đính chính”.
3. Phân biệt hỏi, cung cấp dữ kiện, sửa, rút và dừng. Yêu cầu giải thích không ghi dữ kiện. Chỉ đưa mã đề xuất vào luồng xem trước. Trường hợp chưa rõ hiển thị nhãn lựa chọn có thể sửa. Bộ đọc lỗi vẫn dùng được lựa chọn thủ công.
4. Hiển thị trước từng thay đổi độc lập. “Tôi đã nộp một phần và họ đổi người nhận” có hai đề xuất Q43 và Q44, lần lượt xác nhận, hủy ý hai vẫn giữ ý một. Một câu chọn nhiều như Q49 có một lần xác nhận cả tập.
5. Bản sửa thay đúng trường cùng việc. Rút tạo mốc vô hiệu, không phục hồi giá trị cũ, không tự đổi thành phủ định. Loại lời khuyên và trích dẫn phụ thuộc ở mọi lần đọc. Rút thông tin khác với xóa cả phiên.

### Các cặp không được nhập làm một

- Sàn hiển thị đã trả và ngân hàng thực ghi có. Q35.UNCHECKED không được đổi thành DISPLAY.
- Phí khấu trừ từ tiền rút và đòi chuyển thêm. Q36.INFO không tạo yêu cầu chuyển riêng.
- Khoản bị mất lần đầu và phí cho bên hứa lấy lại tiền. Đã gửi biên lai không có nghĩa đã cho điều khiển thiết bị.
- Cài ứng dụng, chỉ tải tệp và cho xem màn hình là ba sự kiện. Không chuyển Q46.VIEW thành ACCESS_GIVEN.
- “Chuyển đủ rồi” ở Q43 là FULL, không được ép vào PART_PAID của phiên cũ.
