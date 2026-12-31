# Giám sát và truy vết từ giao diện đến PostgreSQL

**M11 trên nhánh `feature/observability-admin`** · [Kết quả và giới hạn](../reports/m11-monitoring.md) · [Quy trình triển khai](../src/phisinglenai/observability/README.md) · [Dashboard](../frontend/src/features/admin/README.md) · [Kế hoạch tích hợp](KE_HOACH_TICH_HOP.md).

M2–M10 đã cung cấp sổ nghiệp vụ, sự kiện và định danh. M11 bổ sung sổ nhận, đối soát trace, chỉ số, giao diện có phân quyền, bộ thu thập và cảnh báo trong ứng dụng. Các bảng dưới mô tả phạm vi đích đến M12. Những mục cần hạ tầng hoặc người đo độc lập được tách trong báo cáo M11.

**Câu hỏi nghiệm thu** · Người dùng báo “bấm kiểm tra hai lần, lần sau báo lỗi”. Với một mã tra cứu, người trực phải biết yêu cầu bị từ chối ở đâu, có bao nhiêu P1 đã ghi, có đổi phiên bản hay không và có gửi diễn giải ra ngoài hay chưa. Người trực không cần xem URL hoặc nội dung hội thoại.

## 1. Luồng thu thập và quyền truy cập

| Lớp | Cần có ngay | Khi mở rộng |
|---|---|---|
| Frontend | Gửi tên thao tác, thời gian tới khi hiển thị, loại lỗi và mã yêu cầu do API trả. Không gửi URL, nội dung ô nhập, DOM, token hoặc ảnh màn hình tự động | So sánh thời gian tới cảnh báo với thời gian backend ghi P1 để tìm lỗi phía trình duyệt |
| Ingress và FastAPI | Tạo trace trước auth, chỉ ghi route template. Đo hàng đợi, kiểm quyền, thời gian và mã phản hồi. Giới hạn body trước khi parse. `/health` kiểm tiến trình, `/ready` kiểm phụ thuộc bắt buộc có timeout | Dùng OpenTelemetry SDK, truyền `traceparent` cho dịch vụ nội bộ tin cậy. Liên kết trace nguồn ngoài sau khi kiểm, không tin ID do client cấp làm quyền truy cập |
| Orchestrator và worker | Span cho từng bước, trạng thái cuối của từng lần xử lý, sự kiện commit nghiệp vụ, kiểm lease, retry, outbox, xóa, nguồn và ngân sách | OpenTelemetry Collector nhận OTLP từ backend và worker. Lọc lần hai, giới hạn bộ nhớ và hàng chờ, báo sự kiện rơi. Tạo span link cho việc bất đồng bộ |
| PostgreSQL | `app.trace_event` cho mốc nghiệp vụ đã che, `app.audit_event` chỉ ghi thêm, `app.context_trace` cho P0, sổ idempotency và reservation làm nguồn đối soát | Xuất tổng hợp qua view giới hạn quyền. Tách tài khoản migration, ứng dụng, worker và đọc giám sát. Không cho dashboard truy cập bảng nội dung riêng |
| Theo dõi vận hành | Log JSON ra stdout có bộ lọc. Metric nội bộ từ API, worker, DB và collector. Dựng trang tổng quan, tìm trace và nút mở hướng dẫn xử lý | Đề xuất Prometheus + Alertmanager, Grafana, Tempo cho trace và Loki cho log. Quản lý dashboard và luật bằng Git. Thêm công cụ LLMOps khi có nhu cầu, khóa ghi prompt và câu trả lời |

**Mức tối thiểu ở M2** gồm ID xuyên request, bộ lọc log, histogram độ trễ, lỗi trước P1 và truy vấn theo mã. M11 kiểm tương quan log–trace–metric, dashboard và cảnh báo thật. Tránh để hệ thống giám sát trở thành điểm lỗi duy nhất. Khi collector mất kết nối, giữ tác vụ hợp lệ và phát tín hiệu thiếu dữ liệu. Khi không ghi được audit cho thao tác đặc quyền, từ chối thao tác đó. Không dùng bộ đệm log để quyết định quyền hoặc cho phép gửi lại.

