# Đối chiếu thiết kế FIN-19, Vetra và PhisingLenAI

[Phạm vi 003](spec.md) · Rà tài liệu ngày 24/12/2026. Các mã commit dưới đây là mốc thay đổi gần nhất của thư mục tham khảo tại thời điểm đọc bản cục bộ. Đường dẫn trong hai dự án khác tính từ gốc dự án tương ứng. Chỉ sử dụng tài liệu thiết kế, không dùng quy trình huấn luyện, dữ liệu riêng, kết quả đo hoặc quyền phát hành của dự án khác.

## Nguồn quyết định của ENG02

Khi có khác biệt, giữ [nguyên tắc dự án](../../../.specify/memory/constitution.md), [phạm vi 001](../001-phishing-assessment/spec.md), [quy tắc 002](../002-hax-postgresql-handover/HANDOVER.md) và các giới hạn nghiệp vụ của [08](../v4.1/agents/ENG02_08_Agent_and_Orchestrator_v4.1.docx), [09](../v4.1/operations/ENG02_09_MLOps_and_Monitoring_v4.1.docx), [10](../v4.1/operations/ENG02_10_AgentOps_and_Evaluation_v4.1.docx), [11](../v4.1/acceptance/ENG02_11_Testing_and_Acceptance_v4.1.docx). Kiểm trường hiện có trực tiếp trong [OpenAPI](../v4.1/ENG02_OpenAPI_v4.1.json) và [SQL](../002-hax-postgresql-handover/database/001_schema.sql). Các thay đổi cần duyệt trước triển khai nằm ở [O4](01-orchestrator/spec.md) và [A4](07-admin/spec.md).

## FIN-19 · AI Transaction Safety Copilot

Thư mục `P-031/docs` tại mốc `868a8863`. Tên thư mục của dự án tham khảo khác tên sản phẩm FIN-19.

| Tệp tính từ docs | Điểm đã đối chiếu | Quyết định trong ENG02 và ca kiểm |
|---|---|---|
| `agent-decision-gate.md` | Gate sau P1, phiên ghim, các lý do dừng độc lập, shadow và giữ quyền trước gọi | O3, O4, L1. Giữ biên và hạn mức 0–3 của website. Không đưa xác nhận chuyển tiền hoặc giới hạn 2–5 câu sang đây. O-01, L-02 |
| `agent-v2/Qsel_v2_5_Delivery_2026-12-10.md` | Ưu tiên giá trị kiểm chứng, giữ ý đã hỏi khi ngữ cảnh đổi, nhận diện phủ định và bất định | Q2–Q4, Q05 trong bảng đánh giá. Câu hỏi phải thay đổi được hướng dẫn. Q-02, Q-03 |
| `agent-v2/GroupC3_Safety_Discovery_Remediation.md` | Phân biệt được phép đề cử câu và điều kiện đủ để chốt | Không biến một câu thăm dò thành fact hoặc điều kiện ép hỏi. Q-04, R-02 |
| `knowledge-update.md` | Duyệt nguồn, từ điển, ánh xạ, trùng, phát hành nguyên tử và kiểm lại thu hồi trên bản ghim | R2–R4. Dùng đối sánh mã của ENG02, không lấy ngưỡng tương đồng từ dự án giao dịch. R-01, R-03 |
| `engine-monitoring.md` | Lượt lỗi trước assessment, số gửi khác số giữ, quan sát thiếu, giới hạn truy vấn | M1–M3 và A2. Áp dụng thêm yêu cầu audit truy cập của ENG02. M-01, M-03 |
| `guide/agent-practices/guardrails.md`, `guide/agent-practices/evals.md` và `guide/patterns/rag-pattern.md` | Kiểm đầu ra, đánh dấu fallback, tập vàng và truy xuất top-k | L2, I1, E2. Chọn ý theo danh mục, không tự đưa toàn bộ đoạn tìm được cho LLM. I-01, E-01 |

## VetraDeepfake · Agent Vee

Thư mục `specs/agent` của VetraDeepfake tại `5d769d0` và bản Vee v4 tại `a6a22a4`. Dùng cả hai để phân biệt thay đổi phiên bản với quy tắc ổn định.

| Tài liệu | Kế thừa và điều chỉnh | Ca kiểm |
|---|---|---|
| `README.md` và `001-agent-orchestration/contracts/orchestration.md` | Một Agent, ghim bộ phiên bản, kiểm câu đang chờ, mẫu trước EXPLAIN. Áp dụng MISS có điều kiện, HINT và ERROR không mở lượt | O-08, L-01 |
| `standards.md` và `metrics.md` | Luật đầu tiên đúng thắng, kiểm liên kết mã, kiểm trên cặp cùng nhóm gốc, tỷ lệ có mẫu số và CI | Q-04, E-01, E-02 |
| `005-agent-knowledge-base/spec.md` | Ca dương và loại trừ cho từng thẻ, quyền nguồn trước xếp hạng, thu hồi cả phụ thuộc | R-01 đến R-05 |
| `006-agent-response-templates/spec.md` | Mẫu độc lập giữ mức chắc chắn, biến đã chuẩn hóa, kiểm nguồn trước hiển thị | Q-05, L-03, L-04 |
| `007-agent-evaluation/spec.md` và `metrics.md` | Tách ca, nhãn, phiếu đo. Không dùng bộ minh họa làm bằng chứng phát hành | E-01, E-02 |

