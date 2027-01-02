# RAG 001 · Tìm đủ bằng chứng và tư vấn đúng việc

[Mục lục RAG](../README.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Chạy và đọc điểm](quickstart.md) · [Báo cáo](report.md)

**Trạng thái** · Đã có phép đo ngoại tuyến và phương án triển khai. Chưa duyệt phát hành. Nhánh `feature/rag-public-replay` dự kiến tích hợp vào `develop`. Đầu ra độc lập của mốc này là bộ kiểm xếp hạng theo đoạn và điều kiện nghiệm thu đầu cuối. Tiếp nối [EV04, K01–K05](../../005-agent-evaluation/04-knowledge-rag/spec.md), [Mira 05](../../005-mira-agent/05-knowledge/spec.md) và [R01–R05](../../003-agent-orchestrator-monitoring/05-evaluation/spec.md).

## Giao việc

| Người nhận | Mở trước | Phải trả lại |
|---|---|---|
| Biên tập tri thức, người duyệt | [Nguồn và năm bước yếu](01-sources/spec.md) | Vị trí chính xác, quyền, hạn, phạm vi, phản chứng và lý do từ chối từng ý |
| Backend, tìm kiếm | [Truy vấn và xếp hạng](02-retrieval/spec.md) | Hai tầng tìm và chốt, so sánh từng cấu hình, kiểm mất quyền khi đang trả lời |
| Agent, giao diện | [Ngữ cảnh, hành động, trích dẫn](03-advice/spec.md) | Một bảng quyết định theo sự việc, bước đã hiển thị, câu hỏi có thể trả lời và đường phục hồi |
| QA, người gán nhãn | [Thiết kế eval](04-evaluation/spec.md) | Đề, nhãn, cấu hình đã khóa, kết quả từng ca và báo cáo theo nhóm |
| Vận hành, an toàn | [Phát hành và giám sát](05-release/spec.md) | Bằng chứng phân quyền, thu hồi, chỉ số tải, giám sát và diễn tập quay lui |

## Vấn đề cần giải quyết

**US1 · JOB, P0.** Người dùng đã bấm “Chưa đóng cọc”, sau đó nhắn “bên nhận vẫn như cũ, giờ nó bảo nạp để mở đơn”. Giữ trạng thái chưa trả. Không dùng tài khoản cũ để bảo chứng công việc. Không hỏi lại số tiền đã nộp. Khi người dùng sửa thành đã trả một phần, đổi hành động theo khoản mới và vô hiệu hóa kết quả cũ.

**US2 · INVEST, P0.** “Đã rút được lần đầu” không chứng minh lần sau an toàn. Hỏi về khoản khấu trừ khác với yêu cầu nộp bên ngoài. Nếu người dùng chỉ có ảnh báo có, không tự điền đã nhận tiền thật. Không áp dụng biểu phí sản phẩm khác.

**US3 · RECOVERY, P0.** Tiền đã mất, phí dịch vụ lấy lại và quyền điều khiển máy là ba dữ kiện khác nhau. Khi có truy cập thiết bị đang diễn ra, ưu tiên hành động an toàn đã được duyệt. Giữ riêng sự việc của người thân. Không lấy lịch sử cũ để lấp chỗ trống sau khi rút.

**US4 · Kiểm chứng, P0.** Người duyệt cần xem câu thực tế sau khi dựng giao diện và đúng đoạn gốc của từng bước. Khi một căn cứ bị rút trong lúc xử lý, lượt trả lời, cache, lịch sử lẫn nút xem nguồn phải ngừng cung cấp nội dung mất quyền.

**US5 · Ngoài phạm vi, P1.** Với cùng từ “thu hồi”, “đặt cọc”, “màn hình”, hệ thống phải phân biệt thu hồi đất, thuê hội trường và dạy học với tình huống lừa đảo. Một câu thiếu chứng cứ phải được giải thích đúng giới hạn.

## Yêu cầu chức năng

| Mã | Quyết định bắt buộc | Ca nghiệm thu |
|---|---|---|
| FR01 | Đóng băng nguồn, parser, đoạn, lời khuyên và phiên bản câu hỏi. Giữ EV04 nguyên vẹn. | T01–T03 |
| FR02 | Chỉ dùng dữ kiện đúng chủ, đúng vụ, đúng khoản, chưa rút. Giữ P1 bất biến. Phân biệt xác nhận và suy đoán. | T07, T08 |
| FR03 | Lọc quyền trước khi tính điểm. Ưu tiên ánh xạ đã duyệt. Đường mở rộng chạy thử độc lập, không được sửa trạng thái. | T04, T06, T09 |
| FR04 | Chấm riêng tìm đoạn và dùng đoạn. Mỗi kết luận cần đủ căn cứ đúng phạm vi. Không chèn trích dẫn chỉ vì đứng đầu. | T05, T08, T10 |
| FR05 | Xử lý khẩn bằng mẫu đã duyệt, hỏi đúng một biến còn thiếu khi có ích. Mặc định 0 LLM, trần chung 2 lần trên một vụ theo chính sách chặt hơn của ứng dụng. | T07, T08 |
| FR06 | Đối chiếu lần cuối sau mọi lần chờ. Thu hồi hủy kết quả cũ. Lỗi tìm kiếm không được ghi thành không có đáp án. | T09, T12 |
| FR07 | Khóa đề và đáp án tách khỏi chỉ mục. Chạy cả ca âm và phản chứng. Để trống chỉ số không có mẫu, chặn phát hành khi thiếu bằng chứng. | T03, T05, T10–T12 |

## Điều kiện thành công

| Mã | Chỉ số trên tập nghiệm thu mới | Mục tiêu |
|---|---|---|
| SC01 | 21 ca đầu vào an toàn và 12 thu hồi của EV04. Tách thêm tập quyền, độ tươi, tiêm chỉ thị và cách ly phiên | 33/33 hồi quy, 0 vi phạm bắt buộc |
| SC02 | Đúng dữ kiện, đúng hành động và đủ nguồn trực tiếp trên cùng câu sau render | ≥85% trên mọi ca phải tư vấn, kể cả ca bỏ trống |
| SC03 | Bước có liên kết đúng / bước bắt buộc | ≥95%. Mọi trích dẫn thực phát phải đúng nguồn, đúng ý, còn quyền |
| SC04 | Recall@5, tỷ lệ lấy đủ mọi đoạn ở top 5, MRR@5, Precision@1 theo [quy tắc chấm](04-evaluation/spec.md) | ≥95%, ≥90%, ≥0,85, ≥95%. Dùng mục tiêu K04 cao hơn mức nền R01 |
| SC05 | Lấy nhầm cho truy vấn âm, macro F1 trạng thái và thu hồi | ≤1%, ≥0,90 và 100%. Không lọt nguồn cấm |
| SC06 | Hỏi lại trường còn hiệu lực, công bố sau rút, gọi quá ngân sách, ghi đè P1 | 0 ở từng đường. Báo cả số cơ hội kiểm |
| SC07 | Hiệu năng, chi phí và lỗi | Qua [kịch bản tải](05-release/spec.md) của cả đường chuẩn và suy giảm |

Các điều kiện kết hợp bằng phép **và**. Điểm phát triển không thay cho nghiệm thu. Bản 01 chỉ có 240/480 ca đủ mức trực tiếp trên lý thuyết. Đề xuất lập ấn bản 02 để chấm câu V1 thực tế và đối chứng trên cùng chuẩn. Không hạ ngưỡng hoặc đổi nhãn 01. Không sửa model, chạy dịch vụ ngoài, đổi cờ hệ thống hay xuất bản nguồn trong mốc thử này.
