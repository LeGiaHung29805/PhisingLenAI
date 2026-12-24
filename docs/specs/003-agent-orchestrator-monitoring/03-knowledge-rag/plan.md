# 03 · Tri thức và mẫu dùng lại

[Đặc tả](spec.md) · [Danh sách việc](tasks.md) · [Ca mẫu](cases.json)

## Cách làm riêng phần này

Nhận release, epoch, action, scope, locale, tập mã đã xác nhận và thời điểm kiểm. Trả lookup, guide_match, ID thẻ, hướng dẫn, phụ thuộc và giới hạn. Fixture dùng nguồn nội bộ tổng hợp.

[Các kho và cache](stores.md) quy định quyền từng bản ghi. [Danh mục](catalog.md) có nội dung và phản ví dụ. Tắt provider trong toàn bộ kiểm thử phần này.

## Nơi triển khai

Bắt đầu trong [src/phisinglenai/knowledge](../../../../src/phisinglenai/knowledge/). Các đường dẫn sau tính từ gốc repo, là vị trí đề xuất cho mã mới. Nếu module đã có chức năng tương đương, mở rộng tại đó. Không viết logic sản phẩm trong thư mục spec.

| Thứ tự | File đề xuất | Trách nhiệm |
|---|---|---|
| 1 | `src/phisinglenai/knowledge/intake.py` | Phân tách bản nguồn, claim, locator và quyền. Đưa nội dung nghi vấn vào cách ly. |
| 2 | `src/phisinglenai/knowledge/release.py` | Kiểm liên kết bản, duyệt tách vai, phát hành cả graph bằng đổi con trỏ. |
| 3 | `src/phisinglenai/knowledge/retrieval.py` | Lọc quyền, nhóm, hạn, mã dương, mã loại. Xếp hạng và chọn tối đa năm. |
| 4 | `src/phisinglenai/knowledge/templates.py` | Biên dịch mẫu theo hành động và giới hạn, kiểm slot sau điền. |
| 5 | `src/phisinglenai/knowledge/cache.py` | Tách cache riêng và khung chung. Kiểm denylist trên mọi lần đọc. |
| 6 | `src/phisinglenai/knowledge/contributions.py` | Gộp mẫu qua đồng ý, loại trùng chủ và chuyển hàng duyệt. |

## Cách kiểm chứng

Dùng [cases.json](cases.json) làm các lát đầu vào độc lập. Mỗi ca chỉ nêu các trường liên quan, điều kiện khác giả định hợp lệ, không dùng trực tiếp làm request thật. Bắt đầu với kiểm thử thất bại tại `tests/unit/test_knowledge.py` hoặc tệp kiểm thử theo lớp đã nêu trên. Giả lập đầu vào ngoài phạm vi module. Đối chiếu từng trường expected và xác nhận không có tác dụng phụ bị cấm.

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc để kiểm tài liệu. Khi có mã, chạy `uv run --locked --group ml pytest` và lưu tên ca, kết quả, lý do lỗi, revision đã thử. Ca nghiệm thu liên quan gồm R-01 đến R-05. Đánh dấu công việc xong sau khi có bằng chứng thực thi.

## Bổ sung cho ngữ cảnh và hội thoại

Vị trí đề xuất `src/phisinglenai/knowledge/events.py`. Biên dịch [năm kho](context-retrieval.md) sau rà nguồn. Viết phần lưu ở `src/phisinglenai/persistence/context.py` theo [hợp đồng DB](context-db.md). Dùng [lịch sử hai chủ](context-history.json) cho test.

## [Thẻ tri thức theo nhóm](site-catalog.md)

Nhập thẻ nháp, ghim phiên bản, time_scope, dependency và dấu chờ sửa trong DB. Thu hồi một thẻ loại cả mẫu ghép và bản cache, không lẫn hai chủ.

## SITE-VI-3.1 · [Nguồn đối chiếu](vn-reference.md)

Vị trí triển khai dự kiến `src/phisinglenai/knowledge/`. Kiểm RV07 và RV08, từ chối tái sử dụng cả miền sau một lần duyệt.
