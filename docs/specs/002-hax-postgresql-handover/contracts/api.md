# Hợp đồng HTTP cho giao diện và backend

[OpenAPI v4.1.1](../../v4.1/ENG02_OpenAPI_v4.1.json) là nguồn sinh kiểu cho giao diện. Mốc M0 của [kế hoạch tích hợp](../../../KE_HOACH_TICH_HOP.md) mô tả **47 thao tác trên 41 đường dẫn**. Tại M0, [ứng dụng chính](../../../../src/phisinglenai/api/main.py) chỉ phục vụ `GET /api/v1/phishing/health`. Các bảng dưới mô tả cả thao tác dự kiến. M2 bổ sung `GET /api/v1/phishing/ready`. M3 mở ba [thao tác assessment](../../../../src/phisinglenai/api/routes/assessments.py) yêu cầu USER. M5 [đã kiểm chứng nạp mô hình thật](../../../../src/phisinglenai/inference/README.md) trên môi trường replay. M4 nối [React](../../../../frontend/src/features/assessment/README.md) và mở đọc một trace theo quyền. M7 mở [phiên xác minh, P0 và tùy chọn](../../../../src/phisinglenai/verification/README.md). M8 mở [chín thao tác về nguồn và tri thức](../../../../src/phisinglenai/api/routes/admin.py) và bổ sung quay lui tri thức. M9 trả [hướng dẫn theo ngữ cảnh](../../../../src/phisinglenai/agents/README.md) qua chính các thao tác xác minh và đọc lại lượt. M10 mở [lịch sử và xóa](../../../../src/phisinglenai/api/routes/assessments.py) cùng [góp ý](../../../../src/phisinglenai/api/routes/feedback.py).

## Quy ước

- Dùng tiền tố `/api/v1/phishing` cho người dùng và `/api/v1/admin` cho quản trị. Chỉ hai probe `health` và `ready` công khai. Các đường khác yêu cầu bearer hợp lệ và vai trò trong `x-roles`. Server kiểm quyền theo hành động, trạng thái tài khoản và chủ tài nguyên. Không lấy chủ tài nguyên từ body.
- Thời gian UTC ISO 8601. UUID truyền dưới dạng chuỗi. Cursor phân trang theo cặp thời điểm tạo và ID, mặc định 20, tối đa 100 mục. Mọi phản hồi khi gắn middleware M2 mang `X-Trace-Id` mới, cùng mã với trường `trace_id` trong lỗi. `Assessment.trace_id` là mã gốc của lần tạo. Mỗi item batch có khóa và mã riêng, kết quả giữ thứ tự input.
- Mỗi lệnh thay đổi có `idempotency_key` trong body, riêng DELETE dùng header `Idempotency-Key`, batch dùng khóa từng item và confirm P0 dùng bộ ba cố định bên dưới. Retry giữ nguyên khóa và nội dung. Cùng chủ, thao tác và khóa nhưng khác nội dung trả 409. Nếu phiên đã đổi, đọc lại bằng GET assessment rồi yêu cầu người dùng kiểm tra trước khi gửi lệnh mới.
- Chỉ tạo assessment sau khi ghim bundle đã duyệt, KB và bộ câu hỏi hợp lệ. B3 dùng CatBoost + Platt, B1 dùng LinearSVC và ExtraTrees kết hợp bằng hồi quy logistic theo [Training 003](../../training/003-b1-b3-lock/spec.md). Thiếu mô hình dùng được trả 503, không tạo P1. Nhãn YES/NO có đủ căn cứ ánh xạ sang SUSPECTED/BELOW_THRESHOLD. UNKNOWN hoặc thiếu mô hình nhãn trả ABSTAIN với điểm null. Luôn giữ `p2_shadow` bằng null trên phản hồi người dùng.
- Từ v4.1.0, client cần cập nhật phần phiên, mã lỗi, phân quyền, phiên bản schema, phản hồi 202 và các trường bắt buộc. Bản thiết kế M0 dùng để phối hợp trước khi mở API. Thay đổi này chưa phát hành endpoint nghiệp vụ.

## Giải thích dự đoán M6

