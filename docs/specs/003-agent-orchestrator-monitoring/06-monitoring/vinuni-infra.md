# Từ tài liệu VinUni đến kế hoạch hạ tầng ENG02

**VN-SCOPE-4 · HOLD** · Tách lỗi gán nhầm khi cần dừng khỏi thành công HTTP. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

Bản đối chiếu ban đầu theo VN-SCOPE-1. Đọc [bản cập nhật sau VN-SCOPE-2 và thử PostgreSQL](p0-vinuni.md) trước khi dùng các nhận định về phần còn thiếu.

[Chỉ mục nguồn PDF, trang, SHA-256](vinuni-pdf-index.json) · [Thử tải nhỏ](../../../../eval/agents/vn_scope/infra_smoke.py) · [Kết quả hội thoại](../../../../eval/agents/vn_scope/README.md) · [Trace và giám sát](spec.md)

## Phạm vi đối chiếu

Hai thư mục gốc trên máy là `D:\VinUni\Phase1` và `D:\VinUni\Phase2`. Đã chạy OCR tiếng Việt và Anh cục bộ trên 373 trang Phase1 B2–B14 và 253 trang Phase2 B1–B13. Thư mục Phase1 không có B1. Rà nội dung theo chủ đề, kiểm ảnh trực tiếp tại các sơ đồ trọng tâm và trang ít chữ. Số trang sau đây tính từ 1 theo PDF, không phải số slide in trong ảnh. OCR có thể sai dấu hoặc đọc lẫn cột. Chỉ giữ thông tin định vị, không nhập OCR, slide hay dữ liệu demo vào RAG. Ví dụ trong khóa học không phải chứng cứ hệ thống ENG02 đã triển khai.

## Phase1 · Những gì đã có và khoảng trống

| Bài và trang PDF | Áp dụng ngay | Phần còn thiếu để nghiệm thu |
|---|---|---|
| B2 tr. 2, 14 | Đặt bài toán theo tổn thất vì gán nhầm hoặc bỏ sót, không chỉ tổng số lượt đúng | Định lượng chi phí sai với người dùng và chủ sản phẩm |
| B3 tr. 2–4 | Đầu vào có cấu trúc theo nhóm, mã và mode | Khi bật tool phải kiểm schema, quyền và kết quả ngoài mô hình |
| B4 tr. 2, 14 | Luồng thử không có vòng tự gọi. Chặn lặp khi hết thời gian | Deadline liên dịch vụ và đối soát giới hạn hai lần gửi trong tuyến khác |
| B5 tr. 3–4, 14 | Cho chủ xem mã, sửa, hủy và xác nhận riêng | Kiểm khả năng hiểu nhãn, khả năng tiếp cận và số lần hỏi lại trên UI |
| B6 tr. 1–2, 16 | KB ghim phiên bản, nguồn tách lời người dùng | Chứng minh provenance từng mệnh đề, xóa nguồn và cache đúng SLA |
| B7 tr. 9, 22 | Cách ly owner, session trước khi xem đề xuất | Kiểm quyền trước truy xuất vector, lỗi thiếu nguồn, thu hồi giữa truy vấn |
| B8 tr. 6–9, 14–16 | Dùng workflow cục bộ cho bước quyết định được, chặn xác nhận trùng | Chống ghi lặp bền vững sau khi tiến trình chết |
| B9 tr. 6, 10–11, 20, 24–25 | Khóa bộ chấm, tách lô cũ và lô mới, phân tích lỗi theo cặp và công bố sửa nhãn | Thu lô kín phân phối thật, hai người chấm, phân xử và đánh giá hành động an toàn |
| B10 tr. 2–3, 22–23 | Tách bằng chứng thử ngoại tuyến khỏi điều kiện pilot | Kế hoạch dừng, chủ trực, diễn tập rollback và quyết định bật |
| B11 tr. 2, 9, 14 | Chặn đầu vào trước tách vế và giới hạn câu dựng theo mã | Bộ kiểm đầu ra độc lập, đo chặn nhầm, kiểm nhiều ngôn ngữ và nội dung gián tiếp |
| B12 tr. 1, 13 | Nối trạng thái P0 với ca kiểm thử và hash phiên bản | CI bắt buộc tái lập replay, reviewer độc lập |
| B13 tr. 1, 12 | Đếm số lượt và tỷ lệ hoàn thành cùng chi phí | Chi phí mỗi phiên xử lý đúng, công hỗ trợ và chi phí khi sai |
| B14 tr. 2–3, 24, 45 | Đo trễ, trace theo danh sách trường cho phép | Dashboard đang trực, kiểm quyền truy cập và lưu giữ audit |

