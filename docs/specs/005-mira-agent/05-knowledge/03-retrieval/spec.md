# 05.3 · Truy hồi cho bước hỏi và bước trả lời

[Điều phối](../../01-flow/pipeline.md) · [Câu hỏi](../../04-questions/selector.md) · [Mã M8](../../../../../src/phisinglenai/knowledge/retrieval.py) · [Quyền M8](../../../../../src/phisinglenai/knowledge/README.md) · [Các bài thử](../06-tests/spec.md)

**Đầu việc.** Tách mục đích tra cứu trước chốt và sau chốt. Trước chốt cho Mira quyền đọc mã câu và điều kiện của các thẻ đã duyệt. Sau chốt chỉ dùng mệnh đề đủ chứng cứ. Không thay đổi điểm rủi ro hoặc biến phỏng đoán thành dữ kiện.

## Yêu cầu và kết quả

| Thuộc tính logic | Hợp đồng bắt buộc |
|---|---|
| Chủ và thời hạn | Lấy từ phiên đã xác minh cùng assessment và chủ, thời điểm do máy chủ cấp. Sai chủ hoặc xóa dừng trước khi đọc chỉ mục |
| Phiên bản | Phiên ghim bộ câu, luật, nguồn, thẻ, mẫu, từ điển, chính sách chọn câu và chỉ mục. Kiểm revision, epoch và quyền hiện hành lúc chọn và trước khi trả |
| Việc | Một người, đối tượng, vụ, giai đoạn, nhóm đã xác định. Nếu mơ hồ chỉ dùng nội dung chung hợp lệ |
| Dữ kiện | Cặp mã câu và đáp án đã xác nhận, mã quan sát và trạng thái áp dụng đã lọc. Không dùng văn bản do người dùng nhập, HTML thô, URL, P1 hay ID bên ngoài để tạo vector |
| Mục đích | ASK chỉ được đề cử câu. ANSWER cần hành động đã chốt và danh tính nguồn cho từng ý. HISTORY chỉ được đọc lại sau khi kiểm quyền, không gửi mạng |
| Biên nhận | Trạng thái, mã lý do, mã bản, số ứng viên trước và sau lọc, mã câu đề cử hoặc mã mệnh đề đủ căn cứ, kết quả kiểm lại. Mã vận hành chỉ cho người có quyền |

## Quy trình theo từng kho

1. Xác minh ghim. Với M8 hiện tại, một nguồn hoặc mục bắt buộc mất quyền làm **cả cặp** KB và câu hỏi không hợp lệ. Không giả định có thể bỏ một tài liệu rồi phục vụ tiếp cặp này. Mục hướng dẫn cục bộ độc lập với gói có thể tiếp tục khi được phép.
2. Lấy danh sách ứng viên theo ánh xạ mã chính xác. Tách 09 thẻ biên tập, 10 mục trực tiếp theo mã P0, 11 mẫu ngữ cảnh có kiểm soát. Lọc đúng bản PUBLISHED, tình trạng thu hồi, hạn ngắn nhất, giấy phép, địa bàn, sản phẩm, nguồn độc lập và ngôn ngữ **trước** xếp hạng. Loại cả khi vector hoặc cache cũ còn trỏ tới ứng viên.
3. Lọc thẻ trái trạng thái hoặc hành động. Một điều cấm đúng là đủ loại. Với điều cấm chưa biết và ảnh hưởng an toàn, không khẳng định thẻ áp dụng. Hỏi làm rõ chỉ khi có căn cứ dương độc lập, còn đúng một ý có thể giải quyết và được hỏi. Không đồng nhất UNKNOWN với phủ định.
4. Xét điều kiện với dữ kiện cùng việc. Nếu đủ, có thể MATCH khi chốt. Nếu thiếu đúng một trường, ít nhất một điều kiện độc lập đã khớp và có đáp án khả dĩ đổi hành động hay thẻ dùng được, trả HINT cho ASK. Không đưa phần thiếu vào lịch sử. Chỉ có từ khóa hoặc chỉ trùng nhãn website không đủ. Mọi ứng viên vẫn qua [chốt hỏi](../../04-questions/selector.md).
5. Xếp thẻ 09 theo hành động và giai đoạn phù hợp, đúng nhóm, số điều kiện cụ thể giảm dần, mã tăng dần. Kho 10 phải trùng ánh xạ phát hành. Kho 11 theo điều kiện riêng [ở đây](../05-intake/spec.md). Giữ tối đa năm mục mỗi luồng. Hợp theo ID mệnh đề và phạm vi, ưu tiên 10 rồi 09 rồi 11, tối đa năm. Truy vấn xung đột trên **toàn bộ** các mệnh đề liên quan, không để top-k che phản chứng.
6. Khi ANSWER, chỉ render tối đa hai mệnh đề không trùng, mỗi mệnh đề hiển thị đơn vị, tài liệu, phiên bản, vị trí và ngày kiểm. Thiếu căn cứ cho một ý bắt buộc thì bỏ cả thẻ. Chỉ đếm trích dẫn còn lại sau khi lắp câu và kiểm quyền lần cuối.
7. Giữ cache dùng chung chỉ gồm ánh xạ mã công khai của bản và epoch. Với kết quả cá nhân, khóa gồm chủ, lượt, phiên, người, việc, đối tượng, giai đoạn, revision, bản, epoch, ngôn ngữ và mục đích. Không đặt transcript trong khóa. Hạn không vượt hạn gần nhất của phụ thuộc. Không trả nội dung từ cache nếu không kiểm được DB. Không dùng kết quả ASK để trả ANSWER.