## 2. Hợp đồng trace, log và audit

### Định danh và thứ tự

- **`trace_id`** là mã mỗi yêu cầu, do server cấp, trả về ở `X-Trace-Id` và lỗi. Giữ dạng UUID cho DB và API hiện có. Quy ước ánh xạ sang 32 chữ số hex của OpenTelemetry bằng cùng 16 byte. Không sinh UUID lần hai trong [middleware P0](../src/phisinglenai/api/context.py) khi lớp ngoài đã cấp.
- **`root_trace_id`** là trace tạo assessment thành công. Mỗi lần đọc, retry hoặc verify có trace mới liên kết về gốc sau kiểm quyền. Batch có một trace cha và một trace riêng cho từng item kèm `item_index` vì `assessment.trace_id` là UNIQUE. Nếu từ chối trước khi kiểm chủ, không bổ sung định danh đích.
- **`attempt_id`** phân biệt các lần xử lý, gồm cả chạy lại sau hết lease. Mỗi attempt có đúng một trạng thái cuối. `event_id` duy nhất để khử trùng, `seq` tăng trong attempt. `span_id`, `parent_span_id` và liên kết bất đồng bộ diễn tả quan hệ nhân quả. Không suy số assessment từ số request, không cộng thời gian các span chạy song song.
- **Phiên bản** gồm bundle, schema, extractor, calibration, taxonomy, policy, KB, questions và khi có thì index, prompt, model, guard. Mã môi trường tách demo, test, replay, staging và production. UTC cho mốc thời gian, đồng hồ đơn điệu để đo ms. Thiếu dữ liệu là UNKNOWN.
- **Thay đổi lưu trữ cần làm.** [DDL 002](specs/002-hax-postgresql-handover/database/001_schema.sql) chưa có đủ trường. Bổ sung event_id UNIQUE, attempt, seq, root và span, status, schema_version, occurred_at và ingested_at theo migration. Lập chỉ mục theo trace và thời điểm. Thêm liên kết trace và kết quả xử lý cho audit. Không sửa bản ghi audit cũ để bổ sung trường. Phân biệt request bị rollback với sự kiện commit trong DB.
- **Quyền riêng tư.** Danh sách trường cho phép theo từng event, từ chối key lạ và chuỗi tự do. Không thu URL/domain, query, body, cookie, bearer, khóa lặp, prompt, đoạn trích, HTML, nội dung khai báo hay SQL parameters. Kiểm cả access log proxy, SQL driver và exporter. Định danh người hoặc phiên chỉ nằm ở nơi nghiệp vụ cần và được cấp quyền. Không đưa ID vào nhãn metric.

### Sự kiện bắt buộc

| Chặng | Tên sự kiện | Thuộc tính được phép ví dụ |
|---|---|---|
| Tiếp nhận | `request_received`, `access_checked`, `idempotency_checked` | operation, nhóm kết quả quyền, replay, trạng thái claim |
| Gate 1 | `snapshot_checked`, `bundle_selected`, `inference_finished`, `evidence_checked` | độ phủ, cỡ theo khoảng, tuyến yêu cầu và thực tế, mã lỗi, số E-ID hợp lệ |
| Chốt điểm | `route_decided`, `assessment_committed` | route, hạn lượt, mức, phiên bản. Một commit cho một assessment |
| Gate 2 | `session_opened`, `context_resumed`, `question_selected`, `fact_confirmed`, `fact_replaced`, `context_saved`, `context_deleted` | revision, số câu đã hiện, loại thao tác, số dữ kiện. Không ghi giá trị tự khai |
| RAG | `kb_lookup`, `citation_checked`, `advice_invalidated` | trạng thái tra cứu, số mục đủ quyền, phiên bản, mã từ chối |
| Diễn giải | `llm_reserved`, `dispatch_committed`, `llm_sent`, `llm_finished`, `fallback` | mục đích, trạng thái, mã phiên bản, token và chi phí nếu biết, lý do dùng mẫu |
| Worker | `outbox_claimed`, `invalidation_applied`, `purge_completed`, `job_failed` | loại việc, tuổi hàng đợi, kết quả khử trùng, số lần thử |
| Kết thúc | `request_finished` hoặc `attempt_finished` theo phạm vi | HTTP status nếu có, duration_ms, OK / DEGRADED / DENIED / ERROR / TIMEOUT / CANCELLED, reason_code |

