# M1 · Lưu trữ ứng dụng trên PostgreSQL

[Đặc tả 002](../../../docs/specs/002-hax-postgresql-handover/spec.md) · [T003 và T004](../../../docs/specs/002-hax-postgresql-handover/tasks.md) · [Kiểm thử](../../../tests/integration/test_database.py)

## Tạo hoặc nâng cấp cơ sở dữ liệu

Chạy từ gốc repo. Dùng cơ sở dữ liệu riêng, có chủ sở hữu thực hiện DDL. Truyền DSN chủ sở hữu qua `MIGRATION_DATABASE_URL` chỉ trong tiến trình triển khai. API chỉ nhận `DATABASE_URL` của tài khoản chạy ứng dụng. Không đặt thông tin đăng nhập trong `alembic.ini`, câu lệnh hoặc log.

```powershell
uv sync --locked
uv run --locked alembic history
uv run --locked alembic current
uv run --locked alembic upgrade head
uv run --locked alembic current
```

| Phiên bản | Đầu vào cố định | Kiểm tra |
|---|---|---|
| [0001](../../../migrations/versions/0001_handover.py) | [DDL bàn giao](../../../docs/specs/002-hax-postgresql-handover/database/001_schema.sql) | 24 bảng `app`, 8 bảng `research`, khóa ngoại ghép và trigger giữ nguyên P1 và audit |
| [0002](../../../migrations/versions/0002_context.py) | [DDL P0](../orchestrator/context.sql) | 7 bảng ngữ cảnh, bảo vệ bản ghi sự kiện và các cột dùng để khóa hàng |
| [0003](../../../migrations/versions/0003_access_tracing.py) | Quyền và quan sát | Lease, quota, trace, audit và thay đổi quyền có CAS |
| [0004](../../../migrations/versions/0004_assessment.py) | [Orchestrator](../orchestrator/README.md) | Manifest bất biến, liên kết nhãn với E-ID, bảo vệ snapshot và các phiên bản ghim |

Hai phiên bản đầu kiểm SHA-256 trên SQL chuẩn hóa LF. Đóng gói cả hai tệp SQL với mã migration. Khi đổi schema, tạo revision mới. Alembic quản lý giao dịch chứa cả DDL và bản ghi phiên bản. Chạy lại `upgrade head` không tạo lại bảng hoặc nạp mẫu.

Với DB đã ở 0001, sao lưu rồi nâng cấp bình thường. Nếu đã chạy SQL thủ công, dừng để đối chiếu schema, trigger, index và quyền với một DB sạch. Không tự gắn mốc cho DB chưa đối chiếu. Không đưa dữ liệu mẫu vào môi trường dịch vụ. [Seed](../../../docs/specs/002-hax-postgresql-handover/database/002_seed.sql) và [assertions](../../../docs/specs/002-hax-postgresql-handover/database/003_assertions.sql) chỉ được nạp riêng trên DB thử dùng một lần.

## Cấp quyền và dùng kết nối

Quản trị viên cấp trước một role riêng (ví dụ `phising_runtime`) không sở hữu bảng, không kế thừa role khác, không có quyền quản trị, tạo schema hay đọc `research`. Dùng một role mới, kiểm tra cả quyền trực tiếp và quyền từ PUBLIC. [Script](../../../scripts/grant_runtime.py) cấp quyền tường minh trong một giao dịch. Từ 0008, script cũng thu lại quyền thực thi mặc định của PUBLIC trên các hàm quản trị. Cần rà riêng các quyền đã cấp trực tiếp cho từng role.

```powershell
uv run --locked python scripts/grant_runtime.py --role phising_runtime
```

- [Quyền M1](grants.py) cho phép đọc thông tin phục vụ kiểm tra chủ phiên, ghi ngữ cảnh, ghi trace và audit, quản lý khóa idempotency. Role không được sửa trực tiếp tài khoản, vai trò, P1, trạng thái tri thức hoặc sổ gửi LLM. Sau [0003](../../../migrations/versions/0003_access_tracing.py), chạy lại script để cấp thêm quyền trên bảng quota, đọc trace nội bộ và gọi hàm đổi quyền có kiểm soát theo [M2](../api/README.md). Kiểm quyền theo từng người dùng vẫn thuộc backend.
- PostgreSQL cần quyền cập nhật ít nhất một cột để khóa hàng bằng `FOR SHARE`. Trên các bảng tham chiếu bất biến dùng trong P0, cấp quyền trên một cột khóa đã có trigger chặn mọi cập nhật vào cột đó. Ví dụ, có thể khóa hàng `role_grant` nhưng sửa `principal_id` bị trigger chặn, sửa `role` bị từ chối quyền.
- Khởi tạo một [Database](session.py) trên mỗi tiến trình sau khi khởi động. Dùng `with db.session() as session` cho ORM, `with db.connect() as conn` cho psycopg và truyền `db.connect` cho factory P0. Cả hai tự commit khi thành công, rollback khi phát sinh ngoại lệ và trả lại kết nối. Gọi `db.close()` khi dừng.
- Mặc định mỗi tiến trình có tối đa 5 kết nối, chờ pool 2 giây, chờ kết nối máy chủ 3 giây. Đặt tổng số kết nối của tất cả worker dưới giới hạn máy chủ sau khi trừ dự phòng cho vận hành. Cấu hình bằng `pool_size`, `pool_timeout`, `connect_timeout`. [load_models](models.py) ánh xạ ORM từ DDL đã migrate. Gọi một lần khi cần và giữ bảng ánh xạ theo tên SQL. Dùng kết nối nghiên cứu riêng cho `research=True`.

