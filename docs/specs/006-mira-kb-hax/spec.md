# 006 · Mira chọn câu hỏi từ kho tri thức và giải thích cho người dùng theo 18 HAX

**Bộ thử 006 · đối chứng đã khóa** · [Đặc tả triển khai 005](../005-mira-agent/spec.md)

006 giữ nguyên 12 câu và 61 lựa chọn của thí nghiệm. Dùng 005 cho thiết kế phiên tiếp theo với 49 câu và 194 lựa chọn. Không ghép các mã câu của hai bộ, cộng số ca hay áp ngưỡng của bài tập vào hệ thống thật.

[2. Bằng chứng từ ba dự án](02-research/spec.md)

[3. Trải nghiệm cần đạt](03-journey/spec.md)

<a id="bank"></a>

[4. Ngân hàng câu hỏi và lựa chọn](04-bank/spec.md)

<a id="select"></a>

[5. Thuật toán chọn câu và xử lý hội thoại](05-selection/spec.md)

<a id="contract"></a>

[6. Hợp đồng triển khai cho backend, KB và frontend](06-contract/spec.md)

<a id="hax"></a>

[7. Hiển thị theo 18 HAX và ranh giới giữa USER với Admin](07-hax/spec.md)

[8. Giám sát và sửa lỗi theo nguyên nhân](08-operations/spec.md)

<a id="eval"></a>

[9. Vòng đánh giá chạy ngay](09-eval/spec.md)

<a id="work"></a>

[10. Chia việc để giao cho người khác](10-handover/spec.md)

## 1. Mục tiêu và giới hạn bàn giao

Một người vừa gửi liên kết tuyển dụng, đã xác nhận nộp một phần tiền cọc và hỏi “giờ phải làm gì?”. Mira cần đưa bước xử lý phần tiền đã gửi ngay, sau đó mới cân nhắc hỏi bên tuyển có đổi nơi nhận tiền hay không. Câu trả lời phải giải thích được vì sao cần hỏi, có đường “Chưa rõ”, dừng hoặc sửa, và không ép người dùng chọn sai sự thật. Người đọc không cần hiểu mã mô hình hay mã truy vết để hành động.

**Đã có trong nhánh này** gồm một đặc tả, dữ liệu tiếng Việt tổng hợp, mã thử chọn câu với KB giả lập chỉ đọc, phép đo trên mã Mira hiện hữu và báo cáo kết quả. Người nhận việc có thể chạy mà không cần nhánh 005, tài khoản đám mây hoặc khóa Gemini. **Còn phải triển khai** các thay đổi giao diện, API, PostgreSQL, bản tri thức thật và vận hành. Việc duyệt nhánh này không kích hoạt tính năng trên ứng dụng.

### 1.1. Các quyết định cần duyệt

| Mã | Quyết định và giới hạn |
|---|---|
| D1 | Mở quyền đọc **khung câu hỏi và các thẻ đủ điều kiện** cho bộ điều phối phía máy chủ. Không cấp SQL tự do, quyền soạn KB hoặc đọc hồ sơ khác cho Agent hay LLM. |
| D2 | Tách gợi ý chủ đề ở màn hình đầu, câu xác minh bắt buộc theo M7, câu ngữ cảnh tự nguyện và câu người dùng tự mở. Chỉ có một câu cần trả lời tại một thời điểm. |
| D3 | Trước khi hỏi thêm tự động, mô phỏng từng lựa chọn trên bản sao trạng thái. Chỉ hỏi nếu câu giúp quyết định việc cần làm, bảo vệ quyền an toàn hoặc giải quyết mâu thuẫn do người dùng chủ động yêu cầu sửa. |
| D4 | Cho người dùng thấy việc nên làm, căn cứ, điều chưa biết và cách kiểm tra. Tách mã kỹ thuật sang kênh hỗ trợ có phân quyền. Vẫn mở được mọi căn cứ hợp lệ và gửi góp ý đúng mục. |
| D5 | Không đổi điểm phân tích URL đã ghi, không phát hành nguồn nháp, không huấn luyện từ câu tự do. Quy tắc và mẫu hoạt động khi không có LLM. Giữ quyền diễn giải hiện tại tối đa một lần. |
| D6 | Khóa đề trước khi đo, so hai phương án trên cùng tình huống, công khai cả lỗi còn lại. Không tự đưa đáp án eval hay phản hồi trực tiếp vào KB công khai. |
