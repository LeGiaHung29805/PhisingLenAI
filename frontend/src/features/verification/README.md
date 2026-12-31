# M10 · Xác minh theo ngữ cảnh

[T018–T022](../../../../docs/specs/002-hax-postgresql-handover/tasks.md) · [Hợp đồng](../../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Kiểm thử](../../../../reports/m10-session-history.md)

- [VerificationPage](VerificationPage.tsx) hiển thị hội thoại và cảnh báo cùng một cột. VERIFY có lời mời theo tùy chọn đã ghim. SKIP không mở hội thoại. EXPLAIN_ONLY giữ hướng dẫn sẵn có. Không tự tạo phiên từ GET.
- Mỗi câu có năm lựa chọn theo tình huống. Lựa chọn và câu ngắn đều cần xác nhận. [Xem trước trên thiết bị](../../services/verification.ts) chỉ nhận một số câu rõ nghĩa. Không gửi chữ tự do. Có thể sửa câu đã xác nhận khi phiên còn mở, không tăng số câu. Bỏ qua cũng có xác nhận. Khi đã đóng chỉ đọc lại hoặc xóa.
- Dùng lại khóa và nội dung nếu mất phản hồi. Sau 409 đọc lại assessment, bỏ lựa chọn chưa ghi và yêu cầu kiểm tra. Tải lại từ lịch sử dùng đúng câu chờ và phiên bản trên máy chủ. Điểm thử nghiệm chỉ được phép bằng null. [Client](../../services/history.ts) kiểm cấu trúc, ID phiên và căn cứ trước khi hiển thị.
- [Góp ý](Feedback.tsx) gắn với kết quả, E-ID, câu hỏi hoặc lời khuyên cụ thể. Phản hồi 202 xác nhận chuyển sang hàng chờ. Xem [quy tắc xử lý](../../../../src/phisinglenai/feedback/README.md).
- [Xóa phần xác minh](../../../../src/phisinglenai/verification/README.md) giữ kết quả ban đầu và đánh dấu phiên đóng. [Lịch sử](../assessment/HistoryPage.tsx) cho phép xóa cả lượt hoặc toàn bộ tới mốc xác nhận. Tắt diễn giải ở [Tùy chọn](../assessment/Preferences.tsx) chặn lượt chưa gửi kể cả khi bật lại sau đó.
- [Dữ kiện bổ sung](ContextPanel.tsx) dùng cùng phiên với Mira. Xóa dữ kiện gửi phiên bản đang hiển thị và khóa chống lặp. Khi một thẻ khác vừa sửa phiên, máy chủ trả 409. Giao diện nạp lại phiên và yêu cầu xác nhận mới, giữ điểm cùng căn cứ ban đầu.
