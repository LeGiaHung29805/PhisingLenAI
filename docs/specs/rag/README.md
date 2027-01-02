# RAG · Tri thức và truy xuất

[Danh mục đặc tả](../README.md) · [Bộ 001](../001-phishing-assessment/spec.md) · [Bộ 002](../002-hax-postgresql-handover/spec.md)

Phạm vi gồm vòng đời nguồn, thẻ tri thức và chất lượng truy xuất. Xem [mô hình dữ liệu](../002-hax-postgresql-handover/data-model.md) và [Agent](../agent/README.md) để xác định dữ liệu nào được phép đưa vào lời khuyên.

## Mốc riêng của RAG

| Mốc | Đầu ra | Phụ thuộc và trạng thái |
|---|---|---|
| 001 · [Spec](001-grounded-retrieval/spec.md) · [Plan](001-grounded-retrieval/plan.md) · [Tasks](001-grounded-retrieval/tasks.md) | [Chấm truy hồi theo đoạn](001-grounded-retrieval/quickstart.md), phân tích bước tư vấn, quyền và đánh giá đầu cuối | Dùng kho EV04. [Đã chạy 156 truy vấn](001-grounded-retrieval/report.md), chưa đạt điều kiện phát hành |

## Tra công việc trong các bộ dùng chung

| Bộ | Task | Công việc | Đầu ra cần kiểm |
|---|---|---|---|
| [001](../001-phishing-assessment/tasks.md) | T016 | Tra vòng đời tri thức | Phân biệt duyệt, phát hành và thu hồi |
| [002](../002-hax-postgresql-handover/tasks.md) | T023–T024 | Kiểm nguồn và phát hành phiên bản | Chỉ truy xuất nguồn đã phát hành, còn hiệu lực |
| [002](../002-hax-postgresql-handover/tasks.md) | T032–T033 | Quản lý thẻ ngữ cảnh và thu thập nguồn | Truy vết được nguồn, quyền dùng và thời hạn |
| [002](../002-hax-postgresql-handover/tasks.md) | T035, T038 | Đo Recall@5 và kiểm việc chặn nguồn | Thử nguồn hết hạn, thu hồi và trường hợp không tìm thấy |
| [005 Agent V1](../005-agent-evaluation/tasks.md) | EV04 | [Kho 29 bản gốc](../../../data/raw/agent-vn/v1-sources/README.md) · [Chạy ba tiêu chí RAG với --bundled](../../../eval/agents/v1_quality/README.md) | [Đã đối chiếu](../../../eval/agents/v1_quality/baseline/rag-receipt.json) cả 29 bản lưu. Hai tiêu chí chất lượng còn trượt |