**Ví dụ log lỗi giả lập** cho một bước của yêu cầu không có assessment. Các mã dưới đây không đại diện dữ liệu người dùng.

```json
{
  "schema_version": 1,
  "env": "test",
  "occurred_at": "2026-12-27T10:00:00.000Z",
  "ingested_at": "2026-12-27T10:00:00.032Z",
  "trace_id": "5abfd2a8-da18-4e4b-bae6-dd3347a383d1",
  "root_trace_id": null,
  "attempt_id": "3a535387-d674-4554-a988-f90a06e0bf6d",
  "event_id": "bd6cb416-e40e-45db-b157-aac404073ad4",
  "span_id": "9b4dedfc31aef218",
  "parent_span_id": "d304b0bf052764a1",
  "seq": 5,
  "stage": "bundle_selected",
  "status": "ERROR",
  "reason_code": "NO_APPROVED_BUNDLE",
  "duration_ms": 4,
  "assessment_id": null
}
```

**Cách lần theo ví dụ.** Lọc trace theo mã API trả về. Xác nhận có `access_checked` đạt, lỗi ở `bundle_selected` và sự kiện cuối HTTP 503. Không có `assessment_committed` hay lệnh gửi LLM. So `/ready` với deployment và hash bundle. Nếu DB mất kết nối, tìm ở log đã che ngoài giao dịch, sau đó đối soát khoảng thiếu. Không tự tạo assessment từ bản ghi lỗi.

### Đối soát và vòng đời

1. Ghi mốc commit cùng giao dịch P1, mốc lỗi qua đường độc lập sau rollback. Định kỳ so số yêu cầu ingress với số terminal theo attempt. Trace thiếu đoạn gắn PARTIAL, không tự gán TIMEOUT. Khi dùng lấy mẫu span chi tiết, giữ bộ đếm và mốc nghiệp vụ bắt buộc không lấy mẫu. Không lấy mẫu audit.
2. Sổ `llm_reservation.status=SENT` xác nhận quyền gửi đã tiêu. `llm_sent` chỉ ghi khi có bằng chứng ở gateway hoặc đầu nhận. Chết trước khi truyền sau commit thì đánh dấu chưa xác định, không gửi lại. Hai cột `reservations_before/after` của P0 thực chất là số lần gửi đã ghi trong sổ. Không suy số lệnh giữ chỗ hay phí từ hai cột này.
3. SUPPORT và AUDITOR được tra cứu theo phạm vi đã cấp. Tìm kiếm, đọc trace, xuất báo cáo, thay quyền, đổi model, publish, revoke và rollback đều ghi actor nội bộ, hành động, mã tài nguyên, lý do, trước/sau, kết quả và trace. Không cấp quyền sửa P1. Hạn chế cửa sổ truy vấn tối đa 7 ngày và phân trang.
4. Theo mặc định đề xuất trong [002 mục 5.5](specs/002-hax-postgresql-handover/HANDOVER.md), phiên và khóa lặp thông thường 24 giờ, HTML riêng tối đa 7 ngày, lịch sử và trace đã che 30 ngày, audit và dấu xóa tối thiểu 90 ngày. Đề xuất log vận hành tối đa 30 ngày, cấu hình trước pilot. Dọn mỗi giờ, xoay bản sao lưu trong 30 ngày. Sau phục hồi phải áp dụng lại sổ xóa trước khi mở đọc. Xác nhận chính sách lưu với chủ dữ liệu trước triển khai.

## 3. Dashboard và cách tính chỉ số

Đặt ba điểm đọc dưới `/api/v1/admin/monitoring`. M11 cung cấp `GET /traces/{id}`, `GET /summary`, `GET /traces` và `GET /compare`. Cả tra cứu, so sánh và mở theo mã đều cần phiếu. Mỗi tổng hợp trả cửa sổ đo, môi trường, `as_of`, n, mẫu số áp dụng và trạng thái dữ liệu. Hiển thị “Chưa đủ mẫu” khi mẫu số bằng 0, “Thiếu dữ liệu” khi mất sự kiện, “Dữ liệu cũ” khi vượt độ trễ. Từ biểu đồ có thể mở trace đã che theo quyền, không đưa ID vào nhãn time series.

