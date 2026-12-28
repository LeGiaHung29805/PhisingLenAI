# M3 · Điều phối đánh giá website

[Tổng quan](../../../docs/KE_HOACH_TICH_HOP.md) · [HTTP](../api/README.md) · [Ảnh chụp](../snapshots/README.md) · [PostgreSQL](../persistence/README.md) · [Truy vết](../observability/README.md)

M3 kiểm tra đường đi từ yêu cầu HTTP tới P1 trên PostgreSQL bằng adapter xác định trong bộ test. Ứng dụng mặc định không nạp mô hình, nguồn tri thức hoặc dữ liệu giả. Khi chưa có bộ suy luận, yêu cầu phân tích hợp lệ có quyền nhận 503. Yêu cầu đọc và phát lại có thể trả kết quả M3 đã ghi ngay cả khi suy luận không khả dụng.

## Trình tự

1. [Route](../api/routes/assessments.py) xác thực bearer, quyền USER và quota. Batch tính từng mục, kể cả mục lỗi. Mỗi mục có trace riêng, khóa riêng và vị trí tính từ 0. Khóa chống lặp của mục cùng phạm vi với yêu cầu đơn.
2. [Orchestrator](service.py) chuẩn hóa URL và lấy hash của payload có URL chuẩn, hash HTML hoặc UUID tham chiếu, cùng cờ diễn giải. Hash URL trong snapshot phục vụ kiểm tham chiếu. Không lưu query, path hay HTML trong log. `include_explanation` là một phần của khóa nội dung, chưa kích hoạt gọi LLM.
3. [Claim](../persistence/idempotency.py) theo chủ, thao tác `analyze` và khóa. Cùng nội dung đã hoàn tất thì đọc lại. Đang chạy trả 409 kèm `Retry-After`. Khác nội dung trả 409, chủ phát lại khóa đã xóa trả 410. Sau khi mất phản hồi, giữ nguyên khóa và payload. Không tạo khóa mới để giải quyết timeout.
4. URL không kèm HTML chạy B1. HTML khả dụng được phân tích ngoại tuyến, không mở URL hay chạy mã trang. Với `snapshot_ref` chỉ dùng UUID của bản gốc còn hạn, cùng chủ và đúng URL. Xác nhận SHA-256 trước khi đọc, kiểm lại khi ghi và không kéo dài hạn gốc. HTML trên 2 MiB bị bỏ, toàn request trên 4 MiB bị chặn trước parse.
5. [Ghim phiên bản](../assessment/service.py) trong giao dịch đọc ngắn. Giữ định danh gói, hash, schema, extractor, calibration, KB, bộ câu hỏi và revision. B3 cần 62 biến hữu hạn. Nếu thiếu phiên bản, lỗi tính hoặc hết ngân sách B3, thử B1 với 28 biến URL khi còn thời gian. Không ghi điểm từ B0. Kết quả sai ID, sai gói hoặc xác suất không hợp lệ làm dừng lượt.
6. [Kiểm căn cứ](../evidence/service.py) trên giá trị tại locator của cùng snapshot. E-ID chỉ được cấp khi đối chiếu được. Không có locator thì lưu mã lý do, thiếu căn cứ hoặc mô hình nhãn thì ABSTAIN và điểm null. Mâu thuẫn giá trị hoặc snapshot trả 503. [Chọn tuyến](../assessment/policy.py) theo P1 gốc.
7. Lưu HTML dùng được ở kho riêng trước giao dịch ghi. Kiểm quyền, lease, thế hệ, nguồn tham chiếu, hash tệp, trạng thái và phiên bản triển khai trước khi hoàn tất. Cùng giao dịch ghi snapshot, assessment, nhãn, bằng chứng, manifest, `assessment_committed` và COMPLETE. Lỗi hủy giao dịch và để lại trace riêng. Worker dọn tệp mồ côi sau khoảng chờ để tránh xóa dữ liệu khi chưa biết kết quả commit.
8. Đọc lại từ DB theo chủ. `trace_id` trong DTO là mã gốc, `X-Trace-Id` là lần gọi hiện tại. P2 luôn null. [M7](../verification/README.md) đọc thêm phiên của đúng chủ và lọc nguồn mất hiệu lực. Hướng dẫn cuối phiên là mẫu cục bộ. Bản ghi trước 0004 thiếu manifest không có đủ thông tin để khôi phục phiên bản nên trả 503.

## Phạm vi thực nghiệm

- [Giao diện suy luận](../inference/registry.py) nhận bản chụp, cấu hình đã ghim, URL riêng, vector theo đúng thứ tự và mặt nạ thiếu giá trị. Mỗi tiến trình giới hạn tám tác vụ tính. Khi hết hạn, tác vụ đang chạy có thể hoàn tất tính toán nhưng không nhận giao dịch hoặc quyền ghi. Mặc định ngân sách một mục là 3 giây, tối đa bằng lease. Sau khi chọn gói, dành 20% phần còn lại cho kiểm chứng và ghi, dành 30% thời gian suy luận cho B1 khi có cả hai. Đây là ngân sách xử lý, chưa phải số đo p95. Chờ pool, truyền HTTP và thời gian commit DB có thể tăng tổng thời gian.
- Chỉ `create_app` với `Settings(env="test")` nhận adapter kiểm thử. Thay biến môi trường không tự tạo mô hình. [M5](../inference/README.md) nạp trọng số thật có kiểm hash tệp và điều kiện chất lượng. [Phát lại 016](../../../reports/m5-inference.md) kiểm cả n-gram và điểm sau hiệu chuẩn. [M6](../evidence/README.md) kiểm SHAP, phép cộng, hiệu chuẩn và E-ID theo từng snapshot. M7 dùng chung revision giữa câu trả lời và khai báo P0. Không mở test ML cuối.
- M3 không chạy worker định kỳ. Đặt `SNAPSHOT_ROOT` trên kho đã kiểm quyền và làm theo [quy trình dọn tệp](../snapshots/README.md). Thiếu kho cho HTML cần lưu thì trả 503. Không truyền dữ liệu thật vào bộ kiểm thử.

## Kiểm chứng

Dùng cụm PostgreSQL thử dùng một lần, cấu hình `CONTEXT_TEST_DSN`. Chạy từ gốc repo.

```powershell
uv sync --locked --group ml
uv run --locked --group ml pytest -q tests/integration/test_orchestrator.py tests/integration/test_assessment_persistence.py
uv run --locked --group ml pytest -q
npm --prefix frontend ci
npm --prefix frontend run test:api
npm --prefix frontend run typecheck
npm --prefix frontend run build
```

[Ca xuyên API và DB](../../../tests/integration/test_orchestrator.py) kiểm sáu biên, sai chủ, HTML, fallback, mất worker, đổi phiên bản và kết quả từng mục. [Ca lưu trữ](../../../tests/integration/test_assessment_persistence.py) kiểm quyền, nâng cấp, khôi phục và bất biến. [Ca HTTP](../../../tests/api/test_assessment_routes.py) kiểm lỗi đơn và lô. Kiểm tra CI trước khi đánh giá nhánh.
