# Giám sát yêu cầu và vận hành M11

[Thiết kế tích hợp](../../../docs/DEVELOPMENT.md) · [Hợp đồng 002](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Kiểm thử](../../../tests/unit/test_observability.py)

## Vòng đời

1. Tạo một `Telemetry(engine, env)` cho mỗi ứng dụng. Trước xác thực, middleware gọi `start(operation)` đúng một lần. `trace_id` là UUID máy chủ trả trong `X-Trace-Id`. Thuộc tính `.hex` của UUID biểu diễn cùng 16 byte cho OpenTelemetry. Mỗi lần xử lý có `attempt_id` riêng và dãy sự kiện `seq` bắt đầu từ 1. Hai mốc nhận và kết thúc dùng chung span gốc. Mỗi lần kiểm quyền và khóa lặp tạo span con.
2. Ghi `access(allowed)`, `idempotency(claim)` nếu thực sự có bước đó. Sau khi xác minh chủ tài nguyên, gọi `link_root(original_trace_id)` để liên kết với lần tạo assessment. Các mốc trước đó giữ root trống. Chỉ lưu tên thao tác hữu hạn, mã quyết định, trạng thái và thời lượng. Không truyền đường dẫn, khóa lặp, header, token, câu người dùng hay tham số SQL.
3. Gọi `finish(status_code, reason_code=...)` trong `finally` qua thread pool sau khi giải phóng giao dịch nghiệp vụ. Gọi lặp không tạo thêm sự kiện cuối. Lệnh đồng bộ này đo thời gian HTTP bằng đồng hồ đơn điệu và ghi các mốc vào `app.trace_event` bằng giao dịch riêng. Dùng `persist=False` cho health để phép thử tiến trình không phụ thuộc PostgreSQL. Khi không cấu hình engine, chỉ có log và chỉ số bộ nhớ.
4. Mỗi mốc ghi một dòng JSON đã lọc ra stdout. Khi ghi PostgreSQL lỗi, tìm `TRACE_WRITE_FAILED` theo trace và xem `trace_failures`. Lỗi stdout tăng `log_failures`. Nếu tiến trình chết trước `finish`, chuỗi log có thể thiếu terminal. Không suy timeout từ phần thiếu. Tắt access log chứa đường dẫn thô ở ASGI và proxy, không bật SQL echo. Các mốc xác nhận commit P1, kiểm toán đặc quyền và outbox cần đi cùng giao dịch nghiệp vụ riêng của chúng.

## Giám sát M3

Mỗi mục lô có trace riêng với `batch_trace_id` và `item_index` trong sự kiện đầu. Không cộng lượt HTTP của lô vào số mục. Kiểm `snapshot_checked`, `bundle_selected`, `inference_finished`, `evidence_checked` và `route_decided` để xác định bước lỗi.

`assessment_committed` chỉ được ghi trong giao dịch nghiệp vụ. Nếu rollback, seq dành cho nó có thể trống. Đối soát bằng DB vì log stdout không có mốc commit này. Khi mất phản hồi sau commit, một lần thử có thể kết thúc HTTP 503 dù P1 đã được lưu. Phát lại cùng khóa sẽ liên kết về trace gốc.

## Đọc nội bộ

- `telemetry.lookup(trace_id)` nhận UUID, truy vấn tối đa 100 mốc của cùng môi trường và schema 1, sắp theo attempt và seq. PostgreSQL cấp `ingested_at`. Dữ liệu sai danh sách trường cho phép bị từ chối. [M4](../api/routes/traces.py) kiểm quyền, ghi audit và chỉ công bố các trường cần thiết của một trace. M11 bổ sung tìm kiếm, phân trang và Dashboard qua các API có kiểm quyền. Không có kết nối là lỗi, không phải kết quả rỗng.
- `telemetry.metrics.snapshot()` trả số liệu tích lũy riêng từng tiến trình. Theo dõi số lượt, tổng ms và histogram cộng dồn theo tên thao tác và nhóm HTTP, tối đa 5 nhóm trạng thái cho mỗi tên trong `OPERATIONS`. Mốc `150` tính cả lần đúng 150 ms, `+Inf` bằng tổng lượt. Khi tổng hợp, cộng chênh lệch từng bucket của các worker cùng môi trường trong cửa sổ đo và xử lý reset khi restart. Đây là thời gian đến khi kết thúc xử lý yêu cầu. Chỉ số đến commit P1 sử dụng mốc giao dịch riêng.
- [Bộ thu thập](worker.py) chạy một chu kỳ mỗi lần gọi. [Giao diện vận hành](../../../frontend/src/features/admin/README.md) đọc từ API nội bộ. Cần bố trí lịch chạy bên ngoài ứng dụng và giám sát độc lập khi triển khai.

