> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Hợp đồng API bổ sung cho người kế nhiệm

Base user: `/api/v1/phishing`; admin: `/api/v1/admin`. Hợp đồng có sẵn: [ENG02_OpenAPI_v4.1.json](../../07_TAI_LIEU_THAM_CHIEU/THIET_KE_GOC/v4.1/ENG02_OpenAPI_v4.1.json). Bảng sau phân biệt API đã có thiết kế với API mới đề xuất; hiện code chỉ có health. Khi implementation phải bổ sung schema/path vào OpenAPI và kiểm drift trước nối frontend, không tự coi bảng Markdown là endpoint đã chạy.

Mọi datetime UTC ISO8601; UUID ở DB, API id là string; p1/p2 [0,1], null nghĩa chưa có; owner từ bearer token. Mutation có `idempotency_key` trong body theo v4.1, trừ DELETE dùng header `Idempotency-Key` mới đề xuất. Pagination cursor opaque theo `(created_at,id)`, limit mặc định 20, tối đa 100. JSON lỗi giữ envelope `Error` của OpenAPI gốc (fields code/message_vi/trace_id/retryable theo schema); bổ sung reason code khi mở rộng tương thích.

| Method + path | Input chính | Output / status | Quyền và trạng thái hợp đồng |
|---|---|---|---|
| POST `/analyze` | url; html XOR snapshot_ref optional; include_explanation; idempotency_key | 200 Assessment, coverage/mode/P1/labels/evidence/versions/route | USER; đã có OpenAPI |
| POST `/analyze/batch` | cases <=100 theo schema gốc | Per-item outcome giữ thứ tự, lỗi từng ca theo OpenAPI | USER, quota theo item; đã có OpenAPI |
| POST `/verify/start` | assessment_id, idempotency_key | Session, revision/limit/question/facts | owner; đã có OpenAPI |
| POST `/verify/answer` | session_id, session_version, question_id, answer hoặc skip, idempotency_key | Session+latest fact/next/advice/p2 | owner; đã có OpenAPI; edit cần thêm `replaces_turn_id` trước triển khai |
| GET `/assessments/{id}` | id | Assessment + phiên/lời khuyên còn hợp lệ | owner; đã có OpenAPI; revoked citation loại khi đọc |
| DELETE `/verify/sessions/{id}` | id, Idempotency-Key | 204, xóa context, giữ budget | owner; có path trong OpenAPI, cần chốt header vào schema |
| POST `/feedback` | assessment_id, kind, idempotency_key; **target** mới | 202 tiếp nhận | owner; v4.1 có body, thêm target enum/pattern và 202 trước tích hợp |
| GET `/health` | none | 200 `{status:"ok"}` | public, đã IMPLEMENT |
| GET `/ready` | none | 200 ready hoặc 503 thiếu DB/bundle | public redacted; mới có OpenAPI |
| GET `/assessments` | cursor, limit | `{items,next_cursor}` của riêng owner | **Mới đề xuất**, thêm OpenAPI |
| DELETE `/assessments/{id}` | Idempotency-Key | 204 xóa content, replay chính chủ 410 | **Mới đề xuất**, USER owner |
| DELETE `/assessments` | Idempotency-Key, explicit `confirm=all` | 202 `{deletion_job_id}`; job xóa theo owner | **Mới đề xuất**, không nhận owner từ query |
| GET `/deletions/{id}` | job id | `{state,pending_count,finished_at}` | **Mới đề xuất**, owner; dùng app.deletion_job, cutoff_at khóa phạm vi xóa |
| GET `/preferences` | none | invite_verify/allow_explain/remember_presentation/contribute_context/concise/revision | **Mới đề xuất**, owner |
| PATCH `/preferences` | flags, expected_revision, idempotency_key | 200 preference mới, 409 stale | **Mới đề xuất**, owner |
| GET `/releases/current` | none | `{release,question_version,published_at,notice}` | **Mới đề xuất**, USER, không trả source riêng |

