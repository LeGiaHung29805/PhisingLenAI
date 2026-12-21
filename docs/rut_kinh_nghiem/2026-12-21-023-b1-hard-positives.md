# Lượt 023 · Tăng trọng số chưa giúp tăng recall

Kaggle 153724116 v1 hoàn tất. 2.762 dương khó ngoài fold, 2.742 dùng HTTPS. H2 phát hiện lại 3 mẫu dương cũ nhưng mất 3 mẫu khác. Chỉ một mẫu trong 97 FN chung cũ được phát hiện lại. Validation 802 TP và 61 FP, kém baseline 022 một FP.

Tăng trọng số H4 hoặc thêm âm khó H2N đều làm giảm TP ở cùng trần FP. Chưa thể kết luận lỗi nhãn hoặc giới hạn của URL chỉ từ phép thử này. Kiểm hai giả thuyết trên train trước khi đổi đặc trưng. Giữ baseline 022, B3 và test đóng.

[Báo cáo](../../reports/kaggle-023.md) · [CSV](../../reports/kaggle-023/metrics.csv) · [Nhật ký liên quan](../next_turn/2026-12-21-023-b1-hard-positives.md) · [Training 003](../specs/training/003-b1-b3-lock/spec.md)