**Điểm dễ nhầm khi tái sử dụng.** Vee v4 dùng V3 để thử diễn giải có điều kiện. ENG02 tài liệu 10 dùng V3 để đo bộ chọn câu và V1 để đo cách diễn giải. [Giao thức E1](05-evaluation/spec.md) giữ cách gọi ENG02. Các nhãn can thiệp video, kênh hình/giọng và bộ câu Q01–Q08 của Vee không thay thế CTX_R01–07 của website.

## Tham chiếu an toàn bổ sung

Đối chiếu kiểm quyền ngoài mô hình và thử nhiều kênh trong [OWASP Prompt Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html), phạm vi cache và xử lý nguồn lỗi trong [OWASP RAG Security](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html), lọc nội dung nhạy cảm trong [OWASP Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html). Các tài liệu này không xác nhận hệ thống đã an toàn hoặc quy định ngưỡng thử nghiệm của 003.

## Đối chiếu bổ sung khi tách tám thư mục

| Bản tham khảo | Điểm dùng trong 003 | Quyết định riêng của ENG02 |
|---|---|---|
| FIN-19 `docs/specs/rulebase.md` | Phân loại tín hiệu, nguồn và UNKNOWN khi thiếu hoặc mâu thuẫn | Tách B0, CTX và bảng ACT trong [Rule Base](02-agent-rules-risk/rule-base.md) |
| FIN-19 `docs/approval/risk-policy-p2-final.md` | Sổ sự kiện mới, nhánh không đóng góp và tính toán xác định | Giữ thang [0,1] và delta website trong [Risk Score](02-agent-rules-risk/risk-score.md), không dùng trọng số giao dịch |
| FIN-19 `docs/approval/adaptive-budget-policy.md` | Ghim trần câu và cho dừng trước hạn | ENG02 giữ tối đa ba câu, [giới hạn gửi ngoài](04-llm-guardrails/budget.md) tách khỏi giới hạn hỏi |
| Vee v4 `specs/agent/003-agent-rule-base/data-model.md` | Bảng luật có thứ tự, liên kết mã và bộ quyết định mẫu | Kiểm 256 tổ hợp của tám cờ riêng ENG02, giữ cảnh báo phụ |
| Vee v4 `specs/agent/005-agent-knowledge-base/data-model.md` | Mệnh đề, thẻ, nguồn, điều kiện loại và bản phát hành | [Tám kho logic](03-knowledge-rag/stores.md), tách truy xuất hướng dẫn biên tập và thẻ theo mã |
| Vee v4 `specs/agent/006-agent-response-templates/data-model.md` | Slot có kiểm soát, bí danh theo phiên, fallback cùng hành động | [Gói vi-1](04-llm-guardrails/inputs.md) chỉ chuyển mã, ưu tiên ghép cục bộ |

## Đối chiếu bổ sung Vee v4 về ngữ cảnh và hội thoại

Đọc tại `VetraDeepfake-vee-v4/specs/agent`, mốc `a6a22a4`. Các quy mô dưới đây thuộc bộ dự thảo được đọc. ENG02 dùng mã và ngữ nghĩa nghiệp vụ riêng.

| Nguồn | Điều chỉnh cho ENG02 |
|---|---|
| `002-agent-data-foundation/data-model.md`, `samples/context.json` | Tách [năm kho sự kiện](03-knowledge-rag/context-retrieval.md) với DB lưu lời khai, revision, rút và quyền sử dụng |
| `004-agent-question-bank/spec.md` và `data-model.md` | Bản nền Vetra có 18 câu và 88 lựa chọn, khác QB-C.2 có 94 lựa chọn. [QB-VI-2](02-agent-rules-risk/question-bank.md) thiết kế 18 ý và 84 lựa chọn riêng, tách FACT và CONTEXT |
| `005-agent-knowledge-base/catalog.md` | Tham khảo điều kiện cần, điều kiện chặn và xử lý sau sự cố. Không chuyển lời khai thành thẻ đã duyệt |
| `006-agent-response-templates/catalog.md` và `001-agent-orchestration/contracts/orchestration.md` | Tham khảo 29 mẫu, ưu tiên, trạng thái hội thoại, kiểm lại nguồn và hành vi sau timeout. [REPLY-VI-2](04-llm-guardrails/responses.md) có 42 mẫu với hai cách trình bày, [25 tình huống dự phòng](04-llm-guardrails/fallback.md) |