| Màn hình · người trực | Chỉ số và mẫu số | Khi bất thường |
|---|---|---|
| D1 · Trải nghiệm và API · frontend, backend | Lưu lượng, p50/p95/p99 từ lúc nhấn đến cảnh báo, 4xx/5xx theo operation, quota, timeout, bỏ dở. Tách trình duyệt và API | Xác định trễ trước API, trong API hay sau phản hồi. Kiểm tần suất retry |
| D2 · Orchestrator và PostgreSQL · backend, DB | p95 từng bước, số đánh giá duy nhất, xung đột claim và revision, lease quá hạn, thời gian chờ pool/lock, deadlock, CPU, RAM, hàng đợi, tuổi sự kiện chưa giao lâu nhất, số PURGE thất bại | Kiểm quá tải, worker chết và công việc lặp. Ưu tiên sửa, rút, xóa khi inference bão hòa |
| D3 · ML và XAI · nhóm mô hình | `p1_duration_ms` từ đủ đầu vào đến commit theo mode, `degraded_rate` = số ca đầy đủ bị hạ cấp / số ca hợp lệ yêu cầu đầy đủ. URL_ONLY chủ động và 503 tách riêng. Độ phủ E-ID = số tín hiệu top-k có locator hợp lệ / tổng tín hiệu top-k, sai snapshot, ABSTAIN, chênh lệch cộng tính | Tìm bản parser, extractor, model hoặc calibration thay đổi. So VIE/quốc tế, đủ/thiếu HTML, tuyến và phiên bản |
| D4 · Chất lượng trễ · ML, kiểm định | Recall = TP/(TP+FN), FPR = FP/(FP+TN), PR-AUC, Macro-F1, ECE, Brier, CI95 theo nhóm, tuổi và độ phủ nhãn. Đo phân bố đầu vào và điểm theo bản | Chỉ tính chất lượng từ nhãn thẩm định. Drift mở điều tra. Feedback tự khai không được coi là nhãn thật và không tự kích hoạt huấn luyện |
| D5 · Agent và RAG · nhóm tri thức | Câu lặp, gán sai chủ, tư vấn theo dữ kiện đã rút, vi phạm ngân sách, tỷ lệ dùng mẫu, lý do fallback. Recall@5 trung bình trên truy vấn có tập đáp án chuẩn = trung bình tỷ lệ mục đúng tìm được trong 5 kết quả đầu. Đếm truy xuất cấm, trích sai và nguồn hết hạn riêng | Lọc theo release, kiểm hiệu lực lúc đọc và sau thu hồi. So replay theo cặp với dữ liệu độc lập. HTTP 200 vẫn có thể sai |
| D6 · LLMOps và chi phí · vận hành | Giữ chỗ, commit gửi, gửi có bằng chứng, chưa rõ, hoàn tất và timeout theo assessment. p95 không tính thời gian người dùng. Token, phí biết được, tỷ lệ có giá và tổng chi phí dịch vụ / số phiên đạt tiêu chí có nhãn | Đối soát provider và gateway, dùng null nếu thiếu giá, hiển thị riêng chi phí hạ tầng. Tách 200 DEGRADED khỏi 5xx |
| D7 · Độ tin cậy dữ liệu · vận hành và kiểm toán | Tỷ lệ attempt đủ mốc / số attempt độc lập tại ingress, chênh lệch đồng hồ, tuổi sự kiện, khoảng trống audit, số sự kiện rơi và bị bộ lọc chặn | Kiểm trễ exporter và lỗi schema. Đối chiếu DB với log đã che. Không tăng tải khi không biết độ phủ |

**Giới hạn nhãn** gồm env, operation, mode, stage, nhóm status, reason đã chuẩn hóa và số ít phiên bản đang hoạt động. Lưu chi tiết từng phiên bản dài hạn trong DB. Dùng histogram để tổng hợp phân vị giữa nhiều worker. Không lấy trung bình các giá trị p95.

