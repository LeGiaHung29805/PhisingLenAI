# M10 · Góp ý và thẩm định

[POST /api/v1/phishing/feedback](../api/routes/feedback.py) nhận `assessment_id`, `kind`, `target` và `idempotency_key`. Chỉ chủ lượt có quyền USER gửi được. [Dịch vụ](service.py) khóa lượt và kiểm tra đối tượng trước khi ghi. Không nhận lời khai, URL hoặc nội dung tự do.

| Đối tượng | Loại có thể gửi ngoài UNCLEAR |
|---|---|
| ASSESSMENT hoặc E-ID thuộc lượt | FALSE_POSITIVE, MISSED_SIGN |
| QUESTION kèm mã đã hiển thị trong phiên còn hạn | IRRELEVANT_QUESTION |
| ADVICE khi phiên còn hạn đã kết thúc | UNHELPFUL |

Trả 202 và biên nhận PENDING. Cùng chủ, lượt, loại và đối tượng trả cùng ID kể cả khi dùng khóa khác. Cùng khóa khác nội dung trả 409. Đây là biên nhận gửi vào hàng chờ. [Khi xóa lượt](../persistence/README.md), ngắt liên kết chủ và lượt, rút gọn mã câu hoặc E-ID về nhóm đối tượng. Duyệt thủ công và ghi lý do thuộc M11. Không đổi kết quả, tự huấn luyện, xuất bản tri thức hay tự chỉnh tùy chọn từ góp ý.

[Kiểm thử](../../../tests/integration/test_history.py) · [Giao diện](../../../frontend/src/features/verification/Feedback.tsx)
