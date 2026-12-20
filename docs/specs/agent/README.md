# Agent · Xác minh và tư vấn

[Danh mục đặc tả](../README.md) · [Bộ 001](../001-phishing-assessment/spec.md) · [Bộ 002](../002-hax-postgresql-handover/spec.md)

Tra [thiết kế Agent và điều phối](../v4.1/agents/ENG02_08_Agent_and_Orchestrator_v4.1.docx). Ghi ở đây cách chọn câu hỏi và tạo lời khuyên. Dẫn sang [RAG](../rag/README.md) cho quy tắc chọn nguồn và [Backend](../backend/README.md) cho trạng thái phiên.

## Tra công việc trong các bộ dùng chung

| Bộ | Task | Công việc | Đầu ra cần kiểm |
|---|---|---|---|
| [001](../001-phishing-assessment/tasks.md) | T010–T012 | Tra luồng xác minh và lời khuyên | Xác định bước hỏi, trả lời và dừng |
| [002](../002-hax-postgresql-handover/tasks.md) | T015–T017 | Kiểm chuyển trạng thái, P2 và ngân sách EXPLAIN | P1 giữ nguyên, timeout có phương án dự phòng |
| [002](../002-hax-postgresql-handover/tasks.md) | T035 | Đánh giá bằng phát lại hội thoại và lập kế hoạch HAX | Tách kết quả fixture khỏi kết quả với người thật |
