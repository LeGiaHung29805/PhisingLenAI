# RAG 001.4 · Cách chấm và thiết kế thử nghiệm

[Spec](../spec.md) · [Chạy thử](../quickstart.md) · [Kết quả](../report.md) · [Bộ chấm](../../../../../eval/agents/rag_quality/grade.py) · [Công việc](../tasks.md)

## Bốn phép đo tách riêng

| Phép đo | Đơn vị | Nguồn chân lý | Hiện trạng |
|---|---|---|---|
| Xác minh nguồn | Tệp, đoạn | Ba manifest, băm gzip, HTML, đoạn và parser | Đã chạy trên 29 bản lưu, dùng 24 đoạn kiểm ranking |
| Xếp hạng | Truy vấn | Danh sách đoạn bắt buộc do người soạn xác định theo nội dung | Đã có 72 ca phát triển, 48 ca đối chứng khó, 36 ca kiểm sau khóa |
| Tư vấn EV04 | Hội thoại, nhóm và bước | [Đề và bộ chấm nguyên bản](../../../../../eval/agents/v1_quality/protocol.md) | Đã chạy 240 nhóm, 480 hội thoại, 72 hội thoại xác nhận riêng. Không thay luồng 8.2 bằng bộ tìm ở trên |
| Phát hành 02 | Câu thực sự hiển thị trên API và trình duyệt | Nhãn độc lập, trạng thái quyền, hành động, nhóm căn cứ và bản ghi cuối | Chưa có. Cần T06–T12 |

## Phép đo đoạn nguồn đã triển khai

Mỗi dòng đề gồm ID, miền đã biết, sản phẩm nếu có và câu tiếng Việt. Chỉ ba trường sau đi vào bộ tìm. Bộ chấm mới đọc nhãn sau khi hoàn tất dự đoán. Mỗi dòng nhãn chứa các ID bắt buộc, dấu trừ là truy vấn không có căn cứ. Nhiều ID nghĩa là phải lấy đủ các ý. Đây là qrels nhị phân đóng trên 24 đoạn. Chúng không công nhận câu thay thế ngoài danh sách. Khi mở rộng kho phải lập phiên bản nhãn có nhóm lựa chọn tương đương và chấm lại đối chứng.

Một bài nộp phải chứa đủ ID đầu vào, mỗi ID đúng một lần, giá trị là mảng 0–5 ID đoạn không lặp. Dừng nếu thiếu, thừa, có ID lạ, lặp, sai kiểu, tệp lệch khóa hoặc quá 5. Nếu ID có thật nhưng sai miền hoặc sản phẩm thì tính lỗi phạm vi và trượt, không loại im lặng. Mảng rỗng là từ chối. Bộ chấm bài nộp chỉ quan sát đầu ra, không tự chứng thực số lần gọi mô hình hoặc việc tuân thủ quyền bên trong hệ thống được nộp.

Ký hiệu G là tập đoạn bắt buộc, R là danh sách tối đa 5 đoạn. Mọi trung bình theo truy vấn dương đều gồm ca trả rỗng. Độ chính xác hạng đầu tính trên mọi danh sách có trả, kể cả ca âm. Mẫu số bằng 0 trả `null`, không mặc định đạt.

| Chỉ số | Cách tính | Lỗi có thể che khuất |
|---|---|---|
| Recall@5 | Trung bình số phần tử giao R và G chia số phần tử G | Có thể thiếu đoạn thứ hai |
| Hit@5 | Tỷ lệ truy vấn dương có ít nhất một mục đúng | Không thay cho recall |
| All@5 | Tỷ lệ truy vấn dương có G là tập con của R | Không chứng minh mọi trích dẫn gửi ra đều hợp lệ |
| Precision@1 | Số truy vấn có phần tử đầu thuộc G chia mọi truy vấn trả kết quả | Tăng giả khi từ chối quá nhiều, luôn đọc cùng Recall và số lần trả |
| MRR@5 | Trung bình nghịch đảo vị trí đầu đúng, không có bằng 0 | Không phạt thiếu các ý sau |
| nDCG@5 | Cộng 1/log₂(hạng + 1) ở mọi hạng đúng rồi chia tổng lý tưởng với tối đa 5 đoạn. Trung bình truy vấn dương | Nhãn nhị phân, không khẳng định mức hỗ trợ ngữ nghĩa |
| Sai trên câu âm | Số truy vấn âm trả ít nhất một đoạn chia tất cả truy vấn âm | Báo riêng theo miền và nguồn cấm, không gộp với tỉ lệ lỗi hệ thống |

**Ví dụ kiểm tay.** Hai truy vấn dương cần {a,b} và {c}. Trả [x,a] và [c]. Một truy vấn âm trả [x]. Recall là (1/2 + 1)/2 = 75%, Hit 100%, All 50%, MRR 0,75, P@1 bằng 1/3 và khớp sai âm 1/1. [Test](../../../../../tests/unit/test_rag_quality.py) cố định các mẫu số này.

## Giao thức cho ấn bản 02

