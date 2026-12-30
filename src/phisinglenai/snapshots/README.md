# M3 · Ảnh chụp website và thời hạn lưu

[Đặc tả 002, T008](../../../docs/specs/002-hax-postgresql-handover/tasks.md) · [Hợp đồng API](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Kiểm thử](../../../tests/unit/test_snapshots.py)

## Đầu vào và phạm vi đánh giá

- [normalize](normalizer.py) nhận HTTP(S) có hostname hợp lệ. Từ chối userinfo, khoảng trắng, ký tự điều khiển, cổng sai, escape sai và tên miền có cách mã hóa IDNA không thống nhất với bộ trích xuất đã khóa. Giữ path, query và cổng tường minh cho suy luận, loại fragment. Không ghi `canonical` vào log. `display` chỉ có scheme, hostname ASCII và cổng. Giá trị này dùng trong lịch sử của chủ lượt, không dùng làm nhãn metric.
- Chuẩn hóa và eTLD+1 dùng chung [mã trích xuất ngoại tuyến](../features/web.py). PSL đi cùng phiên bản tldextract đã khóa. Ghi phiên bản parser, thư viện IDNA, tldextract và selectolax trên snapshot. Không truy vấn DNS, tải URL, chạy script hay tải tài nguyên trong HTML.
- [parse](parser.py) tính theo byte UTF-8. Chấp nhận đúng 2 MiB. Đầu vào thiếu, trống, vượt giới hạn, chứa NUL hoặc không mã hóa được lần lượt cho `URL_ONLY`, `HTML_EMPTY`, `HTML_TOO_LARGE` hoặc `HTML_INVALID`. Các trường hợp đó không chuyển HTML cho B3. Trần 4 MiB toàn request của API được kiểm tra riêng.
- Với `HTML_INSUFFICIENT`, DOM có dưới 10 phần tử tính cả thẻ Lexbor tự tạo, bỏ qua chú thích. Chỉ áp dụng cho bố cục và văn bản đơn giản. Thẻ a có thể không có đích, về gốc `/` hoặc chỉ trỏ đến một neo `#` trong trang với thuộc tính giới hạn. Mốc 10 theo F07. Bộ phân tích không truy cập đích.
- Nếu văn bản khớp các từ khóa khẩn cấp, nhạy cảm hoặc tên thương hiệu đã định nghĩa trong F07 thì vẫn dùng tuyến HTML. Form, input, base, đường dẫn khác, tài nguyên, script, chuyển hướng, ping, download hoặc thuộc tính xử lý sự kiện cũng giữ tuyến HTML.
- Đoạn thiếu cấu trúc dùng B1 với trạng thái `DEGRADED`. Giữ bản chụp và lý do khi đọc lại. Không suy ra trang an toàn. Xem [đánh giá trên validation](../../../reports/b3-html-coverage.md) và giới hạn của phép thử 129 byte.
- Với `HTML_OK`, bộ phân tích HTML tĩnh chấp nhận các đoạn HTML có thể phục hồi. Cờ `text` chỉ tính phần chữ sau khi loại script, style, noscript và template. Không dùng tiêu đề thô làm đoạn trích công khai. Bộ trích xuất và kho riêng nhận cùng chuỗi HTML ban đầu.
- Orchestrator kiểm chủ, hash URL, hạn dùng và ID của `snapshot_ref`. Tham chiếu công khai là UUID. Không trả đường dẫn riêng hoặc nội dung HTML cho trình duyệt. Không gia hạn dữ liệu gốc bằng thao tác sử dụng lại.

## Kho riêng và phát hành tệp

Đặt `SNAPSHOT_ROOT` là đường dẫn tuyệt đối trên ổ đĩa riêng, ngoài repo và thư mục web. Các tiến trình API và dọn tệp phải cùng thấy một kho tương ứng với **một** cơ sở dữ liệu. Không trỏ môi trường thử vào kho thật. Trên POSIX dùng cùng tài khoản hệ điều hành với thư mục 0700 và tệp 0600. Trên Windows cấu hình ACL chỉ cho tài khoản dịch vụ trước khi khởi chạy. Bật mã hóa ổ đĩa và kiểm soát bản sao lưu ở tầng vận hành. Kho cục bộ chưa hỗ trợ nhiều máy có ổ riêng.

[PrivateStore](storage.py) chỉ tạo tệp mới theo UUID, không ghi đè. Worker ghi xong dữ liệu HTML và đồng bộ tệp trước khi công bố tham chiếu. Trong giao dịch PostgreSQL ghi snapshot, gọi `lock_snapshot`, đọc lại và đối chiếu SHA-256 trước INSERT. Dùng mức cô lập READ COMMITTED. Nếu mất phản hồi sau commit, tránh xóa ngay tệp chưa rõ kết quả. Tác vụ dưới đây kiểm tra lại tham chiếu đã ghi.

## Dọn nội dung hết hạn và tệp không còn tham chiếu

Chạy [migration 0004](../../../migrations/versions/0004_assessment.py) trước. Cấp riêng role PostgreSQL `snapshot_cleanup` do quản trị viên tạo, không sở hữu schema hoặc bảng, không kiêm role chạy API. Cấp quyền trong đúng database của ứng dụng.

```sql
GRANT USAGE ON SCHEMA app TO snapshot_cleanup;
GRANT SELECT (id, expires_at, object_uri), UPDATE (object_uri)
    ON app.snapshot TO snapshot_cleanup;
```

Đặt `SNAPSHOT_CLEANUP_DATABASE_URL` qua cơ chế quản lý bí mật của worker. Truyền cùng `SNAPSHOT_ROOT` và `IDEMPOTENCY_LEASE_SECONDS` như API. Sau khi API khởi tạo kho, lên lịch chạy định kỳ lệnh sau từ thư mục gốc.

```powershell
uv run --locked python -m phisinglenai.snapshots.cleanup --limit 100
```

1. [Worker](cleanup.py) chọn theo `expires_at` trên đồng hồ PostgreSQL và bỏ qua hàng đang khóa. Xóa tệp trước khi đặt `object_uri` thành NULL. Khi dừng giữa hai bước, lần sau hoàn tất việc gỡ tham chiếu mà không cần tệp còn tồn tại. Trigger chỉ cho gỡ tham chiếu đã hết hạn. Giữ nguyên P1 và hash.
2. Tệp dở dang không có hàng DB chỉ được dọn khi tuổi tệp vượt cả một giờ và hai lần thời hạn giữ khóa. Worker thử cùng khóa giao dịch như bên phát hành, kiểm tra lại tuổi và tham chiếu trước khi xóa. Nếu bị khóa, để lượt sau xử lý.
3. Mỗi lượt xóa tối đa `--limit` tệp cho mỗi nhóm. Đầu ra chỉ ghi hai số đếm `expired` và `orphaned`. Theo dõi mã thoát khác 0 và kiểm tra lại cấu hình kho, quyền, kết nối khi có lỗi. Tác vụ không chạy nền trong API, không xóa bản sao lưu hoặc lịch sử assessment.
