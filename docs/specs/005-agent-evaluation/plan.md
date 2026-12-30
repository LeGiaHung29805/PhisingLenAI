# Kế hoạch triển khai theo bằng chứng

[Chỉ mục](spec.md) · [Danh sách việc](tasks.md) · [Kết quả đường cơ sở](report.md)

## Giai đoạn 0 · Giữ mốc so sánh

Đã khóa ấn bản 01 tại `2e092c2b362f` trước lần chạy đầu. Lưu đầu ra tham chiếu trong [baseline](../../../eval/agents/v1_quality/baseline/summary.json). Phép thử chẩn đoán được thêm sau khi đọc điểm, không được dùng làm kiểm thử mù. Tất cả bản sửa sau dùng cùng đầu vào và chạy `--compare`. Khi chỉnh sổ nguồn hoặc nghĩa vụ, tạo ấn bản mới và chấm lại bản gốc trước.

## Giai đoạn 1 · Ngăn lỗi lan từ lượt trước

1. **JOB trước.** Chọn J01, J02, J03, J05, J06, J08, J11. Dùng thêm câu mới có nghĩa tương tự và đối chứng đổi chủ thể, khoản giao dịch hoặc phạm vi phủ định. Xác định từng vế cần được giữ, trường được đề xuất và thời điểm ghi. Sửa cơ chế gắn chủ thể và đối tượng, sau đó kiểm lại câu. Không loại câu hỏi chỉ vì chữ trùng với lượt trước.
2. **INVEST và RECOVERY.** Dùng I04, I09 và ca âm về nhận tiền lần cũ, nhầm bên thu, cấp quyền so với từ chối. Tập trung 14 câu trả lời sai ở INVEST. RECOVERY còn 29 ca tự đọc trượt dù cả 48 lượt bổ sung mới đạt. Không bỏ nhóm này khỏi hồi quy.
3. **Chặn sai ngay tại mốc đầu.** So kết quả khi tự đọc với có sẵn dữ kiện trước khi sửa. Theo dõi 99 ca có lỗi trước chỉnh và 30 ca có tiền đề đúng. Mỗi lần thay đổi chỉ sửa một cơ chế, ghi rõ số nhóm được cứu và số nhóm mất. Tách nhánh phát triển khỏi bản thử lịch sử.

Đầu ra là test phản ví dụ, mã thay đổi, bảng trước và sau, cờ quay về phiên bản trước và số liệu từng miền. Chỉ đề nghị tích hợp khi đạt ngưỡng liên quan và không có lỗi an toàn hoặc hồi quy mới.

## Giai đoạn 2 · Đồng bộ câu, khuyến nghị và nguồn

Kiểm cả lựa chọn thủ công và câu tự do đi qua cùng trạng thái. Ưu tiên ca hai ý, hủy, hai tab, xóa và rút một phần. Ánh xạ sáu trường → 12 trạng thái → 24 bước → các vị trí nguồn. Chấm lại năm câu thay đổi của V1 theo [04](04-knowledge-rag/spec.md) bằng chuẩn mới, có người duyệt. Kiểm trang người dùng thật sự hiển thị đúng phiên bản. Không nâng mức hồ sơ nháp để qua cổng.

## Giai đoạn 3 · Kiểm thử độc lập và nhà cung cấp

Nhóm soạn đề có thể dùng [240 ô phân bổ](../../../eval/agents/v1_quality/next-240.csv) ngay trong lúc phát triển. Không cho người sửa Agent xem đề kín. Khóa ứng viên, phát lại cùng hội thoại qua cấu hình cục bộ và cấu hình thử có ủy quyền. Đo riêng khả năng nhận diện, diễn giải, xếp hạng, quyền gửi và chi phí. Không dùng điểm của đề đã mở để kết luận cải thiện ngoài mẫu.

## Giai đoạn 4 · Tích hợp và vận hành

Đối chiếu [07](07-monitoring-performance/spec.md) và [08](08-release/spec.md). Phân tích B1 bằng thử nghiệm có đối chứng trên nhánh hạ tầng riêng. Xử lý khác biệt múi giờ của trace trước khi coi màn hình Admin nhất quán. Chạy staging, khôi phục, người trực và trợ năng sau khi khóa bản ghép. Lưu bằng chứng staging tách khỏi kiểm thử cục bộ. Không gộp nhánh hoặc đưa lên môi trường thật trong đợt này.