## Khi không có câu trả lời trọn vẹn

| Tình huống | Xử lý có thể kiểm |
|---|---|
| Lỗi quyền chủ hoặc đã xóa | Kết thúc yêu cầu. Không dùng hướng dẫn hay cache có dữ liệu phiên |
| REVOKED | Khóa nội dung phụ thuộc, không diễn giải ngoài. Chặn lại cả khi đọc biên nhận cũ |
| ERROR hoặc OFF | Thời gian chờ quá hạn, dịch vụ lỗi hoặc tắt bằng cờ. Trả bước bảo vệ độc lập nếu được phép. Không tính vào thiếu tài liệu |
| CONFLICT | Hai nhận định trái nhau cho cùng việc. Loại cả hai phần tranh chấp, giữ phần độc lập và lập phiếu rà |
| HINT | Đề cử khi ASK. Thiếu điều kiện lúc ANSWER thì bỏ trích, nêu thiếu dữ kiện. Không gọi model để điền ý thiếu |
| MISS | Tra hoàn tất, không có mệnh đề hoặc gợi ý đủ điều kiện, không có tín hiệu lỗi hay thu hồi liên quan. Chỉ trường hợp này mới được xét cổng diễn giải của 005 |

Trên cùng một truy vấn, kiểm quyền và thu hồi trước. Sau đó kiểm kết quả tra có đầy đủ, xung đột và độ phủ. Không hạ lỗi ưu tiên cao xuống MISS. Khi không xác định được phiên bản, không trộn hai bản để cố có MATCH.

## Thử nghiệm BM25 và embedding

- Giữ nhánh đối chứng chỉ dùng mã và luật. Nhánh B thêm BM25 cho tên gọi, bí danh và tiêu đề do biên tập viên duyệt. Nhánh C thêm embedding của cùng văn bản công khai đã được phép và hợp hai danh sách bằng thứ hạng. Không lập chỉ mục dữ kiện người dùng, ca chấm hoặc nội dung không có quyền. Không nhận điểm tương tự như xác suất đúng.
- Mỗi nhánh nhận cùng tập dữ kiện, hành động và quyền. Sinh truy vấn từ mã và từ điển tại chỗ. Nhánh C thử ngoại tuyến với vector chuẩn bị trước theo model, số chiều, phiên bản chuẩn hóa và quyền rõ ràng. Không gọi embedding bên ngoài trong đường phục vụ V1. Đổi model hoặc quyền thì hủy chỉ mục liên quan và dựng bản mới. Chưa có vector được phép thì chỉ so sánh các nhánh chạy được.
- Đề xuất thử hợp nhất bằng tổng `1 / (60 + hạng)` cho từng danh sách có mặt, hạng đầu bằng 1. Chỉ dùng để tìm thêm ứng viên trước khi áp lại điều kiện cứng. Không hạ thứ bậc mục trực tiếp hay bỏ phản chứng. Cùng điểm thì dùng mã tăng dần. Khóa hằng số trên tập phát triển.
- Đo Recall@5 trên mục đích có đáp án chuẩn, MRR, độ đúng của từng mệnh đề cuối, tỷ lệ nguồn bị rút lọt, số câu thừa, thời gian p50/p95, kích thước chỉ mục, lượt và chi phí tạo vector riêng. Tách số ca đúng do tìm thấy với ca đúng do lọc. Chỉ đổi nhánh mặc định sau khi chốt quyền đạt, không tăng lỗi khẩn hoặc hỏi lặp và có lợi ích trên tập độc lập. Đây là thiết kế phép thử.
