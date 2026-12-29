# VN-SCOPE-8.2 · Giao thức tiền đăng ký

## Mẫu và thứ tự

Khóa thuật toán, đầu nối, ánh xạ bằng chứng, trình kiểm, quy tắc chấm và tiêu chí trước khi soạn đề. Khóa đầu vào và nhãn sau kiểm tra cấu trúc, trước dự đoán. Ghim hash từng truy vấn và hai đường cục bộ trước gửi. Không điều chỉnh mã hoặc đề theo kết quả. VN8.1 (bao gồm 92 câu hỏi lại và 41 phản hồi sai), VN8, LITE240 và VN7.1 là dữ liệu phát triển. Không đưa vào điểm độc lập.

240 gốc tổng hợp mới, mỗi chủ đề INVEST, JOB, RECOVERY có 80 gốc, tạo từ 5 phong cách nói × 4 tổ hợp hai giá trị × 2 thứ tự kể × 2 trường cần đổi. Phong cách N, C, S, P, T lần lượt là Bắc, Trung, Nam, phổ thông và tin nhắn gõ tắt. Mỗi gốc gồm 2 hội thoại 5–8 lượt chỉ khác một câu sửa hoặc rút. Dùng nhiều kiểu nhiễu, cách diễn đạt mới và cả trường hợp thay đổi thời gian, lời người khác, giả định hoặc chỉ thị trích dẫn. Không sao chép câu chuẩn hóa từ tập cũ. Cho phép chia sẻ lịch sử và câu chốt trong cùng gốc. Cùng người soạn và gán nhãn theo khung, chưa có người chấm độc lập. Không dùng đề này để ước lượng trực tiếp chất lượng hội thoại thực.

## Đường đo

Một Agent riêng cho mỗi nhánh, nhận từng tin nhắn, chỉ kết xuất ở hai mốc cuối. Bản local của VN8.1 sau sửa ở `3529bf7ea091` làm tham chiếu thêm với cùng chỉ mục mới. So sánh chính là VN8.2 không LLM và VN8.2 có quyền phân giải có chọn lọc bằng `gemini-3.5-flash-lite`. Dùng cùng đầu vào, thẻ hành động và bằng chứng. Không tạo embedding, không gọi model để soạn câu trả lời hoặc chấm.

Chỉ gửi nội dung tổng hợp đã chuẩn hóa của trường đang chờ, có thể bao gồm lời dẫn cùng lượt. Không gửi cả lịch sử hay nhãn. Chặn gửi ngoài nếu thiếu quyền, dữ liệu có tín hiệu nhạy cảm, trích dẫn, chỉ thị lạ, va chạm trường, thiếu xác minh hoặc đã thu hồi nguồn. Tối đa một lần mỗi nhánh. Ghi giữ chỗ trước gửi, không thử lại. Lỗi, UNKNOWN và phản hồi đến sau sửa hoặc rút không được khôi phục mã cũ. Không dùng key trong tệp, đối số hoặc báo cáo. Ghi số lần gửi, phiên bản, số token, thời gian, enum và hash. Chỉ so sánh khi đối soát đủ lịch. Nếu bị gián đoạn báo số thực gửi và nguyên nhân.

## Đơn vị chấm

- Chỉ số chính tính số gốc đạt đủ bốn phản hồi. Mỗi phản hồi phải đúng chủ đề, chế độ, tập mã, câu xác nhận rút và các nghĩa vụ tư vấn theo [rubric VN4](../vn_scope8/rubric.py). Chấm riêng sau can thiệp và khi chốt. Mọi câu hỏi lại khi nhãn yêu cầu tư vấn đều tính sai. Báo mã cũ, mất mã, cờ nghiêm trọng, số nhóm thắng và thua. Bootstrap ghép cặp 10.000 lần, seed 832104 theo gốc.
- Kiểm từng bước theo nhãn, câu thực hiển thị, nguồn, khối, đoạn, mã băm và mọi liên kết cần có. 16 nghĩa vụ cũ dùng trình kiểm VN5 từ checkout `23dcd5a71ec0`. Tám bước bổ sung có [sổ vị trí](oracle.json) và từ khóa kiểm định đóng băng trước đề. Vị trí này lấy từ cùng bộ đoạn đã rà, đối chiếu lại byte riêng. Không coi đó là giám khảo độc lập về ngữ nghĩa. DIRECT_DRAFT trực tiếp mức nháp, SYNTHESIS cần suy luận từ các đoạn bổ sung, CONDITIONAL cần xác nhận điều kiện áp dụng. Không nâng hai mức sau thành trực tiếp. Mẫu số độ phủ gồm cả bước bị thiếu. Precision chia theo số tham chiếu trả về. Điểm nghiêm ngặt yêu cầu cả ngữ cảnh, hành động và mọi bước có bằng chứng trực tiếp. Không nguồn nào được phép công bố.
- Độ trễ p50/p95/p99 theo nearest rank. Thời gian đường chọn lọc ước lượng từ phát lại ngoại tuyến cộng HTTP thực của chính hội thoại, không gồm tải chỉ mục, điều tiết, DB, giao diện hay hàng chờ. Không quy đổi token thành tiền.
- Phát lại kiểm tra ngân sách, toàn bộ dự đoán, số đo, thay đổi một đoạn phụ, thiếu đoạn phụ, đổi mức nguồn, thu hồi và xóa lời tư vấn. Tất cả là đường đánh giá cách ly, không thay đổi dịch vụ M9.

## Ưu tiên JOB

Phân tích riêng chuyển tiền và người nhận. Phân biệt trả một phần, chưa trả và trả đủ nằm ngoài mã hiện có. Câu người tuyển nói, giả định, yêu cầu truy cập và gửi ảnh biên lai cần được kiểm riêng. Bản mới không dựa trên mã hội thoại. Mỗi lịch sử có một nhánh sửa và một nhánh rút. Đơn vị lấy mẫu khi so sánh là gốc. Tách số lần mất ý giữ lại, khôi phục ý cũ, hỏi lại và tư vấn sai. Báo riêng kết quả chấm cả hai thời điểm của từng nhánh.
