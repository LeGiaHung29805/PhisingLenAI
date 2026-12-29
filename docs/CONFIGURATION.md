# Cấu hình local

Chạy `python scripts/setup_env.py` ở gốc repo sau khi clone. Script sao chép hai bản mẫu vào đúng thư mục và giữ cấu hình đã có. Bản mặc định chạy được với dữ liệu mô phỏng trên máy cá nhân.

| File | Biến | Thành phần đọc | Mặc định |
|---|---|---|---|
| `.env` | `UVICORN_HOST` | Uvicorn qua `uv run --env-file .env uvicorn phisinglenai.api.main:app --no-access-log --reload` | `127.0.0.1` |
| `.env` | `UVICORN_PORT` | Port HTTP của backend | `8000` |
| `.env` | `UVICORN_LOG_LEVEL` | Mức log của Uvicorn | `info` |
| `frontend/.env` | `API_PROXY_TARGET` | Vite chuyển các request `/api` đến backend khi phát triển | `http://127.0.0.1:8000` |

Khi đổi port backend, cập nhật cả URL đích của Vite rồi khởi động lại hai tiến trình. Khi triển khai bản build, cấu hình web server chuyển `/api` về backend cùng origin. Frontend chỉ gửi đường dẫn tương đối. Biến có tiền tố `VITE_` có thể xuất hiện trong bundle trình duyệt.

Chia sẻ giá trị mẫu qua `.env.example`. Git bỏ qua hai file local, biến thể `.env.*`, cache công cụ, môi trường Python, node_modules, dữ liệu nghiên cứu và bundle huấn luyện.

## M0 · Cấu hình cho luồng tích hợp

Từ gốc repo dùng `uv sync --locked --group ml`. SQLAlchemy 2, psycopg 3, Alembic và PyJWT có backend mật mã được khóa trong `uv.lock`. Bộ kiểm OpenAPI và JSON Schema thuộc nhóm phát triển. M0 chỉ chuẩn bị hợp đồng cấu hình, việc đọc các giá trị được triển khai ở M1–M2 và các worker sau đó.

| Biến | Giá trị mẫu và phạm vi |
|---|---|
| `APP_ENV` | `local`, `test`, `demo`, `replay`, `staging` hoặc `production`. Không trộn chỉ số giữa các môi trường |
| `DATABASE_URL` | Chuỗi kết nối PostgreSQL cho tài khoản runtime. Để trống khi chỉ chạy health. Tuyệt đối không đưa vào biến `VITE_` |
| `MIGRATION_DATABASE_URL` | Chỉ cấp cho bước Alembic, không cho tiến trình API. CI dùng DB riêng và `CONTEXT_TEST_DSN` chỉ cho cụm tạm được phép tạo database |
| `DB_POOL_SIZE`, `DB_POOL_TIMEOUT`, `DB_CONNECT_TIMEOUT` | 5 kết nối mỗi pool, chờ mượn 2 giây, kết nối 3 giây. Tính tổng theo số worker khi phân bổ tài nguyên |
| `OIDC_ISSUER`, `OIDC_AUDIENCE`, `OIDC_JWKS_FILE` | Issuer HTTPS, audience của API và đường dẫn cục bộ tới JWKS khóa công khai do bên vận hành tin cậy cung cấp. Không tải khóa từ token. Thiếu cấu hình thì không cấp quyền nghiệp vụ |
| `UVICORN_ACCESS_LOG` | `false`. Dùng thêm `--no-access-log` khi chạy Uvicorn và lọc log proxy để tránh ghi URL đầy đủ |
| `MAX_REQUEST_BYTES`, `REQUESTS_PER_MINUTE` | Mặc định 4 MiB cho toàn request và 60 yêu cầu mỗi phút mỗi chủ. Ngưỡng HTML 2 MiB thuộc bước phân tích riêng |
| `IDEMPOTENCY_LEASE_SECONDS`, `IDEMPOTENCY_TTL_HOURS` | 30 giây giữ chỗ, 24 giờ cho khóa lặp thông thường |
| `SESSION_TTL_HOURS`, `HTML_RETENTION_DAYS`, `HISTORY_RETENTION_DAYS` | Đề xuất 24 giờ, 7 ngày, 30 ngày. Worker dọn dữ liệu thuộc mốc sau |
| `TRACE_RETENTION_DAYS`, `AUDIT_RETENTION_DAYS` | Đề xuất 30 và 90 ngày. Chốt với chủ dữ liệu trước pilot. Biến mẫu không tự xóa dữ liệu |