[Assessment](../../v4.1/ENG02_OpenAPI_v4.1.json) dùng cùng cách biểu diễn cho tạo mới, từng kết quả trong lô và đọc lại. M6 chỉ bổ sung trường, giữ nguyên các đường dẫn.

- `xai` và `attribution` đi cùng nhau. Thông tin nền, thang đo, lớp, phiên bản, mã bản chụp và tổng phần còn lại nằm trong `xai`. Mỗi phần tử xếp hạng có `feature`, `contribution` và một trong hai trường có giá trị là `evidence_id` hoặc `reason`. Tối đa năm dòng.
- `rule_evidence` ánh xạ mã luật trong `rule_hits` tới E-ID của lượt này. Có thể dùng lại E-ID đã cấp cho đóng góp. Các mã không có căn cứ không được hiện như quan sát. `snapshot_expired` báo HTML gốc đã hết hạn. Trích đoạn số đã che vẫn có thể đọc theo quyền.
- Khi có `xai_unavailable` thì không có biểu đồ. Phép cộng sai vẫn trả các quan sát hợp lệ. [Quy ước M6](../../../../src/phisinglenai/evidence/README.md) áp dụng cả khi `include_explanation=false`. Không gọi LLM. Lượt M3–M5 không có bản ghi XAI giữ nguyên cấu trúc đã trả.

## Người dùng

| Thao tác | Dữ liệu chính | Kết quả và điều kiện |
|---|---|---|
| POST `/analyze` | URL, tùy chọn HTML hoặc snapshot_ref, include_explanation | 200 với phạm vi, P1, nhãn, bằng chứng, phiên bản và tuyến xác minh |
| POST `/analyze/batch` | 1–100 mục trong items | Kết quả hoặc lỗi riêng cho từng mục, tính hạn ngạch từng mục |
| POST `/verify/start` | assessment_id, resume_session_id nếu tiếp tục | Trả phiên với hạn mức và câu đang chờ |
| POST `/verify/answer` | session_id, session_version, question_id và một trong answer hoặc skip | Trả phiên mới. Dùng replaces_turn_id để sửa câu đã trả lời |
| GET `/assessments/{id}` | ID lượt đánh giá | Kết quả và phiên của chủ lượt. Lọc lại nguồn thu hồi khi đọc |
| DELETE `/verify/sessions/{id}` | ID phiên | 204, xóa ngữ cảnh và giữ ngân sách |
| POST `/feedback` | assessment_id, kind, target | 202, đối tượng phải thuộc lượt đang góp ý |
| GET `/health` | Công khai | 200 với `{"status":"ok"}` tại M0 |
| GET `/ready` | Công khai | M2 trả 200 khi sẵn sàng hoặc 503 khi thiếu điều kiện |
| GET `/assessments` | cursor, limit | Trang lịch sử của chủ yêu cầu kèm next_cursor |
| DELETE `/assessments/{id}` | ID lượt | 204 khi xóa thành công, 410 nếu chính chủ phát lại |
| DELETE `/assessments` | Xác nhận bằng `confirm=all` | 202 với deletion_job_id. Không nhận owner từ query |
| GET `/deletions/{id}` | ID tác vụ | Trạng thái và số mục còn lại, giới hạn phạm vi theo cutoff_at |
| GET `/preferences` | Theo tài khoản | Quyền mời xác minh, diễn giải, ghi nhớ cách trình bày, đóng góp và chế độ ngắn gọn |
| PATCH `/preferences` | Ít nhất một tùy chọn cùng expected_revision | 200 với phiên bản mới hoặc 409 khi xung đột |
| GET `/releases/current` | Theo tài khoản | Thông báo và phiên bản đang công bố, không trả nguồn riêng tư |

`invite_verify` được ghim lúc tạo lượt. Nếu vắng thì mặc định bật. `answers[].prompt` dùng nội dung của câu hỏi đã ghim để chủ lượt kiểm lại trước khi sửa. Khi đã dọn phiên, `verification_closed=true` và không trả `session`. Không mở lại phiên đã xóa.

