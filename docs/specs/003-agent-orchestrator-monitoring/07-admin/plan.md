# 07 · Quản trị và audit

[Đặc tả](spec.md) · [Danh sách việc](tasks.md) · [Ca mẫu](cases.json)

## Cách làm riêng phần này

Nhận danh tính, vai theo thao tác, môi trường, mục đích, phiếu truy cập và bộ lọc. Trả danh sách/chi tiết đã che hoặc biên nhận điều khiển. Có thể mock endpoint bằng T3 và trạng thái lỗi.

Kiểm ở server là bắt buộc. Giới hạn A01–A12 và audit theo bảng A1. Không cho front tự xác định quyền qua chuyển tab.

## Nơi triển khai

Bắt đầu trong [frontend/src/features/admin](../../../../frontend/src/features/admin/). Các đường dẫn sau tính từ gốc repo, là vị trí đề xuất cho mã mới. Nếu module đã có chức năng tương đương, mở rộng tại đó. Không viết logic sản phẩm trong thư mục spec.

| Thứ tự | File đề xuất | Trách nhiệm |
|---|---|---|
| 1 | `src/phisinglenai/api/permissions.py` | Lập ma trận operation, role, scope và phân tách người soạn, duyệt, phát hành. |
| 2 | `src/phisinglenai/api/routes/admin.py` | Cố định snapshot phân trang, kiểm phiếu và lỗi chuẩn. |
| 3 | `src/phisinglenai/observability/audit.py` | Ghi truy cập, thay đổi, từ chối và sự cố audit. |
| 4 | `frontend/src/features/admin/TraceView.tsx` | Dựng bảng lọc, chi tiết, so sánh và focus khi quay lại. |
| 5 | `frontend/src/features/admin/KnowledgeReview.tsx` | Hiện hàng thiếu khung theo nhóm đủ ngưỡng, diff, nguồn và ca loại. |
| 6 | `src/phisinglenai/api/routes/exports.py` | Khử định danh, che nhóm nhỏ, giới hạn một lần tải. |

## Cách kiểm chứng

Dùng [cases.json](cases.json) làm các lát đầu vào độc lập. Mỗi ca chỉ nêu các trường liên quan, điều kiện khác giả định hợp lệ, không dùng trực tiếp làm request thật. Bắt đầu với kiểm thử thất bại tại `tests/unit/test_admin.py` hoặc tệp kiểm thử theo lớp đã nêu trên. Giả lập đầu vào ngoài phạm vi module. Đối chiếu từng trường expected và xác nhận không có tác dụng phụ bị cấm.

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc để kiểm tài liệu. Khi có mã, chạy `uv run --locked --group ml pytest` và lưu tên ca, kết quả, lý do lỗi, revision đã thử. Chạy thêm `npm --prefix frontend run typecheck`, `npm --prefix frontend run build` và thử màn hình 360 px. Ca nghiệm thu liên quan gồm A-01 đến A-04. Đánh dấu công việc xong sau khi có bằng chứng thực thi.

## Bổ sung cho ngữ cảnh và hội thoại

Vị trí đề xuất `frontend/src/features/admin/AgentCatalog.tsx`. Tạo ba tab A6, xem diff câu, mapping, mẫu và preview fixture. Chặn duyệt sai vai ở backend.

## [Duyệt thẻ và xem lượt gọi](spec.md)

Thêm trace theo revision và kiểm quyền duyệt từng nguồn, không lộ lời khai. Từ chối xuất dữ liệu riêng và kiểm rollback khi mất quyền.

## SITE-VI-3.1 · [Kiểm soát nguồn](../03-knowledge-rag/vn-reference.md)

Vị trí triển khai dự kiến `src/phisinglenai/knowledge/`. Thử tách biên tập, duyệt, phát hành và từ chối tự duyệt cùng người dù có nhiều vai.
