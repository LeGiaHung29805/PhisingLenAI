# 01 · Điều phối và vòng đời phiên

[Đặc tả](spec.md) · [Danh sách việc](tasks.md) · [Ca mẫu](cases.json)

## Cách làm riêng phần này

Nhận chủ đã xác thực, operation, khóa, hash payload, đồng hồ và bản chụp. Đầu ra là biên nhận assessment hoặc phiên, trạng thái, phiên bản và trace. Có thể dựng bằng bộ chấm giả cố định 0,58 và kho giả phát hiện ghi kép.

Không chạy lại Gate 1 khi hỏi, đọc lại hay nhận timeout. Dịch vụ điều phối sở hữu thời hạn và giao dịch. Phần hỏi chỉ trả đề xuất chuyển trạng thái.

## Nơi triển khai

Bắt đầu trong [src/phisinglenai/orchestrator](../../../../src/phisinglenai/orchestrator/). Các đường dẫn sau tính từ gốc repo, là vị trí đề xuất cho mã mới. Nếu module đã có chức năng tương đương, mở rộng tại đó. Không viết logic sản phẩm trong thư mục spec.

| Thứ tự | File đề xuất | Trách nhiệm |
|---|---|---|
| 1 | `src/phisinglenai/api/routes/assessments.py` | Xác thực XOR, kích thước và batch. Tạo trace trước mọi lỗi. |
| 2 | `src/phisinglenai/orchestrator/service.py` | Claim khóa theo chủ, lease, generation và final commit. Chọn B3/B1 trong hạn. |
| 3 | `src/phisinglenai/verification/service.py` | Lưu issued, pending, confirmed, TTL, revision và tombstone. |
| 4 | `src/phisinglenai/api/routes/verification.py` | Đưa start, answer, end, resume, delete qua kiểm quyền. |
| 5 | `src/phisinglenai/orchestrator/finalize.py` | Khóa phiên trước khi xét gửi, kiểm lại epoch trước trả. |

## Cách kiểm chứng

Dùng [cases.json](cases.json) làm các lát đầu vào độc lập. Mỗi ca chỉ nêu các trường liên quan, điều kiện khác giả định hợp lệ, không dùng trực tiếp làm request thật. Bắt đầu với kiểm thử thất bại tại `tests/unit/test_orchestration.py` hoặc tệp kiểm thử theo lớp đã nêu trên. Giả lập đầu vào ngoài phạm vi module. Đối chiếu từng trường expected và xác nhận không có tác dụng phụ bị cấm.

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc để kiểm tài liệu. Khi có mã, chạy `uv run --locked --group ml pytest` và lưu tên ca, kết quả, lý do lỗi, revision đã thử. Ca nghiệm thu liên quan gồm O-01 đến O-08. Đánh dấu công việc xong sau khi có bằng chứng thực thi.

## Bổ sung cho ngữ cảnh và hội thoại

Vị trí đề xuất `src/phisinglenai/orchestrator/context_service.py`. Chuyển lệnh CHOOSE, SUPPLEMENT, CONFIRM, REPLACE và RETRACT qua cùng ranh giới giao dịch. Kiểm revision và tombstone trước khi trả, giữ ngân sách sau khi xóa.

## [Đính chính sau chốt và TTL gốc](spec.md)

Thêm AMEND_CONTEXT vào orchestrator, kiểm tranh chấp và TTL ở cả hai trạng thái. Hai tab cùng sửa chỉ có một biên nhận mới, P1 giữ nguyên.

## SITE-VI-3.1 · [Điều phối](../02-agent-rules-risk/adaptive.md)

Vị trí triển khai dự kiến `src/phisinglenai/orchestrator/service.py`. Kiểm O7 sau bổ sung nhiều ý và RV02, RV06, RV09.
