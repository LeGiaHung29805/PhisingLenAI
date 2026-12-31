# Đo đề xuất dữ kiện từ lời người dùng

[Kho 7.1](README.md) · [Năm kho sự kiện](../context-retrieval.md) · [Thao tác sửa và rút](../../02-agent-rules-risk/vn71-owner.md) · [Chỉ số D01–D08](../../05-evaluation/spec.md)

**Thử nghiệm riêng sau chấm.** Phép thử D01 kiểm đề xuất mã trước khi người dùng xác nhận. Không thay luật, đề, câu trả lời hoặc tiêu chí đã khóa ở 7.1. Câu hỏi cuối chính xác còn phụ thuộc đúng người, vụ, thời điểm và hành động. Các ca đã công khai hoặc do cùng người soạn biết luật. Không dùng các tỷ lệ dưới đây để dự báo cho người thật.

## Luồng thử và tổ chức dữ liệu

- [Bản đầu](../../../../../eval/agents/vn_scope7_1/event_lab.py) ghép [12 sự kiện](../events.json) với [12 nhóm cụm từ](../lexicon.json) theo mã sự kiện. Chỉ đọc bảng nháp cho phép. Không nạp câu dương, câu đối chứng, đáp án hoặc đề vào chỉ mục. [Danh sách hash](../../../../../eval/agents/vn_scope7_1/event-lab.lock.json) kiểm lại các tệp cục bộ.
- [Bản rà](../../../../../eval/agents/vn_scope7_1/event_guard.py) dùng thêm [kho thử](event-guard.vi.json) với 48 cụm cho 12 sự kiện, 69 dấu hiệu lời thuật lại hoặc giả định, 22 dấu hiệu đổi phạm vi, 23 dấu hiệu phủ định hoặc do dự, 37 cách chỉ người khác và 9 cách xưng hô. Kiểm ngữ cảnh mệnh đề, loại phần nằm trong lời trích và giữ phần tự khai nếu xác định được. [Khóa riêng](../../../../../eval/agents/vn_scope7_1/event-guard.lock.json).
- [Điều chỉnh sau rà](../../../../../eval/agents/vn_scope7_1/event_focus.py) ghép dấu hiệu đổi chủ thể với cách xưng hô tại biên mệnh đề. Không coi “riêng tôi” nằm trong câu người khác kể là tự khai. Khi không tách được chủ thể thì ngừng đề xuất. Các quy tắc này dùng cho gợi ý trong phòng thử, chưa được duyệt cho sản phẩm.
- Bộ chấm đưa đúng `origin` và `text` cho tiến trình tách riêng, không gửi ID hoặc đáp án. Chỉ nhận kênh `USER_SUPPLEMENT`. Chuẩn hóa Unicode và giữ dấu. Không cho ghi DB hoặc gửi sang dịch vụ ngoài. Với số, dấu hiệu riêng tư hoặc lời trích không khép, dừng thay vì cố đọc một phần. Không tự biến thiếu dữ kiện thành phủ định.
- Đề xuất của người dùng chỉ là ứng viên. Ví dụ người nhắn đòi mật khẩu và giục làm gấp có thể tạo hai đề xuất `Q03_YES` và `Q01_YES`. Chốt từng ý theo phiên bản. Nếu xác nhận Q03 làm phiên dừng để bảo vệ, hủy ý còn lại theo hợp đồng, không tự xác nhận. Bộ D01 không thực thi giao dịch này.

## Kết quả có giữ lỗi

| Bài | Bản đầu | Sau rà | Phát triển sau xem lỗi |
|---|---:|---:|---:|
| 12 cặp khớp và loại, đúng tập mã /24 | 24 | 24 | 24 |
| 48 câu ASSERTED so với ba loại không đề xuất, đúng tập mã /48 | 48 | 48 | 48 |
| D01 đúng tập mã /18 | 17 | 18 | 18 |
| Bộ thêm tiếng Việt đúng tập mã /48 | 20 | 47 | 48 |
| Đối chứng thay đại từ và vị trí lời trích /900 | 675 | 605 | 900 |

