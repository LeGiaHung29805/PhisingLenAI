# 06 · Monitoring và điều tra sự cố

[Đặc tả](spec.md) · [Danh sách việc](tasks.md) · [Ca mẫu](cases.json)

## Cách làm riêng phần này

Nhận luồng sự kiện đã lọc từ sổ ghi, đồng hồ UTC, nguồn đếm attempt độc lập và biên nhận cổng gửi. Trả trace, số liệu theo cohort và cảnh báo. Dựng lại T1–T4 bằng event giả.

Phân biệt giai đoạn kỹ thuật, quyết định dùng mẫu và chứng cứ thực gửi. Số liệu bị trễ phải có cờ. Không đưa định danh vào nhãn metric.

## Nơi triển khai

Bắt đầu trong [src/phisinglenai/observability](../../../../src/phisinglenai/observability/). Các đường dẫn sau tính từ gốc repo, là vị trí đề xuất cho mã mới. Nếu module đã có chức năng tương đương, mở rộng tại đó. Không viết logic sản phẩm trong thư mục spec.

| Thứ tự | File đề xuất | Trách nhiệm |
|---|---|---|
| 1 | `src/phisinglenai/observability/events.py` | Định nghĩa allowlist, schema_version, quan hệ parent và seq. |
| 2 | `src/phisinglenai/observability/projection.py` | Khử trùng event_id, ghép attempt, trace gốc và terminal. |
| 3 | `src/phisinglenai/observability/rollups.py` | Tính cửa sổ UTC, coverage, phân vị và chi phí biết được. |
| 4 | `src/phisinglenai/observability/alerts.py` | Cấu hình cảnh báo theo mức và trạng thái sự cố. |
| 5 | `src/phisinglenai/observability/reconcile.py` | Đối soát quyền gửi, giao vận, telemetry phát bù và kết quả muộn. |

## Cách kiểm chứng

Dùng [cases.json](cases.json) làm các lát đầu vào độc lập. Mỗi ca chỉ nêu các trường liên quan, điều kiện khác giả định hợp lệ, không dùng trực tiếp làm request thật. Bắt đầu với kiểm thử thất bại tại `tests/unit/test_monitoring.py` hoặc tệp kiểm thử theo lớp đã nêu trên. Giả lập đầu vào ngoài phạm vi module. Đối chiếu từng trường expected và xác nhận không có tác dụng phụ bị cấm.

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc để kiểm tài liệu. Khi có mã, chạy `uv run --locked --group ml pytest` và lưu tên ca, kết quả, lý do lỗi, revision đã thử. Ca nghiệm thu liên quan gồm M-01 đến M-04. Đánh dấu công việc xong sau khi có bằng chứng thực thi.

## Bổ sung cho ngữ cảnh và hội thoại

Vị trí đề xuất `src/phisinglenai/observability/context.py`. Ghi sự kiện M5 có danh mục, đo thời gian từ sửa/rút đến lần đọc đã đồng bộ. Đối soát event_id với outbox.

## [Đối soát sau đính chính](spec.md)

Tách số lần giao vận, slot và số assessment, thêm cảnh báo khi lời cũ xuất hiện. Phát lại telemetry không tăng bộ đếm. Gửi lặp thật vẫn bị phát hiện.

## SITE-VI-3.1 · [Theo dõi chất lượng](../05-evaluation/website-controls.md)

Vị trí triển khai dự kiến `src/phisinglenai/observability/`. Đối soát chỉ số từ sự kiện khử trùng và thử che dữ liệu từng nhóm nhỏ.