Nếu đã có `.env` cũ, so với `.env.example` và bổ sung biến thiếu trong môi trường triển khai. Không thay tệp của người khác khi chạy setup. Chỉ dùng tài khoản và khóa giả ở môi trường thử.

## M3 · Phân tích

- `SNAPSHOT_ROOT` là đường dẫn tuyệt đối tới kho nội dung riêng ngoài repo, cùng một kho trên mỗi DB. Không dùng thư mục web. Không cấu hình thì chỉ hỗ trợ đầu vào không cần lưu HTML. Chu kỳ `HTML_RETENTION_DAYS` từ 1 đến 7 ngày, mặc định 7. Tài khoản dọn tệp dùng `SNAPSHOT_CLEANUP_DATABASE_URL` riêng theo [hướng dẫn](../src/phisinglenai/snapshots/README.md).
- `ASSESSMENT_TIMEOUT_MS` từ 100 đến 30000, mặc định 3000 cho một mục, giới hạn trên theo lease. Xem [phân bổ thời gian](../src/phisinglenai/orchestrator/README.md). Cần thực hiện migration 0010 và cấp lại quyền trước khi chạy.
- `APP_ENV=test` không tự nạp fixture. Các adapter giả của M3 chỉ được cấp trong test.

## M10 · Phiên, lịch sử và quyền người dùng

Nâng lên [0010](../migrations/versions/0010_history.py) và cấp lại hai role API và dọn dữ liệu. Worker dùng `CLEANUP_DATABASE_URL` và cùng `SNAPSHOT_ROOT` riêng tư với API, kể cả khi chạy lại sau phục hồi. Chạy `uv run --locked python -m phisinglenai.verification.cleanup` mỗi giờ và sau khi khởi động. Theo dõi `object_errors` và hàng đợi trước khi mở lại bản khôi phục. Xem [quy trình](../src/phisinglenai/persistence/README.md). Thao tác xóa hàng loạt chỉ tạo việc cho worker, API không tự tạo lịch.

## M9 · Tư vấn cục bộ

Dùng [migration 0009](../migrations/versions/0009_advice.py), cấp lại quyền runtime và giữ role dọn dữ liệu riêng. Bộ chọn V2 chạy cục bộ, không cần khóa ngoài. Đầu nối chỉ được truyền trong cấu hình khởi tạo của máy chủ. Không nhận địa chỉ dịch vụ, mã mô hình hay hạn mức từ yêu cầu người dùng. Xem [điều kiện gửi và phục hồi](../src/phisinglenai/agents/README.md).

## M8 · Phát hành tri thức

Sau [migration 0008](../migrations/versions/0008_knowledge.py), chạy lại [cấp quyền runtime](../src/phisinglenai/persistence/README.md) trước khi kết nối ứng dụng. Phân vai KB_EDITOR, KB_REVIEWER và RELEASER theo [quy trình M8](../src/phisinglenai/knowledge/README.md). Nguồn phải có giấy phép, đúng URI và hash, đã duyệt và còn hạn. Kiểm tra cả bộ câu hỏi và bản hướng dẫn. Không có gói dùng được thì `ready` trả 503. Không cần cấu hình dịch vụ ngoài.

## M7 · Xác minh và dọn phiên

Sau khi nâng cấp, chạy lại lệnh cấp quyền cho runtime và tạo quyền worker riêng theo [quy trình M7](../src/phisinglenai/verification/README.md). Chỉ cấp `CLEANUP_DATABASE_URL` cho worker này. Cấu hình chạy hàng giờ và sau khi phục hồi. API không tự chạy tác vụ nền. M7 không cần khóa LLM.

