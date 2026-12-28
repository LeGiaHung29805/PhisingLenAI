# Training · Thực nghiệm PhisingLenAI

[Đặc tả gốc](../README.md) · [Kế hoạch sáu phase](../../../phisingml/KE_HOACH_TRAIN.md) · [Nhật ký tiếp nối](../../next_turn/README.md)

[Rà nguồn 075](../../../reports/independent-sources-075.md) · [Lộ trình 075–077](003-b1-b3-lock/plan.md#lộ-trình-075077) · [Checklist 075–077](003-b1-b3-lock/tasks.md#lộ-trình-075077) · [Kết luận 074](../../../reports/ml-readiness-074.md) · Phase 5, G2 chưa đạt, 004 chưa mở · [Lộ trình 063–074](003-b1-b3-lock/plan.md#lộ-trình-063072) · [Checklist](003-b1-b3-lock/tasks.md#lộ-trình-072074)

**Baseline B1 từ lượt 023** · [022](../../../reports/kaggle-022.md) · [Khóa artifact và ngưỡng](003-b1-b3-lock/baseline-b1.json). Dùng làm đối chứng nghiên cứu, giữ nguyên B3 016 và test đóng.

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

[Lộ trình 078–081](003-b1-b3-lock/plan.md#lộ-trình-078081) · [Checklist 078–081](003-b1-b3-lock/tasks.md#lộ-trình-078081) · ROOT, độ nhạy HTTPS, nhóm feature, chuyển nguồn và xác nhận độc lập.

[081 · Kiểm toán](../../../reports/kaggle-081.md) · [Kế hoạch](003-b1-b3-lock/plan.md#sc-081--kế-hoạch-đăng-ký-trước). Cảnh báo giao mẫu tune 047 với held ROOT khi thay nhóm. Không dùng điểm này để nghiệm thu. Xác nhận độc lập chuyển sang 081B.

[082 · Tổng kiểm toán](../../../reports/kaggle-082.md) · [Kế hoạch 082–085](003-b1-b3-lock/plan.md#sc-082) · [Sổ rủi ro](../../rut_kinh_nghiem/TONG_HOP.md). Tiếp theo 083 đánh giá ROOT lồng nhau. G2 còn mở.

[083 · ROOT lồng nhau](003-b1-b3-lock/plan.md#sc-083) · [Nhiệm vụ](003-b1-b3-lock/tasks.md#sc-083--root-lồng-nhau) · [Đặc tả](003-b1-b3-lock/spec.md#sc-083--root-với-ngưỡng-lồng-nhau).

[083 · Kết quả](../../../reports/kaggle-083.md) · W50 có dự phòng đạt 86,27% Recall và 1,40% FPR. Đã chọn lại 75 ngưỡng theo tune. Tiếp theo 084 so cặp. G2 còn mở, test đóng.

[084 · Kế hoạch đối chiếu ROOT](003-b1-b3-lock/plan.md#sc-084) · [Checklist](003-b1-b3-lock/tasks.md#sc-084--đối-chiếu-từng-mẫu).

[084 · Đối chiếu 077 và 083](../../../reports/kaggle-084.md) · 1.228 quyết định W50 đổi do ngưỡng. 085 kiểm thiên lệch và học tắt. G2 còn mở, test đóng.

[085 · Thiên lệch HTTPS và cấu trúc URL](003-b1-b3-lock/plan.md#sc-085) · [Checklist](003-b1-b3-lock/tasks.md#sc-085--thiên-lệch-và-học-tắt).

[085 · Kết quả kiểm tra thiên lệch và học tắt](../../../reports/kaggle-085.md) · W50 86,27% Recall và 1,40% FPR trên pilot. Nhóm HTTPS ngoài gốc có miền con và không query chỉ đạt 64,85% Recall. Chưa có xác nhận độc lập mới. G2 mở, test đóng.

[086 · Kế hoạch kiểm toán nhãn và HTML của 179 ca](003-b1-b3-lock/plan.md#sc-086--kiểm-toán-179-ca-bỏ-sót-lặp) · [Checklist](003-b1-b3-lock/tasks.md#sc-086--kiểm-toán-179-ca-bỏ-sót).

[086 · Nhãn, HTML và tín hiệu trong 179 trang](../../../reports/kaggle-086.md) · 10.889 nhãn train khớp nguồn. 79/127 trang có trường định danh hoặc nhạy cảm chưa thấy đích gửi rõ. Chưa đủ chứng cứ để thay đổi mô hình. Test đóng, G2 mở.

[087–092 · Kiểm toán feature và độ ổn định xuyên nguồn](003-b1-b3-lock/spec.md#lộ-trình-087092--tín-hiệu-có-thể-sử-dụng-xuyên-nguồn) · [Kế hoạch 087](003-b1-b3-lock/plan.md#sc-087) · [Tasks](003-b1-b3-lock/tasks.md#lộ-trình-087092).

[087 · Bảng đối chiếu CompPhish và B3](../../../reports/kaggle-087.md) · [Bàn giao](../../next_turn/2026-12-27-087-feature-audit.md) · [Bài học](../../rut_kinh_nghiem/2026-12-27-087-feature-audit.md).

[088 · Quan hệ trường nhập, form và đích nhận](../../../reports/kaggle-088.md) · [Bàn giao](../../next_turn/2026-12-27-088-form-destination.md) · [Bài học](../../rut_kinh_nghiem/2026-12-27-088-form-destination.md).

[089 · Thương hiệu theo vùng URL và HTML](../../../reports/kaggle-089.md) · [Bàn giao](../../next_turn/2026-12-27-089-brand-regions.md) · [Bài học](../../rut_kinh_nghiem/2026-12-27-089-brand-regions.md).

[090 · Đích tải tệp, rút gọn và dấu hiệu tĩnh](../../../reports/kaggle-090.md) · [Bàn giao](../../next_turn/2026-12-27-090-static-links.md) · [Bài học](../../rut_kinh_nghiem/2026-12-27-090-static-links.md).

[091 · Độ bền của từng nhóm tín hiệu](../../../reports/kaggle-091.md) · [Bàn giao](../../next_turn/2026-12-27-091-feature-stability.md) · [Bài học](../../rut_kinh_nghiem/2026-12-27-091-feature-stability.md).

[092 · Kiểm tra điều kiện xác nhận](../../../reports/kaggle-092.md) · [Bàn giao](../../next_turn/2026-12-27-092-readiness.md) · [Bài học](../../rut_kinh_nghiem/2026-12-27-092-readiness.md).

[093 · Vì sao B3 hụt Recall theo thời gian](003-b1-b3-lock/spec.md#sc-093--vì-sao-b3-hụt-recall-theo-thời-gian) · [Đăng ký](003-b1-b3-lock/plan.md#sc-093) · [Checklist](003-b1-b3-lock/tasks.md#sc-093--kiểm-soát-thời-gian-số-lượng-và-ngưỡng).

[093 · Báo cáo B3 theo thời gian và cỡ mẫu](../../../reports/kaggle-093.md) · [Bàn giao](../../next_turn/2026-12-28-093-temporal-controls.md) · [Bài học](../../rut_kinh_nghiem/2026-12-28-093-temporal-controls.md).

[094 · Cấu trúc URL và Recall B3](003-b1-b3-lock/spec.md#sc-094--cấu-trúc-url-và-recall-b3) · [Kế hoạch đối chiếu W50](003-b1-b3-lock/plan.md#sc-094) · [Checklist](003-b1-b3-lock/tasks.md#sc-094--kiểm-soát-cấu-trúc-url-và-đối-chiếu-w50).

[094 · Báo cáo đối chứng B3 và W50](../../../reports/kaggle-094.md) · [Bàn giao](../../next_turn/2026-12-28-094-url-structure.md) · [Bài học](../../rut_kinh_nghiem/2026-12-28-094-url-structure.md).

[095 · Vì sao B3 tăng Recall nhưng W50 tăng ít](003-b1-b3-lock/spec.md#sc-095--vì-sao-b3-tăng-recall-nhưng-w50-tăng-ít) · [Kế hoạch](003-b1-b3-lock/plan.md#sc-095) · [Checklist](003-b1-b3-lock/tasks.md#sc-095--đối-chiếu-quyết-định-b3-và-w50).

[095 · Báo cáo vì sao B3 tăng Recall nhưng W50 tăng ít](../../../reports/kaggle-095.md) · [Bàn giao](../../next_turn/2026-12-28-095-w50-recall.md) · [Bài học](../../rut_kinh_nghiem/2026-12-28-095-w50-recall.md).
