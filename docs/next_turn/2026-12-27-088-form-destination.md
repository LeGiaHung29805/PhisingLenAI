# 088 · Bàn giao · Quan hệ trường nhập, form và đích nhận

[Báo cáo](../../reports/kaggle-088.md) · [Nhật ký liên quan](../rut_kinh_nghiem/2026-12-27-088-form-destination.md) · [Kế hoạch](../specs/training/003-b1-b3-lock/plan.md) · [Bằng chứng](../../reports/kaggle-088/sha256.json)

Phase 5 · experiment/ml-form-destination-088 → develop. Đã đọc đủ 88 cặp đến 087 gồm 075B, cả hai mục lục và sổ rủi ro. Kaggle 155431951 v2 COMPLETE. 365 kiểm thử đạt. Đối soát 525 pin và 31.500 vòng CatBoost đạt.

F70 tăng trung bình 4 TP và 4 FP. W50 đạt 86,37% / 1,46% so với 86,27% / 1,40%. Không biến nào vượt đủ tiêu chí sàng lọc.

089 kiểm riêng vùng thương hiệu trên cùng nhóm, không ghép các cờ form vào mô hình gốc. Giữ ROOT 083, baseline 022, B3 016, chuẩn 020, test và xác nhận đóng. Không học từ CompPhish. G2 mở, chưa merge.
