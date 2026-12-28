# 095 · Vì sao B3 tăng Recall nhưng W50 tăng ít?

28/12/2026 · Phase 5 · `experiment/ml-w50-recall-095` → `develop` · [Spec](../docs/specs/training/003-b1-b3-lock/spec.md#sc-095--vì-sao-b3-tăng-recall-nhưng-w50-tăng-ít) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-095) · [Kaggle 155751427 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-w50-recall-095/versions/1) · [Log](kaggle-095/kaggle-log.json) · [Hash](kaggle-095/sha256.json)

**W50 đã bắt từ trước 86,28% số trang phishing mà B3 vừa phát hiện thêm.** Trong trung bình 103,53 ca B3 mới bắt, W50 đã bắt 89,33, bắt thêm 8,73 và vẫn bỏ sót 5,47. Khi xét toàn bộ 1.365 trang phishing, W50 bắt thêm 26,80 nhưng mất 22,07, tăng ròng 4,73 ca. B3 tăng ròng 66,27 ca. Chênh lệch hai mức tăng Recall là 4,51 điểm phần trăm, khoảng bootstrap 95% từ 2,54 đến 6,46.

![Phần trùng và số ca W50 tăng ròng](kaggle-095/overlap.svg)

## Phạm vi và kết quả

Đối chiếu lại đúng hai cấu hình trong [094](kaggle-094.md). **OOO** dùng nhóm B3 cũ. **FREE** thay một phần nhóm học B3 bằng nhóm ngoài fold thuộc cùng đợt thu với đích, giữ cỡ nhóm và cơ cấu nhãn. Hai bên dùng cùng tập hiệu chuẩn và tập chọn ngưỡng cũ. Mỗi tuyến có ngưỡng riêng được chọn trên tune và khóa trước held.

- Trên toàn pilot 083 gồm 10.889 trang, W50 đạt **86,27% Recall và 1,40% FPR**. Phép chia theo nhóm 091 khi chỉ báo 3.704 trang muộn cho W50 77,89% / 1,28%. [Các mốc lịch sử](kaggle-094/historical.csv).
- Tất cả bảng sau dùng phép chia 094 trên **3.704 trang muộn** gồm 1.365 phishing, 2.339 hợp lệ thuộc 2.915 nhóm. Chỉ B3 OOO có hàng rào thời gian đầy đủ. Chưa xác nhận đủ ngày thu của dữ liệu học B1. FREE có dùng nhóm khác cùng đợt. Đây là phép chẩn đoán trên PhreshPhish train.
- Mỗi seed dự đoán mỗi trang đúng một lần ngoài fold cho mỗi cấu hình. Các số ca là trung bình trên 5 seed và 3 lần ghép FREE, OOO giữ nguyên trong mỗi seed. Không cộng các lần lặp thành trang mới. Tính tổng và chênh lệch trước khi làm tròn.

| Tuyến | Tập học B3 | Recall | FPR | Precision | Macro-F1 | AP | AUC | Brier | ECE | Fold ≥ 2% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 | — | 69,89% | 1,10% | 97,41% | 0,8628 | 0,9521 | 0,9602 | 0,0663 | 0,0486 | 2/25 |
| B3 | OOO | 61,52% | 1,18% | 96,82% | 0,8224 | 0,9089 | 0,9207 | 0,0976 | 0,0745 | 1/25 |
| B3 | FREE | 66,38% | 1,10% | 97,25% | 0,8470 | 0,9181 | 0,9255 | 0,0901 | 0,0627 | 2/75 |
| W50 | OOO | 75,66% | 1,48% | 96,77% | 0,8877 | 0,9547 | 0,9625 | 0,0681 | 0,0608 | 6/25 |
| W50 | FREE | 76,01% | 1,31% | 97,15% | 0,8903 | 0,9569 | 0,9636 | 0,0650 | 0,0544 | 11/75 |

| Tuyến | Tập học B3 | TP | FP | TN | FN | FPR fold lớn nhất |
|---|---:|---:|---:|---:|---:|---:|
| B1 | — | 954,00 | 25,80 | 2313,20 | 411,00 | 2,521% |
| B3 | OOO | 839,80 | 27,60 | 2311,40 | 525,20 | 2,070% |
| B3 | FREE | 906,07 | 25,67 | 2313,33 | 458,93 | 2,725% |
| W50 | OOO | 1032,80 | 34,60 | 2304,40 | 332,20 | 2,439% |
| W50 | FREE | 1037,53 | 30,67 | 2308,33 | 327,47 | 2,748% |

| FREE trừ OOO | Δ Recall [95%] | Δ FPR [95%] |
|---|---:|---:|
| B3 | +4,855 [+2,913 đến +7,061] | -0,083 [-0,239 đến +0,068] |
| W50 | +0,347 [-0,203 đến +1,024] | -0,168 [-0,278 đến -0,064] |
| B3 − W50 | +4,508 [+2,542 đến +6,458] | +0,086 [-0,085 đến +0,261] |

Khoảng 95% dùng 2.000 bootstrap cặp theo nhóm, seed 8747. Tính chênh lệch trung bình từng trang trước khi lấy mẫu. Hàng B3 − W50 đo trực tiếp hiệu của hai mức thay đổi trên cùng lượt lấy mẫu. Chưa có bằng chứng W50 tăng Recall ổn định vì khoảng từ −0,203 đến +1,024 chứa 0. FPR W50 giảm 0,168 điểm, với khoảng nằm dưới 0. Đối chứng có 6/25 fold vi phạm. FREE có 11/75 lượt fold, gồm ba lần ghép trên cùng 25 tập held. [Tổng hợp](kaggle-095/summary.csv) · [Chênh lệch](kaggle-095/paired.csv) · [Bootstrap](kaggle-095/bootstrap.csv).

## 1. Bao nhiêu ca mới thật sự giúp W50?

Trong 103,53 ca B3 mới bắt, B1 đã bắt 77,53 ca, tương đương **74,89%**. Còn 26 ca cả B1 và B3 cũ đều bỏ sót. W50 cũ đã bắt 12,67 trong 26 ca đó vì ngưỡng của W50 được chọn riêng trên điểm trung bình. W50 mới bắt thêm 7,87 và vẫn bỏ sót 5,47 trong nhóm này.

| Trong số ca B3 phát hiện thêm | Tổng | W50 bỏ qua cả hai lần | W50 thêm | W50 mất | W50 bắt cả hai lần |
|---|---:|---:|---:|---:|---:|
| B1 đã bắt | 77,53 | 0,00 | 0,87 | 0,00 | 76,67 |
| B1 cũng bỏ sót | 26,00 | 5,47 | 7,87 | 0,00 | 12,67 |
| Tổng | 103,53 | 5,47 | 8,73 | 0,00 | 89,33 |

Hai con số 74,89% và 86,28% đo phần trùng với hai tuyến khác nhau. Không cộng chúng lại. B1 giữ cố định. W50 lấy trung bình điểm đã hiệu chuẩn rồi so với ngưỡng riêng, nên quyết định của B1 chưa xác định được quyết định của W50.

### Phân rã trên toàn bộ trang phishing

| Quyết định B3 | Số trang | W50 bỏ qua cả hai lần | W50 thêm | W50 mất | W50 bắt cả hai lần | Δ W50 |
|---|---:|---:|---:|---:|---:|---:|
| B3 phát hiện thêm | 103,53 | 5,47 | 8,73 | 0,00 | 89,33 | 8,73 |
| B3 mất | 37,27 | 3,33 | 0,00 | 2,07 | 31,87 | -2,07 |
| B3 bắt cả hai lần | 802,53 | 13,60 | 1,27 | 4,20 | 783,47 | -2,93 |
| B3 bỏ sót cả hai lần | 421,67 | 283,00 | 16,80 | 15,80 | 106,07 | 1,00 |
| Tất cả | 1365,00 | 305,40 | 26,80 | 22,07 | 1010,73 | 4,73 |

- B3 tăng ròng 103,53 − 37,27 ≈ 66,27 TP. Trong các trang B3 đổi quyết định, W50 tăng ròng 8,73 − 2,07 ≈ 6,67 TP.
- Ngay cả khi B3 giữ quyết định, điểm xác suất vẫn có thể thay đổi. W50 bắt thêm 18,07 ca và mất 20,00 ca trong các hàng đó. Chênh lệch −1,93 TP đưa tổng tăng ròng của W50 về 4,73 TP, tức +0,347 điểm Recall.
- Trong 327,47 ca W50 FREE còn bỏ sót, **215,13 ca (65,70%)** bị cả B1, B3 và W50 bỏ sót ở cả hai cấu hình trong cùng phép so. Có 187,33 ca thuộc HTTPS ngoài gốc. Đây là số trung bình trên các cặp, chưa phải danh sách trang luôn sai qua mọi seed.

### Phân rã trên trang hợp lệ

| Trên trang hợp lệ | Số trang | W50 đúng cả hai lần | W50 thêm FP | W50 sửa FP | W50 sai cả hai lần | Δ W50 |
|---|---:|---:|---:|---:|---:|---:|
| B3 thêm FP | 5,40 | 2,60 | 0,33 | 0,07 | 2,40 | 0,27 |
| B3 sửa FP | 7,33 | 2,73 | 0,00 | 1,27 | 3,33 | -1,27 |
| B3 sai cả hai lần | 20,27 | 7,20 | 0,47 | 1,60 | 11,00 | -1,13 |
| B3 đúng cả hai lần | 2306,00 | 2289,07 | 2,00 | 3,80 | 11,13 | -1,80 |
| Tất cả | 2339,00 | 2301,60 | 2,80 | 6,73 | 27,87 | -3,93 |

W50 phát sinh 2,80 FP nhưng sửa 6,73 FP, giảm ròng 3,93. [Bảng chéo theo B1 và trạng thái B3](kaggle-095/flow.csv) · [Số đếm từng fold](kaggle-095/transitions.csv). Trong hai tệp này, các số đếm là **tổng** qua các lần chấm. Chia cho 15 để lấy trung bình số ca held trên một lần chấm đủ 3.704 trang.

## 2. Ảnh hưởng của điểm và ngưỡng

Biên điểm bằng xác suất trừ ngưỡng của đúng cấu hình. Biên ≥ 0 được báo phishing. Do B1 giữ cố định, điểm W50 chỉ nhận một nửa mức thay đổi điểm B3. Với từng trang, chương trình kiểm hai đẳng thức sau trước khi tổng hợp.

```text
Δ điểm W50 = 0,5 × Δ điểm B3
Δ biên W50 = 0,5 × Δ điểm B3 − Δ ngưỡng W50
```

- Trên các trang B3 mới bắt, điểm W50 tăng 0,1335 trung bình. Đa số đã ở phía dương của ngưỡng cũ.
- Trong 5,47 ca B3 mới bắt nhưng W50 vẫn bỏ sót, điểm B1 chỉ đạt trung bình 0,1438. Điểm W50 tăng 0,1118, ngưỡng tăng 0,0224, biên từ −0,1671 lên −0,0776. Có 4,80 ca tiến gần ngưỡng, 2,47 ca còn thiếu tối đa 0,05 điểm. Các tập này có thể giao nhau.
- Trong 22,07 TP mà W50 mất, điểm giảm và ngưỡng tăng cùng chiều bất lợi ở **17,87 ca**. 2,53 ca chỉ ngưỡng dịch theo chiều gây mất, 1,67 ca chỉ điểm dịch theo chiều đó. Điểm W50 trung bình của các ca mất giảm 0,0579, ngưỡng tăng 0,0461. Trong 75 cặp fold, ngưỡng W50 tăng ở 56 cặp.
- Đây là phân rã hướng dịch chuyển. Khi cả hai yếu tố cùng hướng, chưa biết riêng từng yếu tố có đủ để đổi quyết định hay không. Không dùng ngưỡng của cấu hình này để chấm cấu hình kia.

| Tập | Nhóm dương | Điểm B1 | Δ điểm B3 | Δ điểm W50 | Δ ngưỡng W50 | Biên W50 cũ | Biên W50 mới |
|---|---:|---:|---:|---:|---:|---:|---:|
| held | all | 0,7869 | 0,0348 | 0,0174 | 0,0190 | 0,1831 | 0,1815 |
| held | b3_gain | 0,8255 | 0,2670 | 0,1335 | 0,0183 | 0,1946 | 0,3098 |
| held | b3_loss | 0,7633 | -0,1052 | -0,0526 | 0,0181 | 0,2347 | 0,1640 |
| held | gain_w_missed | 0,1438 | 0,2237 | 0,1118 | 0,0224 | -0,1671 | -0,0776 |
| held | gain_w_new | 0,4764 | 0,4113 | 0,2057 | 0,0142 | -0,0696 | 0,1219 |
| held | w_gain | 0,6777 | 0,2788 | 0,1394 | 0,0001 | -0,0589 | 0,0804 |
| held | w_loss | 0,7096 | -0,1159 | -0,0579 | 0,0461 | 0,0616 | -0,0425 |
| tune | all | 0,8433 | 0,0010 | 0,0005 | 0,0179 | 0,2871 | 0,2696 |
| tune | b3_gain | 0,8150 | 0,2038 | 0,1019 | 0,0168 | 0,1686 | 0,2537 |
| tune | b3_loss | 0,7200 | -0,1689 | -0,0845 | 0,0195 | 0,2355 | 0,1315 |
| tune | gain_w_new | 0,3454 | 0,3059 | 0,1529 | 0,0197 | -0,0497 | 0,0836 |
| tune | w_gain | 0,5855 | 0,1806 | 0,0903 | -0,0060 | -0,0454 | 0,0509 |
| tune | w_loss | 0,6584 | -0,0930 | -0,0465 | 0,0452 | 0,0438 | -0,0479 |

Các dòng `b3_gain` và `b3_loss` là ca B3 bắt thêm và mất. `gain_w_missed` và `gain_w_new` nằm trong nhóm B3 bắt thêm, lần lượt là ca W50 vẫn bỏ sót và W50 bắt thêm. `w_gain` và `w_loss` xét toàn bộ trang phishing. Chỉ hiện trung bình khi có ít nhất 25 lượt quan sát. Trung bình điểm tính theo số lượt trang trong từng nhóm. [Biên điểm](kaggle-095/moments.csv).

| Tập | Lớp | Tuyến | Đổi | Tổng | Chỉ điểm hỗ trợ | Chỉ ngưỡng hỗ trợ | Cả hai |
|---|---:|---:|---:|---:|---:|---:|---:|
| held | Phishing | B3 | Thêm | 103,53 | 47,80 | 0,60 | 55,13 |
| held | Phishing | B3 | Mất | 37,27 | 7,67 | 7,80 | 21,80 |
| held | Phishing | W50 | Thêm | 26,80 | 15,87 | 0,73 | 10,20 |
| held | Phishing | W50 | Mất | 22,07 | 1,67 | 2,53 | 17,87 |
| held | Hợp lệ | B3 | Thêm | 5,40 | 2,93 | 0,07 | 2,40 |
| held | Hợp lệ | B3 | Mất | 7,33 | 1,80 | 0,20 | 5,33 |
| held | Hợp lệ | W50 | Thêm | 2,80 | 1,20 | 0,20 | 1,40 |
| held | Hợp lệ | W50 | Mất | 6,73 | 0,67 | 0,73 | 5,33 |
| tune | Phishing | B3 | Thêm | 4,84 | 2,81 | 0,08 | 1,95 |
| tune | Phishing | B3 | Mất | 5,39 | 1,04 | 0,23 | 4,12 |
| tune | Phishing | W50 | Thêm | 2,91 | 1,65 | 0,25 | 1,00 |
| tune | Phishing | W50 | Mất | 6,41 | 0,60 | 1,32 | 4,49 |
| tune | Hợp lệ | B3 | Thêm | 1,64 | 1,13 | 0,05 | 0,45 |
| tune | Hợp lệ | B3 | Mất | 1,88 | 0,48 | 0,12 | 1,28 |
| tune | Hợp lệ | W50 | Thêm | 1,05 | 0,84 | 0,03 | 0,19 |
| tune | Hợp lệ | W50 | Mất | 1,27 | 0,25 | 0,07 | 0,95 |

Cột “Thêm” trên trang hợp lệ là báo nhầm mới, “Mất” là sửa báo nhầm. Mỗi hàng held chia cho 15 để có trung bình trên toàn đích. Mỗi hàng tune chia cho 75 để có trung bình trên một fold và lần ghép. Tune lặp lại và đã được dùng chọn ngưỡng. Chỉ đọc hướng biến động, không so số ca trực tiếp giữa hai tập. [Đếm theo hướng](kaggle-095/directions.csv).

## 3. Nhóm URL và độ ổn định

| Nhóm | Lớp | n | Δ B3 | Cùng tăng | W50 thêm | W50 mất | Δ W50 |
|---|---:|---:|---:|---:|---:|---:|---:|
| all | Phishing | 1365 | 66,27 | 8,73 | 26,80 | 22,07 | 4,73 |
| all | Hợp lệ | 2339 | -1,93 | 0,33 | 2,80 | 6,73 | -3,93 |
| https_path | Phishing | 713 | 34,27 | 1,60 | 16,20 | 14,20 | 2,00 |
| https_path | Hợp lệ | 1981 | -0,40 | 0,07 | 0,93 | 2,33 | -1,40 |
| https_root | Phishing | 330 | 32,13 | 6,73 | 10,13 | 7,60 | 2,53 |
| https_root | Hợp lệ | 334 | -0,47 | 0,20 | 1,47 | 2,93 | -1,47 |
| http_root | Phishing | 294 | -0,07 | 0,40 | 0,40 | 0,07 | 0,33 |
| http_root | Hợp lệ | 10 | -0,73 | 0,00 | 0,20 | 1,07 | -0,87 |
| http_path | Phishing | 28 | -0,07 | 0,00 | 0,07 | 0,20 | -0,13 |
| http_path | Hợp lệ | 14 | -0,33 | 0,07 | 0,20 | 0,40 | -0,20 |
| without_largest | Phishing | 1135 | 50,67 | 8,13 | 24,20 | 19,40 | 4,80 |
| without_largest | Hợp lệ | 2339 | -1,93 | 0,33 | 2,80 | 6,73 | -3,93 |

Δ là mức tăng ròng TP trên phishing hoặc FP trên trang hợp lệ. “Cùng tăng” đếm trang mới bị cả B3 lẫn W50 đánh dấu. Các hàng loại nhóm lớn nhất chỉ dùng cho phân tích độ nhạy.

- Trên HTTPS ngoài gốc, B3 bắt thêm 58,47 ca trước khi trừ số mất. W50 đã bắt 55,80 trong số này và chỉ bắt thêm 1,60 cùng B3. Trên HTTPS gốc, hai tuyến cùng bắt thêm 6,73. Mẫu số âm HTTP gốc và ngoài gốc chỉ là 10 và 14.
- Sau khi loại nhóm lớn nhất gồm 230 trang phishing khỏi **thống kê**, B3 vẫn tăng 50,67 TP và W50 tăng 4,80. Chênh lệch vẫn xuất hiện ngoài nhóm này. Không loại trang khỏi quá trình học.

| Seed | Δ TP B3 | Δ FP B3 | Δ TP W50 | Δ FP W50 |
|---|---:|---:|---:|---:|
| 47 | 170,33 | -2,33 | 11,67 | -3,00 |
| 147 | 6,67 | -0,67 | 37,00 | 6,00 |
| 247 | 43,33 | -3,33 | -32,67 | -7,33 |
| 347 | 70,33 | 2,00 | -1,00 | -6,67 |
| 447 | 40,67 | -5,33 | 8,67 | -8,67 |

Số liệu trung bình ba lần ghép mỗi seed. B3 tăng TP ở 5/5 seed. W50 tăng ở 3/5 seed. Seed 247 có B3 tăng 43,33 TP nhưng W50 giảm 32,67 TP. [Đổi theo seed và lần ghép](kaggle-095/seed_changes.csv) · [Số ca theo nhóm](kaggle-095/changes.csv) · [Chỉ số chi tiết](kaggle-095/metrics.csv).

## 4. Quyết định

**Giữ baseline 022, ROOT 083, B3 016, chuẩn 020, trọng số W50 và ngưỡng lịch sử.** Chưa có bằng chứng để tăng trọng số B3 hay hạ ngưỡng. B1 Việt Nam không đo lại. Không học từ CompPhish. Validation, xác nhận và test cuối đều đóng. F9104, F9204, T019 và G2 còn mở. Không duyệt triển khai hay tích hợp từ kết quả này.

Ưu tiên kiểm tra các ca cả B1, B3 và W50 cùng bỏ sót, nhất là HTTPS ngoài gốc. Trên cùng phân hoạch, đo độ xa ngưỡng của cả ba tuyến và so sánh với phishing đã bắt cùng kiểu URL, cùng ngôn ngữ và trang hợp lệ. Kiểm tra độ phủ các nhóm dấu hiệu URL, nội dung, biểu mẫu và điều hướng đã có. So riêng khi bỏ nhóm lớn nhất khỏi thống kê. Chỉ dùng kết quả tổng hợp để xác định thiếu tín hiệu hay sai thứ tự xếp hạng. Không lấy ID lỗi để học, không điều chỉnh theo held hoặc hạ ngưỡng trên tập đã chấm.

## 5. Tái lập và kiểm toán

- Đọc 95 cặp 001–094 gồm 075B, hai mục lục và sổ rủi ro. Từ nhánh 094 tại `0dd1315`, đăng ký trước ở `f731dd4`. [Mã đóng gói](../phisingml/training/stage_095.py) và [phân tích](../phisingml/training/recall_095.py) ở `bc515f3`. Kaggle CPU riêng tư, GPU và Internet tắt, 179,81 giây trong script. Mã tải lại khớp sau chuẩn hóa xuống dòng. [Cấu hình](kaggle-095/config095.json).
- PhreshPhish train revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Giữ 005/006/011/020/065/066/070. Nối nhóm miền, HTML và template trước lọc. Trong 10.889 hàng có 10.787 đủ 62 cột. Tách mốc 01/06/2025, loại 856 hàng sớm giao nhóm. Giữ 6.227 hàng sớm và 3.704 hàng muộn. GroupKFold 8 phần sớm, 5 fold ngoài trên phần muộn. Không ghép từ held. [400 vai trò](kaggle-095/roles.csv) và [75 lần thay nhóm](kaggle-095/matches.csv) khớp 094.
- ROOT 083 tái tạo trên 77.243 hàng ngoài pilot tách nhóm và dấu vân tay, 18.900 dương, 64.643 nhóm. TF-IDF 425.605 cột và 28 biến URL. LinearSVC hội tụ 314 vòng, ExtraTrees 400 cây. 25 hiệu chuẩn interaction. B3 CatBoost 1.2.10, 180 vòng, depth 6, learning_rate 0,08, random_seed 42, 2 luồng. Platt LogisticRegression C=10000, max_iter=2000, random_state 42. scikit-learn 1.6.1, NumPy 2.1.3. Logloss train trung bình vòng 1, 60, 120, 180 lần lượt là 0,6123 → 0,1473 → 0,1090 → 0,0832. [100 lịch sử](kaggle-095/history.csv) · [18.000 giá trị loss](kaggle-095/loss.csv).
- Kiểm check_split trước fit, chọn ngưỡng từng cấu hình trên tune với FPR dưới 1,5%. Lưu [300 pin](kaggle-095/pins.jsonl), kiểm verify_cut theo [bằng chứng ngưỡng](kaggle-095/cuts.json) trước held. Không lấy ngưỡng cũ để chấm. Số đếm khớp tuyệt đối, ngưỡng khớp trong dung sai 1e−10 trên [600 dòng tune/held](kaggle-095/folds.csv) so với 094. Chỉ lưu tổng hợp. Không lưu điểm, URL, ID từng trang hoặc trọng số.
- [Bộ kiểm](../phisingml/training/report_095.py) kiểm hash, pin, log, lớp, số đếm và các chuyển đổi, tính lại bảng và biểu đồ cục bộ. 396 kiểm thử đạt.

```powershell
uv run --locked --group ml python -m phisingml.training.history_082 --check
uv run --locked --group ml python -m phisingml.training.report_087 --check
uv run --locked --group ml python -m phisingml.training.gate_092 --check
uv run --locked --group ml python -m phisingml.training.report_093 --check
uv run --locked --group ml python -m phisingml.training.report_094 --check
uv run --locked --group ml python -m phisingml.training.report_095 --check
uv run --locked --group ml pytest -q
```

[Bàn giao](../docs/next_turn/2026-12-28-095-w50-recall.md) · [Bài học](../docs/rut_kinh_nghiem/2026-12-28-095-w50-recall.md) · [Checklist](../docs/specs/training/003-b1-b3-lock/tasks.md#sc-095--đối-chiếu-quyết-định-b3-và-w50)