## Phase2 · Kiến trúc tối thiểu và thời điểm cần mở rộng

| Bài và trang PDF | Thiết kế cho PhisingLenAI | Kiểm chứng cần có |
|---|---|---|
| B1 tr. 4, 7, 19 | Ingress → API xác thực → Orchestrator → worker CPU. Tách dịch vụ suy luận ML | Ngân sách quota, vùng lưu dữ liệu, giới hạn số kết nối, kiểm từ chối khi quá tải |
| B2 tr. 2, 24–25 | Luật và KB cục bộ chạy CPU, không cần GPU. Chỉ cấp GPU cho service được đo cần nó | Worker restart không mất head, phân bổ tài nguyên không chặn API |
| B3 tr. 3, 6, 9 | Ghi sự kiện và outbox cùng transaction ở DB. Consumer khử trùng bằng event_id | Gửi lại, đảo thứ tự, chết sau commit trước trả lời, một kết quả duy nhất |
| B4 tr. 3–4, 9 | Manifest ghim KB, model, renderer, rubric, nguồn và thời điểm cắt | Tái lập bản cũ, xác minh xóa vật lý và thu hồi bản cache khi cần |
| B5 tr. 1, 17, 25, 47 | Hợp đồng dữ liệu, quarantine khi thiếu nguồn hay nhãn sai | Ngăn xuất bản khi trùng ID, sai nhóm, thiếu quyền, lệch phiên bản |
| B6 tr. 1, 6, 8 | Chỉ dùng vector khi tra đúng mã không đủ. Đo so với tìm tuyến tính | Recall@k trên nguồn được phép, stale citation, p95, bộ nhớ và chi phí |
| B7 tr. 1, 11 | Giữ local-only độc lập hàng đợi inference | Khi inference bão hòa vẫn xử lý được sửa, rút và xóa |
| B8 tr. 3, 10–14 | Không cho agent ký lệnh. Tool đọc theo allowlist, kiểm quyền phía server | Tắt MCP khi không dùng, từ chối role không đủ, timeout và lỗi schema |
| B9 tr. 1, 4, 9 | Tiến trình thử audit mở tệp và mạng sau khi nạp luật | Khi triển khai cần isolation thật, chặn egress, rootfs chỉ đọc, giới hạn tài nguyên và bí mật |
| B10 tr. 3, 6–11 | Đo chất lượng tư vấn tách latency và availability. Lọc PII trước trace | Đo lỗi theo nhóm, kiểm trễ khi tải cao, backpressure và runbook sự cố |
| B11 tr. 2, 8, 12–13, 17–20 | Ghim bản, trace liên dịch vụ, thay đổi phải có lịch sử và nút quay lui | Shadow không ghi dữ kiện, canary, audit bản phát hành và kiểm drift |
| B12 tr. 3, 5, 11–12 | Cost per resolved session gồm cả CPU, DB, hỗ trợ, giám sát | Đối soát chi phí thực theo tuyến, không suy chi phí 0 từ không gọi LLM |
| B13 tr. 5, 9, 13, 20–22 | Tách state phiên khỏi hồ sơ dài hạn. Khóa theo owner, assessment và session. Cấp quyền trước truy vấn | Diễn tập đổi user, crash, xóa, hạ quyền, xác nhận đồng thời, truy cập admin trái phép |