Chạy `uv run --locked pytest tests/unit/test_observability.py`. Đặt `CONTEXT_TEST_DSN` trỏ tới cụm PostgreSQL dùng một lần có quyền tạo database để chạy phép kiểm rollback và đọc lại. Không dùng cơ sở dữ liệu vận hành.

## M6 · Theo dõi giải thích

Sự kiện `evidence_checked` ghi thời gian tính và đối chiếu bằng chứng bằng mili giây. Mã `NO_VERIFIED_EVIDENCE` đánh dấu lượt không có E-ID. `ADDITIVITY_FAILED`, `XAI_TIMEOUT` và `XAI_UNAVAILABLE` ghi lỗi ở bước này, trong khi `request_finished` vẫn có thể là 200 nếu P1 hợp lệ và đã lưu kết quả hạn chế. Kiểm riêng mã `UNAVAILABLE` khi chặn kết quả mâu thuẫn. Không ghi dấu hiệu, URL, số đo, trọng số hoặc mã E-ID vào log.

## Khởi tạo M11

[Điều kiện triển khai](../../../docs/DEVELOPMENT.md) · [Migration 0011](../../../migrations/versions/0011_operations.py) · [Cấp quyền](../persistence/grants.py) · [Bàn giao](../../../reports/m11-monitoring.md)

Dùng một DB riêng cho mỗi môi trường. Một số bảng nghiệp vụ từ M1–M10 không có cột môi trường. Tham số `env` chỉ giới hạn các dòng đã được gắn môi trường. Không dùng nó để chia nhiều khách hàng trên cùng DB.

1. Dừng ghi, lưu bản sao có kiểm tra và chuẩn bị sổ xóa sau thời điểm sao lưu. Thử khôi phục trên DB cách ly trước khi đổi môi trường đang dùng.
2. Tạo riêng các login PostgreSQL cho API, dọn dữ liệu và quan sát. Các tên dưới đây là ví dụ. Dùng tài khoản không sở hữu bảng, không thừa kế vai, không có quyền tạo đối tượng hoặc đọc schema nghiên cứu. Các vai SUPPORT, AUDITOR... là quyền ứng dụng trong DB.
3. Trong shell của người quản lý migration, cấp `MIGRATION_DATABASE_URL` từ kho bí mật. Chạy từ gốc repo, dùng lockfile. Cấp lại quyền sau nâng cấp và sau restore, đặc biệt khi khôi phục không kèm ACL.

```powershell
uv sync --locked --group ml
uv run --locked alembic upgrade head
uv run --locked alembic current
uv run --locked python -m scripts.grant_runtime --role pla_api
uv run --locked python -m scripts.grant_runtime --role pla_cleanup --cleanup
uv run --locked python -m scripts.grant_runtime --role pla_observer --observer
```

4. Kiểm `alembic current` trả `0011`. Không đưa DSN của owner vào API, frontend, bộ thu hay worker dọn. Tách `DATABASE_URL`, `CLEANUP_DATABASE_URL` và `OBSERVER_DATABASE_URL` theo tiến trình. Không xuất DSN vào log. API phải dùng cùng `env` với bộ thu.
5. Trong tiến trình có `OBSERVER_DATABASE_URL` chạy một chu kỳ. Ví dụ dùng môi trường thử.

```powershell
uv run --locked python -m phisinglenai.observability.worker --env test
```

Từ M12, có thể dùng `--cycles 0 --interval-seconds 60` trong supervisor riêng. Dùng `--check` ở tiến trình khác để phát hiện mất heartbeat hoặc thiếu dữ liệu mà không gia hạn heartbeat. Đọc [quy trình vận hành](../../../docs/OPERATIONS.md).