Sau 0004, chạy lại script cấp quyền. API có thể tạo và đọc bản chụp, P1, bộ bằng chứng, nhãn và manifest. Các cột khóa phục vụ kiểm phiên bản bị chặn sửa bằng trigger. Chỉ cấp quyền dọn tệp theo [hướng dẫn snapshot](../snapshots/README.md) cho role riêng.

Sau [0005](../../../migrations/versions/0005_model_deployment.py), chạy lại lệnh cấp quyền. Role runtime chỉ đọc một số cột biên nhận và gọi hàm đổi con trỏ đã kiểm RELEASER. Không cấp trực tiếp quyền đổi trạng thái model hoặc sửa deployment. Kiểm tra [quy trình quản trị model](../api/README.md) trước khi đổi gói. Giữ phiên bản cũ còn hiệu lực để quay lui. Bản sao DB không chứa trọng số, cần giữ riêng đúng các tệp đã ghim theo hash.

## Kiểm thử và khôi phục

Đặt `CONTEXT_TEST_DSN` trỏ tới cụm PostgreSQL thử cô lập. Tài khoản thử được tạo DB và role, không dùng DSN của dịch vụ. Đặt `PG_TEST_BIN` trỏ tới thư mục có `pg_dump` và `pg_restore` cùng phiên bản máy chủ, DSN thử có host, port và user.

```powershell
uv run --locked --group ml pytest tests/integration/test_database.py tests/api/test_context.py -q
```

[CI](../../../.github/workflows/checks.yml) chạy với PostgreSQL 16 và 18. Mỗi job lấy công cụ dump và restore trong chính container dịch vụ. Nếu máy cục bộ chỉ có PostgreSQL nhúng và thiếu công cụ, bài thử sao chép DB bằng `CREATE DATABASE ... TEMPLATE`. Kết quả đó chỉ kiểm bản sao vật lý. Bài thử khôi phục logic cần chạy với đủ công cụ. Các bài thử chỉ dọn DB và role có tên ngẫu nhiên do chính lượt đó tạo.

0001 và 0002 chủ đích không xóa dữ liệu khi hạ phiên bản. Trước nâng cấp, giữ bản sao lưu và kiểm phục hồi vào DB mới. Nếu phải quay lui, dừng ghi, khôi phục sang DB mới, kiểm phiên bản, bất biến, đối soát yêu cầu xóa và ngân sách đã tiêu, cấp lại quyền tối thiểu rồi mới đổi kết nối. Bài thử trên dữ liệu giả chưa chứng minh khôi phục đầy đủ nội dung riêng, đối tượng ngoài DB hoặc sổ xóa thực.

Sau [0006](../../../migrations/versions/0006_snapshot_xai.py), cấp lại quyền runtime và kiểm tra đọc lịch sử. Cột `app.assessment_manifest.xai` cho phép NULL ở lượt cũ. Trigger hiện có khóa toàn bản ghi. Lưu [phép tính M6](../evidence/README.md) cùng bằng chứng, P1 và dấu commit. [Kiểm thử sao lưu](../../../tests/integration/test_assessment_persistence.py) đối chiếu cả lượt có XAI và lượt cũ. Khi cần quay lui, dừng ghi, giữ bản sao mới nhất và khôi phục bản sao đã kiểm tra vào DB riêng. Không bỏ cột trên DB đang phục vụ.

Sau [0007](../../../migrations/versions/0007_verification.py), cấp lại quyền runtime và cấp quyền dọn ngữ cảnh cho một role khác. [Hướng dẫn vận hành](../verification/README.md) mô tả cách chạy sau khởi động và phục hồi. Hàng đợi `context_outbox` tồn tại độc lập với phiên. Xóa vật lý cũng sinh lệnh PURGE qua trigger. Kiểm tra có thể phục hồi và xử lý lại lệnh này trước khi phục vụ.

Sau [0008](../../../migrations/versions/0008_knowledge.py), cấp lại quyền trước khi phục vụ, kể cả khi khôi phục từ bản sao `--no-acl`. Kiểm tra role runtime gọi được `app.manage_knowledge` nhưng không thể gọi trực tiếp `app.publish_package` hoặc ghi nội dung đã phát hành. Đối chiếu lịch sử thu hồi sau thời điểm sao lưu, bản hiện hành, `epoch`, nguồn và hạn theo [M8](../knowledge/README.md). [Bài kiểm tra khôi phục](../../../tests/integration/test_knowledge.py) xác minh cả bản còn hiệu lực lẫn bản có mục đã bị thu hồi.

