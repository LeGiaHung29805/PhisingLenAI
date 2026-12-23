# 070 · Bàn giao đường học

[Đường học 154391156 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-learning-curve-070/versions/1) và [kiểm tra 022 154391621 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-replay-070/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-070.md) · [rut_kinh_nghiem](../rut_kinh_nghiem/2026-12-23-070-learning-curve.md) · [Kế hoạch](../specs/training/003-b1-b3-lock/plan.md#lộ-trình-063072)

Phase 5 · `experiment/ml-learning-curve-070` → `develop`. 252 kiểm thử đạt. Giữ baseline 022, B3 016 và ngưỡng 047. Pilot validation, confirmation, nguồn 072 và test đóng. Chưa xét G2, chưa merge.

B1 fit lại trên 89.827 hàng đạt 88,022% / 1,942% ở validation 011. Artifact 022 88,132% / 1,942%, sai lệch một TP sát ngưỡng. Đánh giá riêng trên pilot sau loại giao, W50 mốc 77.243 đạt 84,938% / 1,471%, 3/25 fold chạm hoặc vượt 2%. W25 đạt 83,821% / 1,699%.

071 ưu tiên đối chứng W50 mở rộng và W25 trên cùng 8.321 nhóm, kiểm độ ổn định theo thứ tự nhóm trước tối ưu nội bộ. Không suy rộng cho B3. Muốn tăng quy mô B3 cần trích thêm 62 biến từ HTML gốc theo quyền, kiểm giao template. Hoãn ghép theo độ tin cậy. F6603 còn thiếu nguồn HTML ngoài.
