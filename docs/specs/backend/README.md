# Backend · API, lưu trữ và tích hợp

[Danh mục đặc tả](../README.md) · [Bộ 001](../001-phishing-assessment/spec.md) · [Bộ 002](../002-hax-postgresql-handover/spec.md)

Tra [hợp đồng API](../002-hax-postgresql-handover/contracts/api.md), [schema PostgreSQL](../002-hax-postgresql-handover/database/001_schema.sql) và [OpenAPI](../v4.1/ENG02_OpenAPI_v4.1.json). Chốt quyền và giao dịch trước khi tích hợp nghiệp vụ.

## Tra công việc trong các bộ dùng chung

| Bộ | Task | Công việc | Đầu ra cần kiểm |
|---|---|---|---|
| [001](../001-phishing-assessment/tasks.md) | T002–T008 | Tra yêu cầu nền về snapshot, suy luận và bằng chứng | Xác định nơi ghi quyết định P1 |
| [002](../002-hax-postgresql-handover/tasks.md) | T001–T007 | Chuẩn bị hợp đồng, lưu trữ, danh tính và idempotency | Có thể kiểm quyền và xử lý retry |
| [002](../002-hax-postgresql-handover/tasks.md) | T008–T013 | Tích hợp snapshot, feature, bundle và API đánh giá | Ghi P1 một lần, truy vết được bằng chứng |
| [002](../002-hax-postgresql-handover/tasks.md) | T015–T020 | Quản lý phiên, lịch sử và phản hồi | Giữ nguyên P1 khi xác minh, tách dữ liệu theo chủ sở hữu |
| [002](../002-hax-postgresql-handover/tasks.md) | T023–T025, T038 | Quản trị phiên bản và kiểm thử tích hợp | Kiểm quyền, thu hồi và rollback qua API |
