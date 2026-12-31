# 01 · Điều phối một phiên Mira

[Từng bước và điểm nối mã](pipeline.md) · [Lý do lựa chọn](research.md) · Chạy A01–A06 và A13 bằng bộ tra giả trước khi nối kho thật.

[Đặc tả](../spec.md) · [Luật](../03-rules/spec.md) · [Hợp đồng](../contracts.md)

Một trợ lý đi cùng một lượt kiểm tra. Máy chủ giữ trạng thái và quyết định bước tiếp theo. Bộ hiểu tiếng Việt đề xuất thông tin. Người dùng mới xác nhận. Bộ tra cứu tìm nguồn. Bộ trình bày diễn đạt quyết định đã chốt.

## Từ liên kết đến hành động

| Trạng thái | Người dùng thấy và làm được | Điều kiện chuyển |
|---|---|---|
| Chưa kiểm tra | Nhập URL, HTML đã bỏ thông tin riêng hoặc bản chụp. Hỏi Mira về cách kiểm tra | Lỗi đầu vào giữ bản nháp tại máy. Hỏi chung không khởi chạy phân tích |
| Đang kiểm tra | Phạm vi, tiến độ thật và cách xử lý lỗi | Chưa có P1 thì không mở xác minh. Có dấu hiệu khẩn do người dùng nêu thì hiện nhắc phòng ngừa có điều kiện ngay |
| Đối chiếu | P1, mức, giới hạn, E-ID, hướng dẫn đầu tiên | B1 chỉ URL. B3 có nội dung. HTML thiếu cấu trúc được chuyển B1 theo chính sách. Không suy gửi dữ liệu từ sự có mặt của ô nhập |
| Mời xác minh | Nêu lợi ích, tối đa bao nhiêu câu, quyền từ chối, hạn lưu | Người dùng chủ động bắt đầu. Thiếu quyền, nguồn bị chặn hoặc hết hạn thì chỉ hiện phần còn hợp lệ |
| Đang hỏi | Một câu, lý do, cách chọn, trả lời tự do, bỏ qua, dừng | Đáp án hoặc câu tự khai đi qua xem trước. Hỏi về E-ID giữa chừng chỉ đọc, giữ nguyên câu và nháp |
| Xem trước | Hiện ý hiểu, đối tượng, thay đổi so với trước, nút sửa, hủy, xác nhận | Hủy không ghi. Sau xác nhận kiểm tra lại phiên, cập nhật dữ kiện, đánh giá luật rồi mới xem có hỏi tiếp |
| Hướng dẫn | Hành động, căn cứ, phần chưa biết, quyền xóa và góp ý | Có thể đọc lại, không tự mở vòng hỏi mới. Hết hạn hoặc xóa phải loại dữ liệu tương ứng |

## Giới hạn và thứ tự

Giữ [Gate 2](../../../../src/phisinglenai/assessment/policy.py) theo P1 **chưa làm tròn**. Trên [0, 0.35) không tự mời, tự mở tối đa 1 câu. Trên [0.35, 0.65) tối đa 3. Trên [0.65, 0.85) tối đa 2. Từ 0.85 đến 1 chỉ giải thích, 0 câu. Mức nghiêm trọng không cần người dùng trả lời để được hướng dẫn.

1. Kiểm chủ sở hữu, trạng thái xóa, thời hạn, quyền và phiên bản. Ghim kết quả, policy, gói tri thức, câu hỏi, bộ chọn, mẫu, quyền và cấu hình diễn giải theo lượt.
2. Bỏ đề xuất chưa xác nhận khỏi quyết định. Tách các trường mâu thuẫn theo [03](../03-rules/spec.md) trước khi xét khẩn. Trên mỗi sự việc, áp [luật theo thứ tự](../03-rules/spec.md). Hiện cảnh báo khẩn trước truy hồi. Nếu không khẩn, kiểm câu đang chờ còn hợp lệ. Không đổi thứ tự chỉ vì tải lại.
3. Chỉ khi còn được hỏi, lập tập ứng viên theo [04](../04-questions/spec.md). Chọn tối đa một ý. Hết ứng viên, đủ căn cứ, hết trần, người dùng dừng hay đã cần bảo vệ thì ghi lý do dừng. Không tạo câu đuôi trong lời khuyên.
4. Chốt theo dữ kiện hiện hành, tra thẻ cùng bản và dựng bản cục bộ. Chỉ xét diễn giải sau các cổng ở [06](../06-experience/spec.md). Đọc lại kiểm quyền và nguồn lần nữa, không phát sinh yêu cầu mới.

**Cách đếm đề xuất cho phiên mới.** Mỗi ý phát chủ động lần đầu tiêu một chỗ, kể cả bỏ qua hay bị thay thế sau sửa. Hỏi lại, xem lý do, sửa cùng ý và hiển thị lại không tăng số này. Trả lời nhiều ý trong một câu vẫn dùng một chỗ. Tách chỉ số đã phát với đã xác nhận. Tự khai không cấp thêm lượt. Đã bấm dừng thì chốt cục bộ. Chốt dừng phát câu. Phiên chưa xóa, còn quyền có thể sửa hoặc rút trong 24 giờ kể từ khi mở kể cả sau khi chốt, không gia hạn khi đọc lại. Bổ sung tự nguyện sau cảnh báo cũng trong hạn này. Sau khi người dùng chọn dừng, không nhận bổ sung mới, vẫn cho sửa hoặc rút ý cũ trong hạn. Không tự mở lại vòng hỏi.

**Lỗi và phục hồi.** Mất mạng sau gửi thì giữ cùng lệnh chờ và khóa lặp. Phiên khác đã sửa thì tải lại, đánh dấu khác biệt và yêu cầu xác nhận mới. Khi một câu mất điều kiện, đóng câu với lý do và hủy nháp phụ thuộc. Không dùng nội dung của phiên vừa xóa để gợi ý ở lượt kế. Danh sách 100 URL tạo các phạm vi riêng. Muốn hỏi chi tiết phải mở đúng dòng.
