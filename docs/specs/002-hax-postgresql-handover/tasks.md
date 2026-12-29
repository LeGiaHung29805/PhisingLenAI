# Tasks: HAX, backend và PostgreSQL

Input: [spec.md](spec.md), [plan.md](plan.md), [data-model.md](data-model.md), [contracts/api.md](contracts/api.md), [HANDOVER.md](HANDOVER.md).

Phạm vi prototype đã thực hiện và còn thiếu: [prototype-audit.md](prototype-audit.md). Không coi menu đã tồn tại là nghiệp vụ backend đã xong.

Mọi checkbox dưới đây là **công việc implementation còn lại**. Prototype/SQL/tài liệu đợt bàn giao đã làm không đồng nghĩa các task đã xong. [P] nghĩa có thể chia người ở file khác sau foundation, không phải ưu tiên P1. Kiểm thử cuối là yêu cầu nghiệm thu nêu rõ trong spec, không yêu cầu TDD cho thay đổi UI nhỏ.

## Phase 1: Setup

Chuẩn bị repository và hợp đồng trước khi thêm route.

- [x] T001 Khóa dependency SQLAlchemy/psycopg/Alembic theo plan trong `pyproject.toml`, `uv.lock`; thêm DATABASE_URL/OIDC/retention env vào `.env.example`.
- [x] T002 [Hợp đồng M0](contracts/api.md) gồm 47 thao tác trên 41 đường dẫn trong [OpenAPI v4.1.1](../v4.1/ENG02_OpenAPI_v4.1.json). Đối chiếu [ví dụ](contracts/examples.json) với [test hợp đồng](../../../tests/api/test_integration_contract.py), kiểm client và kiểu TypeScript trong typecheck/build. Tại M0 chỉ health được gắn vào ứng dụng chính.

## Phase 2: Foundation

Không expose nghiệp vụ khi chưa xong identity, persistence và redaction.

- [x] T003 Tạo engine/session và Alembic config tại `src/phisinglenai/persistence/session.py`, `migrations/env.py`; health/ready phân biệt DB và model.
- [x] T004 Chuyển baseline `database/001_schema.sql` thành `migrations/versions/0001_handover.py` và ORM tại `src/phisinglenai/persistence/models.py`; giữ đầy đủ PK/FK/check/index/trigger và JSON DTO.
- [x] T005 [P] Xác minh token/state/role/owner trong `src/phisinglenai/api/dependencies.py`; thêm principal CAS và role changes audit; không nhận owner từ body.
- [x] T006 [P] Viết error envelope, request cap/quota, redaction và trace allowlist trong `src/phisinglenai/api/middleware.py`, `src/phisinglenai/observability/service.py`.
- [x] T007 Claim/replay/lease/tombstone idempotency trong `src/phisinglenai/persistence/idempotency.py`; kiểm key/hash/principal trước replay.

## Phase 3: US1 — Kiểm tra và hiểu cảnh báo (Ưu tiên P1)

Độc lập: URL_ONLY/HTML/fallback/503/cùng khóa; có P1 và căn cứ trước hội thoại.

- [x] T008 [US1] Chuẩn hóa IDN/PSL và parse HTML không network trong `src/phisinglenai/snapshots/normalizer.py`, `src/phisinglenai/snapshots/parser.py`; hash/coverage/private object TTL.
- [x] T009 [P] [US1] Khóa từ điển 28/24/10 theo Explorer tại `src/phisinglenai/features/schema.py`, dùng extractor chung `src/phisinglenai/features/extractor.py` cho train/serve; missing có mask.
- [x] T010 [US1] Nạp bundle APPROVED/hash/schema/calibration tại `src/phisinglenai/inference/registry.py`; B3→B1 theo deadline; B0 không xác suất.
- [x] T011 [US1] Commit P1/versions/evidence/nhãn đúng một lần trong `src/phisinglenai/assessment/service.py`, `src/phisinglenai/orchestrator/service.py`; Gate2 từ điểm chưa làm tròn.
- [x] T012 [US1] Liên kết locator/E-ID/SHAP base/output/top5/remainder trong `src/phisinglenai/evidence/service.py`; ABSTAIN không fake score.
- [x] T013 [US1] Expose analyze/batch/get assessment trong `src/phisinglenai/api/routes/assessments.py` theo OpenAPI; từng lỗi/owner/idempotency đúng contract.
[Bằng chứng M3](../../../src/phisinglenai/orchestrator/README.md) · [Test phân tích HTTP và PostgreSQL](../../../tests/integration/test_orchestrator.py). T009 dùng lại extractor đã khóa với mặt nạ thiếu, T010 kiểm phiên bản và fallback bằng adapter cách ly. [M5](../../../reports/m5-inference.md) đã kiểm parity, nạp trọng số thật trong replay và chặn gói không hợp lệ. [T012 · M6](../../../reports/m6-xai.md) kiểm cả hai phần B1, TreeSHAP B3, E-ID theo bản chụp, P1 bất biến và đọc lịch sử.

