# Giám sát yêu cầu HTTP · M2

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

- `telemetry.lookup(trace_id)` nhận UUID, truy vấn tối đa 100 mốc của cùng môi trường và schema 1, sắp theo attempt và seq. PostgreSQL cấp `ingested_at`. Dữ liệu sai danh sách trường cho phép bị từ chối. [M4](../api/routes/traces.py) kiểm quyền, ghi audit và chỉ công bố các trường cần thiết của một trace. Tìm kiếm, phân trang và dashboard thuộc M11. Không có kết nối là lỗi, không phải kết quả rỗng.
- `telemetry.metrics.snapshot()` trả số liệu tích lũy riêng từng tiến trình. Theo dõi số lượt, tổng ms và histogram cộng dồn theo tên thao tác và nhóm HTTP, tối đa 11 × 5 chuỗi. Mốc `150` tính cả lần đúng 150 ms, `+Inf` bằng tổng lượt. Khi tổng hợp, cộng chênh lệch từng bucket của các worker cùng môi trường trong cửa sổ đo và xử lý reset khi restart. Đây là thời gian đến khi kết thúc xử lý yêu cầu, chưa đo riêng thời gian đến commit P1.
- Chưa có collector, dịch vụ cảnh báo, dashboard quản trị hoặc tự động xuất log. Cần kiểm tra phạm vi dữ liệu và lịch lưu giữ trước khi triển khai.

Chạy `uv run --locked pytest tests/unit/test_observability.py`. Đặt `CONTEXT_TEST_DSN` trỏ tới cụm PostgreSQL dùng một lần có quyền tạo database để chạy phép kiểm rollback và đọc lại. Không dùng cơ sở dữ liệu vận hành.

## M6 · Theo dõi giải thích

Sự kiện `evidence_checked` ghi thời gian tính và đối chiếu bằng chứng bằng mili giây. Mã `NO_VERIFIED_EVIDENCE` đánh dấu lượt không có E-ID. `ADDITIVITY_FAILED`, `XAI_TIMEOUT` và `XAI_UNAVAILABLE` ghi lỗi ở bước này, trong khi `request_finished` vẫn có thể là 200 nếu P1 hợp lệ và đã lưu kết quả hạn chế. Kiểm riêng mã `UNAVAILABLE` khi chặn kết quả mâu thuẫn. Không ghi dấu hiệu, URL, số đo, trọng số hoặc mã E-ID vào log.
