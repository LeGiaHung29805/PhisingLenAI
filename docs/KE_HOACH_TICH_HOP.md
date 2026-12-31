# Kế hoạch kết nối PhisingLenAI

[Bổ sung sau M12](../reports/cards-collection.md) · T032 và T033 có bằng chứng cục bộ trên nhánh riêng, chưa tích hợp vào develop.

**Mốc kiểm kê** · 27/12/2026 · [develop@57a3b49](https://github.com/LeGiaHung29805/PhisingLenAI/tree/57a3b49f7cfe69efd9f0294c7f2dc3ba2dd469a7) · **Trạng thái** · Đề xuất triển khai, chưa cấp phép chạy mô hình hay tư vấn thật.

**Mốc đầu tiên cần chứng minh** là người dùng đăng nhập, nhập URL, nhận kết quả từ API, tải lại vẫn thấy đúng kết quả của mình. Người vận hành tra được cả lượt thành công lẫn lỗi trước khi có điểm. Hai yêu cầu trùng chỉ ghi một lần. Mốc M4 dùng PostgreSQL thật, tài khoản thử và mô hình giả lập cách ly. Mốc M6 nối mô hình và XAI khi đủ điều kiện. Khi chưa có gói ML được duyệt, môi trường phục vụ phải trả “chưa đánh giá được”.

Đọc cùng [quy tắc nghiệp vụ 002](specs/002-hax-postgresql-handover/HANDOVER.md), [40 công việc gốc](specs/002-hax-postgresql-handover/tasks.md) và [thiết kế giám sát, truy vết và xử lý sự cố](GIAM_SAT_VA_TRUY_VET.md). Số T trong kế hoạch trỏ về bộ 002. **P1** dưới đây là xác suất ban đầu đã hiệu chuẩn. **Gate 2** là bước xác minh sau P1. **G2 của ML** là điều kiện nghiệm thu mô hình, độc lập với bước xác minh.

> **M12 trên `test/integration-acceptance`** phụ thuộc M10 rồi M11, chưa merge. Xem [kết quả, lỗi tải đã sửa và phần thiếu](../reports/handover-acceptance.md), [kiểm thử](specs/002-hax-postgresql-handover/quickstart.md) và [khôi phục](OPERATIONS.md). Chưa mở pilot.

> **Cập nhật M11 trên nhánh `feature/observability-admin`, chờ tích hợp sau M10.** Bảng kiểm kê dưới đây ghi nhận trạng thái khi lập kế hoạch. Xem [các route hiện có](../src/phisinglenai/api/README.md), [React và bằng chứng nghiệm thu M4](../frontend/src/features/assessment/README.md). [M5](../reports/m5-inference.md) đã đối chiếu B1/B3 thật trong môi trường phát lại. [M6](../reports/m6-xai.md) kiểm tra cách tính và căn cứ trên cùng bản chụp, có biểu đồ trên React. G2 và T031 còn mở. [M7](../reports/m7-verification.md) đã kết nối phiên và khai báo P0 trên API cùng PostgreSQL. [M8](../reports/m8-knowledge.md) quản lý nguồn và phát hành đồng thời kho tri thức với bộ câu hỏi. [M9](../reports/m9-agent.md) nối tư vấn theo mẫu, kiểm nguồn và giới hạn một lần gửi. Giữ V2 mặc định, chưa mở diễn giải ngoài. [M10](../reports/m10-session-history.md) nối hỏi đáp, góp ý, tùy chọn và xóa dữ liệu với React. [M11](../reports/m11-monitoring.md) thực hiện T024–026 và T036 trên nhánh dựa vào M10. Đọc [hướng dẫn giám sát](../src/phisinglenai/observability/README.md) và [giao diện vận hành](../frontend/src/features/admin/README.md). Chưa duyệt mở pilot.

## 1. Kiểm kê theo mã đang có

| Thành phần | Đã có trên develop | Khoảng trống quyết định thứ tự làm |
|---|---|---|
| Frontend | [Trang vào](../frontend/index.html) chuyển ngay sang [Workbench v14](specs/v4.1/ENG02_Workbench_Demo_2026-12-17.html). Giao diện quản trị và người dùng đồng bộ qua `sessionStorage` và `BroadcastChannel`. React có [client health](../frontend/src/services/health.ts). | Các thư mục tính năng React còn là khung. Cần đường vào ứng dụng thật, đăng nhập, client theo hợp đồng, quản lý lỗi, phiên, lịch sử và phân quyền. Tách demo khỏi dữ liệu thật và loại các tài nguyên mô phỏng khỏi bản build phục vụ. Vite hiện lấy cả thư mục v4.1 làm publicDir. |
| FastAPI | [App chính](../src/phisinglenai/api/main.py) công khai một nghiệp vụ `GET /api/v1/phishing/health`. [OpenAPI v4.1](specs/v4.1/ENG02_OpenAPI_v4.1.json) mô tả 16 đường dẫn. | 15 đường dẫn thiết kế còn lại chưa gắn vào app. Thiếu `ready`, phân tích, xác minh, phản hồi, quản trị và lớp xác thực dùng chung. |
| Ngữ cảnh P0 | [Ứng dụng con](../src/phisinglenai/api/context.py) có đọc, đề xuất, xác nhận, xóa. [Giao dịch](../src/phisinglenai/orchestrator/context.py) kiểm chủ, revision, hạn và nguồn. | Chưa gắn vào app chính. Cần cấp kết nối, xác thực và tạo assessment/session trước. Chưa có tiến trình tiêu thụ outbox và cơ chế đồng bộ với câu hỏi. |
| PostgreSQL | [Schema 002](specs/002-hax-postgresql-handover/database/001_schema.sql) gồm 24 bảng `app` và 8 bảng `research`. [Phần mở rộng P0](../src/phisinglenai/orchestrator/context.sql) thêm 7 bảng. Đã có khóa ngoại, trigger chặn UPDATE điểm và sổ giữ quyền gửi. | Chưa có migration theo phiên bản, pool, phân quyền triển khai, kho đối tượng riêng, dọn hết hạn, phục hồi và đối soát tác vụ tồn. |
| Orchestrator | Có điều phối giao dịch P0 và [quy tắc 002](specs/002-hax-postgresql-handover/data-model.md). | Thiếu bộ điều phối phân tích, bộ đếm thời gian, ghim phiên bản, chống ghi lặp xuyên worker, chọn tuyến và ghi P1. |
| ML | [Bộ trích xuất](../src/phisinglenai/features/extractor.py), [schema](../src/phisinglenai/features/schema.py), pipeline dữ liệu và huấn luyện, [thiết kế khóa B1/B3](specs/training/003-b1-b3-lock/spec.md). | `inference` và `assessment` còn là khung. Thiếu trình nạp bundle đã duyệt, kiểm tương thích, suy luận có thời hạn, kiểm điểm và hiệu chuẩn trên tuyến phục vụ. |
| XAI | [Hàm định vị](../src/phisinglenai/evidence/locators.py) và [replay ASGI](../eval/xai/replay_api.py) cho nghiên cứu. | Chưa có dịch vụ bằng chứng gắn snapshot UUID thật. Replay dùng B1 XGBoost cũ. Cần giải thích B1 mới và đo lại độ phủ trên hai tuyến. |
| Agent, RAG và phản hồi | Bảng câu hỏi, tri thức, câu trả lời, lời khuyên, feedback và ngữ cảnh đã có trong SQL. | `verification`, `agents`, `knowledge` và `feedback` chưa có dịch vụ hoàn chỉnh. Cần kiểm quyền truy xuất, nguồn, vòng hỏi, thu hồi và mẫu dự phòng. |
| Monitoring, tracing, log | P0 có `X-Trace-Id`, logger `context.audit` và `app.context_trace`. SQL có `trace_event` và `audit_event`. | Chưa có trace xuyên các bước, log chuẩn hóa, tổng hợp metric, cảnh báo, dashboard có dữ liệu thật hay quy trình trực. `observability` còn là khung. |

### Những gì phải giữ riêng

- [ML 092 tại 9a93bc8](https://github.com/LeGiaHung29805/PhisingLenAI/blob/9a93bc8/reports/kaggle-092.md) là tham chiếu Phase 5. Trên pilot, B1 quốc tế đạt recall 82,75% và FPR 1,48%. B1 Việt Nam chưa đo lại. B3 đạt 79,87% và 1,49%. W50 có dự phòng đạt 86,27% và 1,40%, với 5/25 fold có FPR ≥ 2%. Thiếu xác nhận độc lập. Giữ test cuối đóng.
- [Agent VN7.1 tại 23dcd5a](https://github.com/LeGiaHung29805/PhisingLenAI/blob/23dcd5a/eval/agents/vn_scope7_1/README.md) đạt 161/240 cặp sửa và rút. Còn 12 lượt gán nhầm, 17 nhánh trả theo dữ kiện cũ. [Bản sửa kiểm thử 374be4e](https://github.com/LeGiaHung29805/PhisingLenAI/commit/374be4e856ddb1a4630d52b9a248e9149c79d381) giữ riêng cùng nhánh nghiên cứu. Chỉ dùng kết quả để thiết kế ca kiểm, không tự lấy mã, dữ liệu nháp hay chính sách hai lần gọi vào develop.

## 2. Kiến trúc đích và quyền quyết định

Khởi đầu với một ứng dụng FastAPI chia module, một tiến trình xử lý tác vụ nền và PostgreSQL. Đặt suy luận sau giao diện nội bộ có thời hạn và giới hạn số tác vụ. Chỉ tách thành dịch vụ riêng khi đo được tranh chấp tài nguyên hoặc cần triển khai độc lập. Không đợi hạ tầng vector hay GPU để xây luồng đầu tiên.

```mermaid
flowchart TD
  UI["React · người dùng và quản trị"] --> API["FastAPI · trace, quyền, quota, hợp đồng"]
  API --> O["Orchestrator · phiên bản, khóa, thời hạn"]
  O --> S["Snapshot bất biến · URL và HTML tĩnh"]
  S --> F["B0 và đặc trưng dùng chung"]
  F --> ML["Gate 1 · B3 đủ điều kiện, B1 dự phòng"]
  ML --> X["XAI · kiểm chứng E-ID trên snapshot"]
  X --> P["Giao dịch duy nhất · P1, nhãn, quyết định, bằng chứng"]
  P --> DB[("PostgreSQL · app")]
  P --> R["Trả P1 ngay cho người dùng"]
  R --> UI
  O --> V["Gate 2 · xác minh sau khi đã có P1"]
  V --> C["P0 · lệnh sửa, rút, xác nhận"]
  C --> DB
  V --> A["Agent theo luật · RAG chỉ đọc nguồn hợp lệ"]
  A --> AD["Mẫu ưu tiên · kiểm nguồn trước khi trả"]
  AD --> UI
  DB --> W["Worker · outbox, xóa, đối soát"]
  REG["Bản ML và KB đã duyệt"] --> O
  API -.-> TEL["Trace · log đã che · metric"]
  O -.-> TEL
  W -.-> TEL
  TEL --> OPS["Dashboard và cảnh báo"]
```

Mũi tên về UI là phản hồi qua API. Mọi lệnh đi qua backend. **Orchestrator** quyết định phiên bản, tuyến, deadline và giao dịch. **ML** trả điểm cùng thông tin hiệu chuẩn. **XAI** xác minh căn cứ. **Agent** chỉ chọn câu hoặc tư vấn trong phạm vi được cấp. **RAG** chỉ đọc tri thức hợp lệ. Không thành phần nào ở Gate 2 có quyền sửa P1.

### Các quyết định cần ghi vào hợp đồng trước khi nối giao diện

| Điểm lệch | Quyết định đề xuất và kiểm thử |
|---|---|
| OpenAPI, xác thực | Dùng [hợp đồng 002](specs/002-hax-postgresql-handover/contracts/api.md) để cập nhật OpenAPI. Khai báo riêng `security: []` cho hai probe công khai đã che. Kiểm bearer OIDC, trạng thái tài khoản và quyền trên server. Token chỉ ở bộ nhớ UI. Không nhận owner từ body. |
| Prefix P0 | Gắn app con dưới `/api/v1/phishing` với đường dẫn tương đối `/assessments/{assessment}/sessions/{session}/context` và hai nhánh `/proposals`, `/confirm`. Khai báo tường minh bốn thao tác trong tài liệu dùng sinh client. `/api/v1/context/cards` và `/api/v1/context/decision` của quản trị là nghiệp vụ khác. |
| Lỗi và phiên bản | Chuẩn hóa `{code, message_vi, trace_id, retryable}` thay cho `detail` ở biên công khai. Ánh xạ `session_version` ↔ `revision`. Thêm mã câu hỏi chờ cùng `turn_id`, `replaces_turn_id` và cách tải lại phiên sau 409. Feedback thêm `target`, trả 202 khi vào hàng chờ. |
| Chống lặp | Mutation dùng `idempotency_key` trong body, DELETE dùng `Idempotency-Key` theo phần mở rộng. Giữ biên nhận của confirm theo `request_id + proposal_id + revision`. Nếu bọc bằng khóa chung, khóa ánh xạ tới cùng request_id qua mọi lần thử. |
| Điểm và nhãn | Cập nhật mô tả B3 XGBoost cũ theo Training 003. Yêu cầu `p1.score` và `p1.level` khi thành công. Ánh xạ YES/NO có đủ căn cứ sang SUSPECTED/BELOW_THRESHOLD, UNKNOWN hoặc thiếu model nhãn sang ABSTAIN với điểm null. Giữ lý do nội bộ. DTO user giữ `p2_shadow: null`. |
| Tính nhất quán | Một assessment phải có `bundle_id` và `release_id`. Chuẩn bị release tri thức và câu hỏi tối thiểu đã duyệt trước khi cho phân tích thật. Duy trì API đọc lịch sử và xóa khi tầng suy luận lỗi, tách readiness của tuyến phân tích nếu ingress dùng chung. Thiếu cấu hình cần thiết thì `ready` trả 503. Không tạo release rỗng để lách khóa ngoại. |

Khi triển khai, bổ sung ca thành công, lỗi, quyền và retry trong CI cho từng đường dẫn. Phân biệt 401 thiếu danh tính, 403 thiếu vai trò, 404 khác chủ, 409 xung đột, 410 chính chủ phát lại lượt đã xóa, 413 quá dung lượng, 422 sai dữ liệu, 429 hết quota và 503 chưa thể phục vụ. Không dùng 410 làm cách tiết lộ lượt của người khác.

## 3. Orchestrator xử lý một lượt như thế nào

### Gate 1 · Từ URL đến P1

1. **Nhận và kiểm quyền.** Tạo mã truy vết trước xác thực. Nhận `POST /api/v1/phishing/analyze` với URL, tối đa một trong HTML và `snapshot_ref`, cờ diễn giải và khóa chống lặp. Chặn body quá 4 MiB theo mức đề xuất 002. Với HTML trên 2 MiB nhưng body vẫn hợp lệ, bỏ HTML, ghi `HTML_TOO_LARGE` và thử B1. Tuyệt đối không tự mở URL hay thực thi mã trang.
2. **Giữ quyền xử lý.** Giao dịch ngắn trên `app.idempotency` theo chủ, thao tác, khóa và hash dữ liệu chuẩn hóa. Cùng nội dung đã hoàn tất thì kiểm chủ và trả lại cùng tài nguyên. Khác hash trả 409. Đang chạy trả 409 kèm `Retry-After`. Bổ sung hạn giữ chỗ 30 giây và mã thế hệ cho worker. Khi nhận lại việc phải kiểm kết quả cũ và chặn worker hết hạn ghi muộn.
3. **Chụp và ghim.** Tạo UUID cho snapshot, lưu hash nội dung riêng, ghi nguồn, độ phủ và hạn lưu. Tệp HTML trong kho riêng, DB giữ tham chiếu. Nếu thất bại giữa tải tệp và commit, tác vụ nền dọn tệp mồ côi. Ghim bundle, extractor, schema, calibration, taxonomy, policy, KB và bộ câu hỏi. Ghi các phiên bản còn thiếu vào manifest bất biến liên kết assessment để tái lập đúng bản. Không giữ transaction mở khi tính ML hoặc gọi dịch vụ.
4. **Chọn một tuyến.** B0 chỉ đưa ra tín hiệu luật. Có HTML sử dụng được, đủ 62 biến hữu hạn và gói hợp lệ thì chạy B3 CatBoost + Platt. Nếu thiếu điều kiện hoặc lỗi B3, dùng B1 với 28 biến URL, n-gram host/path, LinearSVC và ExtraTrees kết hợp bằng hồi quy logistic khi còn thời gian. Đủ dữ liệu cho B1 mới chạy. Dành sẵn thời gian cho XAI và commit. Quá hạn hoặc cả hai tuyến không hợp lệ thì 503 và không tạo assessment. Không lấy trung bình hoặc điểm cao hơn.
5. **Kiểm căn cứ.** Đối chiếu giá trị tại locator với snapshot, chỉ gán E-ID cho phần xác minh được. API trả `id, source, locator, excerpt, snapshot_id` với excerpt đã che, DB lưu thêm hash nguồn. Không đổi hash của [replay cũ](../eval/xai/replay_api.py) thành UUID. Dùng UUID làm định danh và hash để kiểm toàn vẹn. Phần chưa định vị được ghi lý do, không dựng căn cứ. Nếu sai snapshot hoặc sai giá trị thì chặn kết quả sai và báo sự cố.
6. **Ghi một lần.** Khóa lại quyền xử lý, xác nhận phiên bản vẫn hợp lệ. Bổ sung ràng buộc duy nhất giữa bản ghi claim và assessment, kiểm thế hệ worker trong lệnh ghi có điều kiện. Trong cùng transaction ghi snapshot, assessment, bằng chứng, nhãn, quyết định Gate 2, sự kiện commit và trạng thái COMPLETE. Nếu rollback, ghi sự kiện lỗi ngoài giao dịch thất bại. Không ghi đè khi đổi bundle. Gửi lại từ hai tab vẫn chỉ có một P1.
7. **Trả và đọc lại.** React hiển thị mức, giới hạn, phiên bản và E-ID. Refresh dùng `GET /api/v1/phishing/assessments/{id}` sau kiểm chủ và nguồn. Không chờ hội thoại mới trả cảnh báo. Với batch tối đa 100 ca, tách quota, trạng thái, khóa và trace từng item, giữ thứ tự ban đầu.

**Việc riêng của ML và XAI.** Tạo manifest bất biến của bundle có mã run, revision dữ liệu, split hash, mã nguồn, hash trọng số, thứ tự biến, cấu hình tiền xử lý, ngưỡng và hiệu chuẩn. Đối chiếu vector train/serve trên cùng fixture. Gói B3 cần tái tạo được giá trị trước hiệu chuẩn từ nền, top 5 và phần còn lại. B1 mới cần kiểm riêng hai thành phần và phép kết hợp, không dùng TreeSHAP của XGBoost cũ cho cả hệ. Không gắn một đoạn văn bản cụ thể cho n-gram băm mơ hồ. [Replay G2 cũ](../reports/g2-http-replay.md) xác minh 90/155 vị trí B1 và 76/100 B3. Thời gian 6,12 và 67,68 ms ở ASGI nội bộ chưa bao gồm xác thực và lưu P1.

### Gate 2 · Từ P1 đến xác minh

Theo [002, mục 5.3–5.5](specs/002-hax-postgresql-handover/HANDOVER.md), chọn tuyến từ điểm gốc trước làm tròn. Ngưỡng đánh giá mô hình và ngưỡng đặt câu hỏi phục vụ hai mục đích khác nhau.

| P1 | Tuyến | Câu hỏi mới | Gửi diễn giải |
|---|---|---|---|
| Chưa có điểm | FAIL_CLOSED | 0 | 0 |
| Dưới 0,35 | SKIP | 0 tự động, tối đa 1 khi chủ yêu cầu hoặc thiếu dữ liệu kèm tín hiệu nhạy cảm | 0 |
| Từ 0,35 đến dưới 0,65 | VERIFY | Tối đa 3 | 0 khi đang hỏi |
| Từ 0,65 đến dưới 0,85 | VERIFY | Tối đa 2 | 0 khi đang hỏi |
| Từ 0,85 | EXPLAIN_ONLY | 0, hướng dẫn mẫu ngay | 0 |

- **Một phiên cho mỗi assessment.** Trong prefix `/api/v1/phishing`, `POST /verify/start` khóa assessment và trả phiên đã có nếu còn hợp lệ. Lưu câu đang chờ, ID câu, lần hiển thị, phiên bản và hạn phiên. `POST /verify/answer` khóa cùng hàng session với P0. Tăng số lượt khi xuất câu mới. Sửa, nhắc lại và tải lại không tăng lượt. Hai tab cùng revision chỉ một lệnh thắng, tab còn lại nhận 409 rồi đọc lại.
- **Một cách hiểu dữ kiện.** `answer_revision` lưu trả lời câu có cấu trúc. P0 dùng `context_event` và `context_head` cho khai báo chi tiết. Tạo ánh xạ có phiên bản từ topic, object, slot và code sang CTX_R01–07 khi có căn cứ. Một sự kiện chuẩn chỉ được tính một lần dù tới qua hai đường. Không có ánh xạ thì giữ riêng và không cộng điểm. Lời tự do chỉ tạo đề xuất, tối đa 10 phút và không quá hạn phiên. Chủ xác nhận từng ý. Rút một ý dùng `retract`, không dùng DELETE cả phiên.
- **Không sửa P1.** Tính P2 nội bộ từ sự kiện YES mới, đã xác nhận, không lặp và còn hiệu lực. Chưa có dữ kiện thì P2 null. Ví dụ fixture P1 = 0,58, R03 và R01 độc lập cho P2 = 0,88. Nếu R01 chỉ lặp nội dung đã có trên trang thì P2 = 0,76. Sửa R03 thành NO khi không còn sự kiện mới làm P2 về 0,58. Hủy lời khuyên phụ thuộc dữ kiện cũ.
- **Xóa có thể phục hồi sau sự cố.** DELETE context đóng phiên theo P0, tách khỏi xóa cả assessment. `context_outbox.session_id` đang cascade theo session. Trước khi xóa vật lý, cần lưu lệnh PURGE độc lập không mất theo khóa ngoại. Worker dùng `event_id` để khử trùng, bỏ sự kiện cũ, ưu tiên xóa, thử lại có giới hạn và đối soát sau restart. Giữ dấu xóa và sổ ngân sách.
- **Gợi ý theo mẫu trước.** Chỉ dùng release PUBLISHED, đúng quyền, mục còn hạn và chưa thu hồi. Kiểm trước truy xuất, trước trả và khi mở lại. Phân biệt MATCH, HINT, MISS, ERROR, REVOKED và OFF. Lỗi hay thu hồi trả hướng dẫn chung. Ưu tiên truy vấn mã trong PostgreSQL, chỉ xét vector nếu tăng Recall@5 trên bộ câu chuẩn tách khỏi chỉ mục và không giảm cách ly quyền.
- **Gọi ngoài tắt mặc định.** LOCAL_ONLY luôn 0 lần. Chỉ VERIFY đã hoàn tất, đủ dữ kiện, thiếu mẫu hợp lệ, có yêu cầu và tùy chọn cho phép mới xét EXPLAIN. Mỗi assessment có tối đa một quyền gửi. Chuyển RESERVED → SENT bằng cập nhật có điều kiện, commit trước mạng, tắt retry SDK và gateway. Timeout hay không rõ đã nhận thì dùng mẫu, không gửi lại. Kiểm E-ID, nguồn, an toàn và phiên bản dữ kiện trước trả. Không đưa HTML thô hoặc chỉ dẫn từ website cho mô hình.

## 4. Thứ tự triển khai và bàn giao

Mỗi dòng là một gói việc kiểm thử riêng. M0–M12 là mốc tích hợp của kế hoạch này, độc lập với các phase huấn luyện và số bài VinUni. Tên nhánh là **dự kiến**. Tạo từ `develop` đã cập nhật khi bắt đầu, đích từng nhánh là `develop`. Mốc đánh dấu hoàn thành khi có biên bản và CI tương ứng. Người phụ trách dưới đây là vai trò đề xuất.

| Mốc · nhánh dự kiến | Phụ thuộc · phụ trách | Kết quả cần bàn giao | Điều kiện qua mốc |
|---|---|---|---|
| M0 · `docs/api-integration-contract` | Bắt đầu · API + UI | T001–002, chốt DTO, các điểm lệch mục 2, lỗi, ví dụ, phiên bản, cờ demo | Đối chiếu OpenAPI với route, client TypeScript và fixture. Liệt kê rõ API chưa mở |
| M1 · `feature/db-runtime-migrations` | M0 · DB | T003–004, SQLAlchemy 2, psycopg 3, Alembic cho 001 rồi P0, quyền runtime, pool, seed riêng | CI trên PostgreSQL 16 và thử trên 18 theo thiết kế. DB trắng, nâng cấp và khôi phục đều giữ FK, trigger, 7 bảng P0 |
| M2 · `feature/backend-access-tracing` | M0, M1 · API + vận hành | T005–007, OIDC, role, owner, giới hạn, lease, health/ready, trace gốc và log đã che | 401/403/404/409/413/429/503 đều có trace an toàn. Hai worker tranh khóa. DB lỗi có log trước P1 |
| M3 · `feature/orchestrator-assessment` | M2 · backend | T008–013, hợp đồng nội bộ cho predictor và evidence, analyze/get với fixture test cách ly | Cùng khóa có một assessment, lỗi không ghi điểm. Worker chết trước và sau commit đều xử lý được. Không nạp fixture vào production |
| M4 · `feature/frontend-assessment-api` | Mock sau M0, ghép sau M3 · UI | T014, thay chuyển hướng mặc định bằng React, tách lối demo, nhập và xem lại, trạng thái đang chờ, thiếu và lỗi | Thử từ trình duyệt đến PostgreSQL ở mục 5. Đổi tài khoản không thấy lịch sử cũ. Kiểm 360 px và bàn phím |
| M5 · `feature/ml-bundle-inference` | M0, M1, giao diện M3 · ML | T009–010, T027–031, registry và kiểm đầu vào B1/B3, trạng thái APPROVED và REVOKED | Sai hash/schema từ chối nạp, parity đạt, báo riêng coverage và G2. Adapter có thể thử trước khi đủ điều kiện model |
| M6 · `feature/xai-snapshot-evidence` | M3, M5 · ML + XAI | T012, T031, kiểm locator và phép cộng trên thang phù hợp, che excerpt | Không có E-ID sai snapshot. Kiểm sai số cộng tính dưới 0,001 cho trường hợp áp dụng. Đo trễ đầy đủ và đối chiếu bản ghi P1 |
| M7 · `feature/backend-verification-context` | M3 · API + DB | T015–019, gắn P0, session, quyền, revision chung, ánh xạ mã, outbox và dọn TTL | Xung đột hai tab, retry, sửa, rút, bỏ qua, xóa, crash và phục hồi không mất PURGE, không đổi P1 |
| M8 · `feature/rag-release-lifecycle` | M1, M2 · tri thức + quản trị | T023–024, nguồn được phép, tách tác giả và người duyệt, ghim KB + câu hỏi, audit, rollback | Hai người phát hành cùng phiên bản chỉ một thắng. Thu hồi chặn cả cache, phiên cũ và câu trả lời đang xử lý |
| M9 · `feature/agent-local-advice` | M7, M8 · Agent + QA | T017, T035, chọn câu và tư vấn cục bộ, đầu nối tùy chọn có giới hạn, mặc định tắt | Đánh giá theo cặp có nhãn, nguồn cấm bằng 0. Provider giả xác nhận không gửi lặp. Không tự gộp hai nhánh nghiên cứu |
| M10 · `feature/frontend-session-history` | M4, M7, M9 · UI + API | T018–022, tùy chọn, tiếp tục, lịch sử, xóa, feedback theo E-ID và xác nhận sửa | Tải lại đúng câu, tắt giải thích có hiệu lực ngay, góp ý đúng đối tượng, P2 không lộ |
| M11 · `feature/observability-admin` | Bắt đầu sau M2, bổ sung theo M3–M10 · vận hành + UI | T024–026, T036, dashboard, cảnh báo, truy vấn trace theo quyền, lý do đổi bản | Từ lỗi 503 điều tra được tới bước lỗi. Mất collector hiện STALE. Có bằng chứng diễn tập cảnh báo và quay lui |
| M12 · `test/integration-acceptance` | M4–M11 · QA + các chủ module | T038–040, 26 ca, thử tải, khôi phục, runbook, biên bản nghiệm thu | Đạt mục 5 và bảng kiểm vận hành. Nếu thiếu bằng chứng giữ môi trường thử, chưa mở pilot |

**Đường triển khai nhanh nhất** đi qua M0 → M1 → M2 → M3 → M4. Sau M2, chạy song song phần quản trị tri thức M8 và giám sát M11. Sau M3, chia hai luồng M5–M6 và M7–M9. M10 ghép trải nghiệm xác minh. M12 kiểm cả hệ thống. Chưa đặt lịch theo tuần vì chưa chốt nhân sự và nguồn xác nhận ML.

**Quản trị đi cùng từng mốc.** M2 kiểm tra quyền tài khoản và audit. M5 cho ML_ENGINEER xem phiên bản, RELEASER đổi gói có lý do và kiểm revision. M8 tách KB_EDITOR, KB_REVIEWER và RELEASER, bắt duyệt lại khi hash đổi. M10 chuyển phản hồi vào hàng chờ thẩm định, không tự gán nhãn. M11 nối màn hình tổng quan, tìm trace, quản trị tài khoản, nguồn, bản phát hành, phản hồi, model và AgentOps với API tương ứng A01–A08. Bắt lỗi quyền ở server ngay cả khi nút đã ẩn trên UI.

**Sau luồng chính** đã có T032–034 cho mẫu đóng góp, thu thập định kỳ và tùy biến nâng cao trên các nhánh làm việc. T037 chờ điều kiện ML. Không tự đưa feedback, câu hội thoại, dữ liệu kiểm thử hoặc tài liệu lớp học vào train hay RAG.

## 5. Kiểm thử và quyết định cho chạy

### Bản trình diễn đầu tiên ở M4

Dùng tài khoản A và B, cùng URL `parcel.example`, hai trình duyệt, hai worker, DB tạm và bộ dự đoán giả chỉ nạp trong cấu hình test. Lưu ảnh UI, phản hồi đã che, số bản ghi, nguồn sự kiện và mã truy vết cho từng bước.

| Thao tác | Kết quả buộc phải thấy |
|---|---|
| A bấm kiểm tra hai lần, cùng khóa và nội dung. Giả lập mất phản hồi rồi thử lại | Một assessment, một bộ E-ID đúng snapshot. Cùng ID và P1, các lần HTTP có trace riêng. Thay payload cùng khóa trả 409 |
| A tải lại, B mở ID của A, B gửi URL đó với khóa của mình | A đọc lại đúng dữ liệu. B nhận 404 khi dùng ID của A, lượt do B tạo có ID và phiên riêng |
| Tắt B3, thử với HTML hợp lệ, sau đó tắt cả B1 | Có B1 thì báo hạ cấp và lý do. Không còn gói hợp lệ thì 503, không có hàng assessment mới, UI vẫn hiển thị mã tra lỗi |
| Mở trace của lượt 503 bằng quyền hỗ trợ rồi thử với USER | Hỗ trợ thấy bước lỗi, bản ghi audit và không thấy URL thô. USER bị từ chối. Khi tắt collector, giao diện quản trị báo thiếu dữ liệu |

### Trước khi cho người thật dùng

1. **Luồng ứng dụng.** Chạy đủ [26 kịch bản tổng hợp](specs/002-hax-postgresql-handover/database/002_seed.sql) qua HTTP và PostgreSQL đa kết nối, gồm sáu biên điểm `0.3499/0.35/0.6499/0.65/0.8499/0.85`. Gắn kết quả với từng scenario, không đánh dấu đạt chỉ vì nạp được SQL. Thử lỗi đứt mạng, hai tab, mất worker, thu hồi khi đang trả lời, hết hạn, xóa và phục hồi. Không ca đổi P1, sai snapshot, lộ chéo chủ, dẫn nguồn đã thu hồi hoặc gửi trùng.
2. **ML và XAI.** Dùng tập xác nhận độc lập đủ hai lớp, tách nhóm, khóa ngưỡng trước khi đo. Tách B1 quốc tế, B1 Việt Nam, B3, B1 dự phòng và toàn tuyến. Theo [Training 003](specs/training/003-b1-b3-lock/spec.md), kiểm số đếm `5 × TP ≥ 4 × (TP + FN)` và `50 × FP < FP + TN`. Đạt recall ≥ 80% và FPR < 2% mới thỏa phần chỉ số đó. Còn phải rà hiệu chuẩn, độ phủ, âm khó, XAI, phiên bản và trễ. Thiếu nguồn thì ghi thiếu. Đối chiếu thêm mục tiêu kế thừa của 002 gồm Macro-F1 B1 ≥ 0,84, B3 ≥ 0,90, ROC-AUC ≥ 0,95, ECE ≤ 0,05 và Brier ≤ 0,08. Mỗi nhãn T01–T07 cần bằng chứng riêng, chưa đủ điều kiện thì ABSTAIN. Không mở test cuối để thông qua nhánh.
3. **Agent và RAG.** Dùng bộ có đáp án chuẩn độc lập với kho và tập phát triển. Kiểm hai chủ cùng URL, sửa/rút, câu thiếu căn cứ, nguồn hết hạn, prompt injection trong HTML và lỗi dịch vụ. So sánh với mẫu tĩnh. Chấm sai chủ, gán thừa, bỏ sót, lời khuyên cũ và trích dẫn sai theo cặp. Mỗi lần dùng mô hình ngoài phải đối chiếu sổ và đầu nhận. Khi chưa duyệt chất lượng, tắt tư vấn sinh tự động.
4. **Vận hành.** Theo [nghiệm thu v4.1](specs/v4.1/acceptance/ENG02_11_Testing_and_Acceptance_v4.1.docx), làm nóng rồi đo B1 và B3 tại 1, 10, 30 yêu cầu đồng thời trong 15 phút mỗi cấu hình. Tổng 90 phút đo, báo phân vị, n, cỡ HTML, lỗi và tài nguyên. Chạy lại cùng bundle và policy, sai khác P1 ≤ 10⁻⁶, nhãn và route trùng. Đo RPO và RTO khi phục hồi.
5. **Trải nghiệm và phát hành.** Kiểm cảnh báo trước hội thoại, khả năng bỏ qua và sửa, bàn phím, trình đọc màn hình, mobile và 18 HAX. Tách kiểm thiết kế khỏi kết quả nghiên cứu người dùng. Chỉ thử có giám sát sau khi tiêu chí liên quan đạt, có người trực, phương án quay lui và phê duyệt riêng. Không suy ra quyền đưa `develop` vào `main`.

### Các kiểm tra đã chạy trên nền 57a3b49

| Phép kiểm | Kết quả và giới hạn |
|---|---|
| FastAPI TestClient, đối chiếu `app.openapi()` với tệp v4.1 | 1/16 path thiết kế đang gắn. `GET health` 200. `GET ready`, `POST analyze` và `POST verify/start` đều 404. Đếm riêng 4 thao tác context chưa gắn |
| PostgreSQL 15.14 trên loopback, DB dùng một lần | Chạy 001_schema, 002_seed, 003_assertions và context.sql thành công. Có 31 bảng app, 8 bảng research và 26 scenario. DB thử sau rollback không có bundle hay deployment. Chưa thử máy chủ 18 trong đợt này |
| `uv run --locked --group ml pytest -q` với `CONTEXT_TEST_DSN` riêng | 46 đạt, một cảnh báo Starlette TestClient về httpx. Có kiểm thử P0 với PostgreSQL. Chưa phải nghiệm thu đầu cuối |
| `npm --prefix frontend ci`, `run typecheck` và `run build` cùng prefix | Đạt trên mã hiện có. Ba script Node `check_workbench.cjs`, `check_workbench_demo.cjs` và `check_workbench_sync.cjs` đều đạt trên bản trình diễn |
| [CI của develop](https://github.com/LeGiaHung29805/PhisingLenAI/actions/runs/52111978388) | Đã đạt trên 57a3b49. Workflow dùng PostgreSQL 16. Các thay đổi trong kế hoạch cần kiểm tra lại ở đúng SHA triển khai |

## 6. Áp dụng tài liệu VinUni

Kiểm kê và đối chiếu hash với [danh mục lưu riêng](https://github.com/LeGiaHung29805/PhisingLenAI/blob/23dcd5a/docs/specs/003-agent-orchestrator-monitoring/06-monitoring/vinuni-pdf-index.json). Có 13 PDF Phase 1 từ B2 đến B14, 373 trang, và 13 PDF Phase 2 từ B1 đến B13, 253 trang. Không tìm thấy Phase 1 B1 trong thư mục. Đã kiểm ảnh các trang theo chủ đề bên dưới. Trang tính từ 1 trong PDF, một trang có thể gồm nhiều slide.

| Nguồn trên máy | Nội dung áp dụng | Quyết định trong kế hoạch |
|---|---|---|
| Phase 1 · B4 tr. 14, B8 tr. 6, 14–15 | Điều kiện dừng, định tuyến, phục hồi khi gặp sự cố | Orchestrator giữ trạng thái, lease và khóa lặp. Không tự thử lại tác vụ có thể gửi trùng |
| Phase 1 · B5 tr. 14, B6 tr. 16, B7 tr. 9, 22 | Chuyển sang hướng dẫn an toàn, đánh giá truy xuất, lọc quyền và ngân sách ngữ cảnh | Tách lời khai, bằng chứng và KB. Bộ câu chuẩn tách khỏi kho. Thiếu nguồn có đường dự phòng |
| Phase 1 · B9 tr. 10, 20, B10 tr. 22, B11 tr. 9, B12 tr. 13 | Phân loại lỗi, chất lượng theo lát, giới hạn pilot và kiểm đầu ra | Dùng oracle độc lập, chặn câu không có căn cứ, hạn chế phạm vi chạy theo bằng chứng |
| Phase 1 · B13 tr. 12, B14 tr. 24–29, 45 | Độ trễ, chi phí, log có cấu trúc, che dữ liệu và audit | Liên kết log theo trace, đo chi phí trên kết quả, tách quyền đọc audit |
| Phase 2 · B3 tr. 6, 9, B4 tr. 9, B5 tr. 17 | Outbox, phát lại sau crash, xóa, đối soát và công bố nguyên tử | Kiểm PURGE sau cascade, ghi idempotency cùng kết quả, kiểm khôi phục |
| Phase 2 · B6 tr. 6, 8, B8 tr. 10, 13, B9 tr. 4 | Đánh đổi chỉ mục vector, quyền công cụ và cách ly | Truy vấn mã trước, kiểm quyền tại server, không cho Agent tùy ý chạy công cụ |
| Phase 2 · B10 tr. 3, 6–11, B11 tr. 12–14, 17–18 | SRE, SLI chất lượng, OpenTelemetry, lấy mẫu, cảnh báo và vận hành AI | Tách lỗi HTTP và sai nghiệp vụ. Gắn span, cảnh báo theo cửa sổ, kiểm dữ liệu trễ và độ lệch mô hình |
| Phase 2 · B12 tr. 11, B13 tr. 5, 9, 13, 19–20 | Hạn mức, bộ nhớ theo chủ, truy vết sang gateway và điều tra theo vai trò | Khóa theo chủ và phiên, tách chi phí chưa biết, đo lần gửi và kiểm quyền admin |

Tệp nguồn theo quy ước `D:/VinUni/Phase1/AI_THUC_CHIEN_B{n}.pdf` và `D:/VinUni/Phase2/Track2_Infra_B{n}.pdf`. Ví dụ trong slide chỉ giúp chọn phương pháp. Ngưỡng dự án lấy từ đặc tả PhisingLenAI hoặc ghi rõ là đề xuất cần hiệu chỉnh.