Admin có sẵn trong OpenAPI: GET `/monitoring/traces/{id}`, POST `/knowledge/review`, `/knowledge/publish`, `/models/promote`, `/rollback`. Giữ đúng `hash/current_version/reason/idempotency_key` hiện có; hash cũ/current_version cũ trả 409, role sai 403. Các endpoint context có sẵn `/api/v1/context/cards` và `/api/v1/context/decision` phải backend enforce KB_REVIEWER/RELEASER, không chỉ ẩn nút UI.

Admin cần bổ sung OpenAPI trước implementation:

| Path dưới `/api/v1/admin` | Input/output và quyền |
|---|---|
| GET `/monitoring/summary`, `/monitoring/traces` | time range <=7d, env/mode/version/status/cursor; aggregate/count/as_of/stale; SUPPORT/AUDITOR |
| GET `/users`; PATCH `/users/{id}/state`; PUT `/users/{id}/roles` | Search mã chủ thể đã che; mutate expected_revision/reason/idempotency_key; RELEASER; audit; CAS app.principal.revision |
| GET/POST `/sources`; PATCH `/sources/{id}` | URI allowlist/license/hash/expiry/status, expected_revision; KB_EDITOR, quyền activate RELEASER; dùng app.source/app.collection_job |
| POST `/knowledge/drafts`; GET `/knowledge/releases` | Nguồn/diff/hash, DRAFT/versions, KB_EDITOR; reviewer chỉ đọc/duyệt |
| POST `/knowledge/revoke` | release/item/card ref + reason/current_version/key, RELEASER; 200 epoch mới; invalidate read cache |
| GET `/feedback`; POST `/feedback/{id}/review` | type/target/state/time/cursor; quyết định/reason/key, SUPPORT hoặc KB_REVIEWER; không tự gán nhãn |
| GET `/models`; GET `/ml/runs` | bundle/schema/metrics/data card; ML_ENGINEER/AUDITOR, không expose storage credential |
| GET `/agentops`; GET `/llmops` | n/reserved/sent/timeout/tokens/cost/coverage/as_of; SUPPORT/AUDITOR |
| GET/POST `/collection/jobs`; POST `/collection/jobs/{id}/stop` | allowlist source/schedule/reason/key, RELEASER; state/checksum/duplicate/error; không auto publish |

Baseline đã có app.source/app.collection_job/app.deletion_job. Khi triển khai scheduler cần thêm bảng từng lần chạy nếu muốn lưu lịch sử retry/worker lease; dùng trace_event cho từng sự kiện tối thiểu. Review reason/reviewer lưu ở audit_event, không được chỉ cập nhật feedback.state.

Ví dụ analyze thành công (chỉ minh họa trường cốt lõi; serializer phải tuân schema đầy đủ v4.1):

```json
{"assessment_id":"a-id","trace_id":"t-id","p1":{"score":0.58,"level":"MEDIUM"},"mode":"B3","route":"VERIFY","evidence":[{"id":"E02","snapshot_id":"s-id","source":"HTML","locator":"h1[1]","excerpt":"Thanh toán phí giao lại 15.000đ"}]}
```

Ví dụ prefs mới:

```json
{"invite_verify":false,"allow_explain":false,"contribute_context":false,"remember_presentation":false,"concise":true,"expected_revision":3,"idempotency_key":"prefs-4"}
```

Ca lỗi bắt buộc: 401 token, 403 role, 404 owner mismatch/không tồn tại, 409 revision/key/hash/current_version, 410 deleted replay chính chủ, 413 cap, 422 invalid/XOR/>100 batch, 429 quota, 503 readiness/no-model. Không phản chiếu secret trong message. Đọc không hợp lệ nguồn cũ trả lời khuyên fallback có lý do, không sửa điểm P1.

`remember_presentation` chỉ cho phép học preference trình bày từ góp ý; `contribute_context` chỉ cho phép tổng hợp card. Hai quyền độc lập, mặc định false. Explicit PATCH concise vẫn hoạt động khi remember_presentation=false; chỉ hành vi tự cập nhật từ feedback bị chặn.
