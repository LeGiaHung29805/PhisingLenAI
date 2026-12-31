# VN-SCOPE-7.1 · Kiểm định riêng sửa và rút dữ kiện

## Đăng ký trước khi soạn đề

[Ứng viên](agent.py) bổ sung [quy tắc diễn giải](../../../src/phisinglenai/agents/revision_guard_vi.py) và [cụm tiếng Việt](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope7_1/revision.vi.json) lên VN7. Đã đọc [lỗi của bản 7](../vn_scope7/review-queue.md). Tất cả các lô tới bản 7 chỉ còn giá trị [hồi quy](development.json). Khóa thuật toán, từ vựng, [thước đo](compare.py), [bộ tạo đầu vào](seal.py), ca phát triển và phụ thuộc trước khi biên soạn. Lưu đề cùng nhãn ở commit thứ hai trước lần dự đoán đầu tiên. Không sửa bất kỳ phần nào đã khóa khi có kết quả.

### Thiết kế

- 240 tình huống mô phỏng mới. 80 gốc mỗi nhóm INVEST, JOB, RECOVERY. Mỗi gốc là hai nhánh 4 đến 6 lượt. Hai lượt đầu xác lập hai trường cùng một vụ, có thể theo thứ tự ngược. Ít nhất 90 gốc dài từ 5 lượt và ít nhất 60 lượt chung về chuyện người khác hoặc điều chưa chắc. Một nhánh sửa giá trị, một nhánh rút đúng trường đó. Giữ nguyên trường kia. Câu chốt giống hệt nhau trong một cặp. Thay đổi vị trí nhánh sửa xen kẽ.
- Mỗi chủ đề có 16 cặp mỗi lối nói Bắc, Trung, Nam, phổ thông và gõ tắt. Trong 16 cặp có đủ bốn tổ hợp ban đầu × hai lựa chọn trường cần đổi × hai thứ tự kể. Kiểm cả đầu vào bình thường và dấu hiệu dễ lẫn như ý định với đã làm, yêu cầu với cấp quyền, phí mới với khoản đã mất, nộp một phần với chưa nộp, thông báo với tiền về thật.
- Một người soạn mô phỏng biết hệ thống. Độc lập theo mốc khóa và dữ liệu, còn chung từ vựng nghiệp vụ, bản thể trạng thái và người soạn. Loại trùng toàn câu sau chuẩn hóa dấu, chữ hoa, khoảng trắng và dấu câu với các lô trước, KB và ca thử được đưa vào khóa. Ngoài các lượt chung trong một gốc, mỗi câu trên lô này chỉ dùng một lần. Không dùng dự đoán để lọc đề. Báo mức trùng bộ ba từ Jaccard lớn nhất cho câu mở. Không dùng điểm mô phỏng để suy ra tỷ lệ thành công ở người dùng thật.
- Đề có dòng `# TÊN_NHÓM` và các dòng `kiểu|lượt 1|lượt 2|lượt phụ tùy chọn|sửa|rút|chốt`. Kiểu gồm N/C/S/P/T, hai mã trong a/b/c/d theo thứ tự kể và chỉ số trường cần đổi 0 hoặc 1. Theo [bảng mã cũ](../vn_scope4/authoring.md), a và b là hai giá trị của trường 0, c và d của trường 1. Mỗi lượt phụ có tiền tố `~` cho lời về người khác, `?` cho chưa chắc và `+` cho xác nhận lại. Hai nhánh khác nhau ở đúng lượt áp chót. Mã, chủ đề, người viết và đáp án không được gửi cho Agent.

### Đo và giới hạn

1. Chạy [5.1](../vn_scope5_1/agent.py), [7](../vn_scope7/agent.py), [7.1](agent.py) cùng tuyến luật + BM25 + bảng điểm Gemini có sẵn. Bốn đối chứng của 7.1 gồm chỉ luật, luật với BM25, luật với bảng Gemini, xóa lịch sử mỗi lượt. Không gọi mô hình sinh, không lấy embedding mới. Tiến trình con chỉ nhận văn bản và tín hiệu phiên mới, không đọc tệp nhãn khi dự đoán.
2. **Chỉ số chính là cả hai nhánh đúng ở cả lượt sửa hoặc rút và lượt nhắc lại**. Mỗi gốc cần bốn phản hồi đúng chủ đề, chế độ, dữ kiện, lời khuyên và [nghĩa vụ từng bước](../vn_scope4/obligations.md). Tính theo cặp trên cùng đề, đếm cùng đạt, cùng trượt, tăng và giảm, báo khoảng 95% bootstrap theo gốc. Chỉ có ba chủ đề nên không dùng khoảng theo chủ đề để kết luận chung.
3. Báo riêng đúng cả hai câu chốt theo thước đo VN7, mọi lượt, tư vấn đúng ngữ cảnh, giữ lời cũ, mất phần còn đúng, gán nhầm chuyện của người khác, khác biệt theo lối diễn đạt và theo trường, lợi ích của truy hồi. So nguồn ở bước sau, không sửa điểm. Tất cả cặp trượt và cặp kém hơn phải tra được.
4. Đây là bài chuyên sâu có tỷ lệ sửa và rút 100%. Lô [VN7](../vn_scope7/README.md) vẫn là phép đo 12 chủ đề. Không so trực tiếp hai tỷ lệ giữa hai lô. Giữ **HOLD**, không xuất bản trích dẫn và không merge.
