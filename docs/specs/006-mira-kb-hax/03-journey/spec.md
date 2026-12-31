# 3. Trải nghiệm cần đạt

[Chỉ mục 006](../spec.md) · [Thiết kế Mira mới](../../005-mira-agent/spec.md)


### 3.1. Bốn loại tương tác

| Người dùng đang ở đâu | Được làm gì | Tuyệt đối không làm |
|---|---|---|
| Chưa có lượt kiểm tra | Xem ví dụ theo chủ đề công khai, chọn “Tôi đã làm một thao tác”, “Tôi mới được yêu cầu”, “Tôi đang hỏi giúp” hoặc tự nhập câu. Chỉ đọc. | Không tạo phiên ngầm, không gán sự kiện cá nhân, không dùng hồ sơ người khác. |
| Có kết quả, chưa xác minh | Đọc tóm tắt, mở căn cứ, chọn bắt đầu nếu chính sách cho phép hoặc dừng. | Không ép xác minh để xem khuyến nghị cơ bản. Không xem chủ đề người dùng hỏi là sự kiện đã xảy ra. |
| Đang xác minh | Tối đa một câu, lý do, trợ giúp, các lựa chọn rõ nghĩa, “Bỏ qua câu này” và “Dừng hỏi”. Có thể đính chính bằng chữ rồi xem trước. | Không đồng thời đặt câu M7 và câu ngữ cảnh. Không tự xác nhận theo gợi ý hay cuộc trò chuyện trước. |
| Đã dừng, đã hoàn tất, hết hạn hoặc xóa | Chỉ đọc những phần còn đủ quyền. Mở hướng dẫn an toàn chung, gửi phản hồi, xem quyền lưu và xóa. | Không tạo lại lời khai cũ hoặc tiếp tục ghi vào phiên đóng. |

Khi người dùng mở trợ giúp theo yêu cầu, chỉ hiển thị nội dung hoặc bộ công cụ tự kiểm tra đang có quyền. Muốn lưu một câu trả lời mới phải đi vào phiên còn được phép cập nhật, cùng quy trình xác nhận. Xem trợ giúp không đặt lại ngân sách. Nếu đề nghị sửa khi phiên đã đóng, giải thích giới hạn và dẫn tới quy trình mới được phép. Không hứa sửa bản đã hoàn tất.

### 3.2. Thiết kế một màn hình đơn

**Phần nhìn thấy ngay** có một tiêu đề mức rủi ro, một bước cần làm và tối đa hai dấu hiệu đã kiểm chứng trong tình huống hiện tại. Nếu khẩn cấp, đặt việc dừng thao tác hoặc bảo vệ tài khoản trước. Thiếu bằng chứng thì nói rõ giới hạn. Phần giải thích điểm có thể mở tiếp.

> **Hãy tạm dừng chuyển tiền.**
>
> Bạn cho biết đã nộp một phần tiền cọc. Hãy giữ biên nhận và liên hệ đơn vị thanh toán về khoản đã gửi.
>
> **Bên tuyển có đổi nơi nhận tiền cọc không?**
>
> Nếu họ đổi nơi nhận, bạn cần kiểm tra lại qua kênh độc lập.
>
> [Đã đổi] [Vẫn như ban đầu] [Chưa có thông tin để so sánh] [Chưa rõ] [Trường hợp khác]
>
> [Bỏ qua câu này] [Dừng hỏi] [Sửa thông tin đã chọn]

Ví dụ trình bày trên chỉ hợp lệ nếu đã có xác nhận trả một phần và nguồn tương ứng còn hiệu lực. Chọn “Đã đổi” hiển thị bản xem trước “Bên tuyển đổi nơi nhận cọc. Mình sẽ giữ thông tin bạn đã ứng một phần.” Nút “Xác nhận” và “Quay lại” có độ nổi bật đủ để người dùng sửa, không đếm thêm lượt. Lời khuyên sau xác nhận cần nhắc dừng trả nốt, giữ chứng từ, liên hệ đơn vị thanh toán và xác minh bên tuyển độc lập. Nếu thiếu căn cứ cho một bước, chuyển sang mẫu đã duyệt phù hợp và nêu giới hạn.

**Gợi ý khám phá** xuất hiện trước khi có câu đang chờ. Đề xuất tối đa ba gợi ý phù hợp và “Xem chủ đề khác”, lấy từ danh mục đã duyệt, thay cho hai danh sách cố định. Ví dụ ở trang đầu có “Tôi được mời làm việc”, “Có người đòi phí”, “Tôi đã nhập mã”. Trong một lượt đang mở có “Vì sao cần dừng?”, “Tôi đã làm theo rồi”, “Kiểm tra qua đâu?”. Chọn gợi ý chỉ mở nội dung tương ứng hoặc xem trước. Tuyệt đối không biến thao tác chọn gợi ý thành YES. Khi KB không hoạt động, giữ các gợi ý trợ giúp chung an toàn.