Các cửa sổ tỷ lệ kết thúc trước thời điểm thu 30 giây để nhận mốc kết thúc đang trên đường ghi. Đồng hồ heartbeat, hàng đợi, chi phí ngày và truy vấn vi phạm khẩn cấp theo thời điểm nhập vẫn theo giờ thu thực. Cảnh báo từ kênh xác nhận trực tiếp mở ngay trong giao dịch báo sự cố. Mỗi lần chạy kiểm tra khóa advisory theo môi trường, tính chỉ số, upsert tín hiệu, cập nhật sự cố và ghi heartbeat trong một giao dịch. Nếu chết giữa chừng, lần chốt trước vẫn còn hiệu lực. Nên gọi mỗi phút từ bộ quản lý tiến trình. Không có vòng lặp nền khi khởi động API. Thiếu heartbeat, trễ trên 300 giây hoặc đồng hồ DB lệch tương lai quá 5 giây thì hiện STALE. Phải có giám sát ngoài tiến trình khi chính bộ thu ngừng. Nếu biết đơn giá, khai báo cả `OPS_PRICED_MODEL` và `OPS_DAILY_BUDGET` cùng đơn vị chi phí của một model. Để trống cả hai nếu không xác định được đơn vị. Cấu hình thiếu một trong hai, ngân sách không dương hoặc không hữu hạn khiến lệnh dừng với `OPS_COLLECTION_FAILED`. Không dùng giá trị tổng hợp này để suy ra đơn vị tiền tệ.

## Cấp, thu hồi phiếu và ghi nhận vi phạm

Dùng [công cụ nội bộ](../../../scripts/ops_access.py) của người phụ trách danh tính trong terminal riêng, có `MIGRATION_DATABASE_URL`. Phải xác minh người nhận, vai, môi trường và phạm vi trước. Không cho phép tự cấp phiếu qua HTTP. Thay các biến UUID trong ví dụ bằng mã nội bộ đã đối chiếu. Lệnh cấp in mã phiếu một lần sau commit. Không chuyển stdout vào hệ thống log. Chỉ chuyển mã qua kênh bí mật đến đúng người.

```powershell
uv run --locked python -m scripts.ops_access issue --env test --actor $supportId --role SUPPORT --purpose SUPPORT_CASE --root $rootId --minutes 20
uv run --locked python -m scripts.ops_access issue --env test --actor $supportId --role SUPPORT --purpose SUPPORT_CASE --subject $subjectId --minutes 20
uv run --locked python -m scripts.ops_access issue --env test --actor $supportId --role SUPPORT --purpose INCIDENT
uv run --locked python -m scripts.ops_access issue --env test --actor $releaseId --role RELEASER --purpose INCIDENT
uv run --locked python -m scripts.ops_access issue --env test --actor $auditorId --role AUDITOR --purpose AUDIT
uv run --locked python -m scripts.ops_access revoke --env test
```

- Phiếu gắn nguyên trạng với principal, revision, vai và môi trường. Mặc định 30 phút, cho phép 1–1.440 phút. Lệnh revoke đọc mã ẩn. Đổi quyền hoặc trạng thái làm mất hiệu lực phiếu và token đặc quyền đã cấp trước đó. Đăng nhập lại với token có `iat` sau thay đổi. Token có độ phân giải một giây.
- SUPPORT_CASE ràng buộc đúng một trace gốc và nhánh con, hoặc một tài khoản theo UUID. Không chuyển phiếu tài khoản sang đọc trace. INCIDENT cấp cho SUPPORT để điều tra rộng và nhận xử lý. RELEASER chỉ dùng phiếu INCIDENT của chính vai đó để cô lập, giảm thiểu, đóng. AUDITOR dùng AUDIT hoặc QUALITY_REVIEW để xem trace, chỉ AUDIT để đọc nhật ký và xuất. Biết một UUID không cấp quyền.
- Gửi phiếu trong `X-Ticket-Ref` và mục đích trong `X-Access-Purpose`. Không ghi query hay header thô vào log. Kiểm quyền lần nữa lúc trả dữ liệu hoặc thực hiện lệnh. Thao tác quản trị thất bại nếu thiếu audit. Trường hợp chính kho audit mất kết nối, log ngoài DB chỉ ghi mã thao tác lỗi đã che và mã truy vết.
- Với một phát hiện đã xác minh từ hệ thống khác, dùng mã đóng trong [alerts.py](alerts.py). Ví dụ diễn tập chỉ trên DB thử riêng.