Mỗi DELETE cần đúng một header `Idempotency-Key`. Xóa cả lịch sử dùng duy nhất `?confirm=all`. Phát lại cùng khóa trong 24 giờ trả cùng ID tác vụ. Chỉ xử lý các ID đã nhìn thấy tại mốc xác nhận. GET tiến độ kiểm chủ. Khi đã xóa một lượt, mọi lần đọc lại của chủ nhận 410, chủ khác nhận 404. [Vòng đời tệp riêng và sao lưu](../../../../src/phisinglenai/persistence/README.md).

Khi phiên kết thúc, M9 trả `advice`, `advice_mode` (GENERAL, TEMPLATE hoặc EXPLAIN), `lookup` và mảng `citations`. Tham chiếu có dạng `E01`, `ITEM:<release>:<id>` hoặc `CARD:<release>:<id>`. Mẫu chung có `fallback_reason` và danh sách trích dẫn trống. MATCH dùng đúng hướng dẫn đã duyệt. HINT không cấp nội dung. MISS, ERROR, OFF và REVOKED phân biệt thiếu mẫu, lỗi, tắt và mất hiệu lực nguồn. `include_explanation` mặc định false, độc lập với XAI. Không thể yêu cầu gửi lại qua GET hoặc resume.

Câu đang chờ gồm `pending_question_id`, `next_question` và `turn_id`. Khi kết thúc, hai trường đầu bằng null. Feedback định vị đúng đánh giá (`ASSESSMENT`), lời khuyên (`ADVICE`), mã căn cứ như `E01` hoặc mã câu hỏi như `QUESTION:Q1`. Phản hồi 202 chỉ xác nhận đã vào hàng chờ.

## Ngữ cảnh P0

Tiền tố đầy đủ là `/api/v1/phishing/assessments/{assessment}/sessions/{session}/context`. Chỉ nhận mã ánh xạ có hiệu lực theo phiên. Mọi thao tác ở đây chạy cục bộ và không gọi LLM. Cùng một bộ đếm phiên được gọi là `revision` trên P0 và `session_version` trên verify.

| Thao tác | Đầu vào và hành vi | Kết quả |
|---|---|---|
| GET tại gốc | Xác thực chủ, phiên, hạn và nguồn | 200 với revision, release và danh sách mã |
| POST `/proposals` | Gửi topic, object_key, code, revision và `idempotency_key`. Dùng `retract` để rút một ý. API M7 kiểm tra khóa lặp trong giao dịch P0 | 201 với proposal_id và mã bị thay. Hết hạn sau tối đa 10 phút hoặc khi phiên hết hạn |
| POST `/confirm` | Giữ cùng request_id, proposal_id và revision khi thử lại. Không sinh request_id mới cho một lần xác nhận đã gửi | 200 với revision và replayed. Chỉ đọc dữ kiện hiện hành qua GET |
| DELETE tại gốc | Header khóa lặp, body revision. Đóng phiên và tạo yêu cầu PURGE. Giữ P1 và sổ ngân sách | 200 với biên nhận |

M7 dùng Error chuẩn và trace của middleware M2 trên app chính. App con P0 vẫn dùng `detail` cho thử nghiệm riêng. `Session.why` cho biết lý do hỏi và `Session.answers` liệt kê câu trả lời có cấu trúc còn hiệu lực với `turn_id` để sửa. Khi `route=SKIP`, chỉ yêu cầu thêm một câu bằng `deep_check=true`.

## Quản trị

M4 mở `GET /api/v1/admin/monitoring/traces/{id}` cho SUPPORT hoặc AUDITOR. `Trace.trace_id` là mã cần tra. `X-Trace-Id` là mã thao tác đọc, được ghi vào audit. `X-Audit-Result` ghi kết quả TRACE_READ đã commit, gồm OK hoặc MISSING. Chỉ trả các bước của cùng một lần xử lý, thời gian `duration_ms` tính từ khi nhận yêu cầu. Khi chưa có dữ liệu hoặc thiếu mốc, `stages` rỗng và UI báo thiếu dữ liệu. Khi lỗi kiểm tra hoặc ghi nhật ký, trả 503. Xem [route và cách tra](../../../../src/phisinglenai/api/README.md).