- [x] T014 [US1] Tạo input/result/evidence loading/empty/error/disabled UI trong `frontend/src/features/assessment/AssessmentPage.tsx`, client `frontend/src/services/assessment.ts`.

[Bằng chứng M4](../../../frontend/src/features/assessment/README.md) · [Kịch bản trình duyệt](../../../frontend/tests/browser.mjs) · [Đối chiếu PostgreSQL](../../../frontend/tests/test_assessment_browser.py). Chỉ mở đọc một trace có audit để kiểm lỗi 503. Phạm vi quản trị tiếp theo nằm trong [bằng chứng M11](../../../reports/m11-monitoring.md).

## Phase 4: US2 — Xác minh và dữ liệu riêng (Ưu tiên P1)

Độc lập từ assessment fixture: sửa/resume/skip/delete/global off không đổi P1, không gửi LLM trùng.

- [x] T015 [US2] Gate2, session CAS/lock/expiry/limits và append answer revisions trong `src/phisinglenai/verification/service.py`; map tự do chờ xác nhận, latest wins.
- [x] T016 [US2] Tính P2 unique-new-event từ P1 trong `src/phisinglenai/verification/policy.py`; NO/UNKNOWN/sự kiện lặp không cộng, sửa làm invalid advice.
[Bằng chứng M7](../../../reports/m7-verification.md) · [API và worker](../../../src/phisinglenai/verification/README.md). T018 đã có API và tùy chọn CAS. T019 đã có dọn phiên, dấu xóa và phục hồi PURGE. [M9](../../../reports/m9-agent.md) đã kiểm quyền trước khi gửi và khi đọc lại. [M10](../../../reports/m10-session-history.md) bổ sung lịch sử, xóa toàn bộ lượt, góp ý và giao diện.

- [x] T017 [US2] [Ưu tiên hướng dẫn theo mẫu](../../../src/phisinglenai/agents/advice.py), kiểm trích dẫn và giữ chỗ duy nhất. [Kiểm thử](../../../tests/integration/test_advice.py) xác minh commit SENT trước khi gửi, timeout, phí chưa biết và không gọi lại.
- [x] T018 [US2] Routes verify/start/answer/delete và preferences CAS trong `src/phisinglenai/api/routes/verification.py`, `src/phisinglenai/api/routes/preferences.py`; tắt explain kiểm ngay trước gửi; tách quyền remember presentation khỏi contribute context, lưu `app.preference.remember_presentation` theo [data-model.md](data-model.md).
- [x] T019 [US2] Lịch sử/cursor và deletion job cutoff/TTL/idempotency DELETED tại `src/phisinglenai/persistence/history.py`, `src/phisinglenai/verification/cleanup.py`; xóa private object, giữ budget.
- [x] T020 [P] [US2] Validate target/kind/owner và hàng chờ feedback tại `src/phisinglenai/feedback/service.py`, `src/phisinglenai/api/routes/feedback.py`; không tự train/publish.
- [x] T021 [US2] React câu hỏi/chips/free-text-confirm/edit/skip/final ở `frontend/src/features/verification/VerificationPage.tsx`; 409 reload revision, không hỏi lại câu đã biết.
- [x] T022 [P] [US2] React history/delete confirmation/settings/granular feedback tại `frontend/src/features/assessment/HistoryPage.tsx`, `frontend/src/features/assessment/Preferences.tsx`.

## Phase 5: US3 — Quản trị an toàn (Ưu tiên P1)

Độc lập: author khác reviewer; hash/publish CAS; revoke chặn cache và kết quả cũ.

[Bằng chứng M8](../../../reports/m8-knowledge.md) · [API quản lý tri thức](../../../src/phisinglenai/knowledge/README.md). T024 đã có quản lý nguồn, phân quyền, lý do, audit, kiểm phiên bản model và đọc trace riêng tư. M10 nhận góp ý chờ xử lý. M11 bổ sung [tài khoản và duyệt phản hồi](../../../src/phisinglenai/api/routes/accounts.py).

