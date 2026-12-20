# Training · Thực nghiệm PhisingLenAI

[Đặc tả gốc](../README.md) · [Kế hoạch sáu phase](../../../phisingml/KE_HOACH_TRAIN.md) · [Nhật ký tiếp nối](../../next_turn/README.md)

| Mốc | Đặc tả | Kế hoạch | Công việc | Đầu ra |
|---|---|---|---|---|
| Baseline Phase 1–3 | [Phạm vi ML trong bộ 002](../002-hax-postgresql-handover/spec.md) | [Kế hoạch](../../../phisingml/KE_HOACH_TRAIN.md) | [T027–T031](../002-hax-postgresql-handover/tasks.md) | [Baseline PhreshPhish](../../../reports/baseline.md) |
| 001 · Loại thử biến và chọn ứng viên | [Spec](001-ml-ablation-selection/spec.md) | [Plan](001-ml-ablation-selection/plan.md) | [Tasks](001-ml-ablation-selection/tasks.md) | [Ablation và kiểm bằng chứng](../../../reports/p04-ablation.md) |
| 002 · Quy mô B1 | [Spec](002-b1-scale-up/spec.md) | [Plan](002-b1-scale-up/plan.md) | [Tasks](002-b1-scale-up/tasks.md) | [Kết quả 011](../../../reports/kaggle-011.md) |

Bắt đầu từ nhật ký liên quan và bài học cùng lượt. Khi thêm mốc, tạo thư mục số kế tiếp trong Training, liên kết spec, plan, tasks và báo cáo trong mục lục này.

## Quy định cho mọi lượt train từ lượt 005

Áp dụng cho cả chạy lại baseline, thử mô hình, ablation, tuning, hiệu chuẩn và fit cuối. Các lượt 001–004 giữ nguyên thông tin môi trường đã ghi.

1. **Trước khi chạy**. Dùng xác thực Kaggle ngoài repo. Kiểm tra quota, quyền riêng tư và phiên trùng. Chọn một GPU đủ bộ nhớ, ưu tiên chi phí thấp như T4. Đặt timeout và ghi dự toán. Nếu thiếu quota, quyền hoặc GPU, ghi lý do dừng và giữ nguyên kết quả gần nhất. Không tự nạp tiền hay chuyển sang train trên máy cá nhân.
2. **Dữ liệu**. Chạy pipeline trong Kaggle Notebooks. Đọc trực tiếp từ nguồn được phép theo revision và checksum đã khóa, dùng streaming hoặc thư mục tạm của job. Ưu tiên dữ liệu trên Kaggle. Khi cần chuyển dữ liệu, kiểm checksum và dọn file tạm sau khi tải lên riêng tư. Chỉ lấy phần được phép cho phase hiện tại. Kiểm tra split_hash và giao nhóm trước khi fit. Nếu pipeline cũ cần test để tái tạo split, dùng chỉ mục nhóm đã xác minh hoặc dừng để sửa pipeline. Giữ test đóng đến khi đạt G2 và được duyệt mở.
3. **Thiết bị**. Ghi job ID, link, GPU thực tế từ CUDA hoặc nvidia-smi, commit, phiên bản thư viện, seed và cấu hình. Chạy thử nhỏ trong job. Bật CUDA cho estimator có hỗ trợ và kiểm tra thiết bị sau fit. Dừng nếu estimator yêu cầu CUDA rơi về CPU. Có thể chạy đối chứng CPU riêng trên Kaggle với nhãn thiết bị rõ ràng. Ghi rõ các bước CPU trong job như tiền xử lý hoặc logistic regression của scikit-learn. Máy cá nhân chỉ đóng gói dữ liệu đã được phép, điều phối, chạy unit test với fixture và nhận kết quả.
4. **Đầu ra**. Đưa artifact cần giữ vào kho riêng đã được phép, kiểm checksum trước khi kết thúc job. Chỉ đưa báo cáo tổng hợp về máy. Không ghi token, URL mẫu hoặc HTML vào log, CSV hay Git. Dọn bản tạm và cache dataset của job. Nếu lần chạy lỗi, ghi bước lỗi, trạng thái job và chi phí đã biết, không gán chỉ số cũ cho lượt mới.
5. **Bàn giao**. Gửi bảng so sánh với lượt trước và CSV theo run, model, tuyến và split. Ghi revision, split_hash, ngưỡng, số mẫu từng lớp, TP/FP/TN/FN, recall, FPR, precision, Macro-F1, PR-AUC, ROC-AUC, Brier, ECE, thời gian và chi phí. Nêu rõ khác biệt tập đo. Xét recall ≥ 80% và FPR < 2% trên số đếm chưa làm tròn. Cập nhật tasks, next_turn và rut_kinh_nghiem. Hai chỉ số này chưa đủ để kết luận đạt G2.

## Nhật ký bắt buộc từ lượt 013

Áp dụng cho mọi lượt fit, kể cả baseline, ablation, tuning, hiệu chuẩn và fit cuối. Khi chạy lại mã cũ, bổ sung ghi log trước khi gửi. Mở Logs và Output của đúng phiên bản Kaggle để kiểm tra.

1. In ngay cấu hình thực tế, bao gồm mặc định, dữ liệu và split đã khóa, số hàng theo lớp, seed, thư viện, thiết bị, ngân sách thời gian. Ghi thời gian thực chạy, CPU, RAM đỉnh, GPU và VRAM nếu dùng. Ghi rõ khi không áp dụng hay không đo được. Không ghi bí mật, URL mẫu hoặc HTML.
2. In tiến độ có flush theo epoch, iteration hoặc mốc số cây thực. Ghi số vòng đã chạy, giới hạn, hội tụ và lý do dừng nếu thuật toán cung cấp. Không coi max_iter là số vòng thực. Ghi loss thực khi có, phân biệt loss đánh giá với hàm tối ưu. Không tạo epoch giả cho mô hình cổ điển.
3. Khi tuning, dùng Optuna và ghi miền tìm kiếm, sampler, seed, mục tiêu, ngân sách, tham số, trạng thái, thời gian và kết quả từng trial kể cả lỗi hoặc cắt sớm. Với lượt cấu hình cố định, ghi rõ lý do và bỏ qua tìm kiếm. Báo train và validation theo cấu hình và fold, kèm ngưỡng, recall, FPR, precision, Macro-F1, PR-AUC, ROC-AUC, ECE, Brier và ma trận nhầm lẫn. Phân biệt điểm sàng lọc, chọn ngưỡng và xác nhận. Chỉ tuning trong train, không dùng test để vẽ đường học.
4. Xuất hyperparameters.json, training_history.csv, metrics.csv và learning_curve.png trong Output. JSON chứa cấu hình và phiên bản, CSV lịch sử có bước thực và tài nguyên, CSV kết quả ghi rõ mô hình, split, trial và fold. Vẽ recall, FPR và loss khi đo được trên train và validation. Ghi rõ lý do thiếu trường hoặc đường cong. Lưu thêm bảng trials.csv khi tuning.
5. Trước bàn giao, kiểm tra trạng thái job và phiên bản, đối chiếu log với tệp, tính lại metric từ số đếm, kiểm tra đủ trial và khả năng đọc biểu đồ. Liên kết job, CSV và PNG trong nhật ký. Nếu thiếu bằng chứng, đánh dấu lượt chưa hoàn tất và ghi cách khắc phục.
