# Mô hình dữ liệu chuẩn cho implementation

Canonical field/type/nullability/constraint: [database/001_schema.sql](database/001_schema.sql). Mọi trường không liệt kê thêm ở đây dùng đúng DDL; không tự thay numeric thành float hoặc bỏ FK/check. [HANDOVER §7](HANDOVER.md#7-postgresql-dữ-liệu-và-giao-dịch) giải thích vai trò tất cả bảng. Tên entity trong task là tên bảng schema-qualified ở SQL.

| Entity.field | Ràng buộc nghiệp vụ bổ sung |
|---|---|
| `app.principal.subject`, `app.principal.state` | subject duy nhất từ OIDC, không lấy chủ thể từ request body; DISABLED chặn mọi thao tác mới |
| `app.role_grant.role` | Danh mục USER/SUPPORT/KB_EDITOR/KB_REVIEWER/RELEASER/ML_ENGINEER/AUDITOR; backend authorize theo operation |
| `app.source.state`, `app.source.revision`, `app.collection_job.state`, `app.collection_job.revision`, `app.deletion_job.cutoff_at`, `app.deletion_job.state` | Source approved allowlist trước chạy job; job CAS/lease tại service, xóa hàng loạt chỉ tới cutoff tạo job, không xóa các lượt phát sinh sau |
| `app.preference.remember_presentation` | Boolean mặc định false, độc lập contribute_context; chỉ cho phép cập nhật concise tự động từ UNCLEAR, không ảnh hưởng PATCH concise chủ động |
| `app.preference.revision` | CAS tăng 1; global off áp dụng phạm vi nêu ở HANDOVER §3.2 |
| `app.snapshot.coverage`, `app.snapshot.input_hash`, `app.snapshot.owner_id` | coverage có url/dom/text boolean + missing_reasons array; hash canonical input; chỉ owner được tham chiếu |
| `app.snapshot.object_uri`, `app.snapshot.expires_at` | Private URI không trả public; TTL nội dung theo policy, snapshot không tự refresh URL |
| `app.model_bundle.feature_schema`, `app.model_bundle.extractor`, `app.model_bundle.calibration`, `app.model_bundle.state` | Cùng bundle tương thích; phải APPROVED, artifact hash khớp và mode phù hợp trước inference |
| `app.deployment.revision` | CAS + lock, đổi model/KB có quyền và audit; current_version cũ 409 |
| `app.assessment.p1`, `app.assessment.route`, `app.assessment.turn_limit` | p1 hữu hạn [0,1], không UPDATE; route/limit từ policy biên ở HANDOVER §5.3; scoring error không tạo assessment |
| `app.assessment.release_id`, `app.assessment.bundle_id`, `app.assessment.policy_version` | Ghim lúc tạo, không đổi khi deploy bản mới |
| `app.assessment_manifest.xai` | [Migration 0006](../../../migrations/versions/0006_snapshot_xai.py) thêm JSONB cho phép NULL ở lượt cũ. Chốt cùng P1, chứa phép tính có phiên bản hoặc mã thiếu XAI. Chặn sửa sau giao dịch |
| `app.evidence.snapshot_id`, `app.evidence.locator`, `app.evidence.source_hash` | Snapshot đúng assessment qua composite FK; locator đúng parser; excerpt chỉ dữ liệu đã che, không SELF_DECLARED |
| `app.predicted_label.value`, `app.predicted_label.score` | YES/NO/UNKNOWN/ABSTAIN, ABSTAIN score null; UNKNOWN khác NO; nhãn nghi vấn không phải ground truth |
| `app.verification_session.revision`, `app.verification_session.state`, `app.verification_session.turn_count` | Lock/CAS; ACTIVE→COMPLETED/EARLY_STOPPED/EXPIRED; không reopen cùng phiên đã kết thúc; limit từ assessment, tối đa 3 |
| `app.answer_revision.answer`, `app.answer_revision.origin`, `app.answer_revision.is_new_event` | YES/NO/UNKNOWN, chỉ SELF_DECLARED sau xác nhận; append revision, latest wins; new_event phải khử trùng với E-ID/sự kiện trước |
| `app.verification_session.p2_shadow` | null trước facts, sau đó tính từ p1 + unique new YES; không dùng làm xác suất hoặc sửa mức chính thức |
| `app.llm_reservation.assessment_id`, `app.llm_reservation.sent_count`, `app.llm_reservation.status` | PK một quyền/lượt; RESERVED→SENT→SUCCESS/TIMEOUT/ERROR, hoặc RESERVED→CANCELLED; không reset/delete cùng content; CAS gửi và no network retry |
| `app.advice.context_revision`, `app.advice.citations` | Cache valid chỉ cùng facts/release/policy, mọi nguồn còn hạn/chưa revoked; citations array `{kind,id,release}`; không raw HTML |
| `app.knowledge_release.content_hash`, `app.knowledge_release.state`, `app.knowledge_release.author_id`, `app.knowledge_release.reviewer_id` | DRAFT→APPROVED→PUBLISHED→REVOKED; reject lưu audit và trả DRAFT; approve đúng hash, reviewer khác author |
| `app.knowledge_item.expires_at`, `app.knowledge_item.revoked_at` | Kiểm mỗi retrieval/read advice; thu hồi ưu tiên hơn pin release |
| `app.question.context_code`, `app.question.weight` | CTX_R01–07, bản ghim; trọng số và ý nghĩa HANDOVER §5.3; chỉ hỏi mã được chọn/chưa biết |
| `app.feedback.target`, `app.feedback.kind`, `app.feedback.state` | RESULT/ADVICE/QUESTION hoặc E-ID thuộc assessment; loại theo enum DDL; PENDING→REVIEWED/REJECTED, audit reviewer/reason |
| `app.idempotency.payload_hash`, `app.idempotency.status`, `app.idempotency.key` | Owner+operation+key; khác hash 409; PENDING có lease; COMPLETE→DELETED khi xóa, không replay resource đã xóa |
| `app.context_card.positive_codes`, `app.context_card.signature`, `app.context_card.support_count`, `app.context_card.state` | Mã sorted unique; signature hash(scope+codes+guide release/id); opt-in, k>=5; PENDING→APPROVED→PUBLISHED→REVOKED, reject từ PENDING/APPROVED; còn hạn và guide valid |
| `app.trace_event.data_redacted`, `app.audit_event.reason` | Allowlist metadata, không secret/chat/HTML; reason bắt buộc; audit append-only, quyền purge retention riêng |
| `research.dataset_source.license_status`, `research.dataset_source.checksum` | APPROVED mới fit; checksum bytes thực/revision, thiếu quyền quarantine |
| `research.sample.content_hash`, `research.sample.domain_group`, `research.sample.content_cluster`, `research.sample.synthetic`, `research.sample.binary_label` | Connected-component cùng domain hoặc cluster; synthetic/UNKNOWN không train binary; không feature từ source/label/post-P1 |
| `research.annotation.value`, `research.annotation.adjudicated`, `research.annotation.evidence` | YES/NO/UNKNOWN, mask UNKNOWN theo ô; hai reviewer + adjudication trước train nhãn; locator/excerpt cùng sample |
| `research.split_version.frozen`, `research.split_member.group_id`, `research.split_group.split` | Importer tính connected group trước assign; khóa frozen không mutate; một domain/cluster/hash không giao tập; source author-test tách riêng |
| `research.training_run.state`, `research.training_run.config`, `research.training_run.metrics` | PLANNED→RUNNING→COMPLETE/FAILED; COMPLETE cần artifact/code/env/schema/split hash; metrics N/A khi không xác định |
| `research.scenario.p1_fixture`, `research.scenario.expected` | Điểm giả chỉ test policy; expected là oracle, không phải kết quả thực thi; synthetic không dùng báo ML performance |

Ràng buộc trong DDL không tự thực hiện author separation tại mọi transition, immutable frozen split hay validate JSONB; các task service phải thêm giao dịch/kiểm liên bảng. Kiểm concurrent PostgreSQL riêng, không suy từ VM/SQL parser rằng hệ thống đa worker đã đúng.