## M5–M6 · Suy luận và giải thích

`MODEL_BUNDLE_ROOT` để trống theo mặc định. Khi bật, dùng `--group ml` với uv, kho riêng chỉ đọc và [hướng dẫn xác minh manifest](../src/phisinglenai/inference/README.md). Cần role runtime đã cấp lại quyền sau migration 0010. Chỉ dùng `APP_ENV=replay` cho kiểm chứng cách ly. Không dùng chung DB với production. Không gắn thư mục nghiên cứu vào máy chủ công khai. [XAI](../src/phisinglenai/evidence/README.md) dùng cùng gói, không cần khóa hoặc dịch vụ ngoài.

## M4 · Đăng nhập React

Trong [frontend/.env.example](../frontend/.env.example) có ba biến công khai để đưa vào `frontend/.env` trước khi chạy Vite hoặc build. Nếu chưa cấu hình, trang chủ báo thiếu đăng nhập. Không đưa token, client secret, DSN hoặc khóa ký vào các biến này.

| Biến | Cấu hình |
|---|---|
| `VITE_OIDC_AUTHORITY` | Issuer HTTPS đúng bằng `OIDC_ISSUER`. Phải có discovery tại `.well-known/openid-configuration`, endpoint đăng nhập và đổi mã qua HTTPS |
| `VITE_OIDC_CLIENT_ID` | ID công khai của ứng dụng SPA được phép dùng Authorization Code với PKCE S256 |
| `VITE_OIDC_SCOPE` | Mặc định `openid`. Thêm scope do hệ thống định danh cấp để lấy access token đúng audience của API. Không yêu cầu `offline_access` |

1. Đăng ký callback chính xác tại gốc ứng dụng, ví dụ `http://localhost:5173/` khi phát triển hoặc `https://app.example/` khi triển khai. Cấp CORS cho origin này trên discovery và endpoint đổi mã nếu khác origin. Cần trả bearer access token, ID token và `expires_in`. API xác thực [access token RS256 và quyền](../src/phisinglenai/api/README.md) bằng cấu hình riêng.
2. Dùng migration 0010 và cấp quyền runtime. Ánh xạ `sub` vào `app.principal.subject` của tài khoản ACTIVE. Cấp USER để dùng Assessment, SUPPORT hoặc AUDITOR để truy vấn một trace tại `/#/support`. Không suy ra vai trò từ tham số trình duyệt.
3. Phục vụ React qua HTTPS hoặc localhost. Cấu hình reverse proxy cùng origin cho `/api` và chuyển tiếp `Authorization`, `Retry-After`, `X-Trace-Id`, `X-Audit-Result`. Tắt cache API và lọc log ở cả ứng dụng, IdP và proxy, kể cả query callback, mã xác thực, body và thông tin đăng nhập. Vite chỉ dùng `API_PROXY_TARGET` trong môi trường phát triển.
4. [Bộ kiểm thử M4](../frontend/src/features/assessment/README.md) có issuer và predictor tạm riêng. Không có cấu hình chọn fixture khi khởi chạy ứng dụng. Khi triển khai, xác nhận đăng nhập, đăng xuất cục bộ và quyền trên nhà cung cấp thực trước khi mở dịch vụ.

## Tiến trình thu thập độc lập

Cấp `COLLECTION_DATABASE_URL` dạng DSN psycopg của login riêng được cấp `--collection`, chỉ ở worker. `COLLECTION_ALLOWLIST_JSON` là mảng JSON địa chỉ HTTPS đầy đủ được duyệt. Mặc định `[]` chặn mọi lượt tải. Thiếu địa chỉ làm tác vụ thất bại với mã POLICY. Không gắn DSN, allowlist hoặc khóa provider vào frontend. [Cách chạy và dừng](../reports/cards-collection.md#t033).
