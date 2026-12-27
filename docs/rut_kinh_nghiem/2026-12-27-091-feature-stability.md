# 091 · Bài học · Độ bền của từng nhóm tín hiệu

[Báo cáo](../../reports/kaggle-091.md) · [Nhật ký liên quan](../next_turn/2026-12-27-091-feature-stability.md) · [Kế hoạch](../specs/training/003-b1-b3-lock/plan.md) · [Bằng chứng](../../reports/kaggle-091/sha256.json)

Phase 5 · experiment/ml-feature-stability-091 → develop. Đã đọc đủ 91 cặp đến 090 gồm 075B, cả hai mục lục và sổ rủi ro. Kaggle 155467369 v1 COMPLETE. 369 kiểm thử đạt. Đã kiểm 600 pin theo nhóm và 45 pin theo thời gian. TP, FP, TN, FN trùng khi tái lập F70, F65, F57.

Cùng 3.704 trang muộn gồm 1.365 phishing và 2.339 hợp lệ, B3 gốc chia theo nhóm đạt 69,57% / 1,23%. Chỉ học giai đoạn trước đạt 61,52% / 1,18%, giảm 8,04 điểm Recall. Cũng thay đổi cỡ mẫu, nhóm và ngưỡng nên không quy toàn bộ cho thời gian. Heading ở phép kiểm B3 thời gian đạt 56,76% / 1,03%.

092 rà điều kiện từng tuyến và giữ xác nhận đóng khi thiếu nguồn. Chưa đo xuyên nguồn vì chỉ một nguồn phát triển có đủ HTML và quyền. Không đưa cột mới vào mô hình đang giữ. Giữ ROOT 083, baseline 022, B3 016, chuẩn 020, test và xác nhận đóng. Không học từ CompPhish. G2 mở, chưa merge.
