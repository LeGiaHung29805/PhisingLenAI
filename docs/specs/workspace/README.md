# Workspace · Môi trường và công cụ chung

[Danh mục đặc tả](../README.md) · [Bộ 001](../001-phishing-assessment/spec.md) · [Bộ 002](../002-hax-postgresql-handover/spec.md)

Đọc [hướng dẫn khởi động](../../../README.md) và [cấu hình cục bộ](../../CONFIGURATION.md) trước khi chạy bản thử. Đặt công cụ dùng cho nhiều mảng tại đây. Các hành vi màn hình thuộc [Frontend](../frontend/README.md).

## Tra công việc trong các bộ dùng chung

| Bộ | Task | Công việc | Đầu ra cần kiểm |
|---|---|---|---|
| [001](../001-phishing-assessment/tasks.md) | T001 | Kiểm tra package, môi trường và lockfile | Chạy được kiểm tra health và build |
| [002](../002-hax-postgresql-handover/tasks.md) | T001, T039 | Chuẩn bị phụ thuộc và kiểm dữ liệu Workbench | Bản thử và fixture đồng bộ với nguồn |
| [002](../002-hax-postgresql-handover/tasks.md) | T040 | Chạy lại quickstart và cập nhật hướng dẫn | Người tiếp nhận có thể tái lập môi trường |
