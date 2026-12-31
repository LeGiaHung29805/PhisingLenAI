# Kho dữ kiện riêng và lịch sử thay đổi

[Quy tắc tiếng Việt](spec.md) · [Lệnh ghi](../contracts.md) · [Đóng góp dữ liệu](../05-knowledge/05-intake/spec.md)

**Phạm vi.** Dùng cơ sở dữ liệu hiện có cho lệnh được phép lưu, tách phần tự khai khỏi quan sát của trang. Đề xuất dưới đây là ràng buộc logic cho phiên mới. Kiểm tra các bảng M7 trước khi thêm cấu trúc tương đương. Không mở bảng chat nguyên văn để cấp ngữ cảnh chung.

| Tập dữ liệu | Khóa và nội dung được giữ | Cách đọc và xóa |
|---|---|---|
| Liên kết sự việc | Chủ lấy từ máy chủ, assessment, phiên, incident, mục đích, actor, object, giai đoạn. Có thể có quan hệ vụ sau với vụ trước | Tra đúng khóa ghép. Quan hệ chỉ giải thích diễn tiến, không kế thừa giá trị tài chính hoặc quyền |
| Sự kiện | ID duy nhất, thứ tự tăng trong phiên, mã câu và tập lựa chọn chuẩn, phiên bản, hình thức chọn tay hoặc chữ đã xác nhận, ID bị thay thế, thao tác xác nhận, sửa hoặc rút | Kiểm chủ ở mỗi lệnh. Không lưu văn bản gốc, tiền cụ thể, số tài khoản, tên hay mật khẩu. Không dùng làm chỉ mục tìm kiếm chung |
| Trạng thái hiện hành | Tối đa một phiên bản hiệu lực cho mỗi việc, đối tượng, thời điểm và trường. Mang revision tăng dần và mã mâu thuẫn | Tạo lại từ sự kiện còn được giữ. Mốc rút loại cả giá trị cũ, không phục hồi sự kiện trước đó. Không ghi NO thay cho rút |
| Quyền và biên nhận | Phiên bản đồng ý riêng từng mục đích, hạn tuyệt đối, phiên bản lệnh, khóa lặp dưới chủ phiên và kết quả tối thiểu | Kiểm quyền trước biên nhận. Khi xóa, biên nhận không chứa lựa chọn và không được cấp lại quyền đọc. Kiểm toán chỉ còn thông tin được phép |

## Xử lý trên thiết bị và máy chủ

1. Chuẩn hóa Unicode, giữ bản người dùng nhìn thấy ở thiết bị. Đánh dấu phủ định, sửa lời, trích dẫn, ai làm, việc nào, giai đoạn nào. Nếu nhận thấy bí mật thì bỏ giá trị đó trước mọi đề xuất và khuyên không gửi. Tách câu chứa nhiều việc. Không ghi chuỗi ban đầu vào log, chỉ mục, hàng đợi hay telemetry.
2. Hiện từng đề xuất với điểm khác so với dữ kiện đang giữ. Chọn tay hoặc xác nhận chữ đi qua một lệnh kiểm kiểu duy nhất. Đề xuất chưa rõ người hay đối tượng thì yêu cầu chọn phạm vi trong cùng bước. Khi không có quyền lưu, không gửi lệnh chứa dữ kiện, vẫn cho xem hướng dẫn tại chỗ theo thông tin người dùng đang thấy.
3. Trong giao dịch ngắn kiểm phạm vi, biên nhận, phiên bản, câu đã cấp và mã. Khi lưu hợp lệ, thêm sự kiện, cập nhật trạng thái hiện hành, loại kết quả phụ thuộc, tăng revision và tạo biên nhận cùng lúc. Từ chối khóa chéo phiên và ngăn thao tác đồng thời ghi đè. Chỉ cấp quyền đọc sau khi commit thành công.
4. Hạn sửa và rút 24 giờ tính từ lúc mở theo 005. Không đồng nhất hạn này với thời gian giữ mọi loại dữ liệu. Dùng hạn sớm nhất trong quyền và chính sách lưu tương ứng, không tự kéo dài khi xem. Sau khi hết quyền ghi, còn đường xóa theo chính sách M7. Xóa xác minh giữ P1, xóa cả lượt thì chặn mọi đường đọc. Gỡ đề xuất, cache, tác vụ và đóng góp có liên kết theo [quy tắc rút](../05-knowledge/05-intake/spec.md).

## Ca phát lại đa lượt

| Tin nhận được | Trạng thái sau khi xác nhận | Điều cấm |
|---|---|---|
| “Má tui chuyển rồi, tui chưa chuyển chi” | Hai chủ thể riêng. Nếu không đủ phạm vi cho người kể hộ, không lưu thay mẹ. Chỉ ghi chưa chuyển cho người dùng khi xác định đúng khoản | Không đổi thành người dùng đã chuyển |
| “Hôm qua em cọc nửa. Giờ họ kêu gửi qua số khác” | Một khoản JOB và hai ý Q43.PART_PAID, Q44.CHANGED nếu đã có nơi nhận gốc. Duyệt từng ý | Không dùng chữ “gửi” để ghi đã gửi phần còn lại |
| “À nhầm, tui đang kể chuyện bạn. Rút vụ cọc của tui đi” | Xác định cụ thể việc cần rút, xem trước từng trường. Nếu rút toàn việc thì loại mọi phụ thuộc của việc đó | Không rút cả sự việc độc lập khác hoặc giữ cảnh báo đã nộp dưới tên chủ tài khoản |
| “Trang bảo rút xong rồi, em chưa coi app ngân hàng” | Q35.UNCHECKED. Chỉ xác nhận trạng thái hiển thị chưa đủ để biết đã xem lịch sử nhận | Không dùng K17 khi chưa kiểm tra |
| “Bên lấy lại tiền mới xin xem màn, em hổng có cho bấm” | Chưa đủ biết đã chia sẻ hay chưa. Chỉ sau xác nhận “có cho coi, không cho điều khiển” mới là Q46.VIEW | Không chuyển thành Q46.ACCESS_GIVEN |
| “Họ nhắn ‘không bao giờ gửi OTP’” | Lời cảnh báo trích dẫn, không có hành vi gửi mã | Không gán Q14.DONE hay mở cảnh báo lộ mã |

**Bàn giao.** Viết ca tranh chấp giữa hai thiết bị, mất mạng sau commit, quyền bị rút trước phát lại, đổi tài khoản và xóa trong lúc chờ. Đối chiếu số sự kiện, nội dung trạng thái sau tải lại và số lần hỏi. Không lấy câu trả lời nghe hợp lý làm bằng chứng dữ liệu đã được sửa.
