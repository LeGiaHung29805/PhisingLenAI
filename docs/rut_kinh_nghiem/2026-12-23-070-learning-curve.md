# 070 · Bài học về quy mô

[Đường học 154391156 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-learning-curve-070/versions/1) và [kiểm tra 022 154391621 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-replay-070/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-070.md) · [next_turn](../next_turn/2026-12-23-070-learning-curve.md) · [Kế hoạch](../specs/training/003-b1-b3-lock/plan.md#lộ-trình-063072)

Phase 5 · `experiment/ml-learning-curve-070` → `develop`. 252 kiểm thử đạt. Giữ baseline 022, B3 016 và ngưỡng 047. Pilot validation, confirmation, nguồn 072 và test đóng. Chưa xét G2, chưa merge.

498.255 hàng train gốc chỉ còn 89.827 hàng fit B1 trên split 011 và 77.243 hàng khi loại nhóm giao pilot. Không thêm hàng bằng cách mở nguồn dự phòng. B1 còn tăng theo quy mô, nhưng từ 50k lên tối đa, W25 tăng 1,8 TP và W50 tăng 20,4 TP. Tỷ trọng B1 ảnh hưởng lợi ích của việc tăng dữ liệu. Không kết luận bão hòa từ một thứ tự lấy nhóm.

Giữ riêng hai tập chấm. 8.321 nhóm khác 8.590 ở lượt 069. Đóng băng artifact khi cần quyết định giống hệt. Fit lại calibration ở ngưỡng bằng điểm mẫu có thể lệch một quyết định do sai số số thực. Không đổi ngưỡng để ép khớp.
