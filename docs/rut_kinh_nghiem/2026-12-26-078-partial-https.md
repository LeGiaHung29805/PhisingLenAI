# 078 · Giảm ảnh hưởng cờ HTTPS

experiment/ml-partial-https-078 → develop · [Kaggle 155207181 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-partial-https-078/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-078.md) · [next_turn](../next_turn/2026-12-26-078-partial-https.md). 288 kiểm thử đạt. W50 P05 84,98% Recall và 1,35% FPR trên pilot đủ HTML. Chưa đạt G2, chưa merge.

P05 giảm tỷ lệ W50 đổi quyết định khi đảo cờ B1 từ 6,37% xuống 3,79%. Giảm 11,2 báo nhầm HTTP nhưng tăng 5,8 trên HTTPS. FPR HTTPS gốc tăng từ 3,66% lên 4,22% ở P05 và 4,49% ở P15. Không phương án nào đạt điều kiện của lượt. Giữ ROOT, test đóng.

Không suy ra cải thiện ngoài nguồn từ FPR chung. Chỉ có 82 trang HTTP hợp lệ và một hoán vị nhiễu. Lượt 079 cần kiểm giá trị từng nhóm feature theo giao thức và đường dẫn, không học từ CompPhish.