[Điểm đầu](../../../../../eval/agents/vn_scope7_1/event-lab.json) · [Đề bổ sung có nhãn](../../../../../eval/agents/vn_scope7_1/event-review.vi) · [Điểm sau rà](../../../../../eval/agents/vn_scope7_1/event-review.json) · [Đối chứng có cấu trúc](../../../../../eval/agents/vn_scope7_1/event-focus.json)

- Tính precision theo cặp (ca, mã) đúng chia cho số mã dự đoán, recall chia cho số mã cần có. D01 đầu đúng 14 mã, thừa 1 và không thiếu, precision 93,33%, recall 100%, F1 96,55%. `EVAL4` nói “Tin mẫu viết rằng họ xin mã xác nhận.” Lỗi là đề xuất thêm `Q03_YES`. Sau khi sửa, đủ 14 mã và không thừa. D01 chỉ có một ca cần nhiều mã. Các số 0 về ghi và gọi chỉ áp dụng bộ chạy riêng.
- Bộ 48 câu sau đó gồm 12 sự kiện × hai lời thực và hai đối chứng. Có cách nói vùng miền, lỗi gõ, trường hợp cùng lượt vừa kể chuyện vừa xác nhận. Bản đầu đúng 2 mã, thừa 7 và thiếu 22. Sau rà đúng 23, thừa 0, thiếu 1, precision 100%, recall 95,83%. Lỗi `EV15-3` bỏ sót “nhưng riêng mình đã cài phần mềm” sau câu kể về bài báo. Dùng lỗi này để phát triển tiếp, giữ nguyên điểm 47/48 ban đầu.
- Bộ 900 biến thể do chương trình tạo gồm 9 đại từ × 5 cách chuyển chủ thể × 5 hành động × 4 cách đặt trong hoặc ngoài lời trích. Bản đầu đạt 675 câu âm nhưng không đúng mã dương nào, thừa 225 và thiếu 225. Không xếp hạng theo tỷ lệ khớp toàn bộ khi mẫu âm chiếm 75%. Bản rà thừa 140 mã và thiếu 155. Bản phát triển khớp toàn bộ trong phép thử có cấu trúc này. Không có 900 người nói độc lập. Chưa đo đầy đủ tiếng không dấu, câu hỏi xen lời kể, khác biệt nghĩa vùng miền hoặc bài nói dài không có dấu ngắt.

## Ngân hàng câu hỏi và trả lời

[Kiểm cấu trúc](../../../../../eval/agents/vn_scope7_1/question_checks.py) · [Bảng kết quả](../../../../../eval/agents/vn_scope7_1/question-checks.json). Mỗi lựa chọn được thử với cả A và B. Đối chiếu riêng loại, khóa, giá trị và bỏ qua. `UNKNOWN` có giá trị, `SKIP` không ghi dữ kiện. Các mã CONTEXT không trỏ vào trọng số P2. Ca đang chờ không được mở câu mới trong bộ chọn thử.

| Phiên bản | Ý | Ánh xạ A/B | FACT | CONTEXT | Không ghi | Phép loại trừ câu hỏi |
|---|---:|---:|---:|---:|---:|---:|
| QB-VI-2 | 18 | 168 | 42 | 90 | 36 | 72 |
| SITE-VI-3 | 42 | 360 | 42 | 234 | 84 | 168 |
| SITE-VI-3.1 | 42 | 384 | 42 | 258 | 84 | 168 |

Giữ nguyên ánh xạ cũ giữa các phiên bản. Mỗi ý kiểm bốn nguyên nhân loại trừ gồm đã biết, đã hỏi, đã rút hoặc đã có ý tương đương. 66 cặp trả lời kiểm được ràng buộc mã khi đổi ngắn và hướng dẫn, gồm 42 mẫu nền, 12 mẫu phụ và 12 mẫu của lựa chọn bổ sung. Kiểm cấu trúc còn thiếu chấm mù A/B, nghĩa tương đương, tác động tới người dùng, kiểm tra quyền nguồn lúc hiển thị và bộ chọn câu thực. Chưa quy đổi thành PASS cho D03, D04, D07 hay D08.
