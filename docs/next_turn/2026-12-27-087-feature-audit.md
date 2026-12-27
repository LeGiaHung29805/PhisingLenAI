# 087 · Bàn giao · Bảng đối chiếu CompPhish và B3

[Báo cáo](../../reports/kaggle-087.md) · [Nhật ký liên quan](../rut_kinh_nghiem/2026-12-27-087-feature-audit.md) · [Kế hoạch](../specs/training/003-b1-b3-lock/plan.md) · [Bằng chứng](../../reports/kaggle-087/sha256.json)

Phase 5 · experiment/ml-feature-audit-087 → develop. Đã đọc đủ 87 cặp đến 086 gồm 075B, cả hai mục lục và sổ rủi ro. Kaggle 155424364 v1 và 155430227 v1 COMPLETE. Kế hoạch 30b94db, mã 82731f9 và 1995a4f. 362 kiểm thử đạt.

70 định nghĩa, 62 cột gốc, 115 mục theo họ biến và 87 lượt lịch sử. Gắn thử 67 cột, 10.889 hàng và 8.321 nhóm. Kiểm 7.907 cặp trên 10.787 trang. Không fit, W50 của 083 vẫn 86,27% / 1,40% trên pilot.

088 tách trạng thái đích của đúng form và đo FP đăng nhập hợp lệ. Giữ Phish360 riêng đến khi rõ quyền, thời điểm và trùng nhóm. Giữ ROOT 083, baseline 022, B3 016, chuẩn 020, test và xác nhận đóng. Không học từ CompPhish. G2 mở, chưa merge.
