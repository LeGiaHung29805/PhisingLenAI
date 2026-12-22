# 065 · Bàn giao kiểm toán template

[Kaggle 154162808 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-template-audit-065/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-065.md) · [rut_kinh_nghiem](../rut_kinh_nghiem/2026-12-23-065-template-audit.md) · [Lộ trình](../specs/training/003-b1-b3-lock/plan.md#lộ-trình-063070)

Phase 5. W25 gốc 84,222% Recall và 1,632% FPR, chia nhóm DOM 83,831% và 1,796%. 218 kiểm thử đạt. Giữ B1 022, B3 016 và ngưỡng 047. Pilot validation, confirmation và test đóng. Chưa xét G2.

**Không có bản HTML trùng nguyên văn trong 10.787 hàng đủ HTML.** Trong 327 lỗi, 29 hàng có ít nhất một hàng lỗi khác cùng khung DOM, chỉ 7 hàng có khung ở nhóm website khác. Mẫu trang lặp có ảnh hưởng đến đánh giá trên toàn pilot, nhưng không bao phủ đa số lỗi chung. Chia lại theo DOM làm W25 giảm Recall và tăng FPR. Chưa thể quy toàn bộ chênh lệch cho template.

Gộp 9.169 nhóm gốc thành 8.590 nhóm. W25 có 10/25 fold held chạm hoặc vượt 2% so với 6/25 ở gốc, seed 147 có 144 FP trên 6.592 âm (2,1845%). Không có cơ sở đổi ngưỡng hay công nhận G2. Giữ kết quả mới như phép kiểm độ nhạy. [Kết quả ban đầu](../../reports/kaggle-065/folds.csv).

Lượt 066 theo lộ trình, kiểm khả năng chuyển nguồn trên dữ liệu phát triển đủ quyền. Báo B1 quốc tế, Việt Nam, B3 và tuyến kết hợp riêng. Kiểm URL gốc, query, miền, thời gian, nội dung và khung DOM giao nhau nếu có HTML. Ưu tiên đối chứng URL không query và kiểm độ ổn định của tỷ lệ liên kết ngoài, đuôi miền và subdomain. Không coi thiếu query do schema là bằng chứng URL thực sự không có query. Giữ riêng nguồn dự phòng cho 069. Không mở test hay confirmation, không suy FPR từ nguồn chỉ có phishing.
