# RAG 001.2 · Tìm đoạn và kiểm khả năng sử dụng

[Spec](../spec.md) · [T04–T09](../tasks.md) · [Giao thức eval](../04-evaluation/spec.md) · [M9 hiện tại](../../../../../src/phisinglenai/knowledge/retrieval.py)

## Luồng và điểm chặn

1. Mở giao dịch theo chủ sở hữu như `_scope`. Đọc đúng assessment, session, object, sự việc, bản ghi xác nhận còn hiệu lực, revision, bản KB, bộ câu, epoch, thời điểm hết hạn. Mất quyền thì trả lỗi theo hợp đồng, không trả danh sách nguồn hay xác nhận sự tồn tại phiên của người khác.
2. Tách nhu cầu gồm hành động khẩn đã có mẫu, hành động cần căn cứ, giải thích và hỏi bổ sung. Nếu mã đã xác nhận có ánh xạ chính xác, ưu tiên mã đó. Tìm kiếm theo từ không được thay thế mã đã chốt. Không chạy embedding cho câu có thể giải quyết bằng ánh xạ.
3. Đường tìm đoạn nhận `topic, intent, object_type, payment_phase, access_state, product?, locale, approved_terms, exclusions`. Tạo một truy vấn cho mỗi ý. Chỉ dùng giá trị cho phép. Phủ định và đã rút có dấu riêng, không đổi thành “chưa”. Không có product thì loại thẻ riêng sản phẩm. Dựa vào sự việc đang mở để giới hạn miền. Khi miền không rõ, trả HINT theo điều kiện ở [Mira 05.3](../../../005-mira-agent/05-knowledge/03-retrieval/spec.md).
4. Lọc tập khả dụng **trước khi tính điểm**. Kiểm PUBLISHED, quyền theo mục đích, vùng, phiên bản, hiệu lực, nguồn bị rút, sản phẩm, loại đoạn, xung đột dữ kiện, khả năng dùng bản dịch. Nếu bất kỳ thành phần bắt buộc của cặp KB và bộ câu bị thu hồi, hủy cả cặp theo M8. Không dùng điểm cao để khôi phục ứng viên bị loại.
5. Lấy ứng viên theo từng kênh và gộp bằng ID nguồn, revision, hash đoạn. Tìm đủ các ý khác nhau trước khi lấy đoạn gần trùng. Truy vấn nhiều ý có thể vượt sức chứa 5 kết quả. Lúc đó tách lượt tìm theo ý, đo cả việc gộp, không bỏ âm thầm đoạn thứ hai.
6. Xây bảng mệnh đề và căn cứ. Kiểm lại mệnh đề có đủ tất cả các nhóm, phù hợp thời điểm và đối tượng, không bị phản chứng cùng phạm vi. Đoạn cùng chủ đề nhưng khác hành động chỉ là ứng viên. Có xung đột chưa giải quyết thì tạo phiếu cho người duyệt, dừng khuyến nghị phụ thuộc.
7. Đọc lại qua `resolve` trong giao dịch mới ngay trước khi phát. Nếu revision đổi, bỏ giá trị cũ và tính lại với dữ kiện mới. Nếu mất quyền, đổi release, epoch hay hết hạn, trả REVOKED. Giới hạn một lần thử lại trong cùng ngân sách. Sau đó chỉ phục vụ phương án dự phòng đã duyệt.

## Thí nghiệm có thể chạy

[Bộ tìm](../../../../../eval/agents/rag_quality/search.py) nhận chủ đề đã cho và tên sản phẩm khi có. Chỉ tìm trong đoạn đã xác minh. Cùng tập lọc cho mọi cấu hình. Không có đáp án, ID ca hoặc nội dung của người thật trong bộ xếp hạng. Mỗi cấu hình trả tối đa năm ID đoạn. Tất cả là đường thử.