Sau [0009](../../../migrations/versions/0009_advice.py), chạy lại cấp quyền runtime. Role API có thể gọi `app.explain_step` nhưng không sửa trực tiếp sổ `llm_reservation`. Chỉ dùng bản sao đã kiểm chứng. Trước khi mở lại, đối chiếu xóa nội dung, thế hệ đồng ý, thu hồi và quyền gửi đã dùng sau thời điểm sao lưu. [Kiểm tra phục hồi](../../../tests/integration/test_advice.py) bao gồm xóa đúng phiên, bảo toàn câu trả lời phiên khác và giữ nguyên số lần gửi. Xem [quy trình M9](../agents/README.md).

## M10 · Lịch sử và xóa

1. Sau khi sao lưu, chạy `uv run --locked alembic upgrade head` đến [0010](../../../migrations/versions/0010_history.py). Chạy lại [grant_runtime](../../../scripts/grant_runtime.py) cho hai role riêng theo [quy trình](../verification/README.md). Runtime không có quyền DELETE trực tiếp trên assessment hay sửa sổ gửi. Sau restore không ACL, cấp lại quyền để thu hồi quyền thực thi hàm mặc định trước khi cho phép kết nối.
2. [Dịch vụ](history.py) giới hạn ở chủ hiện tại và cửa sổ 30 ngày. Cùng thời điểm thì phân trang bằng UUID giảm dần. Khi xóa một lượt, khóa theo chủ và lượt, chuyển các biên nhận liên quan sang DELETED ít nhất 90 ngày rồi xóa phiên, lời khai, hướng dẫn, nhãn, căn cứ, P1 và bản chụp không dùng chung. Dấu xóa giữ UUID chủ, lượt, phiên và thời gian. Sổ gửi cùng audit được giữ. Dữ liệu góp ý đã tách chủ và mã lượt chỉ giữ loại cùng nhóm đối tượng. Phiên phát PURGE độc lập.
3. Dọn tệp dựa trên UUID bản chụp tại `app.object_purge`. Không mở đường dẫn do người dùng cung cấp. API thử xóa ngay sau khi giao dịch xóa riêng lẻ đã commit. Lỗi xóa vật lý hoặc mất kết nối trước ACK vẫn để lại việc cho worker. 204 xác nhận lượt đã bị xóa trong DB. Kiểm tra hàng đợi để xác nhận tệp đã được dọn. Cả API và worker phải cùng trỏ đến kho riêng ban đầu. Vẫn chạy worker [hạn HTML tối đa 7 ngày](../snapshots/cleanup.py).
4. Xóa hàng loạt đóng băng danh sách UUID của chủ có thể thấy tại thời điểm nhận yêu cầu. Tác vụ không lấy thêm lượt mới. Worker lấy việc bằng `SKIP LOCKED` và commit từng bước. Chỉ báo COMPLETE khi đã xử lý hết đích và yêu cầu dọn tệp. Xóa hết hạn sau 30 ngày dùng chung đường xóa vật lý. Không chờ worker để chặn đọc lượt quá hạn.
5. Chạy `uv run --locked python -m phisinglenai.verification.cleanup` mỗi giờ, khi khởi động và trước phục vụ bản phục hồi. Cấu hình `CLEANUP_DATABASE_URL` và `SNAPSHOT_ROOT`. Mỗi đợt có tối đa 100 bước lịch sử. Theo dõi `history_steps`, `objects`, `object_errors`. Lỗi tệp trả mã thoát khác 0. Kiểm tra đúng mount và quyền của tiến trình rồi chạy lại. Không tự xóa hàng đợi. Sau restore, đối chiếu cả yêu cầu xóa và sổ chi tiêu phát sinh sau bản sao, chạy lại các yêu cầu thiếu trước khi phục vụ. Nếu phải quay lui, dừng ghi và phục hồi DB và kho từ bản sao đã kiểm chứng ở môi trường riêng.

Kiểm tra hàng đợi bằng tài khoản vận hành có quyền đọc. Chạy lại worker nếu đầy đợt hoặc còn việc.

```sql
SELECT state, count(*), sum(pending_count) FROM app.deletion_job GROUP BY state;
SELECT count(*) AS pending_files FROM app.object_purge;
```

[Kiểm thử nâng cấp, đồng thời, TTL và restore](../../../tests/integration/test_history.py) · [Báo cáo M10](../../../reports/m10-session-history.md)

## PostgreSQL M11

[Migration 0011](../../../migrations/versions/0011_operations.py) nối tiếp 0010. Tách role API, bộ thu và dọn dữ liệu. Chạy lại [lệnh cấp quyền](../../../scripts/grant_runtime.py) sau nâng cấp và sau khôi phục, trước khi mở kết nối ứng dụng. API chỉ đọc bản chiếu audit và bằng chứng thẩm định. Chỉ đầu mối tin cậy ghi biên bản kiểm lại, cấp phiếu và nhập hồ sơ chất lượng. Mỗi môi trường dùng một DB riêng.

[Thiết lập và vận hành](../observability/README.md) · [Kết quả thử nâng cấp, khôi phục và phân quyền](../../../reports/m11-monitoring.md)