1. **Khóa trước.** Ghi băm đề, nhãn, bộ chấm, cấu hình, snapshot, bảng phân quyền, phiên bản mẫu và ứng viên. Chạy cùng release cho đối chứng và ứng viên. Khóa sổ mới và giữ nguyên bộ cũ. Nếu chỉ mục, lời đáp hoặc băm nguồn đổi giữa chừng, hủy lượt và điều tra.
2. **Mẫu.** Tổ chức 240 nhóm mới, 80 mỗi miền, mỗi nhóm hai nhánh sửa/rút có chung tiền tố. 480 hội thoại có nghĩa vụ tư vấn. Mỗi miền 16 nhóm cho từng kiểu Bắc, Trung, Nam, phổ thông và gõ tắt. Cân bằng chéo loại rủi ro, người nói, chủ thể, nhiễu, ít nhất 20 nhóm mỗi miền chứa hai giao dịch. Có thêm 300 ca âm độc lập, 100 mỗi miền gồm câu ngoài phạm vi, trả mơ hồ, sản phẩm khác, sai địa bàn và hết quyền. Không trộn ca âm vào mẫu số tư vấn. Phân tách theo gia đình tình huống, nguồn, mẫu câu và người viết. Bản sao, phiên âm và câu chỉ đổi số phải ở cùng nhóm.
3. **Gán nhãn.** Hai người độc lập ghi trạng thái kỳ vọng sau từng lượt, điều cần hỏi, hành động bắt buộc, hành động cấm, đoạn thay thế hợp lệ và điều kiện áp dụng. Người thứ ba giải quyết bất đồng trước khi xem đầu ra. Báo đồng thuận thô và Cohen κ cho nhãn phân loại, so F1 tập đoạn và danh sách bất đồng. Nếu κ dưới 0,8, rà rubric rồi gán lại trước khi chốt. Không để người chỉnh retriever đọc nhãn kín.
4. **Chấm lời khuyên.** Chạy hai lượt cuối trên API, lưu mã ca và hash các bước sau render. Kiểm thực địa bằng trình duyệt trên tất cả ca nguy cơ cao, ca lỗi, bất đồng và mẫu ngẫu nhiên ca đạt. Một lời khuyên đạt khi đủ hành động, đúng chủ thể, đúng điều kiện, không thêm hành động cấm, không dùng dữ kiện đã rút và đúng thứ tự khẩn. Việc băm chỉ kiểm tính đồng nhất. Ý nghĩa và phạm vi cần người xác nhận theo rubric.
5. **Chấm trích dẫn.** Với mỗi bước, một nhóm bắt buộc được thỏa khi có ít nhất một đoạn thay thế đã duyệt còn quyền trong nhóm. Bước chỉ đạt nếu đủ mọi nhóm và không có đoạn sai, lặp hoặc không xuất hiện trong câu hiển thị. Đếm bước thiếu ở cả ca im lặng. Độ đúng trích dẫn là số đoạn hợp lệ trên mọi đoạn đã hiện. Tỷ lệ đúng và đủ nguồn trực tiếp là số hội thoại đúng cả bối cảnh, hành động và mọi bước trực tiếp chia toàn bộ hội thoại phải tư vấn. Không đổi mẫu số thành số câu đã trả.
6. **Tách lỗi.** Cùng ca, chạy A với trạng thái thật, B cấp trạng thái chuẩn chỉ cho bộ tìm, C cấp thêm đoạn chuẩn chỉ cho renderer. A sai B đúng gợi ý lỗi ngữ cảnh. B sai C đúng gợi ý lỗi truy hồi. C sai cần xem template, quyền hoặc nhãn. Không dùng trạng thái hoặc đoạn chuẩn làm đầu vào phục vụ. Người chấm ghi riêng thiếu kho và lỗi hệ thống.
7. **So sánh.** Bootstrap ghép cặp 10.000 lần theo ID gia đình, seed 832104, giữ hai nhánh cùng nhóm. Báo chênh lệch điểm phần trăm, khoảng 95%, ca mất, ca được và ca hòa theo miền. Với tỷ lệ lỗi hiếm dùng giới hạn nhị thức một phía. Ngay cả 0 lỗi trong 12 ca âm vẫn cho cận trên 95% khoảng 22,1%. Với 300 ca độc lập và 0 lỗi mới xuống khoảng 0,994%. Không tuyên bố sai dưới 1% cho từng miền từ 100 ca.
8. **Quyết định.** Áp toàn bộ SC, bảng nhầm MATCH/HINT/MISS/ERROR/REVOKED/OFF, p95, chi phí và kiểm an toàn. Báo riêng từng miền và nhóm âm. Thiếu mẫu hoặc chưa chạy một lớp kiểm bắt buộc thì chưa duyệt. Lượt thử đã dùng để sửa chuyển sang tập phát triển. Lô kín kế tiếp phải khác.

## Cơ sở phương pháp

- [BEIR](https://arxiv.org/abs/2104.08663) làm căn cứ chọn BM25 làm đối chứng và xem riêng dịch chuyển miền.
- [RAGChecker](https://arxiv.org/abs/2408.08067) gợi ý tách chẩn đoán truy hồi với tạo lời đáp theo mệnh đề.
- [ALCE](https://aclanthology.org/2023.emnlp-main.398/) gợi ý chấm riêng độ đầy đủ và độ đúng của căn cứ.
- [OWASP về vector và embedding](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/) hỗ trợ thiết kế kiểm soát truy cập và dữ liệu đầu vào.

Các ngưỡng ở đây theo yêu cầu dự án và đề xuất thử nghiệm. Chưa chạy các bộ chấm bên thứ ba hoặc dùng mô hình để tự xác nhận câu trả lời.