```powershell
uv run --locked python -m scripts.ops_access violation --env test --rule REVOKED_SOURCE_USED
uv run --locked python -m scripts.ops_access attest --env test --action SMOKE_RAG --reviewer $auditorId --sha256 $proofDigest
```

Lệnh thứ nhất tạo sự cố P0 ngay trong giao dịch của bên báo. Không cần chờ đủ lưu lượng. Lệnh thứ hai ghi nhận hash của biên bản đã được AUDITOR thẩm định, trả mã để đối chiếu. Phải giữ bản gốc bên ngoài repo và kiểm lại nội dung trước khi nhập. Hash hoặc quyền chạy lệnh không chứng minh con người đã thực hiện ca kiểm. Không tạo xác nhận rỗng. Dùng `SMOKE_EXPLAIN` cho diễn giải. Với sửa hạ tầng, chỉ cấp chứng cứ cho đúng sự cố đã được nhận. Ví dụ sau đây dùng mã sự cố và SHA-256 của biên bản đã được duyệt.

```powershell
uv run --locked python -m scripts.ops_access attest --env test --action OPS_REPAIR --incident-id $incidentId --reviewer $auditorId --sha256 $proofDigest
```

Chỉ người thẩm định độc lập được xác nhận. Người này phải còn ACTIVE với cùng vai, revision và khác người thực hiện lệnh. Bản ghi audit đơn lẻ không đủ làm chứng cứ. API kiểm thêm bảng `ops_attestation` mà runtime chỉ có quyền đọc. Cô lập chỉ có giá trị khi chức năng vẫn đang tắt. Khi dùng rollback, API kiểm cả tuyến và con trỏ đang phục vụ. Với lỗi cần rà soát độc lập như lộ dữ liệu, API chỉ nhận biên bản gắn đúng mã sự cố. Mã chứng cứ cũ còn trong lịch sử cả khi lỗi tái diễn.

## Đọc vòng đời ngữ cảnh

`POST .../proposals` tạo bản xem trước. Chỉ yêu cầu mới trả 201 được tính. `POST .../confirm` trả biên nhận revision. Xác nhận có thể đóng phiên trong khi nội dung tư vấn chỉ xuất hiện khi ứng dụng tải lại kết quả. Vì vậy phải tách bốn mốc sau.

1. **Đề xuất**. Trong lúc còn chờ, bảng nghiệp vụ giữ thêm `ops_attempt_id`. Sau khi đóng, `ops_proposal_close` lưu mã lần thử, thời hạn, thời điểm đóng và trạng thái. Bản ghi giám sát không giữ mã đề xuất, mã lựa chọn hoặc nội dung. Worker chỉ được đọc bốn cột của view `ops_proposal_lifecycle`. Đề xuất quá hạn được tính ngay khi đọc, kể cả trước chu kỳ dọn. Một bản xem trước bị thay, hủy hoặc mất hiệu lực trước hạn vào nhóm INVALIDATED. Không suy diễn lý do chi tiết.
2. **Ghi dữ kiện**. Đếm lệnh trả lời, kể cả bỏ qua, lệnh xác nhận hoặc xóa có kết quả cuối. Loại phát lại, 401, 403, 429. Theo dõi riêng 5xx và các 4xx còn lại. Mẫu số sửa và rút chỉ gồm xác nhận mới, thay và rút đã ghi. Việc xem trước, bỏ qua hoặc xóa toàn phiên không làm tăng mẫu số này.
3. **Trả tư vấn**. Với phiên đóng bởi xác nhận, lần phản hồi có tư vấn được ghi nhận đầu tiên theo đúng sự kiện và revision chiếm duy nhất một dòng `ops_context_reply`. Khóa duy nhất do PostgreSQL giữ ngăn hai tiến trình cùng tính khi GET và nối lại chạy đồng thời. Không có truy vấn này trong đường gửi model. Phát lại và đọc lại vẫn có trace nhưng không tăng số tư vấn mới. Việc ghi nhận cho biết API đã tạo phản hồi thành công, không chứng minh người dùng đã đọc.
4. **Hết hiệu lực**. Sau xóa hoặc hết phiên, gỡ liên kết từ dòng đối soát đến sự kiện và xóa tham chiếu quyết định. Mã lần thử phục vụ chống đếm trùng cho đến hết vòng lưu 30 ngày. Thu hồi trước lần đọc đầu phải trả hướng dẫn chung và không có trích dẫn cũ. Đã trả trước khi thu hồi thì chỉ tính phản hồi sau đó là xem lại.

