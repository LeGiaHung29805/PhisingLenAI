# Training · Dữ liệu, mô hình và thực nghiệm

[Danh mục đặc tả](../README.md) · [Bộ 001](../001-phishing-assessment/spec.md) · [Bộ 002](../002-hax-postgresql-handover/spec.md)

Bắt đầu tại [kế hoạch sáu phase](../../../phisingml/KE_HOACH_TRAIN.md) và [danh mục dữ liệu](../../DATASETS.md). Dùng [thiết kế ML](../v4.1/ml/ENG02_06_Data_and_ML_Experiment_v4.1.docx) và [thiết kế XAI](../v4.1/ml/ENG02_07_XAI_and_Evidence_v4.1.docx) để đối chiếu tiêu chí.

## Tra công việc trong các bộ dùng chung

| Bộ | Task | Công việc | Đầu ra cần kiểm |
|---|---|---|---|
| [001](../001-phishing-assessment/tasks.md) | T013–T015 | Tra yêu cầu gốc về train và đánh giá | Xác định phạm vi baseline và XAI |
| [002](../002-hax-postgresql-handover/tasks.md) | T027–T029 | Phase 1 · Kiểm nguồn, chia nhóm và gán nhãn | Manifest, split đã kiểm, quy tắc phân xử nhãn |
| [002](../002-hax-postgresql-handover/tasks.md) | T009, T030 | Phase 2–3 · So thuật toán và nhóm đặc trưng | Schema dùng chung, đối chứng E01–E03 và B2 |
| [002](../002-hax-postgresql-handover/tasks.md) | T012, T030–T031 | Phase 4–5 · Loại thử biến, XAI, hiệu chuẩn và chọn ngưỡng | Giải thích kiểm chứng được và cấu hình đã khóa |
| [002](../002-hax-postgresql-handover/tasks.md) | T010, T031 | Phase 6 · Kiểm bundle và đo trên test | Báo cáo theo độ phủ và phiên bản |
| [002](../002-hax-postgresql-handover/tasks.md) | T037 | Sau nghiệm thu ML · Thử E04a, E04b, E05 | Đánh giá riêng ở chế độ shadow |

## Tra theo cấu hình và thí nghiệm

Mã B chỉ cấu hình đầu vào. Mã E chỉ phép thử. Một cấu hình có thể có nhiều phép thử. Ví dụ E01 và E02 cùng dùng URL của B1 để so Logistic Regression với XGBoost.

| Khi cần đặc tả riêng cho… | Đường dẫn dự kiến từ `docs/specs/` |
|---|---|
| Quy trình chung cho nhiều mô hình | `training/001-data-pipeline/` |
| Cấu hình URL và cách dự phòng khi thiếu HTML | `training/models/B1/` |
| So sánh riêng XGBoost trên URL | `training/models/B1/experiments/E02/` |
| Kết hợp URL và HTML với các biến tương tác | `training/models/B3/experiments/E03/` |

Chỉ mở bộ riêng khi cần mô tả mục tiêu, giao thức hoặc điều kiện nghiệm thu độc lập. Liên kết ngược từ thí nghiệm tới cấu hình và mốc chung. Ghi đối chứng, ID tập, cách đo, ngân sách FPR và điều kiện dừng trước khi chạy.

Giữ checklist sáu phase trong `phisingml/KE_HOACH_TRAIN.md`, cấu hình chạy trong `phisingml/experiments/`, kết quả đã rà trong `reports/` và dữ liệu từng run trong `artifacts/runs/`. Mỗi biến thể tham số dùng run_id riêng, không cần tạo thêm spec.
