# 080 · Độ phủ nguồn và HTTPS gốc

26/12/2026 · Phase 5 · experiment/ml-source-check-080 → develop · [Đăng ký trước 95ea44e](../docs/specs/training/003-b1-b3-lock/plan.md#sc-080--thiết-kế-chi-tiết). [Kaggle 155211862 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-source-cache-080/versions/1) COMPLETE, CPU 30,83 giây, 0 lần fit. Dùng lại mô hình và dữ liệu phát triển đã lưu. Không gắn CompPhish hoặc job chấm độc lập. Test và xác nhận đóng. Giữ ROOT, 022, 016, 047, 051. G2 còn mở.

## Lỗi tập trung ở đâu?

W50 trên 10.787 trang đủ HTML tái lập Recall 84,92%, FPR 1,43%. Trong 967 trang HTTPS gốc hợp lệ, 309 trang không có miền con chiếm 31,95% mẫu nhưng 68,36% báo nhầm. Có miền con bao gồm cả www theo bộ trích xuất. Không suy ra nguyên nhân từ tương quan.

| Pilot W50 HTTPS gốc | Phishing | Hợp lệ | FP trung bình | Recall | FPR và khoảng 95% |
|---|---:|---:|---:|---:|---:|
| Toàn nhóm | 1699 | 967 | 35,4 | 88,89% | 3,66% [2,67–4,69] |
| Không query, không miền con | 351 | 309 | 24,2 | 84,67% | 7,83% [5,51–10,33] |
| Không query, có miền con | 1206 | 658 | 11,2 | 88,92% | 1,70% [0,97–2,56] |
| Có query, không miền con | 107 | 0 | 0 | 99,07% | Không đo được |
| Có query, có miền con | 35 | 0 | 0 | 98,86% | Không đo được |

Trong 10.787 hàng, B1 và B3 có 383 hàng khác độ dài URL, path, số dấu / và entropy URL, 62 hàng khác tỷ lệ chữ số. Cờ HTTPS, độ dài query và số miền con khớp. Trong 200 HTTPS gốc mà B1 thêm /, có 197 phishing và 3 hợp lệ, chỉ 0,8 FP W50 trung bình. 34,6 FP còn lại thuộc 964 trang vốn có /. Không đủ âm để so tỷ lệ nhóm thêm /. Không đổi chuẩn hóa từ kết quả này.

Trước và từ 01/06/2025 Recall W50 lần lượt 89,09% và 76,03%, FPR 1,50% và 1,31%. Tiếng Anh và các ngôn ngữ khác đã biết có FPR 1,37% và 1,58%. Đây là các lát cắt pilot. Không có nguồn HTML tương thích thứ hai để xác nhận B3 hoặc W50 xuyên nguồn.

## Kiểm chuyển nguồn B1

| B1 022 | Phishing / hợp lệ | Recall [95%] | FPR [95%] |
|---|---:|---:|---:|
| PhreshPhish validation | 910 / 3090 | 88,13% [85,39–90,51] | 1,94% [1,47–2,45] |
| PhiUSIIL | 59277 / 119894 | 81,22% [80,40–82,09] | 1,79% [1,72–1,87] |
| RMIT Việt Nam, cache 066 | 178 / 0 | 82,02% [76,27–87,50] | Không đo được |

Trong bốn ô HTTPS gốc, chỉ ô không query có miền con đủ 20 âm mỗi nguồn. FPR validation 4/356 và PhiUSIIL 2151/119875. Độ phủ tương ứng 66,54% và 99,98% số âm HTTPS gốc. PhiUSIIL chỉ có 19 âm không miền con, thiếu bằng chứng cho nhóm dễ báo nhầm nhất trên pilot. Cả hai nguồn thiếu hoàn toàn âm HTTPS gốc có query. Với dương, ba ô đủ mẫu phủ 359/372 và 4294/4481. Recall riêng ô không query có miền con giảm từ 188/214 xuống 1156/2047.

[Cache 066](kaggle-066/url/metrics.csv) theo [SHA](kaggle-066/url/sha256.json) dùng phần candidate sau loại giao nhóm. Đối chứng chỉ hostname học trên PhreshPhish có Recall/FPR 67,13%/2,06% tại nguồn và 50,33%/18,62% trên PhishVN. Học trên PhishVN đạt 79,28%/2,18% tại nguồn và 16,38%/17,01% trên PhreshPhish. Mẫu số PhreshPhish 22.674 dương và 67.052 âm, PhishVN 1.226 dương và 6.043 âm. Khoảng theo nhóm có trong CSV 066. PhishVN thiếu giao thức và path. Chưa xác nhận FPR Việt Nam cho B1 đầy đủ.

## Kiểm toán

[CSV và khoảng theo nhóm](kaggle-080/profiles.csv) · [Cấu hình](kaggle-080/config080.json) · [Log](kaggle-080/kaggle-log.json) · [SHA](kaggle-080/sha256.json). q là có query, s là có miền con, 1 là có. Bootstrap 1.000 lần theo nhóm trong mỗi lát, seed 80, lấy mẫu lại nguyên nhóm bằng phân phối đa thức trên các nhóm cùng số đếm. Trung bình quyết định ngoài fold 5 seed trước bootstrap. Giữ mô hình cố định, không diễn giải khoảng suy biến khi mẫu hiếm.

PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split pilot `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Kiểm SHA artifact, 25 tập held tách nhóm, ngưỡng 047, TP/FP B1 022 từ 076 và B1 ROOT, B3 pilot, W50 từng seed từ 079. Kế thừa lọc giao nhóm 017/066, không rà trùng mới trên dữ liệu thô. 081 cần nguồn độc lập mới đủ hai lớp, ưu tiên Việt Nam và có độ phủ HTTPS gốc không miền con, có query, HTML cùng lần thu.
