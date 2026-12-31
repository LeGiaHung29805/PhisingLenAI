# Training · Thực nghiệm PhisingLenAI

[Đặc tả gốc](../README.md) · [Kế hoạch sáu phase](../../../phisingml/KE_HOACH_TRAIN.md) · [Nhật ký tiếp nối](../../next_turn/README.md)

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| Baseline Phase 1–3 | [Phạm vi ML trong bộ 002](../002-hax-postgresql-handover/spec.md) | [Kế hoạch](../../../phisingml/KE_HOACH_TRAIN.md) | [T027–T031](../002-hax-postgresql-handover/tasks.md) | [Baseline PhreshPhish](../../../reports/baseline.md) |
| 001 · Loại thử biến và chọn ứng viên | [Spec](001-ml-ablation-selection/spec.md) | [Plan](001-ml-ablation-selection/plan.md) | [Tasks](001-ml-ablation-selection/tasks.md) | [Ablation và kiểm bằng chứng](../../../reports/p04-ablation.md) |
| 002 · Quy mô B1 | [Spec](002-b1-scale-up/spec.md) | [Plan](002-b1-scale-up/plan.md) | [Tasks](002-b1-scale-up/tasks.md) | [Kết quả 011](../../../reports/kaggle-011.md) |
| 003 · Khóa B1 và B3 trước 015 | [Spec](003-b1-b3-lock/spec.md) | [Plan](003-b1-b3-lock/plan.md) | [Tasks](003-b1-b3-lock/tasks.md) | [Rà soát 001–014](../../../reports/ml-review-001-014.md) |
| 004 · Sau nghiệm thu ML và XAI | [Spec](004-text-fusion/spec.md) | [Plan](004-text-fusion/plan.md) | [Tasks](004-text-fusion/tasks.md) | PhoBERT, XLM-R, B4 · Chưa mở |

Bắt đầu từ nhật ký liên quan và bài học cùng lượt. Khi thêm mốc, tạo thư mục số kế tiếp trong Training, liên kết spec, plan, tasks và báo cáo trong mục lục này.

## Quy định cho mọi lượt train từ lượt 005

Áp dụng cho cả chạy lại baseline, thử mô hình, ablation, tuning, hiệu chuẩn và fit cuối. Các lượt 001–004 giữ nguyên thông tin môi trường đã ghi.

1. **Trước khi chạy**. Dùng xác thực Kaggle ngoài repo. Kiểm tra quota, quyền riêng tư và phiên trùng. Chọn một GPU đủ bộ nhớ, ưu tiên chi phí thấp như T4. Đặt timeout và ghi dự toán. Nếu thiếu quota, quyền hoặc GPU, ghi lý do dừng và giữ nguyên kết quả gần nhất. Không tự nạp tiền hay chuyển sang train trên máy cá nhân.
2. **Dữ liệu**. Chạy pipeline trong Kaggle Notebooks. Đọc trực tiếp từ nguồn được phép theo revision và checksum đã khóa, dùng streaming hoặc thư mục tạm của job. Ưu tiên dữ liệu trên Kaggle. Khi cần chuyển dữ liệu, kiểm checksum và dọn file tạm sau khi tải lên riêng tư. Chỉ lấy phần được phép cho phase hiện tại. Kiểm tra split_hash và giao nhóm trước khi fit. Nếu pipeline cũ cần test để tái tạo split, dùng chỉ mục nhóm đã xác minh hoặc dừng để sửa pipeline. Giữ test đóng đến khi đạt G2 và được duyệt mở.
3. **Thiết bị**. Ghi job ID, link, GPU thực tế từ CUDA hoặc nvidia-smi, commit, phiên bản thư viện, seed và cấu hình. Chạy thử nhỏ trong job. Bật CUDA cho estimator có hỗ trợ và kiểm tra thiết bị sau fit. Dừng nếu estimator yêu cầu CUDA rơi về CPU. Có thể chạy đối chứng CPU riêng trên Kaggle với nhãn thiết bị rõ ràng. Ghi rõ các bước CPU trong job như tiền xử lý hoặc logistic regression của scikit-learn. Máy cá nhân chỉ đóng gói dữ liệu đã được phép, điều phối, chạy unit test với fixture và nhận kết quả.
4. **Đầu ra**. Đưa artifact cần giữ vào kho riêng đã được phép, kiểm checksum trước khi kết thúc job. Chỉ đưa báo cáo tổng hợp về máy. Không ghi token, URL mẫu hoặc HTML vào log, CSV hay Git. Dọn bản tạm và cache dataset của job. Nếu lần chạy lỗi, ghi bước lỗi, trạng thái job và chi phí đã biết, không gán chỉ số cũ cho lượt mới.
5. **Bàn giao**. Gửi bảng so sánh với lượt trước và CSV theo run, model, tuyến và split. Ghi revision, split_hash, ngưỡng, số mẫu từng lớp, TP/FP/TN/FN, recall, FPR, precision, Macro-F1, PR-AUC, ROC-AUC, Brier, ECE, thời gian và chi phí. Nêu rõ khác biệt tập đo. Xét recall ≥ 80% và FPR < 2% trên số đếm chưa làm tròn. Cập nhật tasks, next_turn và rut_kinh_nghiem. Hai chỉ số này chưa đủ để kết luận đạt G2.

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
| Quy trình chung cho nhiều mô hình | `training/001-ml-ablation-selection/` |
| Cấu hình URL và cách dự phòng khi thiếu HTML | `training/models/B1/` |
| So sánh riêng XGBoost trên URL | `training/models/B1/experiments/E02/` |
| Kết hợp URL và HTML với các biến tương tác | `training/models/B3/experiments/E03/` |

Chỉ mở bộ riêng khi cần mô tả mục tiêu, giao thức hoặc điều kiện nghiệm thu độc lập. Liên kết ngược từ thí nghiệm tới cấu hình và mốc chung. Ghi đối chứng, ID tập, cách đo, ngân sách FPR và điều kiện dừng trước khi chạy.

Giữ checklist sáu phase trong `phisingml/KE_HOACH_TRAIN.md`, cấu hình chạy trong `phisingml/experiments/`, kết quả đã rà trong `reports/` và dữ liệu từng run trong `artifacts/runs/`. Mỗi biến thể tham số dùng run_id riêng, không cần tạo thêm spec.
