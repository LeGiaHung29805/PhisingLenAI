# M8 · Quản lý nguồn và phiên bản tri thức

[Hợp đồng API](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Lộ trình](../../../docs/KE_HOACH_TICH_HOP.md) · [Kiểm thử](../../../tests/integration/test_knowledge.py)

## Phạm vi và quyền

[Router quản trị](../api/routes/admin.py) dùng tiền tố `/api/v1/admin`, OIDC và quyền đang có trong DB. Mỗi lệnh ghi cần `idempotency_key`. Mất phản hồi thì gửi lại cùng khóa và nội dung. PostgreSQL lưu dấu băm của khóa theo tài khoản và thao tác, cùng kết quả giao dịch. Khác nội dung trả 409. Trạng thái hiện hành cần đọc lại qua GET. Nhật ký có người thực hiện, thao tác, đối tượng, mã lý do, phiên bản trước và sau cùng trace. Không ghi văn bản hướng dẫn vào trace.

| Bước | Quyền | Thao tác |
|---|---|---|
| Đăng ký | KB_EDITOR | `POST /sources` với URI HTTPS không chứa thông tin đăng nhập, truy vấn hay fragment, giấy phép, SHA-256 bản nguồn và hạn có múi giờ. Trạng thái đầu là PENDING |
| Rà soát nguồn | RELEASER | `GET /sources` và `PATCH /sources/{id}` với `expected_revision`, `state` và `reason`. Chỉ chuyển từ PENDING sang APPROVED hoặc REJECTED, từ APPROVED sang REVOKED |
| Soạn bản | KB_EDITOR | `POST /knowledge/drafts` với `source_ids`, `diff`, `hash` và khóa lặp. Dùng mã bản mới khi sửa. Nguồn phải được duyệt, trùng hash và còn hạn tới hết hạn từng mục |
| Đọc và đối chiếu | KB_EDITOR, KB_REVIEWER, RELEASER, AUDITOR | `GET /knowledge/releases` trả danh sách, `current_version` và `epoch`. Dùng `?candidate_id=...` để xem toàn bộ bản cần rà. Khi phân trang dùng `cursor` và `limit` từ 1 đến 100 |
| Duyệt | KB_REVIEWER | `POST /knowledge/review` với `candidate_id`, `hash`, `decision` và `reason`. Tác giả không thể tự duyệt dù có cả hai vai trò. REJECTED kết thúc lần xét, giữ DRAFT để đối chiếu. Cần ID mới khi nộp lại |
| Phát hành | RELEASER | `POST /knowledge/publish` với `kb`, `questions`, `hash`, `current_version` và `reason`. Ghi hướng dẫn, câu hỏi, mã P0, ánh xạ, con trỏ và audit trong cùng giao dịch |
| Quay lui | RELEASER | `POST /rollback` với `scope=KNOWLEDGE`, `target_version`, `current_version` và `reason`. Chỉ quay về một bản từng phát hành, còn hiệu lực, có đầy đủ nguồn. Giữ nguyên nhánh xử lý `scope=MODEL` của M5 |
| Thu hồi | RELEASER | `POST /knowledge/revoke` với `scope` là RELEASE, ITEM hoặc CARD, `release_id`, `target_id`, `current_version` và `reason`. Dùng cùng ID cho RELEASE. Với CARD dùng ID thẻ và bản hướng dẫn gắn với thẻ |

KB_EDITOR cũng đọc được danh sách nguồn. Mã lý do có thể dùng gồm `REVIEWED`, `QUALITY`, `EXPIRED`, `INCIDENT`, `RECOVERY`, `LICENSE`, `SOURCE_REVOKED`, `OUTDATED` và `CORRECTION`. Mã thao tác tạo là `SUBMITTED` do máy chủ cấp. Không tải URL khi đăng ký. Người duyệt nguồn phải đối chiếu bản sao được phép dùng, giấy phép, nội dung đã lọc và hash trước khi duyệt. Không đưa lời khai cá nhân hoặc HTML vào bộ tri thức.

`current_version` là `NONE@0` trước lần phát hành đầu hoặc `id@hash@revision` đọc từ danh sách. `target_version` là `id@hash`. Khi 409, tải lại và đối chiếu thay đổi trước khi gửi lệnh mới. Hai người thay đổi cùng con trỏ theo một phiên bản chỉ một người thành công. `GET /api/v1/phishing/releases/current` cho USER trả mã KB, bộ câu hỏi và thời điểm phát hành. Không công bố bản nháp hoặc URI nội bộ.

## Tạo nội dung nháp

[Hợp đồng dữ liệu](contracts.py) kiểm đầu vào. `diff` là chuỗi JSON đầy đủ của một bản. Ví dụ dưới đây tạo phần thân yêu cầu từ biến `source` là bản nguồn đã duyệt trong môi trường thử. Chọn hạn nhỏ hơn hạn nguồn. Tính hash trên đúng byte UTF-8 của chuỗi, kể cả khoảng trắng. Người duyệt tính lại từ `diff` và kiểm nội dung trước khi gửi quyết định.