M5 mở [xem, đổi và quay lui gói model](../../../../src/phisinglenai/api/README.md) với hash và revision. M8 dùng [quy trình soạn và phát hành](../../../../src/phisinglenai/knowledge/README.md). Với `GET /knowledge/releases`, truyền `candidate_id` thay cho `cursor` để đọc đúng `diff` đã nộp. Chỉ KB_EDITOR, KB_REVIEWER và RELEASER có quyền yêu cầu `candidate_id`. Vai AUDITOR chỉ xem lịch sử phiên bản. Tính SHA-256 trên byte UTF-8 trước khi gửi `POST /knowledge/review`. Dùng `current_version` từ danh sách khi phát hành, thu hồi hoặc quay lui với `scope=KNOWLEDGE`. `epoch` tăng khi đổi bản hoặc thu hồi. Phiên bản hoặc hash cũ trả 409. Sai vai trò trả 403. Hai đường dẫn `/api/v1/context/cards` và `/api/v1/context/decision` dùng cho thẻ tri thức tổng hợp. Người duyệt có quyền duyệt hoặc từ chối. Chỉ RELEASER được phát hành hoặc thu hồi.

| Thao tác dưới `/api/v1/admin` | Dữ liệu và quyền |
|---|---|
| GET `/monitoring/summary` và `/monitoring/traces` | SUPPORT hoặc AUDITOR. Lọc tối đa bảy ngày, môi trường, tuyến, phiên bản và trạng thái. Bản tổng hợp có as_of và stale |
| GET `/users`, PATCH `/users/{id}/state`, PUT `/users/{id}/roles` | RELEASER. Tra mã đã che. Mọi thay đổi kiểm expected_revision và ghi audit |
| GET/POST `/sources`, PATCH `/sources/{id}` | KB_EDITOR đăng ký nguồn có quyền dùng, hash và hạn. RELEASER đổi trạng thái sau kiểm phiên bản |
| POST `/knowledge/drafts`, GET `/knowledge/releases` | KB_EDITOR soạn nháp từ nguồn đã duyệt. Tách tác giả và người duyệt |
| POST `/knowledge/review` | KB_REVIEWER duyệt hoặc từ chối đúng bản có hash được kiểm tra, kèm lý do |
| POST `/knowledge/publish`, POST `/rollback` | RELEASER đổi đồng thời bộ tri thức và câu hỏi. Quay lui chỉ đến bản đã phát hành, còn hiệu lực |
| POST `/knowledge/revoke` | RELEASER thu hồi bản, mục hoặc thẻ, tăng epoch và vô hiệu cache |
| GET `/feedback`, POST `/feedback/{id}/review` | SUPPORT hoặc KB_REVIEWER. Lọc theo loại, đối tượng, trạng thái, thời gian. Quyết định có lý do và không tự gán nhãn |
| GET `/models` và `/ml/runs` | ML_ENGINEER hoặc AUDITOR. Trả phiên bản, schema, số liệu và thẻ dữ liệu, không trả thông tin truy cập kho |
| GET `/agentops` và `/llmops` | SUPPORT hoặc AUDITOR. Tách số giữ chỗ, số gửi, timeout, mức bao phủ và thời điểm cập nhật. Token hoặc chi phí chưa biết trả null |
| GET/POST `/collection/jobs`, POST `/collection/jobs/{id}/stop` | RELEASER lập lịch từ nguồn được phép, theo dõi trùng lặp và dừng tác vụ có lý do. Không tự xuất bản |

Các lệnh đổi quyền, trạng thái tài khoản, trạng thái nguồn và dừng tác vụ dùng mã lý do đã duyệt trong `reason`. Audit chỉ lưu mã, phiên bản trước và sau, chủ thể và thao tác. Không đưa nội dung tự do vào log.

## Kiểm tra hợp đồng

[Ví dụ JSON](examples.json) chỉ chứa dữ liệu giả. [Kiểm thử Python](../../../../tests/api/test_integration_contract.py) kiểm cấu trúc OpenAPI, ví dụ, quyền khai báo, biên lỗi và đối chiếu đường dẫn với ứng dụng FastAPI. Khi mở thêm đường dẫn, thêm kiểm thử hành vi cho đường đó và cập nhật danh sách được phép. Bộ kiểm tra này chưa chứng minh backend thực thi đầy đủ các thao tác dự kiến.