### Đối chiếu D5 trên nhánh M11

`GET /api/v1/admin/agentops` đo theo lớp nghiệp vụ. Tạo đề xuất chưa làm tăng số thay đổi. Xác nhận có thể chỉ trả một revision. Tư vấn đầu tiên ở lần đọc kế tiếp được tính một lần theo sự kiện đã xác nhận, kể cả khi có hai yêu cầu cùng đến. Đo riêng số lần đọc lại, dự phòng có hoặc không cam kết gửi, đề xuất thiếu biên nhận, hết hạn và lệnh ghi bị từ chối. Các giá trị đó không chứng minh chủ thể, nội dung hoặc hành động được hiểu đúng. Cần kiểm riêng trên bộ đã gán nhãn. [Mẫu số và vòng đời](../src/phisinglenai/observability/README.md#đọc-vòng-đời-ngữ-cảnh) · [Đối chiếu 24 đánh giá](../reports/m11-monitoring.md#replay-016)

## 4. Cảnh báo và xử lý sự cố

Các dòng ghi **09** theo [MLOps v4.1](specs/v4.1/operations/ENG02_09_MLOps_and_Monitoring_v4.1.docx). Các dòng **Thử** là cấu hình khởi điểm cho staging, tham khảo [thiết kế giám sát riêng](https://github.com/LeGiaHung29805/PhisingLenAI/blob/23dcd5a/docs/specs/003-agent-orchestrator-monitoring/06-monitoring/spec.md). Hiệu chỉnh theo lưu lượng thực và ghi quyết định trước khi bật cảnh báo trực.

| Mức · nguồn | Kích hoạt | Xử lý đầu tiên và điều kiện mở lại |
|---|---|---|
| Khẩn · 09 và 002 | Một lần đọc chéo, P1 đổi, bằng chứng sai snapshot, lộ bí mật, dùng nguồn đã thu hồi, gửi lặp hoặc thiếu audit đặc quyền | Khóa thao tác hoặc bản bị ảnh hưởng, giữ đường xóa an toàn. Báo chủ hệ thống, bảo toàn audit đã che. Chỉ mở sau khi cô lập nguyên nhân, tái chạy ca lỗi và có người duyệt |
| Cao · 09 | Phản hồi 5xx > 1% với ít nhất 100 yêu cầu trong 5 phút | Trực API dừng tăng tải, kiểm ready, DB, worker và bản vừa đổi. Kiểm tra chủ động và đợi hai cửa sổ đạt |
| Cao · 09 | p95 B1 > 150 ms hoặc B3 > 500 ms trong hai cửa sổ 5 phút đủ mẫu liên tiếp. Đề xuất ít nhất 100 mẫu/mode/cửa sổ | So span theo tuyến và cỡ HTML. Tắt shadow nếu tranh tài nguyên, giảm tải và đo lại cùng điều kiện |
| Điều tra · 09 | Hạ cấp tăng ít nhất 10 điểm phần trăm so cùng khung giờ tuần trước | Nhóm ML kiểm cơ cấu nguồn, parser và bundle. Thiếu tuần đối chứng thì hiện chưa đủ mẫu. Không tự đổi ngưỡng |
| Cao · Thử | Timeout diễn giải > 5% hoặc lookup lỗi > 2% với ít nhất 50 lượt tương ứng trong 15 phút | Trực Agent tắt gọi ngoài hoặc dùng mẫu chung, kiểm quyền và index. Chạy lại MISS, ERROR, REVOKED và timeout trước mở |
| Cảnh báo · Thử | Trễ dữ liệu > 5 phút hoặc đủ trace < 99% trên ít nhất 100 attempt trong 15 phút | Gắn STALE hoặc PARTIAL, kiểm collector và phát bù theo event_id. Đóng khi đối soát đủ |
| Cảnh báo · Thử | Outbox tồn quá 5 phút hoặc PURGE bị lỗi sau số lần thử cho phép | Trực DB kiểm khóa và lease, phát lại theo mã sự kiện. Nếu có bản đã xóa còn được đọc, nâng mức khẩn |
| Cảnh báo · Thử | Chi phí đã biết chạm 80% hạn ngày hoặc phí chưa rõ trên 5% của ít nhất 50 gửi | Chủ ngân sách kiểm bảng giá và hóa đơn. Chặn giữ quyền gửi mới nếu chưa chứng minh còn ngân sách |

Ví dụ 2 lỗi trong 120 yêu cầu là 1,67%, vượt ngưỡng tỷ lệ. Với 30 yêu cầu, kiểm từng lỗi và dùng probe chủ động. Lỗi sai quyền vẫn chặn ngay. Cảnh báo kèm môi trường, khung giờ, n, phiên bản, liên kết dashboard và hành động được phép. Gộp theo môi trường, luật và phiên bản trong 15 phút, giữ số lần lặp và thời điểm đầu/cuối.

## 5. Diễn tập trước khi tăng lưu lượng

| Phép thử | Bằng chứng cần lưu | Điều kiện đạt |
|---|---|---|
| Lỗi trước P1, mất DB và mất collector | Trace 401/503, log dự phòng, dashboard khi dữ liệu trễ | Tìm được nguyên nhân mà không cần URL hoặc nội dung nhập, không sinh P1 giả |
| Hai worker, retry, chết giữa giữ khóa và commit, mất phản hồi | Dòng idempotency, trace từng attempt, số bản ghi assessment và E-ID | Một kết quả hợp lệ, worker muộn không ghi đè, trả lại đúng chủ |
| Tắt gửi ngay trước dispatch, timeout, tiến trình chết sau SENT | Trạng thái sổ trước/sau, số lần đầu nhận giả thấy, nhánh mẫu | Tắt thì 0 gửi mới, mọi trường hợp tối đa 1 cho mỗi assessment. Không rõ thì không gửi tiếp |
| Thu hồi KB, sửa hoặc rút dữ kiện, xóa khi worker dừng | Mốc KB và revision, dữ liệu trả lại, trạng thái cache và outbox sau restart | Không đọc nội dung cũ. Không cấp lại ngân sách. Lệnh xóa không bị mất |
| Thay phiên bản và quay lui | Hash gói, audit, kiểm ready, replay cùng snapshot, bản hiển thị trước/sau | Bản cũ giữ P1 và căn cứ đúng, phiên mới dùng bộ khớp, nguồn đã thu hồi vẫn bị chặn |
| Khôi phục DB và kho đối tượng | Timestamps, ledger xóa, đếm hàng, kiểm chủ, kiểm tra dữ liệu đã hết hạn | Không hồi sinh nội dung đã xóa. Đo RPO, RTO và ghi nhận sai khác |

**Phát hành có giám sát.** Tách môi trường, ghim phiên bản theo phiên và chuẩn bị bản quay lui trước pilot. Khi đã đủ điều kiện và phê duyệt, theo 09 tăng 5% → 25% → 100% trong nhóm đồng ý thử. Mỗi nấc ít nhất 24 giờ **và** 500 phiên, đủ nhãn, không còn sự cố chặn và có phê duyệt tiếp. Mức cuối chỉ áp dụng cho nhóm thử.

**Quay lui.** Ngừng tăng tải. Người có quyền dùng hành động rollback có lý do, khóa lặp và phiên bản mong đợi. Đổi trọn bộ model, schema, extractor, calibration và ngưỡng, hoặc đổi cặp KB và bộ câu hỏi đã duyệt. Giữ bản đã thu hồi bị chặn. Kiểm ready, replay, phiên mới và dữ liệu lịch sử. Mỗi sự cố có người phụ trách, thời gian phát hiện, thời gian khôi phục, phạm vi ảnh hưởng và ca hồi quy.

**Đầu ra bàn giao M11–M12** gồm cấu hình collector và dashboard lưu trong Git, quy tắc cảnh báo, ma trận quyền, trace mẫu đã che, bằng chứng cảnh báo tới đúng vai trò, kết quả diễn tập và biên bản quyết định mở hoặc dừng. Đối chiếu [AgentOps 10](specs/v4.1/operations/ENG02_10_AgentOps_and_Evaluation_v4.1.docx) và [kiểm thử 11](specs/v4.1/acceptance/ENG02_11_Testing_and_Acceptance_v4.1.docx).
