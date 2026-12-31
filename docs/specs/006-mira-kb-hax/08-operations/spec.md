# 8. Giám sát và sửa lỗi theo nguyên nhân

[Chỉ mục 006](../spec.md) · [Thiết kế Mira mới](../../005-mira-agent/spec.md)


[Giám sát M11](../../../../src/phisinglenai/observability/README.md) · [Trace được phép đọc](../../../../src/phisinglenai/api/routes/traces.py) · [Phân quyền và đối chiếu](../../../../tests/integration/test_trace_detail.py)

### 8.1. Chuỗi quyết định phía vận hành

Một lần phân tích có thể có nhiều yêu cầu HTTP liên quan. Mỗi yêu cầu giữ trace và attempt riêng, liên kết với assessment sau khi kiểm chủ. Một lượt chọn câu có mã lần phát riêng và một phiên bản trạng thái. Cần truy ra “vì sao hỏi câu này”, “vì sao dừng”, “tại sao mã đã rút còn ảnh hưởng” và “đã gửi ra ngoài hay chưa”.

| Sự kiện đề xuất | Trường được phép ở cấp vận hành | Kiểm tra tính nhất quán |
|---|---|---|
| CONTEXT_CHECKED | nguồn lựa chọn tay hoặc đề xuất cục bộ, trạng thái, số trường có hiệu lực, revision | Tách dự đoán, xem trước và xác nhận. Không ghi câu hay mã bí mật. |
| KB_FILTERED | phiên bản, epoch, số ứng viên trước và sau lọc, trạng thái quyền, số thẻ mất hiệu lực | Thẻ nháp, thẻ hết hạn và nguồn đã thu hồi không xuất hiện trong danh sách hợp lệ. |
| QUESTION_SELECTED / QUESTION_SKIPPED | mã câu được phép, số câu hữu ích, lý do, thời gian, lượt còn lại | Không ghi lựa chọn giả định thành lời người dùng. Có lý do rõ cho trường hợp lợi ích bằng 0. |
| ISSUE_RESOLVED | thao tác, revision trước và sau, ghi mới hoặc phát lại | Retry cùng nội dung không tạo sự kiện ghi mới. Thống kê theo lần phát thật. |
| GUIDANCE_RENDERED | mã mẫu, số bước đủ nguồn, lý do dự phòng | Nếu không có căn cứ, không có liên kết hướng dẫn riêng. |
| EXTERNAL_CHECKED | đủ điều kiện, chặn, giữ chỗ, đã gửi, thành công, timeout hoặc không có số liệu | Phân biệt 0 lần gửi, chưa biết và lỗi thu thập. Không suy gửi thật từ trạng thái đã giữ chỗ. |

Bổ sung qua schema có phiên bản và danh sách trường được phép. Không gắn ID hội thoại, URL, nhãn lựa chọn tự do hoặc tên người dùng vào nhãn metric. Dùng UTC nhất quán cho danh sách lẫn chi tiết, định dạng giờ Việt Nam ở giao diện. Chạy cùng test `test_503_to_diagnosis_and_visibility` với PostgreSQL đặt giờ UTC và Asia/Ho_Chi_Minh trước khi đóng lỗi thời gian. Mốc cũ giờ Việt Nam đã ghi nhận định dạng khác nhau. Lần thử tích hợp của nhánh này dùng UTC.

### 8.2. Dashboard và phản hồi người dùng

- **Trải nghiệm** theo dõi số câu mỗi phiên, số lần hỏi trùng với trạng thái thực đã xác nhận, tỷ lệ dừng, tỷ lệ sửa, số lần chọn “Khác”, số lần quay lại sau lỗi. Không dùng các tín hiệu này thay nhãn “Agent hiểu sai” khi chưa có thẩm định.
- **Kho tri thức** theo dõi tỷ lệ có câu hữu ích, số lần không tìm thấy, số thẻ bị chặn, cache trước và sau thu hồi, thời gian chọn câu, tỷ lệ hướng dẫn có đủ nguồn và độ phủ theo từng miền.
- **Giải thích và an toàn** theo dõi bước thiếu liên kết, dùng nguồn sai phiên bản, lộ mã vận hành ở giao diện, sai chủ, bỏ sót cảnh báo khẩn, lần gọi vượt ngân sách. Các lỗi nghiêm trọng yêu cầu dừng phát hành, lưu chứng cứ tối thiểu đã che và kích hoạt mẫu an toàn.
- **Góp ý** cho chọn một vấn đề ở đúng câu, đáp án, nguồn hoặc bước. Từ report tạo mã việc, gắn bản câu, người phụ trách, ca tổng hợp gần nhất, bản sửa và kết quả hồi quy. Một trường hợp không rõ chuyển cho người rà, không tự đưa câu người dùng vào dữ liệu kiểm thử.
