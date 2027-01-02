# 04 · Kho tri thức và nguồn cho từng hành động

[Chỉ mục](../spec.md) · [M8](../../../../src/phisinglenai/knowledge/README.md) · [Truy xuất M9](../../../../src/phisinglenai/knowledge/retrieval.py) · [Đối chiếu V1](../../../../v1/overlay/src/phisinglenai/agents/reference_review.py) · [Sổ vị trí đã khóa](../../../../eval/agents/v1_quality/anchors.json)

**P0 · K01–K05.** Mỗi bước phải trỏ được tới đúng nguồn, đúng câu và đúng phạm vi. Một trang uy tín không tự chứng minh mọi hành động đề nghị. Không dùng số tệp hoặc số kết quả tìm được làm tỷ lệ tư vấn có căn cứ.

[Chạy lại EV04 từ GitHub](../../../../eval/agents/v1_quality/README.md) bằng `uv run --locked --inexact python -B -X utf8 -m eval.agents.v1_quality.replay --bundled` từ gốc repo. Lệnh kiểm 29 tệp nén và nội dung HTML, đối chiếu vị trí từng đoạn rồi thử thu hồi và chấm lại hội thoại. Lệnh bỏ cả `--bundled` và `--snapshots` chỉ phát lại bằng siêu dữ liệu.

## K01 · Tách ba phép đo

| Thành phần | Đã kiểm trong lần đo này | Việc cần hoàn tất |
|---|---|---|
| Văn bản phát ra từ Agent 8.2 | 1.105/1.440 bước và 1.452/1.920 vị trí khớp. 351 ca đúng đều đủ liên kết. Chỉ 178/480 ca vừa đúng vừa đủ mức trực tiếp dạng nháp | Dùng để hồi quy. 19 bước trực tiếp, 4 tổng hợp, 1 có điều kiện. Chỉ 240/480 đáp án có thể đủ trực tiếp dù Agent hoàn hảo |
| Hồ sơ câu điều chỉnh V1 | 29 snapshot, 24/24 bước có căn cứ kỹ thuật `DIRECT_DRAFT` trong `REVIEW_ONLY` | Cần người duyệt, kiểm quyền sử dụng, tái chấm câu thực tế sau render và đối chiếu phiên bản đang phục vụ. Chưa cấp phép hiển thị |
| Tìm kiếm thực của ứng dụng | Chưa đo xếp hạng trên kho phát hành | Phải có danh sách đoạn liên quan do người độc lập gán, bài kiểm thu hồi và đo trên API với tài khoản thật trong môi trường thử |

Cổng 85% của ấn bản 01 là yêu cầu sản phẩm cho câu có căn cứ trực tiếp. Với sổ 8.2 cũ, trần chỉ 50%. Giữ kết quả trượt và công bố trần. Không tối ưu bộ phân tích để đuổi theo ngưỡng bất khả thi. Tạo ấn bản đánh giá văn bản V1 riêng, khóa lại sổ, đo lại đối chứng và ứng viên trên cùng ấn bản. Không so hiệu hai tỷ lệ nếu hai bên dùng khác sổ.

## K02 · Năm vị trí cần tái thẩm định

| Bước lịch sử | Giới hạn cần giải quyết khi duyệt câu V1 |
|---|---|
| SAME.limit | Xác minh vị trí và người phụ trách bằng kênh chính thức. Không biến nơi nhận không đổi thành chứng nhận an toàn. |
| FEE_DEDUCT.terms | Tách phí từ sao kê và điều kiện của đơn vị cung cấp. Ghi rõ phạm vi nguồn nước ngoài khi áp dụng ở Việt Nam. |
| FEE_DEDUCT.limit | Lời khuyên dừng chuyển chỉ áp dụng nếu có yêu cầu nộp ngoài. Không mặc định yêu cầu đã xảy ra. |
| FEE_UNPAID.separate | Phân biệt tổn thất ban đầu và phí dịch vụ. Tách phần nhắc lại dữ kiện của người dùng khỏi lời khuyên dựa vào tài liệu. |
| FEE_SENT.records | Kiểm nguồn cho việc giữ chứng từ, thông tin bên nhận và trao đổi. Không gắn thêm cam kết hoàn tiền hoặc thời hạn không có trong nguồn. |

Đọc [bản hướng dẫn mới](../../../../v1/overlay/src/phisinglenai/agents/v1_decisions.json) cùng [nguồn bổ sung](../../../../v1/overlay/src/phisinglenai/agents/v1_review.json). Giữ mức lịch sử, mã băm cũ và căn cứ mới riêng. Khi một bước cần hai đoạn, thiếu một đoạn là thất bại. Không nâng mức bằng cách sửa nhãn.

## K03 · Kho dữ liệu, quyền và vòng đời

