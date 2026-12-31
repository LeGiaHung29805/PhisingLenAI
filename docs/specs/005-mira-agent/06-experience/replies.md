# Mẫu trả lời theo sự việc, hành động và nguồn

[18 HAX](spec.md) · [Các cặp đối chứng](../03-rules/cases.md) · [Kiểm giao diện 006](../../006-mira-kb-hax/07-hax/spec.md)

**Hợp đồng mẫu.** Dùng phiên bản, mục đích, điều kiện bắt buộc, điều cấm, hành động chính, thay đổi so với lần trước, mệnh đề được phép, loại nút và văn bản đã duyệt. Không đưa mã luật, trace, hash, điểm thử nghiệm, nhãn truy hồi hoặc mã câu vào nội dung người dùng. Các câu dưới đây là mẫu thiết kế.

## Chọn câu đầu theo thông tin mới nhất

| Điều kiện | Mẫu có thể hiển thị | Cấm kèm theo |
|---|---|---|
| JOB đã chuyển một phần rồi đổi nơi nhận | “Tạm dừng chuyển phần còn lại. Bạn đã gửi một phần cọc và bên tuyển vừa đổi nơi nhận. Hãy liên hệ ngân hàng qua kênh chính thức và giữ lại chứng từ.” | “Bạn đã nộp cọc chưa?” hoặc lời hứa lấy lại tiền |
| JOB sửa lại chưa nộp, nơi nhận vẫn đổi | “Mình đã sửa thành chưa nộp cọc. Bên tuyển đã đổi nơi nhận. Hãy kiểm tra lại với đơn vị tuyển dụng trước khi chuyển.” | Hướng dẫn khi đã mất tiền hoặc coi như cả vụ được rút |
| INVEST chỉ khấu trừ | “Bạn cho biết phí được trừ vào số tiền rút. Mình chưa xác nhận được tiền đã vào tài khoản của bạn.” | Câu cuối nếu đã xác nhận có ghi có, hoặc kết luận bị đòi nộp thêm |
| INVEST đổi sang chuyển ngoài | “Đừng chuyển thêm tiền để mở lệnh rút. Bạn vừa cho biết họ yêu cầu chuyển riêng. Hãy kiểm tra điều kiện rút qua kênh bạn tự tìm.” | Hỏi tiếp về cách tính phí khi đã xác nhận |
| RECOVERY mất ở vụ trước, chưa gửi phí mới | “Đừng ứng phí cho bên hứa lấy lại tiền. Khoản đã mất là ở vụ trước. Bạn chưa gửi phí cho bên này.” | Nói người dùng mất tiền hai lần |
| RECOVERY chỉ cho xem | “Nếu vẫn đang chia sẻ màn hình, hãy dừng lại. Bạn cho biết họ chỉ xem màn hình. Hãy kiểm tra xem có thông tin nhạy cảm nào từng hiện trên đó.” | Viết như thể đã cấp quyền điều khiển |
| RECOVERY đã cho điều khiển | “Hãy ngắt phiên điều khiển. Dùng thiết bị bạn tin cậy để liên hệ nơi quản lý tài khoản và kiểm tra hoạt động lạ.” | Trì hoãn vì thiếu tài liệu hay yêu cầu cấp thêm quyền |
| Chỉ biết có ô nhập trên trang | “Trang có ô nhập mã. Mình chưa biết bạn đã nhập gì. Đừng gửi mã cho mình.” | Suy rằng mã đã lộ, đọc lại mã hoặc hiển thị dữ liệu nhập |

## Khi cần hỏi, sửa hoặc từ chối

- Nếu chưa biết mức nộp cọc và câu có tác dụng, hiển thị Q43 với “Chưa nộp”, “Đã nộp một phần”, “Đã nộp đủ”, “Tôi chưa rõ”. Nêu lý do “Cách xử lý khác nhau tùy phần tiền đã gửi”. Ngoài nhóm lựa chọn có ô diễn đạt khác, bỏ qua và dừng. Không chọn sẵn.
- Nếu đã xác nhận một phần rồi nói “chưa đủ”, không đổi thành chưa nộp. Nếu nói “ý mình là chưa nộp đồng nào”, hiển thị “Đổi từ đã nộp một phần sang chưa nộp” với nút xác nhận và quay lại. Hủy thì giữ trạng thái cũ.
- Khi rút dữ kiện, chỉ nói “Đã rút thông tin về khoản cọc” sau khi máy chủ xác nhận. Nếu ghi thất bại, hiện “Chưa lưu được thay đổi. Bạn có thể thử lại”. Dùng lại khóa lệnh.
- Khi bấm dừng, không có câu hỏi cuối mẫu. Hết lượt nhưng còn quyền sửa thì cho xem và sửa dữ kiện cũ. Không dùng nút sửa để mở thêm lượt.

## Lắp câu và dự phòng

1. Ưu tiên bước cần làm ngay, sau đó nêu điều người dùng vừa xác nhận hoặc dấu hiệu có thể mở. Tách nhãn “Bạn cho biết”, “Trên trang” và “Hướng dẫn tham khảo”. Mỗi câu giữ liên kết nội bộ với đúng căn cứ để có thể gỡ khi rút.
2. Khi thẻ đủ quyền, gắn nguồn sát câu có căn cứ. Khi gỡ nguồn phải bỏ nguyên nhận định phụ thuộc. Giữ cảnh báo độc lập còn hiệu lực. Nếu đang xem lịch sử, có thể nói “Hướng dẫn tham khảo này không còn dùng được”.
3. Với lỗi kho, dùng “Mình chưa kiểm tra được tài liệu tham khảo lúc này” nếu cần giải thích. Với thiếu căn cứ, dùng “Mình chưa đủ thông tin để xác nhận điều này”. Với thông tin trái nhau, chỉ nêu phần chưa thống nhất. Không hiện tên lỗi hạ tầng.
4. Chỉ chọn biến thể câu chữ trong cùng ý nghĩa. Tải lại giữ lựa chọn theo biên nhận. Nếu hết quyền thì dựng lại mẫu cục bộ tương thích. Không gọi Gemini để thay từ đồng nghĩa.
5. Kiểm bằng văn bản nhìn thấy và tên điều khiển mà trình đọc màn hình đọc được. Thu cửa sổ về 360 px, dùng bàn phím xác nhận, quay lại và rút. Sau lỗi, giữ tiêu điểm tại nơi sửa. Không để mã trace lọt qua tooltip, thuộc tính hỗ trợ đọc hoặc bản sao kết quả.
