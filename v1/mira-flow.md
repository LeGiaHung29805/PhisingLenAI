# Kiểm chứng cùng Mira trên máy Windows

[Mở Mira trong quy trình](runtime/open-mira-chat.cmd) khởi động cụm riêng, đăng nhập bằng tài khoản thử và hiển thị trang kiểm tra. Tài khoản thử chỉ dùng với dữ liệu tổng hợp. Cổng giao diện là `https://127.0.0.1:20443`. Chứng chỉ loopback được kiểm tra trong trình mở Chromium bằng mã ghim của cụm.

## Dùng thử

1. Ở **Kiểm tra**, gửi liên kết thử hoặc kèm HTML. Mức thấp chỉ có kết luận, hướng dẫn và góp ý. Từ mức trung bình có thể hỏi Mira. Mức rất cao chuyển thẳng tới hướng dẫn khẩn.
2. Ở **Đối chiếu**, xem cảnh báo cạnh Mira và chọn “Xem lý do”. Nút tạm dừng ở cạnh nhân vật cho phép dừng và tiếp tục hoạt ảnh. Khi thiết bị bật giảm chuyển động, giao diện dùng ảnh tĩnh.
3. Ở **Xác minh**, chọn một trong năm cách trả lời của câu hỏi chuẩn. Ví dụ nhỏ bên dưới có thể thay đổi theo những gì bạn đã xác nhận. Bạn cũng có thể nhập câu ngắn, sửa hoặc dừng. Thử “Tôi ứng tuyển, tôi đã ứng một nửa tiền cọc.” trên V1 để xem cách Mira hiểu trước khi lưu. Câu hỏi chuyên biệt về sự việc dùng các lựa chọn của kho đang phục vụ.
4. Ở **Hướng dẫn**, xem lại câu trả lời, lý do, việc cần làm trước, cách kiểm chứng và cách phòng tránh. Nếu bạn đã chuyển tiền hoặc cung cấp thông tin, đọc mục xử lý sự cố phù hợp. Câu hỏi “Bước tiếp theo?” dùng hướng dẫn hiện tại.

Để quay ca kiểm thử bằng dữ liệu tổng hợp, đặt biến môi trường `MIRA_RECORD=1` khi chạy `frontend/tests/test_assessment_browser.py` với cấu hình mặc định và PostgreSQL thử nghiệm. Tệp `mira-verify.webm` nằm trong thư mục bằng chứng `M4_EVIDENCE_DIR`. Đoạn quay bắt đầu sau đăng nhập và dừng ở kết luận của Mira. Không dùng tài khoản thật cho kịch bản này.

## Phạm vi và quyền riêng tư

- Câu hỏi tự do được phân loại trên thiết bị theo các chủ đề hỗ trợ. Endpoint `GET /api/v1/phishing/mira/chat` nhận mã chủ đề, cùng mã lượt và mã căn cứ khi cần. Endpoint này chỉ đọc. Lệnh xác nhận và sửa dùng API phiên có kiểm tra phiên bản và khóa chống gửi lặp.
- Tin nhắn chỉ ở trong bộ nhớ thẻ hiện tại, tối đa 30 lượt mỗi kết quả và 20 ngữ cảnh gần nhất. Đăng xuất hoặc tải lại sẽ xóa văn bản. Lịch sử trên máy chủ cho phép mở lại kết quả và các lựa chọn đã xác nhận còn hiệu lực.
- Kho tri thức cung cấp ví dụ có điều kiện từ các mục đã công bố. Mira hiển thị nguồn khi tra cứu thành công. Khi thiếu nguồn tra cứu, Mira vẫn có thể dùng [hướng dẫn cục bộ](../src/phisinglenai/verification/README.md) theo tình huống. Câu hỏi tự do không tự động xác nhận dữ kiện.
- Gemini chỉ chọn cách trình bày lời khuyên khi phiên đủ điều kiện và người dùng đồng ý ở cả **Tùy chọn → Cho phép diễn giải bên ngoài** và **Yêu cầu diễn giải ngoài cho lượt này**. Máy chủ gửi mã hành động, cờ dữ kiện và số lượng căn cứ. Văn bản trò chuyện, URL, HTML và tài liệu gốc không đi tới Gemini. Khi cần thêm bằng chứng hoặc khi nhà cung cấp lỗi, dùng hướng dẫn cục bộ.

## Khởi động và kiểm thử

Cài theo [hướng dẫn V1](README.md), thiết lập các biến bên dưới trước khi khởi tạo cụm 20443 theo [hướng dẫn runtime](runtime/README.md). Chỉ chạy `init`, `install-review` và `bootstrap` cho hồ sơ mới. Hồ sơ nằm ở `%LOCALAPPDATA%\PhisingLenAI\mira-chat`.

```powershell
$env:PLA_MIRA_STACK = '1'
$env:PLA_V1_JOB_STACK = '0'
$py = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
$entry = 'v1/runtime/stack.py'
& $py $entry status
```

Nếu cần dùng Gemini, đặt `GEMINI_API_KEY` trong tệp `.env` ở gốc worktree. Tệp này nằm ngoài Git. Biến môi trường của tiến trình được ưu tiên. Không đặt khóa trong frontend. Khi khởi động nguội, `start-mira` tự chọn Gemini nếu có khóa, còn `start` luôn khởi động cục bộ. Thay khóa cần dừng rồi chạy lại cụm riêng.

```powershell
& $py $entry stop
& $py $entry start
& $py $entry status
& $py $entry e2e
```

Khi mọi kiểm tra trạng thái đều đạt, mở một ví dụ B1 ở bước xác minh bằng `node v1/runtime/mira-check.mjs open-example`. Ví dụ tạo một lượt thử, không tự trả lời thay người dùng.

Phép thử sau gửi một yêu cầu Gemini thật có thể tính phí. Chạy riêng với tài khoản thử đang tắt đồng ý. Kiểm tra quá trình mở lại, rút đồng ý, phục hồi tùy chọn và số lượt gửi.

```powershell
& $py $entry stop
& $py $entry start-gemini
& $py $entry status
& $py $entry gemini-probe
```