## Hợp đồng khi đưa bản thử lên nhiều replica

1. Cổng nhận request tạo trace_id, kiểm danh tính và giới hạn. Server tra owner từ phiên đăng nhập, không tin khóa do chatbot tự khai. Chỉ đọc P1 và E-ID đã có. Cố định phiên bản trên assessment. Không gửi văn bản tự do tới gateway mô hình trong LOCAL_ONLY.
2. Worker nạp head đã xác nhận của đúng chủ, assessment và session. Đề xuất tạm có TTL, phiên bản, revision và token một lần. Kiểm lại quyền ở thời điểm confirm. Trong một transaction, khóa hàng head, so revision, kiểm token, ghi event và outbox rồi mới trả revision mới. Gửi trùng cùng idempotency key và nội dung trả lại kết quả cũ. Khác nội dung với cùng key thì từ chối. Bản thử chỉ từ chối lặp ở một tiến trình.
3. PostgreSQL là nguồn chính theo [hợp đồng lưu](../03-knowledge-rag/context-db.md). Có thể dùng Redis cho cache đọc có TTL. Khóa cache gồm owner nội bộ, assessment, session, head, quyền và phiên bản. Không gộp hai người dùng có cùng tên miền. Khi DB lỗi không dùng cache để xác nhận, không tự hồi sinh dữ kiện bị rút. Xóa hoặc revoke phải vô hiệu cả đề xuất đang chờ, worker muộn và cache.
4. Trace bản thử chỉ có route, mode, số lượt gọi, thời gian và số mã. Đề xuất production tạo span nhận, nhận diện phạm vi, đề xuất, xác nhận, dựng câu, fallback. Chỉ ghi mã lý do ít giá trị, không dùng raw text, URL, số tiền, bí mật, session_id hay user_id làm nhãn metric. Tách audit quản trị khỏi log ứng dụng. Không tự sao chép câu thật vào test.
5. Theo dõi p50/p95/p99, timeout, backlog, bất đồng revision, tỷ lệ hỏi lại, mã thừa sau rút, gán nhầm chủ, bỏ sót cập nhật thật, số lần thử gọi model và chi phí. Chất lượng phải lấy từ replay có nhãn hoặc mẫu có quyền được rà, không gán thành công vì HTTP 200. Thiếu telemetry là UNKNOWN. Xem [quy tắc giám sát](spec.md) và [nghiệm thu](../08-acceptance/review.md).
6. Dừng rollout khi rò dữ liệu, khi head sai chủ, phát thông tin đã rút hoặc LOCAL_ONLY thử gọi model. Ngừng nhận phiên mới trên bản lỗi, giữ thao tác xóa, pin phiên cũ về bản tương thích. Đối chiếu outbox, truy vết bằng mã nội bộ và diễn tập trước khi mở lại. Chưa triển khai Compose, Kubernetes, Postgres, Redis, collector hay dashboard trong đợt này.

## Bằng chứng cục bộ

Chạy `python -I -S eval/agents/vn_scope/infra_smoke.py` với 4 luồng và 48 phiên giả lập, mỗi phiên 4 lượt gồm cập nhật, lời khác chủ, bổ sung và nhắc lại. 48/48 phiên đạt kiểm tra mode và mã cần có ở câu cuối. Cùng một đề xuất chỉ 1/16 thao tác confirm đồng thời thành công. Không có trường ngoài danh sách cho phép, không tái dùng được phiên đã xóa. Một lượt đo bằng perf_counter cho 192 thao tác có p50 1,00 ms và p95 5,54 ms. Lần chạy lại cùng cấu hình khi kiểm thử có p50 1,24 ms và p95 17,30 ms. Các thời gian chỉ gồm preview và xác nhận trong bộ nhớ trên máy phát triển. Không dùng làm cam kết API. Không đo HTTP, lưu bền, queue, nhiều máy hoặc restart.