1. **Kho nguồn** lưu ID, tổ chức, phạm vi pháp lý, URI HTTPS chính thức, loại nội dung, giấy phép, thời điểm lấy, băm nội dung, hạn kiểm lại, trạng thái, lý do và revision. Tệp nguồn vận hành ở kho giới hạn quyền. Không đưa HTML thô vào log hay prompt. Ngoại lệ Git chỉ áp dụng cho [29 tệp kiểm thử EV04 đã khóa](../../../../data/raw/agent-vn/v1-sources/README.md) ở mức `REVIEW_ONLY`. Nguồn mới vào PENDING, RELEASER duyệt hoặc từ chối. Thu hồi phải có audit.
2. **Kho bằng chứng** lưu ID đoạn, khối, khoảng câu `[begin,end)`, băm khối và đoạn, phiên bản parser, ngôn ngữ, mã hành động, điều kiện và ngoại lệ. Tách tiêu đề, ví dụ trích dẫn và khuyến nghị thực. Loại script, chỉ thị cài cắm, dữ liệu tài khoản và nội dung ngoài phạm vi. Không dùng tài liệu do người dùng gửi để tự xác nhận cùng vụ.
3. **Kho hành động và câu hỏi** ghim bộ mã, điều kiện, phiên bản mẫu, thẻ ngữ cảnh, băm từng bước, liên kết bằng chứng và hạn. KB_EDITOR soạn, KB_REVIEWER khác tác giả đối chiếu, RELEASER xuất bản. Bản nháp chỉ dùng khu vực duyệt. Thu hồi tăng epoch và làm mất hiệu lực cache liên quan, kể cả phiên đang mở.
4. **Dữ kiện riêng** theo tài khoản, lượt, phiên, sự việc, revision và dấu rút. Chỉ dùng ở lượt được phép. Gợi ý KB từ phản hồi phải tổng hợp, loại định danh và qua quy trình biên tập riêng. Không đưa hội thoại vào vector dùng chung. Thẻ M9 cần đủ hỗ trợ theo hợp đồng đang có, ít nhất 5, vẫn phải qua duyệt độc lập.

## K04 · Thiết kế truy xuất để kiểm thử

- Lọc trước bằng quyền, bản ghim, hiệu lực và trường đã xác nhận. Nếu đã có ánh xạ chính xác từ mã sang bước đã duyệt, lấy trực tiếp. Bản vận hành giữ đường truy xuất có cấu trúc. Chỉ đánh giá tìm kiếm lai ở luồng thử độc lập.
- Với nhu cầu tìm bổ sung, lập truy vấn từ miền, đối tượng, hành động, mức độ và từ đồng nghĩa Việt đã phê duyệt. Loại nội dung người dùng, URL, số tài khoản và câu đã rút. So sánh bốn cấu hình có cùng kho và tập câu hỏi gồm quy tắc, quy tắc + BM25, quy tắc + embedding, và kết hợp cả ba. BM25 xếp hạng từ khóa cục bộ. Embedding tìm gần nghĩa, có chi phí tách biệt.
- Đề xuất lấy 20 đoạn mỗi danh sách, hợp nhất theo ID đoạn bằng `RRF = tổng 1/(60 + thứ hạng)`, thứ hạng từ 1. Hòa thì ưu tiên điều kiện khớp chính xác rồi ID. Trả tối đa 5 đoạn. Các hằng số này là cấu hình thử. Không để điểm tìm kiếm vượt quyền, thay đổi mã người dùng hoặc thay trích dẫn của một bước đã chốt.
- Cache chỉ chứa ID công khai. Khóa theo phiên bản KB, epoch, bộ câu, ngôn ngữ, cấu hình trích xuất, model embedding và mã truy vấn chuẩn. Kiểm quyền và hạn ngay trước trả. Khi model đổi chiều vector, tạo chỉ mục mới và đổi phiên bản nguyên tử. Nếu embedding lỗi, dùng từ khóa và quy tắc. Nếu thiếu bằng chứng, bỏ khuyến nghị không hỗ trợ và trả mẫu an toàn.
- Đo Recall@5 bằng tỷ lệ đoạn chuẩn tìm được trong 5 kết quả đầu, MRR@5 theo nghịch đảo vị trí đoạn đúng đầu tiên, và tỷ lệ câu có đủ **tất cả** đoạn cần. Báo trung bình theo câu có đáp án và riêng từng miền. Câu không có đáp án chấm khả năng từ chối, không gộp vào Recall. Đề xuất Recall@5 ≥95%, MRR@5 ≥0,85, từ chối đúng ≥95%. Cần đối chứng chi phí và p95 trước khi bật.

## K05 · Nghiệm thu

Bộ thử mới phải có đổi URL nguồn, băm tệp sai, đoạn dịch vị trí, sai đối tượng, thiếu liên kết thứ hai, chỉ thị độc hại trong đoạn, nguồn hết hạn và thu hồi giữa truy vấn với render. Với lỗi quyền hoặc thu hồi, yêu cầu 0 lần hiển thị nội dung bị cấm và 0 lần gọi ngoài. Đánh giá riêng tỷ lệ bước đúng trên toàn bộ bước cần, tỷ lệ trích dẫn đúng trên trích dẫn thực sự gửi, và tỷ lệ câu đúng đủ nguồn trên tất cả ca. Mục tiêu phát hành là mọi bước **đã hiển thị có trích dẫn** đều có quyền, còn hạn và hỗ trợ đúng nghĩa. Đưa ca từ chối vào mẫu số chất lượng để tránh đạt điểm bằng cách không trả lời.
