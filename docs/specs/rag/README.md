# RAG · Tri thức và truy xuất

[Danh mục đặc tả](../README.md) · [Bộ 001](../001-phishing-assessment/spec.md) · [Bộ 002](../002-hax-postgresql-handover/spec.md)

Phạm vi gồm vòng đời nguồn, thẻ tri thức và chất lượng truy xuất. Xem [mô hình dữ liệu](../002-hax-postgresql-handover/data-model.md) và [Agent](../agent/README.md) để xác định dữ liệu nào được phép đưa vào lời khuyên.

## Tra công việc trong các bộ dùng chung

| Bộ | Task | Công việc | Đầu ra cần kiểm |
|---|---|---|---|
| [001](../001-phishing-assessment/tasks.md) | T016 | Tra vòng đời tri thức | Phân biệt duyệt, phát hành và thu hồi |
| [002](../002-hax-postgresql-handover/tasks.md) | T023–T024 | Kiểm nguồn và phát hành phiên bản | Chỉ truy xuất nguồn đã phát hành, còn hiệu lực |
| [002](../002-hax-postgresql-handover/tasks.md) | T032–T033 | Quản lý thẻ ngữ cảnh và thu thập nguồn | Truy vết được nguồn, quyền dùng và thời hạn |
| [002](../002-hax-postgresql-handover/tasks.md) | T035, T038 | Đo Recall@5 và kiểm việc chặn nguồn | Thử nguồn hết hạn, thu hồi và trường hợp không tìm thấy |
