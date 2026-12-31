# 005 · Cải thiện và đánh giá Agent V1

[Báo cáo đã chạy](report.md) · [Kế hoạch](plan.md) · [Danh sách công việc](tasks.md) · [Phiếu thử 72 hội thoại](06-evaluation/kiem-thu.md) · [Lệnh chạy eval](../../../eval/agents/v1_quality/README.md) · [Giao thức đã khóa](../../../eval/agents/v1_quality/protocol.md)

**Việc nên làm đầu tiên là nhận đúng chủ thể, khoản tiền và phạm vi phủ định khi người dùng bổ sung ngữ cảnh JOB.** Trong 144 lượt có xác nhận, xuất hiện 14 lượt hỏi lại, đều ở JOB. Cấp đúng thay đổi cho cùng bộ chọn câu thì không còn lượt hỏi lặp. Ở luồng tự đọc, 99/129 hội thoại trượt đã có sai lệch trước khi người dùng sửa hoặc rút.

Nhánh `test/agent-v1-evaluation` tách từ `develop@99e577b22ce1`, đích dự kiến `develop`. Phạm vi đã thực hiện gồm đặc tả, công cụ, đề hồi quy và đo đường cơ sở. Các thay đổi hành vi sản phẩm dưới đây là yêu cầu để phát triển. Không đổi Agent, P1, model, KB đang phục vụ hoặc hạ tầng. Chưa triển khai VN-SCOPE-8.3.

## Chọn đúng thư mục để bắt đầu

| Phần | Tình huống cần sửa | Bằng chứng nghiệm thu |
|---|---|---|
| [01 · Hiểu và lưu ngữ cảnh](01-context/spec.md) | Gán nhầm người, nhầm khoản, bỏ sót hai ý, sửa sai trường | Đúng 6 trường, lưu có xác nhận, không hồi sinh dữ kiện đã rút |
| [02 · Orchestrator, câu hỏi và lựa chọn](02-dialogue/spec.md) | Hỏi lại, hủy vẫn ghi, kết thúc sai, thiếu lựa chọn | Đúng kế hoạch và trạng thái sau từng lượt, kiểm cả UI và API |
| [03 · Tư vấn và mẫu trả lời](03-advice/spec.md) | Đúng chủ đề nhưng hướng dẫn sai, thiếu bước, nhắc lại thông tin cũ | 12 trạng thái, 24 nghĩa vụ, không hướng dẫn nguy hiểm |
| [04 · KB và RAG](04-knowledge-rag/spec.md) | Thiếu nguồn trực tiếp, nhầm phiên bản, trích sai hoặc nguồn đã thu hồi | Đối chiếu từng bước với đoạn thật, đo truy xuất riêng, duyệt trước công bố |
| [05 · Gemini và guardrail](05-llm-guardrails/spec.md) | Gọi không cần thiết, chèn chỉ thị, gửi nhầm dữ liệu, lỗi mạng | Không gửi ngoài trái phép, có dự phòng, kiểm sổ gửi và ngân sách |
| [06 · Eval và đề độc lập](06-evaluation/spec.md) | Đếm sai mẫu số, lẫn dữ kiện cấp sẵn, tối ưu theo đề | Chấm từng lượt, ghép nhóm, khoảng tin cậy và phân bổ 240 nhóm mới |
| [07 · Monitoring, Admin và B1](07-monitoring-performance/spec.md) | Mất trace, chậm ở tải đồng thời, cảnh báo không đủ bằng chứng | Đối soát trace, p95 từng mức, diễn tập người trực |
| [08 · Nghiệm thu V1](08-release/spec.md) | Thiếu kiểm thử độc lập, staging, trợ năng và quy trình quay lui | Kiểm quyền, hạ tầng, người thực, CI và các điều kiện mở của 002 |

## Quyết định dựa trên bằng chứng

- **Tự đọc từ đầu** đạt 351/480 hội thoại và 158/240 nhóm trọn vẹn. [129 ca cần xem](../../../eval/agents/v1_quality/baseline/errors.csv).
- **Đã xác nhận rồi bổ sung** đạt 122/144 lượt, 61/72 hội thoại và 27/36 cặp. [22 lượt cần xem](../../../eval/agents/v1_quality/baseline/guided-errors.csv).
- **Chỉ sửa hoặc rút khi đã cấp đủ hai mã** đạt 480/480 trên cùng đề cũ. Phép thử này không đánh giá nhận diện ban đầu.
- **Nguồn** có 24/24 bước của hồ sơ V1 ở mức nháp. Trên văn bản 8.2, 178/480 trường hợp vừa tư vấn đúng vừa có đủ nguồn trực tiếp dạng nháp. [Chẩn đoán hai phiên bản](../../../eval/agents/v1_quality/baseline/diagnostics.json).
- **Kết luận** đạt 2/12 điều kiện đề xuất cho ứng viên ngoại tuyến. Đây là số điều kiện đạt trong một giao thức mới. Không dùng làm phần trăm hoàn thành toàn dự án hoặc xác nhận phát hành.

## Liên kết nền

[Quy trình xác minh M7](../../../src/phisinglenai/verification/README.md) · [Quản trị nguồn M8](../../../src/phisinglenai/knowledge/README.md) · [Tư vấn M9](../../../src/phisinglenai/agents/README.md) · [Giám sát M11](../../../src/phisinglenai/observability/README.md) · [V1](../../../v1/spec.md) · [VN-SCOPE-8.2](../vn-scope82/spec.md) · [Hợp đồng 002](../002-hax-postgresql-handover/tasks.md) · [Liên thông 004](../004-frontend-backend-integration/spec.md)