- [x] T023 [US3] Soạn, duyệt, phát hành và quay lui tại `src/phisinglenai/knowledge/service.py`. Ghim KB và bộ câu hỏi trong cùng giao dịch, kiểm hạn và thu hồi từng mục.
[Bàn giao M11](../../../reports/m11-monitoring.md) · [Số liệu kiểm thử](../../../reports/m11-measurements.json) · [Vận hành và cấp phiếu](../../../src/phisinglenai/observability/README.md) · [Màn hình theo vai](../../../frontend/src/features/admin/README.md) · [Kiểm thử trình duyệt](../../../frontend/tests/admin.browser.mjs). Dấu hoàn thành dưới đây áp dụng cho phần triển khai trên nhánh công việc. Chưa nghiệm thu U04 với người trực hoặc chạy pilot.

- [x] T024 [US3] Validate source/role/state/feedback review/reason và promote model CAS trong `src/phisinglenai/api/routes/admin.py`; emit audit kể cả đọc trace riêng tư.
- [x] T025 [P] [US3] Dashboard aggregates/traces/errors-before-P1/reserved-vs-sent/null-cost/as_of tại `src/phisinglenai/observability/queries.py`.
- [x] T026 [US3] Admin overview/users/sources/KB/feedback/models/ops UI với quyền và confirmation có diff/reason tại `frontend/src/features/admin/AdminPage.tsx`; không sửa P1 từ dashboard.

## Phase 6: US4 — Dữ liệu và ML (Ưu tiên P1)

Độc lập: preflight chặn giao nhóm/hash, synthetic, post-P1; chưa cần chat để train.

- [x] T027 [US4] Importer streaming/quarantine/manifest/hash/license/label map và object path tại `phisingml/datasets/import_sources.py`; PhreshPhish label khác target.
- [x] T028 [US4] Connected component domain OR content cluster + exact hash, frozen split train/calibration/validation/test và AUTHOR_TEST tại `phisingml/datasets/split_groups.py`.
- [ ] T029 [P] [US4] Annotation handbook/gán đôi 100 mẫu/disagreement/adjudication/UNKNOWN mask tại `phisingml/datasets/annotation.py`, `phisingml/datasets/annotation-handbook.md`.
- [x] T030 [US4] E01/E02/E03 + B2 ablation, train-only fit/calibration/validation threshold và manifest run tại `phisingml/training/train_baselines.py`, `phisingml/experiments/baselines.json`. [Kết quả lượt thử trên 6/56 tệp train](../../../reports/baseline.md) · chưa mở test.
- [ ] T031 [US4] Đánh giá group CI95/FPR/PR-AUC/ECE/Brier/slices/coverage/p95/XAI trên artifact thật tại `eval/ml/evaluate.py`, `eval/xai/validate_evidence.py`; không dùng fixture score.

[Nghiệm thu M5](../../../reports/m5-inference.md) · T027 kiểm nguồn PhreshPhish và kho cách ly. T028 kiểm nhóm bắc cầu, hash, AUTHOR_TEST trên dữ liệu tổng hợp và tính toàn vẹn của pilot phát triển. T029 có [hướng dẫn](../../../phisingml/datasets/annotation-handbook.md) và [kiểm thử](../../../tests/unit/test_m5_data.py), còn chờ 100 mẫu được người gán độc lập. T031 có [CSV](../../../reports/m5-pilot-016.csv) và p95 kiểm tra tích hợp, [M6](../../../reports/m6-xai.md) bổ sung XAI trên trọng số 016, độ phủ E-ID ở mẫu tổng hợp và thời gian tới giao diện. Còn thiếu xác nhận độc lập, dữ liệu VN, thẩm định lời giải thích và đo tải nghiệm thu.

## Phase 7: US5 — Hoàn thiện (Ưu tiên P2)

Độc lập trên nền P1: đủ ngưỡng/published mới retrieval; opt-out và revoked hiệu lực; báo HAX đúng bằng chứng.

