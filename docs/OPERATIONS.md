# Quy trình vận hành và khôi phục M12

[Biên bản kiểm thử](../reports/handover-acceptance.md) · [Chạy lại](specs/002-hax-postgresql-handover/quickstart.md) · [Cấu hình](CONFIGURATION.md) · [Sự cố và quyền](../src/phisinglenai/observability/README.md)

Áp dụng cho schema 0012. Mỗi môi trường có một DB, một kho snapshot riêng và bộ bí mật riêng. Mọi lệnh chạy từ gốc dự án. Các vai trò PostgreSQL phải được tạo trước. Không gắn login chủ sở hữu vào máy chủ API. Giữ bản triển khai trong môi trường thử đến khi các điều kiện trong [mục 5](KE_HOACH_TICH_HOP.md) có bằng chứng.

## Triển khai có thể quay lui

1. Ghi SHA, phiên bản frontend, revision DB, mã kho và bộ câu hỏi, bundle, policy, checksum, thời điểm UTC, người thực hiện và người kiểm. Khóa ghi, chờ yêu cầu đang xử lý, dừng thay đổi quyền và xuất dữ liệu. Sao lưu trước migration.
2. Trong tiến trình triển khai, cấp riêng `MIGRATION_DATABASE_URL`. Bốn login bên dưới không sở hữu bảng, không thừa kế quyền của nhau. Cấp lại sau restore không ACL. Kiểm quyền [dọn snapshot](../src/phisinglenai/snapshots/README.md) riêng.

```powershell
uv sync --locked --group ml
uv run --locked --group ml alembic upgrade head
uv run --locked --group ml alembic current
uv run --locked --group ml python -m scripts.grant_runtime --role pla_api
uv run --locked --group ml python -m scripts.grant_runtime --role pla_observer --observer
uv run --locked --group ml python -m scripts.grant_runtime --role pla_cleanup --cleanup
uv run --locked --group ml python -m scripts.grant_runtime --role pla_collection --collection
```

3. Xác nhận `0012`. Trong tiến trình API chỉ cấp `DATABASE_URL` của runtime, `APP_ENV`, issuer, audience, JWKS, kho snapshot riêng có ACL và thư mục model chỉ đọc. Cấu hình theo [biến môi trường](../.env.example). Tắt log truy cập thô ở API và proxy, tắt SQL echo. Giữ khóa và DSN ngoài frontend. Dùng HTTPS, OIDC Code + PKCE và kiểm tra đường chuyển hướng theo môi trường.
4. Chạy `uv run --locked --group ml uvicorn phisinglenai.api.main:app --no-access-log --workers 2`. Hai worker phải nhìn thấy cùng DB và kho tệp. Trừ dự phòng vận hành trước khi chia giới hạn kết nối cho các pool. Từng worker giới hạn 8 việc tính toán, tối đa 16 luồng chờ lấy chỗ. Hết thời hạn trả lỗi có kiểm soát. Không tự gửi yêu cầu mới khi mất phản hồi.
5. Kiểm `GET /api/v1/phishing/health` và `/api/v1/phishing/ready`. Dùng hai tài khoản thử, cùng khóa phải đọc lại đúng kết quả, chủ khác nhận 404. Gỡ cấu hình bundle trong môi trường thử phải thấy 503 trước P1 và tra được bước lỗi. Không cho gói `RESEARCH_ONLY` phục vụ thật. Đối chiếu màn hình, nguồn, vết, audit và số gửi trước khi cấp lưu lượng.
6. Nếu lỗi ngay sau phát hành, dừng mở rộng, trả lưu lượng về bản tương thích đã xác minh. Việc quay lại KB/bundle dùng lệnh quản trị có revision, audit và phiếu phù hợp. Phiên cũ vẫn dùng bản ghim và luôn kiểm thu hồi. Không downgrade schema tại chỗ hoặc khôi phục chồng DB đang ghi.

## Giám sát độc lập với API

