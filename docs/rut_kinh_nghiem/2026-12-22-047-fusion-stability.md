# 047 · Giới hạn FPR khi chọn ngưỡng

[Kaggle 154075280 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-fusion-stability-047/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-047.md) · [Bàn giao](../next_turn/2026-12-22-047-fusion-stability.md)

Ở ngân sách 2%, 25/75 vi phạm FPR cả 5 lần chia mới dù 046 đạt. 50/50 trung bình 1,990% vẫn vi phạm 2 lần. Ở 1,5%, cả hai đạt 5/5, đổi lại mất 1,93 và 2,47 điểm Recall. Mức trung bình che khuất fold xấu nhất (3,09% và 2,58%). Thiếu HTML chỉ có 1 FP mỗi lần.

Việc thay đồng thời nhóm học, hiệu chuẩn, chọn ngưỡng và chấm chưa tách được nguyên nhân. Lượt sau nên cô lập biến động chọn ngưỡng, kiểm FP có tập trung trong vài nhóm và giữ nguyên dữ liệu chấm. Không xem các lần chia lại là xác nhận độc lập.
