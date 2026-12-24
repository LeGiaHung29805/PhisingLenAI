# 08 · Nghiệm thu tích hợp

[Đặc tả](spec.md) · [Danh sách việc](tasks.md) · [Ca mẫu](cases.json)

## Cách làm riêng phần này

Bắt đầu bằng seed tổng hợp, hai chủ, hai tab, đồng hồ điều khiển, provider giả và bản nguồn thu hồi được. Bàn giao biên bản theo từng ID.

[Ví dụ tính toán](examples.json) giúp thử phép đo. Chỉ đánh dấu PASS khi có thực thi hệ thống và bằng chứng. Không coi kiểm Markdown là test sản phẩm.

## Nơi triển khai

Bắt đầu trong [tests/integration](../../../../tests/integration/). Các đường dẫn sau tính từ gốc repo, là vị trí đề xuất cho mã mới. Nếu module đã có chức năng tương đương, mở rộng tại đó. Không viết logic sản phẩm trong thư mục spec.

| Thứ tự | File đề xuất | Trách nhiệm |
|---|---|---|
| 1 | `tests/integration/test_assessment_lifecycle.py` | Ghép O và Q trên DB thật có unique, revision và tombstone. |
| 2 | `tests/integration/test_knowledge_lifecycle.py` | Ghép R và A với hai bản phát hành, rollback và thu hồi nóng. |
| 3 | `tests/integration/test_explain_lifecycle.py` | Ghép L và I với fake provider, đồng hồ và lỗi giữa các lần ghi. |
| 4 | `tests/integration/test_operations.py` | Kiểm M và A với sự kiện lặp, role mất hiệu lực và audit hỏng. |
| 5 | `eval/agents/acceptance.py` | Ghép E với bằng chứng và quyết định từng mốc. |

## Cách kiểm chứng

Dùng [cases.json](cases.json) làm các lát đầu vào độc lập. Mỗi ca chỉ nêu các trường liên quan, điều kiện khác giả định hợp lệ, không dùng trực tiếp làm request thật. Bắt đầu với kiểm thử thất bại tại `tests/integration/test_acceptance.py` hoặc tệp kiểm thử theo lớp đã nêu trên. Giả lập đầu vào ngoài phạm vi module. Đối chiếu từng trường expected và xác nhận không có tác dụng phụ bị cấm.

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc để kiểm tài liệu. Khi có mã, chạy `uv run --locked --group ml pytest` và lưu tên ca, kết quả, lý do lỗi, revision đã thử. Chạy thêm `npm --prefix frontend run typecheck`, `npm --prefix frontend run build` và thử màn hình 360 px. Ca nghiệm thu liên quan gồm Toàn bộ 33 ID và 10 nhóm injection. Đánh dấu công việc xong sau khi có bằng chứng thực thi.

## Bổ sung cho ngữ cảnh và hội thoại

Vị trí đề xuất `tests/integration/test_agent_context.py`. Thực thi các ca CX trong [ma trận](spec.md) với DB và provider giả. Ghi số câu, số gửi, trạng thái từng head và mã kết quả đã che.

## [Nghiệm thu SV01–SV07](spec.md)

Ghép ca ngoại tuyến và kiểm tích hợp trên dữ liệu tổng hợp. Chặn phát hành nếu sai ý người dùng, gọi vượt trần hoặc hiện nguồn bị rút.

## SITE-VI-3.1 · [Kết luận rà soát](review.md)

Vị trí triển khai dự kiến `tests/integration/`. Chạy đủ 10 ca trên bản ghim, ghi rõ phiên bản cũ và mới, đính kèm báo cáo theo E5.