Chạy dưới `OBSERVER_DATABASE_URL` trong tiến trình riêng. Thay `test` bằng đúng môi trường. Mặc định chạy một lần. Chọn một cơ chế lập lịch. Dùng một supervisor cho vòng lặp hoặc lịch gọi một lần mỗi phút. Không chạy cả hai cùng lúc.

```powershell
uv run --locked --group ml python -m phisinglenai.observability.worker --env test --cycles 0 --interval-seconds 60
```

Ở một tiến trình kiểm tra độc lập, gọi định kỳ và chuyển mã thoát bất thường cho người trực.

```powershell
uv run --locked --group ml python -m phisinglenai.observability.worker --env test --check
```

| Tín hiệu | Xử lý |
|---|---|
| `OK` | Heartbeat mới, lần thu đủ. Kiểm thêm `firing` và sự cố chưa đóng. |
| `STALE` | Thiếu heartbeat, quá 300 giây hoặc lệch tương lai quá 5 giây. Kiểm đồng hồ, kết nối và tiến trình. |
| `PARTIAL` | Có vùng thiếu dữ liệu. So khớp đầu vào, terminal, context và mốc trễ. Không ghi nhận hệ thống khỏe từ số liệu đó. |
| `FAILED` hoặc mất kết nối | Giao dịch thất bại không gia hạn heartbeat. Kiểm quyền, khóa, dung lượng, timeout. Cảnh báo cả khi tiến trình im lặng. |

`--check` chỉ đọc, trả mã khác 0 nếu thiếu, cũ, không đủ hoặc lỗi. `--cycles N` với N dương trả mã khác 0 nếu một vòng lỗi, dù vòng sau phục hồi. Khoảng cho phép 10–240 giây. Vòng liên tục cần supervisor theo dõi stdout đã lọc và kiểm tra ngoài tiến trình. Không tự cài lịch hay đích thông báo. Chỉ cấu hình đồng thời `OPS_PRICED_MODEL` và `OPS_DAILY_BUDGET` khi đơn vị và giá được xác minh. Không quy giá chưa biết về 0.

- Tra theo mã yêu cầu của lần bị lỗi, giới hạn đúng môi trường, mục đích, chủ thể hoặc trace gốc. Phiếu lấy từ [quy trình cấp quyền](../src/phisinglenai/observability/README.md). Không ghi phiếu, JWT, khóa lặp, URL, HTML, prompt, tên người hoặc nội dung phản hồi vào log. Thu hồi khi đổi quyền. Kiểm cả audit từ chối.
- Nếu lộ dữ liệu, sai chủ, gửi trùng, sai căn cứ hoặc dùng nguồn đã thu hồi, cô lập thành phần, ngừng EXPLAIN/RAG liên quan, bảo toàn biên nhận đã che. Không chạy lại suy luận để tra cứu. Theo dõi lượt đã dành, đã cam kết, đã gửi và chưa rõ độc lập. Không giải phóng quyền gửi khi chưa rõ kết quả.
- Dùng [quy trình M11](../reports/m11-monitoring.md) để tiếp nhận, giảm thiểu, kiểm lại và đóng. P0/P1 cần xác nhận độc lập đúng sự cố sau giảm thiểu và đủ cửa sổ quan sát. Không dùng bài chạy M12 làm xác nhận của AUDITOR.

## Dọn và sao lưu

- Worker dọn phiên dùng `CLEANUP_DATABASE_URL` và `SNAPSHOT_ROOT` đúng kho. Chạy mỗi giờ, khi khởi động và trước phục vụ bản phục hồi. Theo dõi hàng đợi, số lỗi tệp và số lần thử. Tách job dọn HTML theo [quyền snapshot](../src/phisinglenai/snapshots/README.md) với `SNAPSHOT_CLEANUP_DATABASE_URL`. Theo dõi số lô chạm trần và chạy tiếp nếu còn tồn đọng.

```powershell
uv run --locked --group ml python -m phisinglenai.verification.cleanup
uv run --locked --group ml python -m scripts.ops_access cleanup --batches 10
uv run --locked --group ml python -m phisinglenai.snapshots.cleanup --limit 100
```

