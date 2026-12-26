# 084 · Vì sao 5 fold W50 vượt FPR 2%?

**Điểm của ROOT gần như giữ nguyên. Toàn bộ 1.228 quyết định W50 thay đổi trên pilot được tái hiện bằng cách chỉ thay ngưỡng.** Trong 5 fold vượt 2%, ngưỡng mới thấp hơn 077 và các trang hợp lệ được chấm có nhiều điểm cao hơn tập chọn ngưỡng. Tác động lên Recall và FPR đi cùng nhau. Không thể lấy ngưỡng cũ làm cách khắc phục vì nó đã dùng một phần mẫu chấm để chọn ngưỡng.

[Job Kaggle v2](https://www.kaggle.com/code/thomastedison/phisinglenai-root-paired-084/versions/2) · 155298592 COMPLETE · 27/12/2026 · Phase 5 · experiment/ml-root-paired-084 → develop. [Đăng ký](../docs/specs/training/003-b1-b3-lock/plan.md#sc-084) tại `26f2f12`, bổ sung đối soát biên trước v2 tại `acc6140`. [Mã chạy](../phisingml/training/paired_084.py) · [Kiểm kết quả](../phisingml/training/report_084.py) · [Log](kaggle-084/kaggle-log.json).

## Đối chiếu từng hàng

Ghép 10.889 mẫu train của pilot trên 5 seed, thành **54.445 lượt chấm** W50 và B1. Mỗi hàng xuất hiện đúng một lần mỗi seed. B3 chỉ có 10.787 hàng đủ HTML mỗi seed. Đã kiểm 100 vai trò và 75 pin, truy vết theo cùng vị trí trong dữ liệu đã khóa, cùng nhóm, seed và fold. Các bảng dưới đây phân biệt lượt chấm lặp và số hàng riêng biệt.

| Tuyến | Sai khác xác suất lớn nhất 077–083 | Chỉ thay điểm, giữ ngưỡng 077 | Chỉ thay ngưỡng, giữ điểm 077 | Tổng quyết định đổi |
|---|---:|---:|---:|---:|
| B1 | 9,29 × 10⁻¹² trở xuống | 0 | 1.064 | 1.064 |
| B3 đủ HTML | 0 | 0 | 1.262 | 1.262 |
| W50 có dự phòng | 4,65 × 10⁻¹² trở xuống | 0 | 1.228 | 1.228 |

Cả thứ tự đổi ngược lại cũng cho cùng kết luận. Có 102 trang thiếu HTML mỗi seed dùng điểm và ngưỡng B1. So sánh phản thực chỉ để phân tích quyết định trong quá khứ. Không chứng minh việc xử lý leakage tự nó làm tăng Recall ở nguồn mới.

| Quyết định W50 của 083 so với 077 | Lượt qua 5 seed | Hàng riêng từng loại | Nhóm riêng từng loại | Trung bình mỗi seed |
|---|---:|---:|---:|---:|
| Phishing bắt thêm | 632 | 447 | 256 | 126,4 |
| Phishing bị mất | 338 | 262 | 195 | 67,6 |
| Báo nhầm mới | 124 | 86 | 84 | 24,8 |
| Báo nhầm đã sửa | 134 | 102 | 101 | 26,8 |

Trung bình **tăng 58,8 TP, giảm 2 FP** mỗi seed. Riêng HTTPS ngoài gốc đủ HTML tăng 40,2 TP. Ở seed 447 bị mất ròng 4 TP. Không cộng cột hàng riêng giữa các loại vì một hàng có thể đổi chiều giữa các seed. [Đổi điểm và ngưỡng](kaggle-084/changes.csv) · [Cặp theo seed](kaggle-084/paired.csv) · [Tần suất lặp](kaggle-084/unique.csv).

## Năm fold vượt giới hạn

Mỗi fold dùng ngưỡng đã khóa trên tune, gồm ngân sách dự phòng. Cột cuối là số báo nhầm tối thiểu cần giảm ở mẫu số hiện tại để đạt FPR **nhỏ hơn** 2%. Số liệu 077 chỉ là đối chứng lịch sử.

| Seed / fold | Ngưỡng 077 → 083 | FPR tune 083 | FP held 077 → 083 | Số âm held | FPR held 083 | TP thêm | FP vượt trần |
|---|---|---:|---|---:|---:|---:|---:|
| 47 / 1 | 0,6479 → 0,4656 | 1,44% | 12 → 35 | 1.315 | 2,66% | 64 | 9 |
| 147 / 4 | 0,6316 → 0,5080 | 1,45% | 21 → 34 | 1.286 | 2,64% | 56 | 9 |
| 247 / 4 | 0,5954 → 0,4561 | 1,36% | 9 → 26 | 1.270 | 2,05% | 51 | 1 |
| 247 / 5 | 0,6407 → 0,5108 | 1,47% | 18 → 34 | 1.313 | 2,59% | 95 | 8 |
| 347 / 4 | 0,5632 → 0,4682 | 1,39% | 19 → 30 | 1.284 | 2,34% | 41 | 5 |

![FPR tune so với held và mô phỏng lấy lại nhóm](kaggle-084/diagnostics.png)

### Ngưỡng và điểm của trang hợp lệ

- Đúng 5 ngưỡng thấp nhất trong 25 fold nằm ở đây. Cả 5 có phân vị 98% của điểm âm W50 trên tune dưới ngưỡng và trên held cao hơn ngưỡng. Ví dụ 47/1 có phân vị 0,428 trên tune và 0,516 trên held với ngưỡng 0,466. Điểm phân vị dùng mô tả, số đếm có tính dự phòng mới quyết định vi phạm.
- Trên 5 fold, 083 bắt thêm 307 lượt phishing kèm 80 lượt FP mới. Không mất TP hay sửa FP trong 5 fold này. Trên 20 fold khác, 083 mất ròng 13 TP và giảm ròng 90 FP. Vì vậy FPR tổng có thể giảm dù số fold vượt giới hạn tăng từ 3 lên 5. Ba fold vượt ở 077 đều khác năm fold vượt ở 083.
- Không nên suy ra một mức sàn ngưỡng chung. Seed 347 fold 5 có ngưỡng 0,5111 gần trùng 247/5 nhưng FPR chỉ 1,18% so với 2,59%. Mỗi fold có hiệu chuẩn và nhóm chấm riêng.

### Thành phần website và tỷ lệ lỗi trong từng nhóm

Trung bình đơn giản trên 5 fold, FPR tăng từ 1,423% trên tune lên 2,456% trên held. Trong chênh lệch **1,033 điểm phần trăm**, thay đổi tỷ trọng bốn loại URL đóng góp **0,350 điểm**. Thay đổi tỷ lệ báo nhầm bên trong từng loại đóng góp **0,683 điểm**. Đây là phép phân rã mô tả dùng tỷ lệ tune làm mốc trên 5 fold đã chọn theo lỗi, không phải tỷ lệ nguyên nhân ngoài thực tế.

| Loại URL, gồm dự phòng | FP / âm trên tune | FP / âm trên held | FP mới so với 077 | Do cơ cấu, điểm % | Do tỷ lệ trong nhóm, điểm % |
|---|---:|---:|---:|---:|---:|
| HTTPS gốc | 23 / 481 | 66 / 998 | 43 | +0,067 | +0,265 |
| HTTPS ngoài gốc | 12 / 2.799 | 49 / 5.370 | 19 | −0,006 | +0,395 |
| HTTP gốc | 8 / 9 | 29 / 34 | 10 | +0,215 | −0,017 |
| HTTP ngoài gốc | 4 / 14 | 15 / 66 | 8 | +0,073 | +0,040 |

Số đếm cộng theo lượt. Hai cột đóng góp là trung bình theo fold trước làm tròn. HTTPS gốc chiếm **43/80 FP mới**. HTTPS ngoài gốc chiếm đông nên thay đổi nhỏ về tỷ lệ cũng có ảnh hưởng lớn. HTTP gốc có rất ít âm trên tune, chỉ 1–4 mỗi fold. Không suy rộng tỷ lệ từ các ô này.

| Fold | Cơ cấu, điểm % | Trong nhóm, điểm % | Quan sát chính |
|---|---:|---:|---|
| 47/1 | +0,382 | +0,838 | HTTPS ngoài gốc tăng từ 1/595 lên 10/1.076. HTTP gốc sai 8/8 trên held. |
| 147/4 | +0,046 | +1,143 | Chủ yếu do tỷ lệ lỗi trong nhóm. HTTPS gốc từ 3/83 lên 14/201, ngoài gốc từ 2/527 lên 10/1.062. |
| 247/4 | +0,224 | +0,465 | Chỉ dư 1 FP. HTTPS gốc sai 15/192. Biến động khi thay nhóm held cao hơn khi thay nhóm tune. |
| 247/5 | +0,414 | +0,700 | HTTPS ngoài gốc tăng từ 3/562 lên 17/1.118. Nhạy nhất với việc lấy lại nhóm tune trong 5 fold. |
| 347/4 | +0,681 | +0,269 | Thay đổi cơ cấu chiếm phần lớn. Âm HTTP từ 3/649 lên 18/1.284, trong đó 8 FP trên held. |

[25 fold](kaggle-084/diagnosis.csv) · [Từng nhóm](kaggle-084/strata.csv) · [Phân vị điểm âm](kaggle-084/tail.csv). Ngoài 5 fold này có một ô HTTP gốc không có âm tune ở 47/3, đánh dấu thiếu hỗ trợ. Không diễn giải ô đó như bằng chứng FPR bằng 0.

### Độ nhạy và lỗi dai dẳng

- Với 1.000 lần lấy lại nhóm tune và giữ nguyên held mỗi fold, độ lệch chuẩn FPR lớn hơn phép lấy lại nhóm held với ngưỡng khóa ở 4/5 fold vượt và 18/25 fold tổng. Trong 5 fold vượt, FPR vẫn chạm hoặc vượt 2% trong 63,5–93,2% lần thay nhóm tune. Đổi nhóm held cho tỷ lệ 54,9–92,7%. Hai phép thử không cộng được và không cho xác suất vi phạm ngoài nguồn. [Chi tiết mô phỏng](kaggle-084/sensitivity.csv).
- Không có FP dự phòng trong 159 FP của 5 fold. Có 43 lượt nằm trong 0,05 trên ngưỡng, 59 lượt thuộc hàng bị báo nhầm cả 5 seed. Hai lát có thể giao nhau. Nhóm nhiều FP nhất mỗi fold chỉ đóng góp 1–2. Nếu bỏ giả định nhóm này cùng mẫu số thì 4/5 fold vẫn vi phạm. Không có nhóm nào bị xóa khỏi kết quả.
- Trên cả pilot, 151 hàng thuộc 148 nhóm từng bị W50 083 báo nhầm. Trong đó 43 hàng sai cả 5 seed, so với 38 ở 077. Cần xem riêng lỗi lặp và đặc trưng nguồn ở 085. Không chọn lại ngưỡng theo 5 fold đã xem.

## Chỉ số và độ bất định

Trung bình sau ghép held từng seed. B1 là ROOT quốc tế. B3 là pilot trên 62 biến đủ HTML ở cả hai lượt, dòng 077 dùng lại đúng B3 pilot 073 mà 077 đã nạp. Không có số đo mới cho B1 Việt Nam.

| Tuyến | TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | AP | ROC-AUC | Brier | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 077 | 3.450,2 | 83 | 6.509 | 846,8 | 80,29% | 1,26% | 97,66% | 0,9073 | 0,9723 | 0,9770 | 0,0496 | 0,0105 |
| B1 083 | 3.555,8 | 97,4 | 6.494,6 | 741,2 | 82,75% | 1,48% | 97,34% | 0,9169 | 0,9723 | 0,9770 | 0,0496 | 0,0105 |
| B3 077 | 3.437,8 | 128,4 | 6.388,6 | 832,2 | 80,51% | 1,97% | 96,43% | 0,9037 | 0,9629 | 0,9699 | 0,0584 | 0,0145 |
| B3 083 | 3.410,4 | 97,4 | 6.419,6 | 859,6 | 79,87% | 1,49% | 97,23% | 0,9038 | 0,9629 | 0,9699 | 0,0584 | 0,0145 |
| W50 077 | 3.648,4 | 94,4 | 6.497,6 | 648,6 | 84,91% | 1,43% | 97,48% | 0,9267 | 0,9804 | 0,9847 | 0,0430 | 0,0337 |
| W50 083 | 3.707,2 | 92,4 | 6.499,6 | 589,8 | 86,27% | 1,40% | 97,57% | 0,9329 | 0,9804 | 0,9847 | 0,0430 | 0,0337 |

Khoảng bootstrap 95% ghép cặp trên 8.321 nhóm, 2.000 lần, mang cùng năm dự báo của mỗi hàng. W50 tăng **1,368 điểm Recall** với khoảng **+0,559 đến +2,230**. Chênh FPR **−0,030 điểm** với khoảng **−0,129 đến +0,070** bao gồm 0. Chưa đủ bằng chứng FPR giảm ổn định. Khoảng này có điều kiện trên điểm và ngưỡng đã có, chưa bao gồm bất định khi học lại hoặc đổi nguồn. [Khoảng ước lượng](kaggle-084/intervals.csv) · [Theo seed](kaggle-084/metrics.csv) · [Tổng hợp](kaggle-084/summary.csv).

## Tái lập và giới hạn

- [V1](https://www.kaggle.com/code/thomastedison/phisinglenai-root-paired-084/versions/1) dừng ở [kiểm số đếm B1 tune 147/5](kaggle-084/v1-error.json), không đủ log để khẳng định nguyên nhân v1. V2 tái lập đúng ô đó. Ở W50 tune 47/4, v2 có 224 TP thay vì 225, một điểm dương thấp hơn ngưỡng 1,11 × 10⁻¹⁶. [Bảng sai số](kaggle-084/boundary.csv) lưu số thô. Không sửa điểm hay ngưỡng. Cả 75 số FP tune khớp, mọi quyết định held 083 khớp tuyệt đối. Không trộn số v1.
- 077 không lưu vector quyết định gốc. Dựng lại bằng bundle đã kiểm SHA và xác minh số đếm từng fold. Không thể chứng thực từng bit của dự báo 077 khi thiếu vector gốc. 083 có vector đã lưu. Điểm replay 083 sai khác tối đa 3,34 × 10⁻¹⁶ trở xuống. [Dấu vết phân chia](kaggle-084/splits.csv) · [SHA](kaggle-084/sha256.json) · [Cấu hình](kaggle-084/config084.json).
- Kaggle CPU riêng tư ngoại tuyến, 56,90 giây trong hàm v2, không fit, không epoch, không mua tài nguyên, không có báo phí. Revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Điểm và trọng số ở lại Kaggle. Chạy `python -m phisingml.training.report_084 --check` từ gốc repo để đối soát số đếm.
- Giữ B1 022, B3 016, ROOT 083, mốc 047 và 051. Không dùng CompPhish. Test và xác nhận đóng. 077 có giao lịch sử, pilot đã dùng nhiều lần. G2 còn mở.