- [x] T032 [US5] [Mẫu ngữ cảnh có đồng ý](../../../src/phisinglenai/knowledge/context_cards.py) với ngưỡng theo người, chữ ký, duyệt, phát hành và thu hồi. [Luồng và kiểm thử A09](../../../reports/cards-collection.md#t032).
- [x] T033 [P] [US5] [Lịch kiểm tra nguồn](../../../src/phisinglenai/knowledge/collection.py) có danh sách cho phép, khóa lượt, băm, thử lại, dừng và audit. [Luồng và kiểm thử A10](../../../reports/cards-collection.md#t033).
- [x] T034 [US5] [Ghi nhớ ngắn gọn khi có đồng ý](../../../src/phisinglenai/feedback/service.py), [góp ý](../../../frontend/src/features/verification/Feedback.tsx), [thông báo bản mới và thu hồi](../../../frontend/src/features/assessment/AssessmentPage.tsx). [Ca kiểm consent, replay, phiên ghim](../../../tests/integration/test_handover.py).
- [x] T035 [US5] [Phát lại V0–V3](../../../eval/agents/evaluate.py), Recall@5, nguồn cấm, cặp đổi tên người gửi và ngôn ngữ. [Kế hoạch HAX](../../../reports/hax-study-protocol.md) tách riêng nghiên cứu người thật. V1 dùng giả lập. Chưa nghiệm thu với người dùng.
- [x] T036 [P] [US5] [Nhãn đến trễ, drift, CI95 và xuất có audit](../../../reports/m11-monitoring.md#bao-cao) tại `src/phisinglenai/observability/reports.py`, `frontend/src/features/admin/Reports.tsx`.
- [ ] T037 [US5] Chỉ sau gate ML, triển khai E04a/b/E05 shadow và XAI/paired eval tại `phisingml/training/train_shadow.py`, `phisingml/experiments/shadow.json`; không thay P1 online.

## Phase 8: Polish & cross-cutting

Kiểm các bất biến đã yêu cầu trong spec và ghi bằng chứng thật trước pilot.

- [x] T038 [Kiểm thử liên mốc](../../../tests/integration/test_handover.py) cho auth, chủ, hai worker, revision, khóa lặp, quyền gửi, rollback, thu hồi và TTL. Xem [bằng chứng M12](../../../reports/handover-acceptance.md).
- [ ] T039 Đã kiểm [60 thao tác](../../../tests/api/test_handover_contract.py), đồng bộ Workbench, 26 kịch bản, bàn phím, mobile, axe và cây ARIA. [Biên bản HAX](../../../reports/handover-acceptance.md) còn thiếu phiên dùng trình đọc màn hình thực tế và bằng chứng người dùng. Giữ mở.
- [x] T040 [Chạy lại từ môi trường mới](quickstart.md), [cấu hình](../../../.env.example), [hướng dẫn](../../../README.md), [vận hành và phục hồi](../../OPERATIONS.md), [kiểm sổ xóa](../../../scripts/verify_restore.py). Diễn tập thực tế đo RPO và RTO vẫn là điều kiện trước pilot.

## Dependencies & execution order

Setup → Foundation → US1 + US4; US2 cần assessment từ US1 (có thể phát triển bằng fixture cùng contract); US3 bắt đầu service sau foundation nhưng nghiệm thu cần assessment/model/release; US5 sau US1–4/P1. Polish kiểm phần đã tích hợp. MVP chức năng là US1 + bundle B1 được phê duyệt, auth và trace; pilot P1 cần cả US2/US3/US4.

## Parallel examples

- US1: extractor và parser ở file riêng sau khóa schema; inference chạy sau có model artifact.
- US2: feedback service và UI lịch sử có thể phân công riêng sau chốt DTO; không sửa chung VerificationPage cùng lúc.
- US3: queries giám sát và KB service tách file, cùng contract.
- US4: handbook annotation và importer có thể soạn riêng sau source registry; train đợi split/gán nhãn.
- US5: collection scheduler và context-card service tách file; concise UI đợi feedback/preference.

## Constraint traceability

T004 phải ánh xạ mọi field/constraint DDL vào migration/DTO. Các field có ràng buộc bổ sung trong data-model.md được trích rõ dưới đây; đây cũng là yêu cầu triển khai cho T004, sau đó từng service ở phase tương ứng chịu trách nhiệm validation/giao dịch.

T004 triển khai các ràng buộc canonical: `app.principal.subject` theo [data-model.md](data-model.md); `app.principal.state` theo [data-model.md](data-model.md); `app.role_grant.role` theo [data-model.md](data-model.md); `app.source.state` theo [data-model.md](data-model.md); `app.source.revision` theo [data-model.md](data-model.md); `app.collection_job.state` theo [data-model.md](data-model.md); `app.collection_job.revision` theo [data-model.md](data-model.md); `app.deletion_job.cutoff_at` theo [data-model.md](data-model.md); `app.deletion_job.state` theo [data-model.md](data-model.md); `app.preference.remember_presentation` theo [data-model.md](data-model.md); `app.preference.revision` theo [data-model.md](data-model.md); `app.snapshot.coverage` theo [data-model.md](data-model.md); `app.snapshot.input_hash` theo [data-model.md](data-model.md); `app.snapshot.owner_id` theo [data-model.md](data-model.md); `app.snapshot.object_uri` theo [data-model.md](data-model.md); `app.snapshot.expires_at` theo [data-model.md](data-model.md); `app.model_bundle.feature_schema` theo [data-model.md](data-model.md); `app.model_bundle.extractor` theo [data-model.md](data-model.md); `app.model_bundle.calibration` theo [data-model.md](data-model.md); `app.model_bundle.state` theo [data-model.md](data-model.md); `app.deployment.revision` theo [data-model.md](data-model.md); `app.assessment.p1` theo [data-model.md](data-model.md); `app.assessment.route` theo [data-model.md](data-model.md); `app.assessment.turn_limit` theo [data-model.md](data-model.md); `app.assessment.release_id` theo [data-model.md](data-model.md); `app.assessment.bundle_id` theo [data-model.md](data-model.md); `app.assessment.policy_version` theo [data-model.md](data-model.md); `app.evidence.snapshot_id` theo [data-model.md](data-model.md); `app.evidence.locator` theo [data-model.md](data-model.md); `app.evidence.source_hash` theo [data-model.md](data-model.md); `app.predicted_label.value` theo [data-model.md](data-model.md); `app.predicted_label.score` theo [data-model.md](data-model.md); `app.verification_session.revision` theo [data-model.md](data-model.md); `app.verification_session.state` theo [data-model.md](data-model.md); `app.verification_session.turn_count` theo [data-model.md](data-model.md); `app.answer_revision.answer` theo [data-model.md](data-model.md); `app.answer_revision.origin` theo [data-model.md](data-model.md); `app.answer_revision.is_new_event` theo [data-model.md](data-model.md); `app.verification_session.p2_shadow` theo [data-model.md](data-model.md); `app.llm_reservation.assessment_id` theo [data-model.md](data-model.md); `app.llm_reservation.sent_count` theo [data-model.md](data-model.md); `app.llm_reservation.status` theo [data-model.md](data-model.md); `app.advice.context_revision` theo [data-model.md](data-model.md); `app.advice.citations` theo [data-model.md](data-model.md); `app.knowledge_release.content_hash` theo [data-model.md](data-model.md); `app.knowledge_release.state` theo [data-model.md](data-model.md); `app.knowledge_release.author_id` theo [data-model.md](data-model.md); `app.knowledge_release.reviewer_id` theo [data-model.md](data-model.md); `app.knowledge_item.expires_at` theo [data-model.md](data-model.md); `app.knowledge_item.revoked_at` theo [data-model.md](data-model.md); `app.question.context_code` theo [data-model.md](data-model.md); `app.question.weight` theo [data-model.md](data-model.md); `app.feedback.target` theo [data-model.md](data-model.md); `app.feedback.kind` theo [data-model.md](data-model.md); `app.feedback.state` theo [data-model.md](data-model.md); `app.idempotency.payload_hash` theo [data-model.md](data-model.md); `app.idempotency.status` theo [data-model.md](data-model.md); `app.idempotency.key` theo [data-model.md](data-model.md); `app.context_card.positive_codes` theo [data-model.md](data-model.md); `app.context_card.signature` theo [data-model.md](data-model.md); `app.context_card.support_count` theo [data-model.md](data-model.md); `app.context_card.state` theo [data-model.md](data-model.md); `app.trace_event.data_redacted` theo [data-model.md](data-model.md); `app.audit_event.reason` theo [data-model.md](data-model.md); `research.dataset_source.license_status` theo [data-model.md](data-model.md); `research.dataset_source.checksum` theo [data-model.md](data-model.md); `research.sample.content_hash` theo [data-model.md](data-model.md); `research.sample.domain_group` theo [data-model.md](data-model.md); `research.sample.content_cluster` theo [data-model.md](data-model.md); `research.sample.synthetic` theo [data-model.md](data-model.md); `research.sample.binary_label` theo [data-model.md](data-model.md); `research.annotation.value` theo [data-model.md](data-model.md); `research.annotation.adjudicated` theo [data-model.md](data-model.md); `research.annotation.evidence` theo [data-model.md](data-model.md); `research.split_version.frozen` theo [data-model.md](data-model.md); `research.split_member.group_id` theo [data-model.md](data-model.md); `research.split_group.split` theo [data-model.md](data-model.md); `research.training_run.state` theo [data-model.md](data-model.md); `research.training_run.config` theo [data-model.md](data-model.md); `research.training_run.metrics` theo [data-model.md](data-model.md); `research.scenario.p1_fixture` theo [data-model.md](data-model.md); `research.scenario.expected` theo [data-model.md](data-model.md).

Tổng cộng 40 task; phân bố shared: 10, US1: 7, US2: 8, US3: 4, US4: 5, US5: 6. Tất cả task có ID/checkbox/file đích; task story có nhãn US.