Tỷ lệ xác nhận bằng số đã nhận trên tổng đã nhận và đang chờ, theo lúc tạo đề xuất. Tỷ lệ hết hạn chia cho số đề xuất có trạng thái xác định. Lệnh ghi và tư vấn theo lúc nhận yêu cầu của từng lệnh. Nếu một đề xuất thiếu trạng thái, `context.missing` tăng, API báo PARTIAL và bộ thu không dùng cửa sổ đó làm bằng chứng phục hồi. Không có mẫu số thì trả `null`. Số liệu còn có thể đổi khi có đề xuất đang chờ. Xem [kiểm thử vòng đời](../../../tests/integration/test_agentops.py) và [đối chiếu replay](../../../reports/m11-monitoring.md#replay-016).

## Xử lý cảnh báo

| Tín hiệu | Khi mở | Cách xử lý đầu tiên |
|---|---|---|
| P0 | Sai quyền, sai bằng chứng, đổi P1, lộ dữ liệu, dùng nguồn cấm, gửi lặp, thiếu audit hoặc sự kiện sai giao thức | Ngừng tăng tải. Giữ bằng chứng. Cô lập phần bị ảnh hưởng. Không chặn yêu cầu xóa hợp lệ |
| HTTP_5XX | Trên 1% trong 5 phút, ít nhất 100 phản hồi | Tách lỗi trước P1 và lỗi sau commit, kiểm tra ready, quyền ghi, bundle |
| P95_B1, P95_B3, P95_B4 | Lần lượt trên 150, 500, 800 ms ở hai cửa sổ 5 phút liên tiếp đủ 100 mẫu mỗi tuyến | So thời lượng từng bước, đầu vào và lịch đổi bản. B4 vẫn thử nghiệm |
| DEGRADED_INCREASE | Tăng ít nhất 10 điểm phần trăm so cùng khoảng tuần trước | Kiểm số yêu cầu đầy đủ, HTML, parser và lỗi dự phòng |
| LOOKUP_ERROR, LLM_TIMEOUT | Trên 2% trong số tra cứu đã bật hoặc trên 5% trong số có bằng chứng gửi, ít nhất 50 lượt trong 15 phút | Kiểm index, epoch, hạn nguồn, gateway, phản hồi trễ và trạng thái chưa xác định |
| TRACE_GAPS, COLLECTOR_STALE | Dưới 99% đầy đủ trên ít nhất 100 lượt trong 15 phút hoặc thiếu heartbeat | Đối soát sổ nhận, trace, trễ nhập và stdout đã lọc. Không dựng lại phần bị mất |
| OUTBOX_AGE, PURGE_EXHAUSTED | Hàng đợi quá 300 giây hoặc PURGE hết số lần thử | Kiểm lease, khóa, sổ xóa và kho đối tượng |
| COST_UNKNOWN, DAILY_BUDGET | Hơn 5% thiếu giá trong ít nhất 50 lần có bằng chứng, hoặc chạm 80% hạn mức ngày đã cấu hình | Kiểm từng model và đơn vị. Phí trống chưa phải phí bằng 0 |

Một sự cố mở cho mỗi bộ môi trường, luật, phiên bản chính sách. Các lần báo lặp cách nhau ít nhất 15 phút. Số lần báo trong giao diện là số đợt thông báo đã gộp. Trang sự cố hiển thị trạng thái và chủ xử lý. Bộ thu tự đối chiếu thiếu audit, gửi lặp theo attempt, E-ID lỗi và sai cấu trúc sự kiện. Các vi phạm ngữ nghĩa như dùng nguồn cấm trong một kết quả cần bên phát hiện độc lập báo vào. Tín hiệu không đủ mẫu không chứng nhận phục hồi. Khi thiếu dữ liệu, tín hiệu âm tính không được tích lũy thành cửa sổ phục hồi. Vi phạm P0 có bằng chứng vẫn mở ngay. Đối soát lượt gửi trùng theo gốc trong lịch sử còn giữ, ngay cả khi hai lượt đến trong hai chu kỳ thu khác nhau. Kiểm tra thiếu audit áp dụng từ lúc cài 0011 vì dữ liệu cũ chưa gắn môi trường cho mọi hành động. Một lần đọc lại lệnh KB có cùng khóa được ghi là KNOWLEDGE_REPLAY và không tạo thay đổi thứ hai.

1. SUPPORT nhận sự cố bằng `ACKNOWLEDGED`. Giữ lại mã trace của thao tác. Xác định rule, bản ảnh hưởng, thời gian, n và mã lỗi.
2. RELEASER tắt RAG hoặc EXPLAIN theo đúng phiếu, revision và lý do. Xem `ops_control` và kiểm tra hành vi bằng phiên thử, kể cả tình huống giữ chỗ trước khi tắt. Tắt RAG trả mẫu chung và ngăn sử dụng dữ liệu truy xuất. Không huỷ được yêu cầu đã gửi đi. Không tái gửi nếu vận chuyển chưa xác định.
3. Quay lui bằng cặp KB và bộ câu hỏi, hoặc gói model đã duyệt. Kiểm con trỏ mới, lượt mới, phiên cũ và nguồn thu hồi. Chọn `MITIGATED` kèm mã trace của lần cô lập, quay lui hoặc biên bản sửa đã commit sau lần lỗi gần nhất.
4. Với P0 và P1, chạy lại ca lỗi và ca hồi quy liên quan sau khi khắc phục, ghi nhận phiên bản, kết quả và hash của biên bản. Chỉ sau khi AUDITOR độc lập xác nhận mới ghi `uv run --locked python -m scripts.ops_access attest --env test --action RESOLUTION_CHECK --incident-id $incidentId --reviewer $auditorId --sha256 $proofDigest`. Không dùng người tiếp nhận, khắc phục hoặc đóng vụ việc làm người thẩm định. Dùng mã này khi đóng. Nếu lỗi tái diễn phải kiểm lại sau lần khắc phục mới.
5. Mở lại từng chức năng bằng mã xác nhận smoke đúng chức năng và mới hơn thay đổi gần nhất. Đóng `RESOLVED` sau hai khoảng quan sát đủ mẫu, không chồng lấn, heartbeat còn mới và không thiếu dữ liệu. P0 cần người đóng khác cả người nhận và người giảm thiểu. Vi phạm tái diễn sau giảm thiểu mở lại và xóa chứng cứ đóng cũ khỏi trạng thái hiện tại. Lịch sử chuyển trạng thái được giữ.
6. Mất dashboard đơn thuần không cho phép gọi lại suy luận hoặc bỏ qua kiểm quyền. Nếu PostgreSQL nghiệp vụ mất kết nối thì trả lỗi được kiểm soát, đối chiếu log và khôi phục DB. Chưa có đích thông báo bên ngoài ứng dụng được cấu hình.

## Dọn và khôi phục

Dùng DSN riêng `CLEANUP_DATABASE_URL` cho tài khoản đã nhận `--cleanup`. Chạy theo chính sách dọn, ví dụ mỗi giờ. Lệnh sau xử lý tối đa 10 lô, mỗi lô tối đa 10.000 dòng trace. Khi chạm trần cần kiểm tra tồn đọng và gọi tiếp.

```powershell
uv run --locked python -m scripts.ops_access cleanup --batches 10
```

Trace, mốc nhận, bằng chứng trả lời và giao vận đã che có hạn 30 ngày. Tham chiếu theo phiên còn bị xóa khi phiên bị xóa hoặc chuyển EXPIRED. Con trỏ và tệp xuất tối đa 15 phút. Dữ liệu tệp bị xóa khi tải thành công. Biên nhận lệnh hết vòng lưu sau 24 giờ. API đọc audit giới hạn 90 ngày, không cung cấp xóa audit. Phiếu quá hạn hơn 90 ngày được dọn. Đối soát việc lưu audit, sự cố, sao lưu và xử lý xóa với chủ dữ liệu trước pilot. Chạy thêm quy trình dọn nội dung M7/M10 độc lập.

Không downgrade tại chỗ. Khi cần khôi phục, dừng ghi, đưa bản sao đã kiểm tra sang DB mới, áp dụng sổ xóa phát sinh sau sao lưu và rà lại trạng thái thu hồi, ledger gửi, khóa lặp, phiếu và quyền. Không để bản khôi phục phục vụ phiếu hoặc tệp đã dùng. Kiểm tra chủ tài khoản, ready, ánh xạ phiên bản và ca 503 trước khi chuyển lại lưu lượng.
