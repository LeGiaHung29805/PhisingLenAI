# 04 · Gói gửi, quyền và ngân sách

[Đặc tả](spec.md) · [Danh sách việc](tasks.md) · [Ca mẫu](cases.json)

## Cách làm riêng phần này

Nhận quyết định đã khóa, căn cứ có quyền và trạng thái cuối. Trả mẫu cục bộ hoặc đề xuất đã kiểm, mã phục vụ và bằng chứng gửi. Dùng provider giả đếm lệnh nhận.

Đọc [hợp đồng đầu vào](inputs.md), [schema](request.schema.json) và [cửa ngân sách](budget.md). Mặc định LOCAL_ONLY. Chỉ thay bộ chọn diễn đạt trong phép thử, không thay hành động.

## Nơi triển khai

Bắt đầu trong [src/phisinglenai/agents](../../../../src/phisinglenai/agents/). Các đường dẫn sau tính từ gốc repo, là vị trí đề xuất cho mã mới. Nếu module đã có chức năng tương đương, mở rộng tại đó. Không viết logic sản phẩm trong thư mục spec.

| Thứ tự | File đề xuất | Trách nhiệm |
|---|---|---|
| 1 | `src/phisinglenai/agents/eligibility.py` | Thực hiện từng cửa ưu tiên và mã lý do đầu tiên. |
| 2 | `src/phisinglenai/agents/projection.py` | Chiếu sang gói vi-1, tạo alias và kiểm schema cùng quan hệ chéo. |
| 3 | `src/phisinglenai/agents/budget.py` | Giữ quyền theo assessment cùng hạn tổng, hạn chủ, tiền và chỗ chạy. |
| 4 | `src/phisinglenai/agents/provider.py` | Cam kết gửi trước mạng, tắt retry, ghi bằng chứng bàn giao và timeout. |
| 5 | `src/phisinglenai/agents/output_guard.py` | Kiểm key, enum, alias, tập claim, style và giới hạn. |
| 6 | `src/phisinglenai/agents/render.py` | Ráp bằng từ vựng đã duyệt, kiểm nguồn lại ở revision cuối. |

## Cách kiểm chứng

Dùng [cases.json](cases.json) làm các lát đầu vào độc lập. Mỗi ca chỉ nêu các trường liên quan, điều kiện khác giả định hợp lệ, không dùng trực tiếp làm request thật. Bắt đầu với kiểm thử thất bại tại `tests/unit/test_explain.py` hoặc tệp kiểm thử theo lớp đã nêu trên. Giả lập đầu vào ngoài phạm vi module. Đối chiếu từng trường expected và xác nhận không có tác dụng phụ bị cấm.

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc để kiểm tài liệu. Khi có mã, chạy `uv run --locked --group ml pytest` và lưu tên ca, kết quả, lý do lỗi, revision đã thử. Ca nghiệm thu liên quan gồm L-01 đến L-04 và I01–I10. Đánh dấu công việc xong sau khi có bằng chứng thực thi.

## Bổ sung cho ngữ cảnh và hội thoại

Vị trí đề xuất `src/phisinglenai/agents/context_builder.py`. Dựng [gói căn cứ](grounding.md), chọn [mẫu](responses.md) và kiểm [dự phòng](fallback.md) tại `src/phisinglenai/agents/render.py`.

## [Hai lượt có điều kiện](two-calls.md)

Tạo migration llm_dispatch và cấp slot nguyên tử, tắt retry ở mọi lớp. Chạy dispatch-cases với fake transport và hai worker.

## SITE-VI-3.1 · [Mẫu phụ](support.md)

Vị trí triển khai dự kiến `src/phisinglenai/agents/render.py`. Thử cả hai cách nói của 24 mẫu, kết hợp rút head và rút nguồn.
