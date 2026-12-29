# V1 · Hợp đồng ghép thử

[Danh sách bản ghim](README.md) · [Kết quả P0](p0-report.md) · [Cách mở trên Windows](runtime/README.md) · [Kết quả lượt trước](report.md)

## Từ đầu vào đến hành động

1. Người dùng qua OIDC mở lượt đánh giá. Backend kiểm quyền, chống ghi lặp và tách URL với snapshot. Tải B1 cho URL hoặc B3 cho URL kèm HTML khi ở chế độ replay. Khớp hash và phiên bản gói. Lưu P1 một lần, cùng nhãn, bằng chứng, XAI, câu hỏi, phiên bản KB và định tuyến.
2. Chỉ mở phiên khi chính chủ thao tác. Khi phiên đang hoạt động, người dùng có thể trả lời câu hỏi hoặc mở **Bổ sung hoặc rút dữ kiện**. Giao diện [ContextPanel](overlay/frontend/src/features/verification/ContextPanel.tsx) luôn hỗ trợ chọn mã. Bản HTTPS riêng bật thêm cách diễn đạt bằng lời. Cả hai đều phải xem trước và xác nhận. Một câu chỉ được dùng cho một lượt đề xuất.
3. Client cục bộ khác có thể dùng [Conversation](overlay/src/phisinglenai/agents/context_bridge.py) để lấy đề xuất từ VN8.2. Phải tạo đối tượng riêng cho từng chủ, assessment, session và object. Không chia sẻ instance hoặc credentials. Nạp chỉ mục của ứng dụng, gọi `consider`, hiển thị giá trị cũ và mã đề xuất. Chỉ khi người dùng chấp thuận mới gọi `confirm(preview, approved=True)`. Không dùng văn bản nháp làm kết quả điều tra. Không gửi nội dung trò chuyện từ React tới backend. Python trong Web Worker chạy ngay trên thiết bị. Hai client gặp nhau tại cùng giao thức mã P0.
4. Đọc `GET /api/v1/phishing/assessments/{assessment}/sessions/{session}/context` và kiểm revision. Gửi `POST …/proposals` với topic, object_key, code, retract, revision, idempotency_key. Không có quyền ghi bản chính khi chỉ xem trước. Đề xuất cũ mất hiệu lực khi có đề xuất khác. Nếu mã cũ không khớp khi thay hoặc rút, đọc lại. Chỉ lưu sau `POST …/confirm` với proposal_id, revision và request_id. Đọc lại trạng thái chủ sở hữu. UI yêu cầu đọc lại nếu mất phản hồi, không tự gửi lại.
5. Topic JOB dùng UNPAID, PART_PAID, SAME, CHANGED. INVEST dùng DISPLAY, CREDITED, FEE_EXTRA, FEE_DEDUCT. RECOVERY dùng FEE_UNPAID, FEE_SENT, ACCESS_DENIED, ACCESS_GIVEN. Server phải kiểm mã trong bản KB của phiên. Giao diện chỉ thao tác object A và chỉ hiện mã khớp tập trên. Mã ngoài kho hoặc đã bị thu hồi không được tự thêm. Tránh nhập trường hợp trả đủ vào mã trả một phần.
6. Sau xác nhận, truy xuất theo mã và bản đã duyệt của phiên. Căn cứ trả về phải truy được từ mã và phiên bản. Giữ hướng dẫn dự phòng khi thiếu nguồn. Không đưa 22 nguồn kiểm tra của VN8.2 vào bản phát hành qua đường này. Dữ kiện tự khai không thay P1. Đóng hoặc xóa phiên giữ nguyên kết quả đánh giá ban đầu và sổ ngân sách.
7. Quyền đóng góp cho kho chung tách khỏi lưu dữ kiện của phiên. T032 chỉ xử lý mã đủ điều kiện theo chính sách đồng ý và duyệt. T033 xử lý lịch và trạng thái riêng. Lần ghép chạy nguồn tổng hợp. Không chạy thu thập công khai, gửi nội dung người dùng hoặc phát hành tài liệu thật.
8. Theo dõi qua trace đã lọc, vai trò và phiếu hợp lệ. AgentOps đo preview, ghi thành công, rút, sửa, từ chối, số gửi và trạng thái nguồn. Admin không được đọc ngữ cảnh riêng chỉ vì có phiếu chẩn đoán. Sổ gửi phía ứng dụng tách khỏi 38 biên nhận của phép đo bên ngoài.

## Điều kiện kiểm và lỗi

| Tình huống | Phản ứng bắt buộc | Bằng chứng |
|---|---|---|
| Phiên thay đổi, đề xuất cũ, thay nhầm trường | Từ chối, đọc lại và cần xác nhận mới | [Kiểm tra tích hợp](overlay/tests/integration/test_v1_connected.py) và M7 |
| Người dùng thay đổi ý định | Xem trước giá trị trước và sau, hủy không ghi | [Máy tính và mobile](browser-flow.mjs) |
| Phân quyền | Không cho người khác xem dữ kiện, SUPPORT cần quyền và phiếu cho trace | M11 và ca nối ba miền |
| XAI và lời khuyên | Khớp điểm replay, giữ nguyên P1, truy cập căn cứ bản đã duyệt | [Bài chạy mô hình](overlay/tests/integration/test_v1_model.py) |
| Mất nguồn | Tra lại sau thu hồi, ngăn hiển thị căn cứ cũ | M12 thu hồi giữa hai worker |
| Hết ngân sách, mất kết nối | Không tự gửi tiếp, tách giữ chỗ và biên nhận | M9 và M12 |
| Đếm theo khoảng | Lấy từ đầu khoảng đến trước cuối khoảng. Tính quyết định cùng cohort đề xuất và lệnh ghi theo thời điểm nhận riêng | [Điểm cắt kiểm thử](cutoff.txt) |