```python
from datetime import datetime, timedelta, UTC
from hashlib import sha256
import json
from uuid import uuid4

until = (datetime.now(UTC) + timedelta(hours=1)).isoformat()
doc = {
    "id": "kb-" + str(uuid4()),
    "question_version": "bank-" + str(uuid4()),
    "valid_until": until,
    "items": [{"id": "contact", "source_id": source["id"], "source_hash": source["content_hash"],
               "guide": "Kiểm tra qua kênh liên lạc chính thức.", "expires_at": until}],
    "questions": [{"id": "urgency", "context_code": "CTX_R01", "separate_event": True,
                   "prompt": "Có người thúc ép bạn trong tin nhắn riêng không?",
                   "why": "Xác minh thông tin ngoài trang."}],
    "codes": [{"topic": "CHAT", "code": "URGENT", "slot": 0, "item_id": "contact",
               "mappings": [{"object_key": "A", "context_code": "CTX_R01", "answer": "YES",
                             "separate_event": True}]}],
}
diff = json.dumps(doc, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
body = {"source_ids": [source["id"]], "diff": diff,
        "hash": sha256(diff.encode("utf8")).hexdigest(), "idempotency_key": str(uuid4())}
```

Cho phép 1–64 mục, 1–7 câu hỏi, tối đa 128 mã và tối đa ba đối tượng mỗi mã. Mỗi CTX chỉ có một câu trong bản. `priority` thấp được hỏi trước, mặc định 100. Trọng số do chính sách M7 quy định. Chỉ đánh dấu `separate_event` khi câu hỏi hoặc mã mô tả sự kiện riêng có căn cứ. Bộ mã có thể để trống. Mỗi thay đổi cần một bản mới và được duyệt lại.

## Cách áp dụng

- [Migration 0008](../../../migrations/versions/0008_knowledge.py) cung cấp hàm ghi có kiểm vai trò và khóa chung. Role ứng dụng không có quyền trực tiếp sửa trạng thái nguồn, nội dung đã phát hành hay con trỏ. Thu hồi tăng `epoch`, vô hiệu lời khuyên liên quan và buộc tra lại khi dùng mã đã lưu. Mất một nguồn hay một mục của gói M8 khiến toàn bộ cặp KB và câu hỏi đó ngừng phục vụ cho đến khi chuyển sang bản hợp lệ.
- [Gate 1](../assessment/service.py) kiểm lại trước khi commit. Khi thay bản, các lượt cũ giữ nguyên KB và bộ câu hỏi đã ghim nếu còn hiệu lực. [M7](../verification/service.py) chặn ghi khi nguồn bị thu hồi, vẫn trả P1, lý do và hướng dẫn chung khi đọc. Tài khoản vẫn có thể xóa dữ kiện.
- [Truy xuất](retrieval.py) là thư viện nội bộ. `select` chỉ lấy mã theo chủ phiên, dữ kiện đã xác nhận và phiên bản đã ghim. Cache chỉ chứa mã công khai trỏ tới ID mục. `resolve` kiểm lại chủ, trạng thái phiên, revision, epoch, thời hạn và liên kết trực tiếp trong DB ngay trước khi cung cấp tối đa năm trích dẫn. Không giữ khóa khi đợi xử lý ngoài giao dịch. [M9](../agents/README.md) dùng chung hàm `live_heads` trong giao dịch đã khóa, đối chiếu dữ kiện mới nhất và kiểm lại sau khi chờ. Chưa gắn tư vấn sinh tự động.
- Trước nâng cấp hãy sao lưu. Dùng `uv run --locked alembic upgrade head` rồi `uv run --locked python scripts/grant_runtime.py --role app_runtime` với tài khoản migration. Cấp quyền worker riêng theo [M7](../verification/README.md). Với DB cũ, cần đối chiếu URI, SHA-256 và hạn của nguồn. Khi không có nguồn phù hợp thì `ready` trả 503. Không tự tạo bản đã duyệt. Bản cũ thiếu hồ sơ M8 không dùng được cho truy xuất nội bộ, thông báo phát hành và đích rollback M8. Hãy nộp lại nội dung đã kiểm tra thành bản M8.
- Khi khôi phục DB, cấp lại quyền, đối chiếu mọi quyết định thu hồi, lệnh xóa và ngân sách sau thời điểm sao lưu. Kiểm tra phiên bản và nguồn trước khi mở lại. Chỉ quay lui bằng API khi bản đích hợp lệ. Khi phải phục hồi schema, dùng bản sao đã xác minh trong DB tách biệt.

## Sau M12

[T032 và T033](../../../reports/cards-collection.md) bổ sung thẻ tổng hợp có đồng ý và lịch kiểm hash của nguồn biên tập. Đăng ký nguồn không tự tải. Chỉ worker riêng được cấp `--collection` mới nhận lượt và tải địa chỉ đã được vận hành cho phép. [Các lệnh API](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) và [kiểm thử](../../../tests/integration/test_cards_collection.py).