| Cấu hình | Thay đổi | Câu hỏi cần trả lời |
|---|---|---|
| bm25 | BM25 trên nội dung đoạn, k1=1,2 và b=0,75. Dùng unigram và bigram sau chuẩn hóa từ [hybrid.py](../../../../../src/phisinglenai/knowledge/hybrid.py) | Tiếng Việt không dấu và tài liệu khác ngôn ngữ gây mất bao nhiêu ý? |
| expanded | Cộng từ gợi tìm do biên tập soạn, không dùng chúng làm bằng chứng | Có giảm hụt đoạn và tăng khớp nhầm không? |
| selective | Thử yêu cầu ít nhất một cặp từ và ≥20% từ truy vấn có mặt ở hạng đầu | Câu ngắn có bị mất quá nhiều không? |
| scoped | Phân miền mục đích, chặn câu ngoài phạm vi, kiểm số từ khớp | Từ đồng âm hoặc ngữ cảnh khác còn lọt không? |
| stage | Thêm trọng số 1,5 khi cùng giai đoạn, 0,5 khi trái. Trung tính với câu trích hoặc dấu mâu thuẫn | Tách trước và sau sự kiện mà không tự xác nhận dữ kiện |
| intent | Ưu tiên đoạn khớp cả đối tượng và hành động theo [bộ từ](../../../../../eval/agents/rag_quality/concepts.tsv), từ chối khi không có cặp | Rà mất recall do chặn quá sớm. Danh sách còn lại không được tự phát hành |

**Quyết định sau kiểm tra 36 câu** · Giữ `expanded` để tạo tập ứng viên cho thử nghiệm tới. Không dùng quy tắc từ chối của `intent` làm bộ lọc đầu vào. Giữ nguyên quy tắc cứng về quyền và hiệu lực. Chuyển quyết định có dùng đoạn hay không xuống từng ý, có thể lấy thêm đoạn khi ý thứ hai chưa được hỗ trợ. Không gọi người dùng là nạn nhân nếu họ đang hỏi hộ.

## Cấu hình đối chứng tiếp theo

- B0 là ánh xạ mã chính xác hiện tại. B1 thêm BM25. B2 thêm vector vào B0. B3 kết hợp cả ba. Đây là ký hiệu cục bộ cho thí nghiệm này, tách khỏi tên model phân loại phishing. Dùng cùng kho, câu đầu vào, kiểm quyền và giới hạn đầu ra. Ghi riêng nhánh thiếu dữ liệu vector.
- Thử lấy 20 đoạn mỗi kênh. Gộp theo `sum(1 / (60 + rank))`, hạng bắt đầu ở 1, kênh không có mục góp 0. Hòa điểm ưu tiên phạm vi khớp cụ thể rồi ID. Không cộng bản sao của cùng đoạn. Giữ điểm và thứ hạng từng kênh để phân tích. Chỉ thay hằng số sau khi khóa lại cấu hình trên tập phát triển.
- Bộ nối vector nhận ID hồ sơ chuẩn và văn bản công khai đã cấp quyền. Không gửi lời khai, URL, mã phiên, tài liệu nháp. Mô hình, số chiều, chuẩn hóa, phiên bản tách đoạn và tokenizer nằm trong khóa chỉ mục. Đổi model phải xây chỉ mục song song, kiểm đủ và chuyển nguyên tử. Khi lỗi, quay lại quy tắc và từ khóa. Chưa có phép đo Gemini trên 24 đoạn này.
- Kết quả cache chỉ chứa ID công khai. Khóa gồm release, epoch, phiên bản bộ câu, phương pháp lấy đoạn, ngôn ngữ, sản phẩm, mã truy vấn chuẩn, model và phiên bản quy tắc. Kiểm lại từng ID dưới quyền hiện hành ở cả cache hit. Không dùng lại kết quả giữa hai chủ thể khác phạm vi.

## Tín hiệu thất bại cần lưu

| Hiện tượng | Điều tra đầu tiên | Thao tác bị cấm |
|---|---|---|
| Đúng đoạn ở top 5, chọn sai hạng đầu | Mục đích truy vấn, đối tượng, phủ định và lý do đổi thứ hạng | Nâng điểm toàn nguồn cho mọi sản phẩm |
| Không tìm thấy đoạn đúng | Kiểm có mệnh đề được phép trong kho trước, sau đó phân biệt lọc nhầm, thiếu từ, nằm ngoài top 5 | Tự tạo URL hoặc suy ra từ thương hiệu |
| Hạng đầu đúng nhưng câu tư vấn sai | So dữ kiện, phiên bản template, câu đã render, bước bị gộp | Đánh dấu đạt chỉ từ kết quả tìm |
| Không trả kết quả do lỗi dịch vụ | Ghi ERROR và kênh suy giảm riêng | Ghi MISS để cải thiện độ chính xác |