## Phạm vi P0 trên hạ tầng máy thử

### Nhập câu tiếng Việt

1. Chỉ bản build bật `VITE_LOCAL_AGENT=1` mới có ô nhập. Chọn JOB, INVEST hoặc RECOVERY. Chấp nhận tối đa 500 ký tự. Câu không được gắn vào URL, lịch sử trình duyệt của ứng dụng, log hoặc nội dung request. [Worker](runtime/worker.mjs) nạp Python, giao diện phân tích và hai từ điển cùng nguồn. Dữ liệu được truyền qua biến JSON. Không thực thi câu người dùng như mã.
2. [Bộ đọc](overlay/src/phisinglenai/agents/local_input.py) khởi tạo đối tượng VN-SCOPE-8.2 mới cho từng lần xem trước. Chỉ nạp mã đã xác nhận của sự việc A, đúng nhóm từ ảnh chụp trạng thái máy chủ. Không sử dụng câu trước nếu bị hủy. Không đưa bản nháp vào RAG. Đường này chỉ gọi `ingest`. Không dựng chỉ mục nghiên cứu hay dùng đầu ra văn bản của Agent để tư vấn.
3. Chặn câu riêng tư, chỉ thị bỏ qua quy tắc, trích dẫn, khác nhóm, còn tranh chấp, nhiều thay đổi, không phát sinh thay đổi hoặc rút sai trường. Khi chưa chắc chắn hoặc không tải được bộ đọc, yêu cầu nói rõ một ý hoặc chọn tay. API chỉ nhận mã sau kiểm tra danh sách cho phép. So lại giá trị cũ máy chủ trả về. Khi chủ phiên xác nhận, đọc lại phiên cùng revision mới.
4. [Kiểm thử bộ đọc](overlay/tests/unit/test_v1_input.py) bao phủ thêm, sửa, rút ở ba nhóm, rút nhầm đối tượng và câu không được tạo đề xuất. [Kiểm thử giao diện thật](runtime/probe.mjs) đối chiếu các trường mạng, chín lần thêm, thay hoặc rút thuộc ba nhóm, trường hợp mất worker và câu chứa dấu thử. Đối chiếu bảng trace, audit, event và proposal sau khi chạy. Không suy rộng kết quả sang mọi cách diễn đạt.

### Kho câu hỏi và RAG

Bản thử có ba câu độc lập về thúc ép, yêu cầu mật khẩu hoặc mã xác thực, và yêu cầu cài ứng dụng. Mỗi câu có lời giải thích. Cả ba đặt `separate_event=false`. Một mã khai báo về tình trạng trả cọc, nhận khoản rút hay quyền điều khiển máy không đồng nghĩa với câu trả lời YES của ba câu đó. Bản thử để trống mappings cho cả 12 mã.

- Nội dung gốc tổng hợp gồm mã, nhãn xác nhận, hành động và câu hỏi. Tính SHA-256 trên JSON chuẩn hóa, giữ bản gốc riêng tại máy. URI dưới tên miền `v1.test` là định danh thử. Không tải nội dung từ URI này. Một editor tạo nháp, tài khoản reviewer duyệt đúng hash, tài khoản release phát hành đúng phiên bản. Các tài khoản được tự động hóa trên cùng máy. Thời hạn bản thử 28 ngày.
- [Quy tắc bổ sung](context_advice.txt) chỉ xét phiên đã hoàn thành, tuyến VERIFY, KB quản lý, RAG được bật và có câu trả lời cấu trúc toàn NO. Chỉ dùng một hoặc hai mục đang có hiệu lực của cùng nhóm, cùng sự việc A, chưa ánh xạ sang sự kiện rủi ro. Mã mục phải khớp `context-{topic}-{code}`. Mỗi mục có dẫn chiếu `ITEM:{release}:{item}`. Đọc lại từ bản đã ghim và giới hạn bởi hạn ngắn nhất. Rút dữ kiện thì không lấy hướng dẫn từ đầu cũ. P1 bất biến.
- YES đi theo logic rủi ro đã có của M9. UNKNOWN, thiếu căn cứ hoặc ghép lẫn nhiều sự việc phải giữ đường an toàn, không gán căn cứ của một trường hợp khác. Mất hiệu lực nguồn thì không trả lại hướng dẫn cũ. Không tự phát hành nguồn cách ly, không dùng bản thử để khẳng định đã kiểm tra quyền tái sử dụng hay độ đúng ngoài thực tế.

### Đo tải và khôi phục

[Quy trình vận hành](runtime/README.md) mô tả dịch vụ và dữ liệu riêng. Lần chạy đầu tạo cặp model và KB rồi nạp trước cả hai mô hình. GET readiness kiểm tra B1, phép thử từng chế độ mới kết luận B3. Kiểm tra gói B1 bằng đối chứng NumPy trước khi sử dụng đường native. Tắt tăng tốc bằng cách dùng cấu hình mặc định chưa cấp thư viện. Có kiểm deadline, giới hạn chiều sâu, chỉ số nút và tính cộng của XAI. Không lưu cache ngữ cảnh giữa các chủ phiên.

Tách kết quả tải ngắn với kết quả nghiệm thu trên máy đích. So p95 với 150 ms cho B1 và 500 ms cho B3. Dùng cùng dữ liệu khi so sánh, ghi số tiến trình, cỡ mẫu, phản hồi lỗi và sai khác điểm. Các vòng đời nguồn, vai trò, phiếu và khôi phục phải vượt các cổng riêng, bất kể tốc độ. Chỉ diễn tập tạo sự cố và làm sai lệch dữ liệu trong bản sao tạm.