[Client TypeScript](../../../../frontend/src/services/api.ts) dùng token do giao diện lấy từ bộ nhớ theo từng yêu cầu. Hai probe không gửi bearer. Client chặn khác origin và không tự thử lại. [Kiểu sinh từ OpenAPI](../../../../frontend/src/services/api.generated.d.ts) không sửa tay. Chạy từ gốc dự án với Node theo package và Python theo lockfile.

```powershell
uv run --locked pytest -q tests/api/test_health.py tests/api/test_integration_contract.py
npm --prefix frontend ci
npm --prefix frontend run api:generate
npm --prefix frontend run test:api
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

Chỉ chạy `api:generate` khi chủ động cập nhật hợp đồng, rồi commit kiểu mới cùng OpenAPI. Các lệnh typecheck và build tự chạy `api:check`, báo lỗi nếu bản đã commit lệch khỏi nguồn. Kiểu TypeScript hỗ trợ kiểm tra lúc biên dịch. Backend vẫn phải kiểm tra các ràng buộc khi nhận dữ liệu.

Mã lỗi gồm 401 khi thiếu xác thực, 403 khi sai quyền, 404 khi sai chủ hoặc không có đối tượng, 409 khi xung đột, 410 khi chủ phát lại lượt đã xóa, 413 khi quá dung lượng, 422 khi dữ liệu không hợp lệ, 429 khi hết hạn ngạch và 503 khi chưa thể phục vụ. Mỗi lỗi có code, message_vi, trace_id và retryable. Không trả lại nội dung đầu vào. Khi nguồn bị thu hồi, dùng hướng dẫn chung có lý do và giữ P1.

`remember_presentation` chỉ cho phép học cách trình bày từ góp ý. `contribute_context` chỉ cho phép tổng hợp thẻ. Hai quyền độc lập và mặc định tắt. Người dùng vẫn được chủ động đổi chế độ ngắn gọn khi không bật ghi nhớ.

## Phần vận hành đã nối ở M11

[Đặc tả OpenAPI](../../v4.1/ENG02_OpenAPI_v4.1.json) có 60 thao tác trên 53 đường dẫn. FastAPI phục vụ cả 60, gồm 38 dưới `/api/v1/admin` và hai thao tác hạn chế quyền dưới `/api/v1/context`. [Đối chiếu T032 và T033](../../../../reports/cards-collection.md). [Ma trận quyền](../../../../frontend/src/features/admin/README.md) · [Đối chiếu với runtime](../../../../tests/api/test_integration_contract.py).

- M4 được siết quyền. Ngoài Bearer, mọi lần tìm, mở hoặc so trace gửi hai header `X-Access-Purpose` và `X-Ticket-Ref`. Chỉ dùng phiếu còn hiệu lực đã gắn với tài khoản, revision, vai và môi trường. Tránh đưa phiếu vào URL. `X-Trace-Id` là lần đọc, không phải mã của đối tượng. `stages` của trace thiếu mốc vẫn rỗng. `attempt` và `events` cho biết phần nào còn quan sát được.
- M11 dùng `/api/v1/admin`. Xem `GET /access`, `/monitoring/summary`, `/monitoring/traces`, `/monitoring/compare`, `/agentops`, `/llmops`, `/knowledge/gaps`, `/monitoring/incidents`, `/monitoring/controls` và `/audit-events`. Dùng hai đầu `from`, `to` có múi giờ, khoảng nửa mở tối đa 7 ngày. Audit mặc định 24 giờ. Bộ lọc ngoài hợp đồng hoặc lặp khóa trả 422.
- `OpsSummary.context` tách số đề xuất phát ra, đã nhận, còn chờ, quá hạn, mất hiệu lực sớm và thiếu kết quả. Đề xuất theo thời điểm tạo, trạng thái tại `as_of`. Lệnh ghi, lỗi máy chủ, 4xx và tỷ lệ sửa hoặc rút theo thời điểm nhận lệnh. Tỷ lệ có mẫu số bằng 0 là `null`. Xem [cách tính](../../../../src/phisinglenai/observability/README.md#đọc-vòng-đời-ngữ-cảnh).
- `template_rate` và `general_rate` tính trên số tư vấn mới. Xác nhận P0 trả biên nhận. Nếu tư vấn chỉ có ở lần mở lại, chỉ một phản hồi thành công được đối soát với phiên và revision đó. `rereads` đếm riêng các phản hồi đọc lại. `fallback_without_dispatch` và `fallback_after_dispatch` phân tách theo dấu cam kết gửi trong cùng lần thử. Cả hai đều không chứng minh đã thanh toán.
- Màn hình quản trị dùng các nhóm `/users`, `/sources`, `/knowledge`, `/feedback`, `/models` và `/rollback`. Gán thêm RELEASER cần đề xuất ở `POST /users/{id}/proposals` và một người phát hành khác duyệt đúng revision và tập quyền trước khi đề xuất hết hạn.
- `GET /ml/runs` và `GET /monitoring/quality` phục vụ ML_ENGINEER và AUDITOR. Khoảng xem chất lượng và khoảng xuất dùng ngày UTC đã kết thúc, hai biên đều ở 00:00 UTC, tối đa 7 ngày. AUDITOR có phiếu AUDIT mới được tạo bản tổng hợp bằng `POST /monitoring/exports`. Trả 202 khi đã tạo xong. `GET /monitoring/exports/{id}` kiểm biên nhận. `GET /monitoring/exports/{id}/download` trả đúng byte JSON có SHA-256 đã công bố. Từ chối lần thứ hai hoặc hết hạn bằng 410, sai chủ bằng 404, mất quyền bằng 403. [Quy trình vận hành](../../../../src/phisinglenai/observability/README.md).

Khi sự cố ở ACKNOWLEDGED, chọn một giá trị `mitigation_reasons` máy chủ trả về và chứng cứ tương ứng để ghi MITIGATED. Lệnh đóng P0 và P1 cần thêm `evidence_id` của `RESOLUTION_CHECK` gắn cùng sự cố, mới hơn lần giảm thiểu và do AUDITOR độc lập thẩm định. Từng phần tử `history` giữ mã bằng chứng của lần chuyển đó. Mở lại chức năng bị cô lập dùng biên bản smoke riêng từng chức năng. Xem [quy trình](../../../../src/phisinglenai/observability/README.md).

## A09 và A10 trên schema 0012

- `GET /api/v1/context/cards` trả mảng Card. `positive` là chỉ số 1–7 tăng dần của CTX_R01–07. Đối chiếu `guide_release`, `guide_key` và `current_version`. `POST /api/v1/context/decision` nhận `card_id`, `action`, `current_version`, `reason` và `idempotency_key`. KB_REVIEWER thực hiện approve hoặc reject, RELEASER thực hiện publish hoặc revoke. Cấm tác giả tự duyệt và người duyệt tự phát hành. Đọc lại thẻ sau khi thao tác.
- `GET /api/v1/admin/collection/jobs` nhận `limit` từ 1–100 và `cursor` là UUID của dòng cuối. `POST` cùng đường dẫn nhận `source_id`, `schedule`, `reason` và `idempotency_key`. Lịch nhận null, HOURLY, DAILY hoặc WEEKLY. `POST /api/v1/admin/collection/jobs/{id}/stop` nhận `expected_revision`, `reason` và `idempotency_key`. Chỉ RELEASER. `last_outcome` ghi nhận lần xử lý gần nhất. `changed` so sánh hash thu được gần nhất với hash nguồn. Lỗi gần nhất nằm ở `error_code`.
- Ghi dùng mã lý do đóng theo OpenAPI. 401 thiếu xác thực, 403 sai vai, 404 tài nguyên không hiện hữu hoặc không còn đủ điều kiện hiển thị, 409 phiên bản cũ hoặc xung đột trạng thái, 422 sai trường. Mỗi thay đổi ý định dùng khóa mới. Cùng khóa và cùng lệnh trả lại biên nhận khi còn quyền và phạm vi hiển thị. Không ghi URL, câu trả lời hay mã người đóng góp vào nội dung thẻ.
