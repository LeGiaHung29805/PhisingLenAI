# Thứ tự làm P1/P2

Đọc [file đầu tiên](00_DOC_DAU_TIEN.md) trước. Đây là thứ tự triển khai được đề nghị, không phải danh sách công việc đã hoàn thành.

Mã T001–T040 dùng để tìm việc cụ thể trong [danh sách công việc](03_BACKEND/tasks.md). Mỗi việc ghi rõ file cần tạo/sửa. Chỉ đánh dấu xong sau khi có mã nguồn và bằng chứng kiểm tra; việc có sẵn màn hình trong bản thử chưa có nghĩa là tính năng thật đã xong.

## P1 — Phải xong trước khi cho dùng thử với dữ liệu thật

| Thứ tự | Việc cần làm | Đối chiếu công việc | Kết quả phải có trước khi đi tiếp |
|---|---|---|---|
| 1 | Xem bản thử, chốt chức năng và dữ liệu gửi/nhận giữa giao diện với phần xử lý | T001–T002 | Thống nhất trường dữ liệu, cách báo lỗi và các chức năng sẽ xây; ghi thay đổi vào tài liệu |
| 2 | Kết nối PostgreSQL, tạo bảng, đăng nhập, kiểm tra quyền, che thông tin riêng và chống ghi lặp | T003–T007 | Người này không xem/sửa được lượt của người khác; gửi lại cùng yêu cầu không tạo thêm kết quả |
| 3 | Làm phần duyệt/phát hành hướng dẫn tối thiểu; chuẩn bị bản hướng dẫn và bộ câu hỏi đầu tiên | Phần tri thức của T023–T024; phần mã nguồn vẫn theo danh sách việc | Có bản đã duyệt và người phát hành hợp lệ để lượt mới sử dụng. Chưa cần làm đẹp toàn bộ màn quản trị |
| 4 | Đọc địa chỉ và bản sao trang; thống nhất cách lấy các dấu hiệu; chuẩn bị nguồn và nhãn nghiên cứu | T008–T009 và T027–T029 | Cùng một trang luôn được đọc theo cùng cách; biết phần nào thiếu; có quyền dùng dữ liệu; không đưa trang trùng vào nhiều tập |
| 5 | Huấn luyện, kiểm tra và chốt cách đánh giá ban đầu | T030–T031 | Có báo cáo thật, bộ công cụ đã được duyệt và có thể chạy lại; chưa đạt thì tiếp tục sửa, không lấy điểm giả từ prototype thay vào |
| 6 | Nối công cụ đánh giá vào ứng dụng; trả kết quả, căn cứ và lời nhắc ban đầu | T010–T014 | Luồng thật từ gửi trang đến kết quả chạy được; thiếu dữ liệu có thông báo; lỗi không bị hiểu thành nguy cơ thấp |
| 7 | Xây hỏi đáp, sửa trước xác nhận, bỏ qua, lời khuyên, lịch sử, xóa, tùy chọn và góp ý | T015–T022 | Giữ nguyên điểm ban đầu; tiếp tục đúng câu; không tự gửi phần soạn lời khuyên nhiều lần; quyền ghi nhớ và đóng góp tách riêng |
| 8 | Hoàn thiện quản trị và khả năng khắc phục lỗi | Hoàn tất T023–T026, gồm phần mô hình của T024 | Duyệt/phát hành/thu hồi có quyền và lý do; xem lỗi; tiếp nhận góp ý; trở lại cách đánh giá trước nếu bản mới có lỗi |
| 9 | Kiểm toàn bộ P1 và ghi cách chạy lại | Phần P1 của T038–T040 | Kiểm hai tiến trình cùng xử lý, lỗi chờ quá lâu, sai người dùng, nguồn bị thu hồi, xóa rồi gửi lại; lưu kết quả kiểm tra |

**Lưu ý về thứ tự:** danh sách 40 việc được chia theo nhóm chức năng nên phần dữ liệu T027–T031 nằm phía sau trong tài liệu. Khi làm thật, phải hoàn thành phần cần thiết của nhóm này **trước T010–T014**. T023–T024 được tách làm hai lượt: hướng dẫn ban đầu làm sớm; việc phát hành công cụ đánh giá chỉ làm sau khi có kết quả ở bước 5. Không có yêu cầu phải xây xong toàn bộ màn quản trị trước khi thử từng phần bằng dữ liệu giả.

### Điều kiện kết thúc P1

- [ ] Người dùng gửi địa chỉ/bản sao trang và xem được kết quả thật cùng căn cứ.
- [ ] Có đăng nhập và kiểm quyền; không lộ dữ liệu người khác.
- [ ] Điểm ban đầu không đổi khi trả lời thêm, sửa câu, xem lại hoặc đổi hướng dẫn.
- [ ] Gửi lại cùng yêu cầu không tạo thêm kết quả; hai bên cùng thao tác không làm sai dữ liệu.
- [ ] Dừng hỏi hoặc tắt soạn lời khuyên vẫn nhận được hướng dẫn có sẵn.
- [ ] Mỗi lượt chỉ được gửi tối đa một yêu cầu soạn lời khuyên; chờ quá lâu không tự gửi lần hai.
- [ ] Thu hồi hướng dẫn có hiệu lực cả khi mở lại kết quả cũ.
- [ ] Có cách sao lưu, khôi phục, xóa theo thời hạn và hướng dẫn chạy từ máy mới.
- [ ] Kết quả kiểm tra được ghi rõ, không còn lỗi nghiêm trọng trong phạm vi cho dùng thử.

## P2 — Làm sau khi nền tảng P1 ổn định

| Thứ tự | Việc cần làm | Công việc | Kết quả phải có |
|---|---|---|---|
| 10 | Tổng hợp mẫu được cho phép đóng góp, duyệt rồi mới dùng lại | T032 | Không lấy dữ liệu riêng của một lượt làm lời khuyên cho người khác; chặn mẫu hiếm, hết hạn hoặc đã thu hồi |
| 11 | Đọc lại các nguồn được phép theo lịch | T033 | Bật/dừng được, phát hiện trùng, có ghi lỗi, không tự phát hành nội dung chưa duyệt |
| 12 | Nhớ cách trình bày khi được cho phép, báo khi hướng dẫn thay đổi | T034 | Có thể tắt; không gộp quyền ghi nhớ với quyền đóng góp; không làm đổi điểm ban đầu |
| 13 | Làm báo cáo, kiểm câu hỏi/lời khuyên và thử trải nghiệm với người dùng | T035–T036 | Biết lỗi nằm ở đâu, số liệu đến từ đâu; phân biệt dữ liệu giả với người dùng thật |
| 14 | Kiểm lại toàn bộ phần mới và cập nhật bàn giao | Phần P2 của T038–T040 | Không làm hỏng P1; tài liệu và cách chạy theo kịp thay đổi |

**T037 là nhánh mở rộng có điều kiện:** chỉ thử cách đánh giá phức tạp hơn sau khi cách ban đầu đã được kiểm chứng, có dữ liệu và đủ nguồn lực. Không cần hoàn thành nhánh này mới được chốt P2. Đọc chữ trong ảnh hoặc tài liệu, phân tích hình ảnh và các hướng tương tự cũng cần đánh giá riêng trước khi đưa vào dùng thật.

## Trước khi chuyển việc cho người tiếp theo

Ghi người phụ trách, ngày xong, mã thay đổi và đường dẫn kết quả kiểm tra cho từng việc đã làm. Nếu có bước bị chặn, ghi rõ thiếu gì và việc nào còn làm tiếp được; không đánh dấu hoàn tất chỉ vì đã có giao diện mô phỏng.
