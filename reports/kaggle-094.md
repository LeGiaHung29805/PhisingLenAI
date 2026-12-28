# 094 · Cấu trúc URL có giải thích phần tăng Recall B3?

28/12/2026 · Phase 5 · `experiment/ml-url-structure-094` → `develop` · [Spec](../docs/specs/training/003-b1-b3-lock/spec.md#sc-094--cấu-trúc-url-và-recall-b3) · [Kaggle 155746997 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-url-structure-094/versions/1) · [Log](kaggle-094/kaggle-log.json) · [Hash](kaggle-094/sha256.json)

**Phần tăng Recall của B3 vẫn xuất hiện khi giữ nguyên tỷ lệ giao thức và đường dẫn theo từng lớp.** Trên 3.704 trang muộn, B3 đạt 61,52% khi chỉ học nhóm cũ và 66,21% khi thay nhóm cùng đợt, ghép đủ hai điều kiện. Mức tăng là 4,69 điểm phần trăm. So trực tiếp với cách thay nhóm chỉ khớp cỡ và nhãn, ghép thêm cả hai điều kiện làm Recall B3 thay đổi −0,17 điểm, khoảng 95% từ −0,59 đến +0,45. Chưa phân biệt được khác biệt này với dao động lấy mẫu. Vẫn còn ảnh hưởng tiềm tàng của nội dung, chiến dịch, thời điểm và ngôn ngữ.

**W50 không tăng Recall ổn định so với đối chứng cũ.** Với cùng các vị trí thay, ghép đủ hai điều kiện làm Recall W50 giảm từ 76,01% xuống 75,40%. Chênh lệch −0,61 điểm, khoảng 95% từ −0,90 đến −0,27. Bốn trong năm seed và cả ba lần ghép đều giảm. FPR từ 1,31% xuống 1,26%, nhưng khoảng chênh FPR chứa 0. Không đổi mô hình đang giữ.

## Đặt đúng mốc so sánh

Mỗi ô ghi Recall / FPR. Các hàng lịch sử được tính lại từ số liệu lưu ở [083](kaggle-083.md) và [091](kaggle-091.md). [Số liệu lịch sử](kaggle-094/historical.csv).

| Phép đo | B3 | W50 | Phạm vi |
|---|---:|---:|---|
| 083, toàn pilot, chia theo nhóm | 79,87% / 1,49% | **86,27% / 1,40%** | B3 có 10.787 trang đủ HTML. W50 có 10.889 trang kể cả dự phòng. |
| 091, chỉ báo các trang muộn của phép chia theo nhóm | 69,57% / 1,23% | 77,89% / 1,28% | 3.704 trang, học qua các đợt. |
| 094, nhóm B3 cũ, cal và tune cũ | 61,52% / 1,18% | 75,66% / 1,48% | Cùng 3.704 trang, thay đổi cả phân hoạch học và cách lấy cal, tune so với phép đo 091 ở dòng trên. |

Mốc toàn pilot vẫn được giữ. Chỉ B3 OOO của 094 có đủ bằng chứng về thời gian cho cả học, hiệu chuẩn và chọn ngưỡng. B1 ROOT đã tách nhóm khỏi pilot nhưng chưa xác minh đầy đủ ngày thu của 77.243 hàng học. Vì vậy W50 là đối chứng trên các trang muộn, chưa chứng minh khả năng dự báo tương lai. Các cấu hình thay nhóm nhìn thấy trang khác cùng đợt với đích. Tất cả kết quả ở đây thuộc dữ liệu phát triển.

## So sánh trực tiếp lượt 094

Kaggle CPU riêng tư, Internet và GPU tắt. Script `a3fac9a` hoàn thành trong 360,84 giây. Đích gồm 1.365 trang phishing và 2.339 trang hợp lệ thuộc 2.915 nhóm. B1 ROOT đạt **69,89% / 1,10%**, bất biến giữa các cấu hình, 2/25 fold có FPR từ 2% trở lên. B1 Việt Nam chưa đo lại.

| Tập học B3 | B3 Recall / FPR | B3 fold ≥ 2% | W50 Recall / FPR | W50 fold ≥ 2% |
|---|---:|---:|---:|---:|
| OOO | 61,52% / 1,18% | 1/25 | 75,66% / 1,48% | 6/25 |
| FREE | 66,38% / 1,10% | 2/75 | 76,01% / 1,31% | 11/75 |
| SCHEME | 65,80% / 1,03% | 3/75 | 76,23% / 1,30% | 7/75 |
| PATH | 65,67% / 1,05% | 4/75 | 75,89% / 1,30% | 6/75 |
| BOTH | 66,21% / 1,03% | 3/75 | 75,40% / 1,26% | 8/75 |

![Recall và FPR của B3 và W50 trên cùng 3.704 trang](kaggle-094/comparison.svg)

- **OOO** giữ nguyên nhóm cũ. Tái lập đủ TP, FP, TN và FN của [093](kaggle-093.md) ở cả 25 fold trên tune và held.
- **FREE** chỉ khớp số trang từng lớp trong mỗi nhóm. **SCHEME** ghép thêm HTTP/HTTPS. **PATH** ghép thêm gốc/ngoài gốc. **BOTH** ghép đủ cả hai. Cách ghép thay đổi thành phần tập học B3, không thêm hoặc bỏ cột. Phép kiểm này chưa chứng minh mô hình có phụ thuộc trực tiếp vào từng cột URL lúc suy luận hay không.
- Mỗi seed gộp dự đoán ngoài fold trên cùng 3.704 trang. OOO chạy một lần mỗi seed, tổng 25 fold. Bốn cách thay nhóm có 3 lần ghép cho mỗi seed, tổng 75 lượt fold cho mỗi cách. 75 lượt dùng lại cùng 25 tập held. Không coi các lượt lặp là trang mới.
- W50 có điểm Recall cao nhất ở SCHEME, 76,23% / 1,30%. Mức tăng +0,57 điểm so với OOO có khoảng 95% từ −0,03 đến +1,42. FPR giảm 0,18 điểm với khoảng từ −0,29 đến −0,07. Vẫn có 7/75 lượt fold chạm hoặc vượt 2%. Không chọn cấu hình theo điểm cao nhất.

### Các nhóm website còn yếu

| Tuyến và lát cắt | Phishing | Hợp lệ | OOO | FREE | SCHEME | PATH | BOTH |
|---|---:|---:|---:|---:|---:|---:|---:|
| B3 https_path | 713 | 1981 | 41,82% / 0,19% | 46,63% / 0,17% | 46,23% / 0,19% | 45,96% / 0,20% | 46,42% / 0,20% |
| W50 https_path | 713 | 1981 | 61,71% / 0,57% | 61,99% / 0,49% | 62,26% / 0,51% | 61,74% / 0,50% | 60,94% / 0,46% |
| B3 https_root | 330 | 334 | 68,85% / 4,25% | 78,59% / 4,11% | 78,06% / 4,05% | 77,27% / 3,75% | 79,01% / 3,87% |
| W50 https_root | 330 | 334 | 82,67% / 3,71% | 83,43% / 3,27% | 83,82% / 3,33% | 83,54% / 3,19% | 83,33% / 3,17% |
| B3 http_root | 294 | 10 | 98,50% / 72,00% | 98,48% / 64,67% | 97,51% / 51,33% | 98,37% / 61,33% | 97,76% / 54,67% |
| W50 http_root | 294 | 10 | 99,66% / 72,00% | 99,77% / 63,33% | 99,80% / 58,00% | 99,80% / 62,00% | 99,73% / 60,67% |
| B3 http_path | 28 | 14 | 88,57% / 17,14% | 88,33% / 14,76% | 86,67% / 12,86% | 87,38% / 15,24% | 88,10% / 12,86% |
| W50 http_path | 28 | 14 | 96,43% / 27,14% | 95,95% / 25,71% | 95,24% / 23,81% | 95,24% / 25,71% | 94,76% / 25,24% |
| B3 without_largest | 1135 | 2339 | 58,84% / 1,18% | 63,30% / 1,10% | 63,12% / 1,03% | 62,96% / 1,05% | 63,24% / 1,03% |
| W50 without_largest | 1135 | 2339 | 71,70% / 1,48% | 72,12% / 1,31% | 72,49% / 1,30% | 72,10% / 1,30% | 71,62% / 1,26% |

1. **HTTPS ngoài gốc** còn 269,1/713 trang phishing bị W50 SCHEME bỏ sót trung bình, chiếm 82,9% của 324,4 FN. Với BOTH so với FREE, nhóm này góp 7,53 trong 8,33 TP giảm ròng của W50. B3 riêng còn dưới 47% Recall ở cả năm cấu hình trên lát cắt này.
2. **HTTPS gốc** có 334 trang hợp lệ. W50 SCHEME báo nhầm 3,33% dù FPR chung 1,30%. Chỉ có 10 và 14 trang hợp lệ trong hai nhóm HTTP nên tỷ lệ dễ biến động mạnh.
3. **Nhóm 230 trang phishing** được giữ trong phép đo chính. Khi loại riêng nhóm này khỏi thống kê, BOTH trừ FREE còn −0,67 TP với B3 và −5,73 TP với W50. Kết quả W50 vẫn giảm về mặt số đếm. Các lát cắt khác và ngôn ngữ nằm trong [strata.csv](kaggle-094/strata.csv).

### Độ phủ ghép

Với mỗi lần ghép, chọn trước các vị trí khả thi theo ràng buộc BOTH rồi dùng chung cho bốn phương án. Giữ cỡ từng nhóm, thứ tự nhãn, số trang và số nhóm học. Áp dụng trần một phần tư số nhóm cũ trong từng tầng. Ghép được trung bình **963,12/975,40 nhóm** sau khi áp trần, đạt 98,74%, còn thiếu 12,28 nhóm. Trung bình thay 1.002,96 trang. Chỉ số này đo độ phủ trong số nhóm dự kiến thay. FREE cũng chịu điều kiện đủ vị trí của BOTH. Vì vậy FREE ở đây khác MOO ở lượt 093.

| Nhóm trong các vị trí thay | Trước thay | FREE | SCHEME | PATH | BOTH |
|---|---:|---:|---:|---:|---:|
| Hợp lệ http_root | 2,4 | 3,4 | 3,8 | 3,5 | 2,4 |
| Hợp lệ http_path | 6,2 | 4,4 | 4,8 | 4,4 | 6,2 |
| Hợp lệ https_root | 113,8 | 105,3 | 105,2 | 112,7 | 113,8 |
| Hợp lệ https_path | 622,4 | 631,7 | 631,0 | 624,3 | 622,4 |
| Phishing http_root | 44,8 | 87,3 | 51,8 | 90,0 | 44,8 |
| Phishing http_path | 12,0 | 7,8 | 4,9 | 7,1 | 12,0 |
| Phishing https_root | 132,9 | 85,4 | 105,8 | 87,7 | 132,9 |
| Phishing https_path | 68,5 | 77,5 | 95,6 | 73,4 | 68,5 |

Bảng ghi số trang trung bình trong các vị trí thay. Kiểm tra trên từng nhóm dùng phép so nguyên, không dựa vào trung bình đã làm tròn. Ví dụ ở FREE, phishing HTTP gốc tăng từ 44,8 lên 87,3 trang và HTTPS gốc giảm từ 132,9 xuống 85,4. BOTH giữ nguyên cả hai con số ban đầu mà B3 vẫn tăng 4,69 điểm so với OOO. [300 lần ghép theo fold và cấu hình](kaggle-094/matches.csv) · [Tổng hợp](kaggle-094/support.csv).

### Kiểm tra chênh lệch theo cặp

Các mức thay đổi Recall và FPR tính bằng điểm phần trăm. Cột cứu/mất và thêm/sửa là số trung bình mỗi lần chấm đủ 3.704 trang. Δ fold quy đổi OOO về cùng mẫu số 75 khi so với ba lần ghép. Số điểm tăng tính trên dữ liệu chưa làm tròn.

| Phép so | Δ Recall [95%] | Δ FPR [95%] | Seed tăng TP | Lần tăng TP | Cứu / mất TP | Thêm / sửa FP | Δ fold | Qua lọc |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B3 FREE − OOO | +4,855 [+2,913 đến +7,061] | -0,083 [-0,239 đến +0,068] | 5/5 | 3/3 | 103,5 / 37,3 | 5,4 / 7,3 | -1 | Có |
| B3 SCHEME − OOO | +4,274 [+2,384 đến +6,667] | -0,145 [-0,313 đến +0,003] | 5/5 | 3/3 | 99,7 / 41,4 | 5,0 / 8,4 | 0 | Có |
| B3 PATH − OOO | +4,142 [+2,254 đến +6,614] | -0,125 [-0,266 đến +0,006] | 4/5 | 3/3 | 99,3 / 42,8 | 5,1 / 8,0 | 1 | Không |
| B3 BOTH − OOO | +4,689 [+2,689 đến +7,093] | -0,145 [-0,290 đến -0,011] | 4/5 | 3/3 | 106,4 / 42,4 | 4,9 / 8,3 | 0 | Có |
| B3 SCHEME − FREE | -0,581 [-1,293 đến +0,339] | -0,063 [-0,164 đến +0,029] | 1/5 | 1/3 | 26,5 / 34,5 | 4,3 / 5,7 | 1 | Không |
| B3 PATH − FREE | -0,713 [-1,441 đến +0,117] | -0,043 [-0,126 đến +0,034] | 1/5 | 2/3 | 30,5 / 40,2 | 4,5 / 5,5 | 2 | Không |
| B3 BOTH − FREE | -0,166 [-0,587 đến +0,452] | -0,063 [-0,161 đến +0,017] | 2/5 | 2/3 | 34,3 / 36,6 | 4,7 / 6,2 | 1 | Không |
| W50 FREE − OOO | +0,347 [-0,203 đến +1,024] | -0,168 [-0,278 đến -0,064] | 3/5 | 3/3 | 26,8 / 22,1 | 2,8 / 6,7 | -7 | Không |
| W50 SCHEME − OOO | +0,571 [-0,028 đến +1,423] | -0,177 [-0,291 đến -0,069] | 4/5 | 3/3 | 27,9 / 20,1 | 3,2 / 7,3 | -11 | Không |
| W50 PATH − OOO | +0,230 [-0,316 đến +0,952] | -0,180 [-0,293 đến -0,086] | 4/5 | 3/3 | 26,1 / 22,9 | 2,5 / 6,7 | -12 | Không |
| W50 BOTH − OOO | -0,264 [-0,817 đến +0,436] | -0,222 [-0,344 đến -0,116] | 3/5 | 1/3 | 22,5 / 26,1 | 2,8 / 8,0 | -10 | Không |
| W50 SCHEME − FREE | +0,225 [-0,045 đến +0,598] | -0,009 [-0,078 đến +0,064] | 2/5 | 3/3 | 16,0 / 12,9 | 3,5 / 3,7 | -4 | Không |
| W50 PATH − FREE | -0,117 [-0,357 đến +0,168] | -0,011 [-0,067 đến +0,043] | 1/5 | 1/3 | 11,9 / 13,5 | 3,2 / 3,5 | -5 | Không |
| W50 BOTH − FREE | -0,611 [-0,904 đến -0,272] | -0,054 [-0,129 đến +0,014] | 1/5 | 0/3 | 12,0 / 20,3 | 3,4 / 4,7 | -3 | Không |

Mỗi khoảng 95% dùng 2.000 lần bootstrap theo 2.915 nhóm, seed 8747, trên chênh lệch trung bình của từng trang qua 5 seed và 3 lần ghép. Không ước lượng lại mọi nguồn bất định khi huấn luyện hay điều chỉnh cho nhiều phép so. So chính đã đăng ký là **B3 BOTH trừ FREE**. Một tín hiệu tăng phải có cận dưới dương, ít nhất 4/5 seed và 2/3 lần tăng, FPR từng seed mỗi lần dưới 2% và không tăng số fold vi phạm. Khoảng đi qua 0 chưa cho phép kết luận hai phương án tương đương. [Đủ 18 phép so](kaggle-094/contrasts.csv) · [Các khoảng](kaggle-094/bootstrap.csv) · [Số ca đổi quyết định từng seed](kaggle-094/changes.csv) · [Từng nhóm](kaggle-094/effects.csv).

Với BOTH so với FREE, B3 cứu 34,3 và mất 36,6 TP trung bình. W50 cứu 12 và mất 20,3 TP. AUC trung bình trong fold của W50 chỉ thay đổi khoảng +0,00002. Đây là lý do cần kiểm tra cách điểm số của hai mô hình kết hợp quanh ngưỡng. Bảng hiện có chưa phân biệt được tác động của ngưỡng và mức trùng giữa các ca B1, B3 phát hiện.

### Chỉ số bổ sung

| Tuyến và cách ghép | TP | FP | TN | FN | Precision | Macro-F1 | AP | AUC | Brier | ECE | AUC trong fold |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 OOO | 954,0 | 25,8 | 2313,2 | 411,0 | 97,41% | 0,8628 | 0,9521 | 0,9602 | 0,0663 | 0,0486 | 0,9580 |
| B3 OOO | 839,8 | 27,6 | 2311,4 | 525,2 | 96,82% | 0,8224 | 0,9089 | 0,9207 | 0,0976 | 0,0745 | 0,9179 |
| W50 OOO | 1032,8 | 34,6 | 2304,4 | 332,2 | 96,77% | 0,8877 | 0,9547 | 0,9625 | 0,0681 | 0,0608 | 0,9600 |
| B3 FREE | 906,1 | 25,7 | 2313,3 | 458,9 | 97,25% | 0,8470 | 0,9181 | 0,9255 | 0,0901 | 0,0627 | 0,9236 |
| W50 FREE | 1037,5 | 30,7 | 2308,3 | 327,5 | 97,15% | 0,8903 | 0,9569 | 0,9636 | 0,0650 | 0,0544 | 0,9614 |
| B3 SCHEME | 898,1 | 24,2 | 2314,8 | 466,9 | 97,39% | 0,8446 | 0,9200 | 0,9276 | 0,0890 | 0,0621 | 0,9253 |
| W50 SCHEME | 1040,6 | 30,5 | 2308,5 | 324,4 | 97,17% | 0,8914 | 0,9575 | 0,9643 | 0,0646 | 0,0545 | 0,9620 |
| B3 PATH | 896,3 | 24,7 | 2314,3 | 468,7 | 97,32% | 0,8438 | 0,9173 | 0,9248 | 0,0908 | 0,0636 | 0,9222 |
| W50 PATH | 1035,9 | 30,4 | 2308,6 | 329,1 | 97,17% | 0,8899 | 0,9568 | 0,9637 | 0,0653 | 0,0555 | 0,9613 |
| B3 BOTH | 903,8 | 24,2 | 2314,8 | 461,2 | 97,40% | 0,8466 | 0,9170 | 0,9245 | 0,0910 | 0,0638 | 0,9224 |
| W50 BOTH | 1029,2 | 29,4 | 2309,6 | 335,8 | 97,24% | 0,8879 | 0,9568 | 0,9637 | 0,0653 | 0,0549 | 0,9615 |

Số đếm lấy trung bình qua các seed và lần ghép nên có thể có phần thập phân. AP và ROC-AUC gộp trong mỗi seed và lần ghép. Cột cuối lấy trung bình ROC-AUC từng fold. [Tổng hợp](kaggle-094/summary.csv) · [Từng lần](kaggle-094/by_repeat.csv) · [Chi tiết](kaggle-094/metrics.csv).

| Tuyến và cách ghép | Khoảng ngưỡng | FPR fold lớn nhất | Số fold ≥ 2% mỗi lần trên 25 | Seed × lần FPR ≥ 2% | Đạt 80/2 | Đạt 90/2 |
|---|---:|---:|---:|---:|---:|---:|
| B1 OOO | 0,6067 – 0,8972 | 2,521% | 2 | 0/5 | 0/5 | 0/5 |
| B3 OOO | 0,7273 – 0,8448 | 2,070% | 1 | 0/5 | 0/5 | 0/5 |
| W50 OOO | 0,4912 – 0,6093 | 2,439% | 6 | 0/5 | 0/5 | 0/5 |
| B3 FREE | 0,6783 – 0,9108 | 2,725% | 2 · 0 · 0 | 0/15 | 0/15 | 0/15 |
| W50 FREE | 0,4809 – 0,7143 | 2,748% | 4 · 4 · 3 | 0/15 | 3/15 | 0/15 |
| B3 SCHEME | 0,6713 – 0,9159 | 2,306% | 1 · 2 · 0 | 0/15 | 0/15 | 0/15 |
| W50 SCHEME | 0,4938 – 0,7112 | 2,537% | 4 · 3 · 0 | 0/15 | 2/15 | 0/15 |
| B3 PATH | 0,6821 – 0,9157 | 2,484% | 3 · 0 · 1 | 0/15 | 0/15 | 0/15 |
| W50 PATH | 0,4841 – 0,7088 | 2,960% | 3 · 2 · 1 | 0/15 | 1/15 | 0/15 |
| B3 BOTH | 0,6805 – 0,9396 | 2,306% | 0 · 2 · 1 | 0/15 | 0/15 | 0/15 |
| W50 BOTH | 0,4876 – 0,7077 | 2,311% | 3 · 3 · 2 | 0/15 | 0/15 | 0/15 |

80/2 và 90/2 đếm số tổ hợp seed và lần ghép thỏa đồng thời Recall tối thiểu 80% hoặc 90% và FPR nghiêm ngặt dưới 2%. Đây là tín hiệu phát triển. Chưa có cấu hình nào đạt cả hai mục tiêu ổn định.

## Quyết định sau lượt 094

Giữ B3 016, chuẩn 020, baseline 022 và ROOT 083. Chưa đạt G2, chưa thay tuyến hay ngưỡng lịch sử. Không dùng CompPhish. Validation, xác nhận và test cuối vẫn đóng. F9104, F9204 và T019 còn mở. Chưa đủ điều kiện tích hợp vào develop hoặc mở nghiên cứu 004.

Lượt sau nên đo vì sao B3 tăng TP nhưng W50 hưởng lợi ít. Trên cùng phân hoạch 094, tái tạo OOO và FREE, giữ nguyên B1 và cách chọn ngưỡng. Đếm riêng các ca B3 phát hiện thêm mà B1 đã bắt, các ca cả hai trước đó bỏ sót và số ca W50 thực sự đổi quyết định. Tách biến động điểm khỏi dịch chuyển ngưỡng bằng phân tích biên điểm trên tune và held sau khóa. Phân tầng HTTPS gốc và ngoài gốc, kiểm ảnh hưởng nhóm lớn. Chỉ báo thống kê tổng hợp. Không dùng ID lỗi, chọn trọng số hay chỉnh ngưỡng theo held.

## Giao thức và bằng chứng

[Đăng ký trước chạy](../docs/specs/training/003-b1-b3-lock/plan.md#sc-094) ở `8226bc6` sau khi đọc 94 cặp bàn giao và bài học đến 093 gồm 075B, hai mục lục và sổ rủi ro. Đã kiểm lịch sử 082, 087, 092 gồm 088–091 và đối chứng 093.

- Dùng đúng [train PhreshPhish](kaggle-094/config094.json) revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Kiểm ID chuỗi 006, nhóm miền, HTML và liên kết 065/070 trên 10.889 trang trước khi lọc. Còn 10.787 đủ HTML. Theo mốc 01/06/2025 từ 066, tách 3.704 trang muộn và gỡ 856 trang sớm giao nhóm với đợt muộn. Còn 6.227 trang sớm cho ba vai trò học, hiệu chuẩn và chọn ngưỡng của B3.
- Dùng nguyên 5 seed 47, 147, 247, 347, 447. Chia GroupKFold 8 trên đợt sớm và 5 fold trên đợt muộn. Mỗi trang đích thuộc đúng một fold chấm mỗi seed và cấu hình. Kiểm lại 5 phân hoạch 091, 25 phân hoạch OOO 093 và thứ tự bốn vai trò. Mỗi lần thay nhóm chỉ lấy từ bốn fold ngoài phần đang chấm. Dữ liệu cùng đợt chỉ dùng cho thí nghiệm phát triển. Không dùng ngày chụp hay mã nhóm làm đặc trưng.
- [B3](../phisingml/training/url_structure_094.py) giữ 62 cột của 016. CatBoost 1.2.10 trên CPU, 180 vòng, depth 6, learning_rate 0,08, random_seed 42, 2 luồng. Platt với LogisticRegression C=10000, max_iter=2000 và random_state 42. scikit-learn 1.6.1, NumPy 2.1.3. Logloss trung bình trên tập học ở vòng 1, 60, 120 và 180 là 0,6139 → 0,1494 → 0,1105 → 0,0845. [Loss từng vòng](kaggle-094/loss.csv) và [lịch sử từng fit](kaggle-094/history.csv).
- B1 tái tạo riêng theo ROOT 083. Chỉ học một lần trên 77.243 hàng 011 train ngoài pilot, 18.900 dương, 64.643 nhóm, loại giao nhóm và dấu vân tay. Giữ chuẩn hóa 020, trọng số của 083, TF-IDF 425.605 cột, 28 biến URL, LinearSVC và 400 cây ExtraTrees. Hiệu chuẩn interaction trên cal cũ từng fold. W50 lấy trung bình hai xác suất B1 và B3 sau hiệu chuẩn. Toàn bộ 3.704 trang đủ HTML nên không kích hoạt dự phòng. B1, cal, tune, held giống nhau giữa các cách ghép trong fold.
- Gọi check_split trước fit. Chọn lại ngưỡng riêng cho mỗi tuyến trên tune với ngân sách FPR dưới 1,5%. [975 ngưỡng](kaggle-094/cuts.json) gắn với mã phân hoạch, mô hình và bộ hiệu chuẩn. [Pin](kaggle-094/pins.jsonl) được ghi trước chấm, dựng lại proof và kiểm verify_cut trước held. [1.950 dòng tune và held](kaggle-094/folds.csv) · [1.300 dòng vai trò](kaggle-094/roles.csv).
- Đối chiếu lại [mã tạo job](../phisingml/training/stage_094.py) với mã tải từ Kaggle, metadata riêng tư và bảy nguồn đã khóa. Chỉ nhận log cùng tệp tổng hợp. Mô hình tạm được xóa trong job. Không mang dữ liệu mẫu hoặc trọng số về máy.

### Kiểm tra cục bộ

389 kiểm thử đạt. [Bộ kiểm](../phisingml/training/report_094.py) xác minh bằng chứng, hash, số đếm, việc ghép, điều kiện FPR và tính lại các bảng từ đầu ra Kaggle. Không fit hoặc chấm lại từng trang trên máy cá nhân.

```powershell
uv run --locked --group ml python -m phisingml.training.history_082 --check
uv run --locked --group ml python -m phisingml.training.report_087 --check
uv run --locked --group ml python -m phisingml.training.gate_092 --check
uv run --locked --group ml python -m phisingml.training.report_093 --check
uv run --locked --group ml python -m phisingml.training.report_094 --check
uv run --locked --group ml pytest -q
```

[Bàn giao](../docs/next_turn/2026-12-28-094-url-structure.md) · [Bài học](../docs/rut_kinh_nghiem/2026-12-28-094-url-structure.md) · [Checklist](../docs/specs/training/003-b1-b3-lock/tasks.md#sc-094--kiểm-soát-cấu-trúc-url-và-đối-chiếu-w50)