- Lưu DB và kho đối tượng tại cùng mốc nhất quán. Ghi UTC, WAL LSN, revision, kiểm tổng, danh mục tệp và quyền. Bảo vệ bản sao bằng mã hóa, kiểm soát truy cập, hạn lưu và bản sao tách biệt. Không lưu trong Git hay artifact CI. Với DB đã dừng ghi và service libpq được cấp riêng, có thể dùng `pg_dump --format=custom --no-acl --file=handover.dump --dbname=service=pla_frozen` vào thư mục bảo mật mới. Muốn phục hồi theo thời điểm phải chuẩn bị base backup và chuỗi WAL hợp lệ riêng.
- Đồng bộ sổ xóa, yêu cầu xóa theo cutoff, thu hồi quyền, phiếu, consent, khóa lặp, sổ gửi và trạng thái nguồn tới nơi độc lập trước khi chấp nhận mất bản chính. Nếu thiếu đoạn sau bản sao, không mở lại lưu lượng. Bản sao cũ có thể chứa dữ liệu trước khi xóa. Áp lại toàn bộ thay đổi đến mốc chốt trước khi cho phép đọc.

## Diễn tập khôi phục

1. Đánh dấu thời điểm sự cố, khóa cả tác vụ nền và lưu lượng. Chọn bản đã kiểm tra. Phục hồi vào DB rỗng cách ly, không có kết nối từ người dùng hay nhà cung cấp. Với dump logic dùng `pg_restore --exit-on-error --no-owner --dbname=service=pla_isolated handover.dump`. Khôi phục kho tệp riêng tương ứng. Cấp lại quyền tối thiểu. Đối chiếu schema và các phiên bản đã ghim.
2. Áp WAL hoặc phát lại thay đổi đã được xác minh qua quy trình nghiệp vụ. Giữ nguyên cutoff của yêu cầu xóa, không xóa lượt tạo sau cutoff. Chạy dọn đến khi job hoàn tất và xác nhận tệp đã biến mất. Đối soát kho vật lý độc lập, kể cả tệp mồ côi. Thu hồi phiếu còn sống, vô hiệu hóa tệp xuất cũ, đối chiếu lượt gửi treo với bên nhận. Không tự sửa sổ để vượt kiểm tra.
3. Đóng băng bản tham chiếu đã cập nhật đến cùng mốc. Cấp riêng `REFERENCE_READONLY_URL` và `RESTORE_READONLY_URL` cho hai DB khác nhau với quyền SELECT cần thiết. Chạy `uv run --locked --group ml python -m scripts.verify_restore`. [Công cụ](../scripts/verify_restore.py) chỉ xuất tên nhóm sai lệch và chặn. Thiếu tham chiếu đáng tin cậy, bất kỳ lỗi đọc, `BLOCKED` hoặc mã thoát khác 0 đều phải giữ cách ly.
4. `MATCH` chỉ xác nhận 23 nhóm trường được chọn và 8 điều kiện chặn trong DB. Công cụ không áp WAL, không sửa dữ liệu, không kiểm toàn bộ nội dung tệp, ACL, cấu hình SSO, tính đầy đủ audit hoặc hóa đơn. Kiểm các mục này riêng. Chạy lại ca chéo chủ, quyền cũ, 410 sau xóa, thu hồi nguồn, replay và kiểm tra heartbeat rồi mới xin mở lại.
5. Ghi RPO bằng khoảng cách từ thời điểm sự cố đến giao dịch cuối khôi phục được. Ghi RTO từ sự cố tới khôi phục dịch vụ đã kiểm chứng. Ghi người kiểm, dấu thời gian, dữ liệu mất và điều kiện quay lui. Thời gian chạy pytest không đại diện cho hai chỉ số này.

Xem [cách chạy worker kiểm tra nguồn và tạo mẫu](../reports/cards-collection.md). Dừng lịch và chờ hết lượt đang giữ trước khi sao lưu hoặc phục hồi.
