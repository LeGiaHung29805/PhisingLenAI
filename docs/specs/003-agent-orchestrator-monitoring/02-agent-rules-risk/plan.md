# 02 · Bộ luật, điểm và câu hỏi

[Đặc tả](spec.md) · [Danh sách việc](tasks.md) · [Ca mẫu](cases.json)

## Cách làm riêng phần này

Dùng P1 đã lưu, coverage, tập quan sát có E-ID, câu xác nhận và policy.json. Trả action_id, ý bảo vệ, lý do, mã câu kế hoặc stop_reason và P2 riêng. Có thể dùng fixture không cần mạng hay model.

Tách phần nhận diện tín hiệu trên trang khỏi phần kết hợp luật. [Rule Base](rule-base.md) và [Risk Score](risk-score.md) là hợp đồng chi tiết. [policy.json](policy.json) là bản DRAFT để kiểm thử.

## Nơi triển khai

Bắt đầu trong [src/phisinglenai/verification](../../../../src/phisinglenai/verification/). Các đường dẫn sau tính từ gốc repo, là vị trí đề xuất cho mã mới. Nếu module đã có chức năng tương đương, mở rộng tại đó. Không viết logic sản phẩm trong thư mục spec.

| Thứ tự | File đề xuất | Trách nhiệm |
|---|---|---|
| 1 | `src/phisinglenai/assessment/observations.py` | Ánh xạ kết quả tĩnh thành tám predicate B0 ba trạng thái theo RB2. |
| 2 | `src/phisinglenai/verification/facts.py` | Kiểm SELF_DECLARED, revision hiệu lực, kênh và sự kiện độc lập. |
| 3 | `src/phisinglenai/verification/rules.py` | Nạp policy theo phiên bản, đánh giá FIRST và giữ cảnh báo độc lập. |
| 4 | `src/phisinglenai/verification/shadow.py` | Cộng Decimal theo mã mới từ P1, chặn trên ở 1, giữ sổ lý do riêng. |
| 5 | `src/phisinglenai/verification/selector.py` | Lọc câu, mô phỏng hai câu trả lời, xếp thứ tự V2/V3, xét dừng. |
| 6 | `src/phisinglenai/agents/advice.py` | Xuất danh sách ý bắt buộc và hướng dẫn khi KB tắt. |

## Cách kiểm chứng

Dùng [cases.json](cases.json) làm các lát đầu vào độc lập. Mỗi ca chỉ nêu các trường liên quan, điều kiện khác giả định hợp lệ, không dùng trực tiếp làm request thật. Bắt đầu với kiểm thử thất bại tại `tests/unit/test_agent_policy.py` hoặc tệp kiểm thử theo lớp đã nêu trên. Giả lập đầu vào ngoài phạm vi module. Đối chiếu từng trường expected và xác nhận không có tác dụng phụ bị cấm.

Chạy `python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py` từ gốc để kiểm tài liệu. Khi có mã, chạy `uv run --locked --group ml pytest` và lưu tên ca, kết quả, lý do lỗi, revision đã thử. Ca nghiệm thu liên quan gồm Q-01 đến Q-05. Đánh dấu công việc xong sau khi có bằng chứng thực thi.

## Bổ sung cho ngữ cảnh và hội thoại

Vị trí đề xuất `src/phisinglenai/verification/question_bank.py`. Nạp [questions.json](questions.json) theo edition và [điều kiện chọn câu](question-bank.md). Kiểm mã lựa chọn trước khi tạo event. Tách chủ động bổ sung khỏi issued.

## [Chọn câu Q19–42](site-questions.md)

Mở rộng bộ chọn theo gate và loại câu trùng nghĩa, liên kết ý bắt buộc với head. Kiểm cả hai cách hỏi, hai phương án, chưa rõ và bỏ qua cho từng câu.

## SITE-VI-3.1 · [Câu hỏi và ACT](adaptive.md)

Vị trí triển khai dự kiến `src/phisinglenai/verification/rules.py`. Thử mọi đáp án từng câu, bỏ lựa chọn không thay đổi hướng dẫn, kiểm kết quả với và không có HINT.
