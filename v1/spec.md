# V1 · Hợp đồng ghép thử

[Danh sách bản ghim](README.md) · [Kết quả chạy](report.md)

## Từ đầu vào đến hành động

1. Người dùng qua OIDC mở lượt đánh giá. Backend kiểm quyền, chống ghi lặp và tách URL với snapshot. Tải B1 cho URL hoặc B3 cho URL kèm HTML khi ở chế độ replay. Khớp hash và phiên bản gói. Lưu P1 một lần, cùng nhãn, bằng chứng, XAI, câu hỏi, phiên bản KB và định tuyến.
2. Chỉ mở phiên khi chính chủ thao tác. Khi phiên đang hoạt động, người dùng có thể trả lời câu hỏi hoặc mở **Bổ sung hoặc rút dữ kiện**. Giao diện [ContextPanel](overlay/frontend/src/features/verification/ContextPanel.tsx) không nhận văn bản tùy ý, không tự tạo phiên mới, không tự xác nhận hay dùng một câu cũ để trả lời câu mới.
3. Client cục bộ khác có thể dùng [Conversation](overlay/src/phisinglenai/agents/context_bridge.py) để lấy đề xuất từ VN8.2. Phải tạo đối tượng riêng cho từng chủ, assessment, session và object. Không chia sẻ instance hoặc credentials. Nạp chỉ mục của ứng dụng, gọi `consider`, hiển thị giá trị cũ và mã đề xuất. Chỉ khi người dùng chấp thuận mới gọi `confirm(preview, approved=True)`. Không dùng văn bản nháp làm kết quả điều tra. Không gửi nội dung trò chuyện từ React tới Python. Hai client gặp nhau tại cùng giao thức mã P0.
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

## Giới hạn

Bản ghép chỉ xác minh đường kết nối với dữ liệu kiểm thử. Giao diện có fixture 12 mã. Bài mô hình đi qua quy trình biên tập, duyệt và phát hành một mã JOB tổng hợp trong database tạm. Muốn áp dụng đủ 12 mã vào vận hành phải rà lại ánh xạ câu hỏi, nguồn, điều kiện thực tế và quyền phát hành. Chưa bật nhập hội thoại tự do trên web, Gemini tự động hay lưu nội dung thô. Mọi cụm test đều được đóng sau khi chạy.
