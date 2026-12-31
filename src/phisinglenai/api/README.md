# HTTP API · M11

[Hợp đồng M0](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [PostgreSQL M1](../persistence/README.md) · [Giám sát M2](../observability/README.md) · [Cấu hình](../../../docs/CONFIGURATION.md)

## Khởi động và kiểm tra

Từ gốc repo, tạo môi trường bằng `python scripts/setup_env.py` và `uv sync --locked --group ml`. Trước khi cấp kết nối, dùng quyền migration chạy `uv run --locked alembic upgrade head` đến [0011](../../../migrations/versions/0011_operations.py), rồi chạy lại [grant_runtime](../../../scripts/grant_runtime.py) cho role ứng dụng. Cấp `MIGRATION_DATABASE_URL` riêng cho hai lệnh này. Kiểm tra và lưu bản sao trước khi nâng cấp. Với DB 0002 đã có dữ liệu, các cột trace và audit mới cho phép giá trị trống trên dòng cũ. Khi phải quay lui, dừng ghi và khôi phục bản sao đã kiểm tra sang DB mới theo hướng dẫn M1.

```powershell
uv run --locked --group ml --env-file .env uvicorn phisinglenai.api.main:app --no-access-log
```

| GET công khai | Điều kiện |
|---|---|
| `/api/v1/phishing/health` | 200 và `{"status":"ok"}` nếu tiến trình trả lời. Chỉ ghi log đã che và chỉ số tại tiến trình, không chờ DB |
| `/api/v1/phishing/ready` | Khả năng phân tích. Thiếu khóa xác thực, DB, B1 APPROVED đang được trỏ, release PUBLISHED có mục hợp lệ và câu hỏi, hoặc bộ nạp model xác nhận đúng gói thì trả 503. 200 chỉ sau khi kiểm đủ |

**Mặc định ready trả 503.** [M5](../inference/README.md) nạp gói theo `MODEL_BUNDLE_ROOT` và deployment, xác minh cả manifest và trọng số. Chỉ test cô lập mới cấp hàm giả. Không trỏ liveness của cả dịch vụ vào readiness phân tích. Hai probe không yêu cầu xác thực. M7 gắn P0 vào cùng ứng dụng và giữ [factory P0](context.md) cho kiểm thử độc lập. Workbench tiếp tục dùng dữ liệu demo.

## Ba thao tác đánh giá yêu cầu quyền USER

Dùng tiền tố `/api/v1/phishing` và Bearer token. Xem [route](routes/assessments.py), [luồng xử lý M3](../orchestrator/README.md) và [các trường XAI từ M6](../evidence/README.md).

| Thao tác | Kết quả |
|---|---|
| `POST /analyze` | 200 sau khi lưu P1. Cần URL và `idempotency_key`, có thể kèm HTML hoặc UUID `snapshot_ref`. Thiếu gói khả dụng trả 503 |
| `POST /analyze/batch` | `items` có 1–100 phần tử. 200 trả `results` theo thứ tự, mỗi phần tử có `index` và một trong `result` hoặc `error`. Giới hạn kích thước áp dụng cho cả lô |
| `GET /assessments/{id}` | Trả kết quả đã ghi cho chủ lượt. Không chạy lại ML. Khác chủ trả 404, bản ghi cũ thiếu manifest trả 503 |

## Phiên xác minh và tùy chọn

Cùng tiền tố và quyền USER, M7 mở [start, answer và xóa phiên](routes/verification.py), bốn thao tác đọc, đề xuất, xác nhận và xóa ngữ cảnh cùng [GET và PATCH preferences](routes/preferences.py). `GET /assessments/{id}` trả cả phiên khi có. Trường `session_version` dùng chung với `revision` của P0. Sau 409 cần tải lại để người dùng kiểm tra. Xem [vòng đời, giới hạn, xóa và phục hồi](../verification/README.md). [M9](../agents/README.md) trả lời khuyên cùng mã nguồn và lý do dự phòng. Mặc định chạy cục bộ.

## Lịch sử và góp ý

M10 mở năm thao tác cho USER theo [hợp đồng](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md). [Lịch sử](routes/assessments.py) có GET và DELETE tại `/assessments`, DELETE tại `/assessments/{id}` và GET tại `/deletions/{id}`. [Góp ý](routes/feedback.py) nhận POST tại `/feedback`. Đọc lại sau khi xóa phiên nhận `verification_closed=true` và P1. Đã xóa cả lượt hoặc quá 30 ngày thì chủ nhận 410. Xem [hướng dẫn worker](../persistence/README.md).

## Phiên bản và đổi gói

[Ba route M5](routes/models.py) dưới `/api/v1/admin` dùng cùng OIDC, kiểm quyền đang có trong DB, quota và trace. Không cung cấp đường dẫn lưu trữ hoặc dữ liệu nghiên cứu thô.

- `GET /models` cho ML_ENGINEER và AUDITOR, phân trang bằng `cursor` và `limit` từ 1 đến 100. Xem mode, trạng thái, ID, SHA-256, revision đang dùng hoặc null, schema, mã thẻ dữ liệu và các chỉ số được phép. `/ml/runs` chưa mở.
- `POST /models/promote` và `POST /rollback` chỉ cho RELEASER. Body theo Change, `scope` là `MODEL`. `target_version` có dạng `<id>@<hash-manifest>`. `current_version` là `<id>@<hash-manifest>@<revision>` của cùng tuyến hoặc `NONE@0` khi khởi tạo. Dùng thông tin đã được ML_ENGINEER hoặc AUDITOR đối chiếu. `reason` là REVIEWED, QUALITY, RECOVERY hoặc INCIDENT. Gửi `idempotency_key` riêng cho mỗi thay đổi. Không gửi nội dung tự do.
- Chỉ nhận gói APPROVED nạp được trong môi trường hiện thời. Quay lui đòi gói từng là phiên bản trước trên cùng tuyến và còn hợp lệ. Sai hash, revision, gói bị thu hồi hoặc khóa dùng cho nội dung khác trả 409. Đổi con trỏ, tăng revision, lưu biên nhận và audit trong cùng giao dịch. Gửi lại thành công không đổi con trỏ lần hai. [Kiểm thử](../../../tests/integration/test_model_deployment.py).

## Quản lý tri thức và câu hỏi

[M8](routes/admin.py) mở đăng ký, duyệt và thu hồi nguồn, tạo nháp, duyệt, phát hành và thu hồi tri thức dưới `/api/v1/admin`. Đọc [phân quyền và ví dụ tạo gói](../knowledge/README.md). Dùng `POST /api/v1/admin/rollback` với `scope=KNOWLEDGE` để chuyển về cặp tri thức và câu hỏi còn hiệu lực. Với USER, `GET /api/v1/phishing/releases/current` trả thông tin bản M8 đang phục vụ hoặc 503 nếu chưa có bản hợp lệ. Phiên cũ vẫn kiểm tra bản đã ghim.

## M11 · Quản trị và giám sát

[Hợp đồng](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Vận hành và cấp phiếu](../observability/README.md) · [Quyền theo màn hình](../../../frontend/src/features/admin/README.md) · [Bằng chứng](../../../reports/m11-monitoring.md).

## Đọc một trace

`GET /api/v1/admin/monitoring/traces/{id}` chỉ nhận SUPPORT hoặc AUDITOR có phiếu đã xác minh qua `X-Access-Purpose` và `X-Ticket-Ref`. [Route](routes/traces.py) gọi `Telemetry.lookup` trong cùng môi trường, chỉ trả các trường của Trace trong hợp đồng, kiểm tra lại quyền và ghi audit trước khi trả. Mã truy vết HTTP của lần tra cứu dùng để đối chiếu `app.audit_event.trace_id`. UUID đích nằm trong `resource`. Truy vấn không đủ mốc trả danh sách trống, ghi MISSING. Lỗi đọc hoặc ghi audit chặn trả nội dung. [Kiểm thử quyền, lỗi và thu hồi](../../../tests/integration/test_trace_detail.py).

## Xác thực và phân quyền

- Cấu hình một issuer HTTPS cố định, audience API và tệp JWKS công khai tin cậy. Khóa RSA ký RS256, ít nhất 2048 bit và `kid` duy nhất. Thay tệp có giai đoạn chồng khóa, khởi động lại các tiến trình và kiểm tra trước khi bỏ khóa cũ. Backend không lấy JWKS từ nội dung token. Thiếu cấu hình thì khóa nghiệp vụ. Cấu hình một phần hoặc khóa lỗi thì dừng khởi tạo.
- [AccessTokens](dependencies.py) xác minh access token theo [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068.html) với `typ=at+jwt` hoặc `application/at+jwt`, chữ ký, `iss`, `aud`, `exp`, `iat`, `nbf` nếu có, `sub`, `client_id` và `jti`. Token chỉ đến từ header Bearer. Khi đổi issuer phải rà lại ánh xạ subject trước khi cho truy cập.
- Gắn `Depends(require_role("USER"))` hoặc vai trò theo hợp đồng trên từng route mới. Dùng principal nội bộ ACTIVE và quyền hiện tại trong DB. Đối chiếu owner bằng `owned_assessment` hoặc `owned_session` rồi mới liên kết trace gốc. Tài khoản khác chủ nhận 404. DTO từ client phải cấm trường thừa. Quota theo principal dùng cửa sổ phút của PostgreSQL. Với batch, trừ thêm số item còn lại bằng `charge` trước khi chạy.
- `change_principal` nhận RELEASER từ dependency, chặn tự sửa, khóa hai tài khoản theo thứ tự, kiểm revision và ghi audit cùng giao dịch. Mã lý do hỗ trợ `TEAM_CHANGE`, `REVIEWED`, `ACCESS_REVOKED`, `SECURITY_REVIEW`, `ACCOUNT_RECOVERY`. Lỗi audit hủy thay đổi. Không cấp kết nối runtime cho người dùng cuối.

## Ghi an toàn và truy vết

1. [Middleware](middleware.py) tạo `X-Trace-Id` trên máy chủ và chặn payload lớn trước parse, kể cả khi thiếu Content-Length. Lỗi chỉ gồm `code`, `message_vi`, `trace_id`, `retryable`. Cấu hình proxy giới hạn thời gian đọc, dung lượng, lưu lượng ẩn danh và tắt ghi URL đầy đủ, body hoặc token.
2. Gọi [claim](../persistence/idempotency.py) sau khi xác thực và chuẩn hóa payload, gồm ID đích, phiên bản và tùy chọn. Chỉ dùng tên operation do server đặt. Với tài nguyên khác assessment, truyền hàm kiểm chủ tương ứng. Replay phải kiểm lại quyền và chủ. Cùng khóa khác nội dung trả 409. Đang xử lý trả 409 kèm `Retry-After`.
3. Tính toán ngoài giao dịch. `complete` nhận callback chỉ ghi vào connection được truyền và trả UUID tài nguyên. DB kiểm lease và generation trước và sau callback. Khi đã chắc chắn rollback, `fail` nhả đúng thế hệ. Khi mất phản hồi, kiểm lại khóa. Lease không cấp quyền gửi lại LLM. Xóa phải gọi `tombstone` trong cùng giao dịch sau kiểm chủ. Chủ phát lại nhận 410 tối thiểu 90 ngày.
4. Tìm bằng `app.state.telemetry.lookup(trace_id)` nội bộ. Log JSON đã che và histogram vẫn hoạt động khi DB lỗi. M4 mở đọc theo một UUID. M11 bổ sung [dashboard, danh sách, đối chiếu và AgentOps](routes/monitoring.py). Sự kiện `assessment_committed` được ghi cùng giao dịch P1.

## Kiểm thử

Dùng `CONTEXT_TEST_DSN` trên cụm thử có quyền tạo DB và role, không dùng DB dịch vụ. Chạy `uv run --locked --group ml pytest -q`. Kiểm tra [truy cập và sự cố](../../../tests/integration/test_access.py), [tranh khóa và phục hồi](../../../tests/integration/test_idempotency.py), [telemetry](../../../tests/unit/test_observability.py) và [hợp đồng](../../../tests/api/test_integration_contract.py). [Test điều phối](../../../tests/integration/test_orchestrator.py) dùng chính route ứng dụng, khóa sinh tạm và adapter chỉ dành cho test. Chưa xác nhận SSO với nhà cung cấp thật.
