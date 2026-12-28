# 093 · Điều gì giúp B3 phát hiện thêm phishing ở đợt thu sau?

28/12/2026 · Phase 5 · `experiment/ml-temporal-controls-093` → `develop` · [Spec](../docs/specs/training/003-b1-b3-lock/spec.md#sc-093--vì-sao-b3-hụt-recall-theo-thời-gian) · [Kế hoạch khóa trước chạy](../docs/specs/training/003-b1-b3-lock/plan.md#sc-093) · [Kaggle 155725872 v2](https://www.kaggle.com/code/thomastedison/phisinglenai-temporal-controls-093/versions/2) · [Bằng chứng](kaggle-093/sha256.json)

**Khi giữ nguyên cỡ mẫu, thay một phần nhóm học cũ bằng nhóm cùng đợt với đích giúp Recall tăng 2,95 điểm phần trăm.** B3 cứu thêm trung bình 107 ca nhưng mất 66,8 ca, tăng ròng 40,2 ca trong 1.365 trang phishing. FPR giảm từ 1,18% xuống 1,06%, tuy nhiên khoảng bootstrap của chênh lệch FPR chứa 0. Thay riêng dữ liệu hiệu chuẩn không thay đổi quyết định nào. Đổi riêng dữ liệu chọn ngưỡng làm số fold có FPR từ 2% trở lên tăng từ 1 lên 3.

**Thêm nhóm muộn vào tập học cũ** đạt Recall cao nhất 67,58% và FPR 1,15%. Cả 5 seed đều tăng TP, cả 25 fold có FPR dưới 2%. Phép so này đồng thời tăng số trang và thay đổi thành phần dữ liệu. Chỉ dùng dữ liệu trước mốc thời gian cho cả ba vai trò vẫn cho kết quả **61,52% / 1,18%** với đầy đủ nhóm cũ. Không có cấu hình nào đạt Recall 80% trên toàn bộ đợt muộn ở bất kỳ seed nào. Không nâng cấp mô hình.

![Chênh lệch Recall, FPR và số fold vi phạm trên năm phép so cặp](kaggle-093/effects.svg)

## Đọc kết quả

[Lượt 091](kaggle-091.md) đo B3 trên cùng 3.704 trang muộn. Chia theo nhóm qua các đợt cho 69,57% / 1,23%. Chỉ học từ trước mốc cho 61,52% / 1,18%. Lượt 093 giữ cố định 62 cột và tập đích để tách các yếu tố. Ba ký tự lần lượt chỉ tập học cây, tập hiệu chuẩn và tập chọn ngưỡng. **O** dùng nguyên nhóm cũ. **M** thay một phần bằng nhóm thu muộn ngoài fold đang chấm. **SMALL** bỏ nhóm cũ ở các vị trí dự kiến thay. **PLUS** giữ toàn bộ nhóm cũ và thêm các nhóm muộn tương ứng vào tập học.

Chỉ **OOO và SMALL** có hàng rào thời gian nghiêm ngặt. Các cấu hình trộn đợt giúp nghiên cứu độ phủ. Dù tách nhóm, chúng vẫn nhìn thấy trang khác cùng đợt với đích. Không dùng kết quả này dự đoán chất lượng trên đợt tương lai hoặc nguồn độc lập.

### Kết quả trên 1.365 trang phishing và 2.339 trang hợp lệ

Mỗi chỉ số là trung bình 5 seed. Mỗi seed gộp các dự đoán ngoài fold trên đúng 3.704 trang. Số fold tính trên 5 × 5 lần chấm. Cột AP và ROC-AUC trong bảng đầu dùng điểm gộp từng seed. Bảng sau báo thêm trung bình chỉ số xếp hạng tính riêng trong từng fold.

| Mã | Recall | FPR | Precision | Macro-F1 | AP | AUC | Brier | ECE | Fold ≥ 2% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| OOO | 61,524% | 1,180% | 96,821% | 0,8224 | 0,9089 | 0,9207 | 0,0976 | 0,0745 | 1/25 |
| MOO | 64,469% | 1,060% | 97,255% | 0,8379 | 0,9258 | 0,9332 | 0,0859 | 0,0604 | 1/25 |
| OMO | 61,524% | 1,180% | 96,821% | 0,8224 | 0,9087 | 0,9201 | 0,0963 | 0,0662 | 1/25 |
| OOM | 62,799% | 1,394% | 96,334% | 0,8275 | 0,9089 | 0,9207 | 0,0976 | 0,0745 | 3/25 |
| MMO | 64,469% | 1,060% | 97,255% | 0,8379 | 0,9257 | 0,9326 | 0,0849 | 0,0563 | 1/25 |
| MOM | 66,081% | 1,189% | 97,018% | 0,8448 | 0,9258 | 0,9332 | 0,0859 | 0,0604 | 3/25 |
| OMM | 62,799% | 1,394% | 96,334% | 0,8275 | 0,9087 | 0,9201 | 0,0963 | 0,0662 | 3/25 |
| MMM | 66,081% | 1,189% | 97,018% | 0,8448 | 0,9257 | 0,9326 | 0,0849 | 0,0563 | 3/25 |
| SMALL | 57,260% | 1,231% | 96,429% | 0,8006 | 0,9026 | 0,9143 | 0,1013 | 0,0766 | 1/25 |
| PLUS | 67,575% | 1,154% | 97,161% | 0,8524 | 0,9286 | 0,9365 | 0,0838 | 0,0562 | 0/25 |

| Mã | TP | FP | TN | FN | AUC trong fold | AP trong fold | Ngưỡng thấp nhất | Cao nhất | FPR fold cao nhất |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| OOO | 839,8 | 27,6 | 2311,4 | 525,2 | 0,9179 | 0,8969 | 0,7273 | 0,8448 | 2,070% |
| MOO | 880,0 | 24,8 | 2314,2 | 485,0 | 0,9322 | 0,9173 | 0,6939 | 0,8966 | 2,193% |
| OMO | 839,8 | 27,6 | 2311,4 | 525,2 | 0,9179 | 0,8969 | 0,7388 | 0,8638 | 2,070% |
| OOM | 857,2 | 32,6 | 2306,4 | 507,8 | 0,9179 | 0,8969 | 0,5750 | 0,8972 | 2,537% |
| MMO | 880,0 | 24,8 | 2314,2 | 485,0 | 0,9322 | 0,9173 | 0,7067 | 0,9157 | 2,193% |
| MOM | 902,0 | 27,8 | 2311,2 | 463,0 | 0,9322 | 0,9173 | 0,5576 | 0,9093 | 2,632% |
| OMM | 857,2 | 32,6 | 2306,4 | 507,8 | 0,9179 | 0,8969 | 0,5847 | 0,8974 | 2,537% |
| MMM | 902,0 | 27,8 | 2311,2 | 463,0 | 0,9322 | 0,9173 | 0,6091 | 0,8817 | 2,632% |
| SMALL | 781,6 | 28,8 | 2310,2 | 583,4 | 0,9114 | 0,8902 | 0,6951 | 0,8801 | 2,114% |
| PLUS | 922,4 | 27,0 | 2312,0 | 442,6 | 0,9347 | 0,9192 | 0,7027 | 0,8669 | 1,974% |

TP, FP, TN, FN có phần thập phân do lấy trung bình. [Tổng hợp](kaggle-093/summary.csv) · [Từng seed và nhóm](kaggle-093/metrics.csv) · [Từng ngưỡng trên tune và held](kaggle-093/folds.csv).

### So cặp trên cùng trang

Chênh lệch tính bằng điểm phần trăm, từ số chưa làm tròn. Khoảng 95% dùng 2.000 lần lấy mẫu lại theo 2.915 nhóm trên chênh lệch dự đoán trung bình 5 seed của từng trang, seed bootstrap 8747. Không xem các seed là năm tập dữ liệu độc lập. Khoảng này không bao gồm toàn bộ biến động do huấn luyện hoặc tìm kiếm nhiều giả thuyết trên cùng pilot.

| So cặp | Δ Recall [95%] | Δ FPR [95%] | Seed tăng TP | Cứu / mất TP | Thêm / sửa FP | Qua sàng lọc |
|---|---:|---:|---:|---:|---:|---:|
| MOO − OOO | 2,945 [0,142 đến 6,509] | -0,120 [-0,291 đến 0,042] | 4/5 | 107,0 / 66,8 | 5,4 / 8,2 | Có |
| OOO − SMALL | 4,264 [1,554 đến 7,125] | -0,051 [-0,185 đến 0,077] | 4/5 | 90,2 / 32,0 | 5,0 / 6,2 | Có |
| PLUS − OOO | 6,051 [3,111 đến 8,636] | -0,026 [-0,181 đến 0,143] | 5/5 | 105,0 / 22,4 | 6,4 / 7,0 | Có |
| OMO − OOO | 0,000 [0,000 đến 0,000] | 0,000 [0,000 đến 0,000] | 0/5 | 0,0 / 0,0 | 0,0 / 0,0 | Không |
| OOM − OOO | 1,275 [-0,421 đến 3,118] | 0,214 [0,096 đến 0,352] | 3/5 | 56,0 / 38,6 | 6,8 / 1,8 | Không |
| PLUS − MOO | 3,106 [-0,436 đến 7,073] | 0,094 [-0,034 đến 0,223] | 5/5 | 67,8 / 25,4 | 7,2 / 5,0 | Không |

Điều kiện nghiên cứu đã khóa là cận dưới Δ Recall dương, TP tăng từ 4/5 seed, FPR từng seed dưới 2%, số fold vi phạm không tăng. [21 phép so cặp](kaggle-093/contrasts.csv) · [Khoảng bootstrap](kaggle-093/bootstrap.csv) · [Cặp đúng và sai theo seed](kaggle-093/changes.csv).

- **Tập học**. MOO giúp AUC trung bình trong fold tăng từ 0,9179 lên 0,9322. Khả năng xếp hạng tăng ngay khi số hàng, số nhóm và nhãn từng vị trí không đổi. Thay nhóm vẫn có thể đổi ngôn ngữ, dạng URL, nội dung, chiến dịch và thời điểm thu cùng lúc.
- **Quy mô**. Hoàn lại nhóm cũ vào SMALL giúp tăng 4,26 điểm Recall. Khi thêm nhóm muộn vào OOO, mức tăng là 6,05 điểm. Hai phép so dùng mốc gốc khác nhau. Chỉ riêng PLUS so với MOO có khoảng Δ Recall chứa 0. Chưa thể quy toàn bộ mức tăng cho số trang.
- **Hiệu chuẩn**. OMO hạ ECE từ 0,0745 xuống 0,0662. Các đường Platt đều đồng biến. Khi giữ tập tune rồi chọn lại điểm cắt, cả bốn cặp chỉ đổi cal đều giữ nguyên quyết định trên held. Điểm gộp giữa các fold có thể đổi thứ tự.
- **Ngưỡng**. OOM tăng ròng 17,4 TP cùng 5 FP và hai fold vi phạm. MOM so với MOO tăng 22 TP cùng 3 FP và hai fold vi phạm. Không dùng hai phép thử này để đổi ngưỡng lịch sử.

### Tính ổn định và nhóm còn yếu

| Seed | OOO TP / FP | MOO TP / FP | PLUS TP / FP | Δ TP MOO | Δ TP PLUS |
|---|---:|---:|---:|---:|---:|
| 47 | 735 / 23 | 908 / 18 | 929 / 25 | +173 | +194 |
| 147 | 875 / 26 | 804 / 22 | 902 / 24 | -71 | +27 |
| 247 | 888 / 30 | 914 / 18 | 921 / 22 | +26 | +33 |
| 347 | 853 / 29 | 908 / 31 | 916 / 30 | +55 | +63 |
| 447 | 848 / 30 | 866 / 35 | 944 / 34 | +18 | +96 |

Với MOO, 4/5 seed tăng TP. Ở seed 147, chênh lệch −71 TP bằng đúng phần chênh của nhóm lớn nhất gồm 230 trang phishing. Bỏ nhóm này **khỏi thống kê** cho chênh lệch 0 TP ở seed đó và +49,4 TP trung bình 5 seed. Ở seed 47, 103 trong 173 TP tăng ròng đến từ nhóm này. [Số đếm theo nhóm](kaggle-093/slices.csv).

Mỗi ô kết quả dưới đây ghi Recall / FPR. Các lát cắt theo URL, ngôn ngữ và loại nhóm lớn nhất giao nhau. Nhóm `other` gồm các mã ngoài tiếng Anh, không đại diện riêng cho Việt Nam.

| Lát cắt | Phishing | Hợp lệ | OOO | MOO | PLUS |
|---|---:|---:|---:|---:|---:|
| https_root | 330 | 334 | 68,85% / 4,25% | 78,85% / 3,77% | 78,06% / 4,25% |
| https_path | 713 | 1981 | 41,82% / 0,19% | 42,86% / 0,16% | 48,95% / 0,19% |
| http_root | 294 | 10 | 98,50% / 72,00% | 98,50% / 68,00% | 98,98% / 68,00% |
| http_path | 28 | 14 | 88,57% / 17,14% | 87,86% / 15,71% | 88,57% / 15,71% |
| en | 1039 | 2010 | 61,64% / 1,16% | 63,98% / 1,08% | 67,99% / 1,15% |
| other | 320 | 320 | 60,62% / 1,31% | 65,69% / 0,94% | 65,94% / 1,19% |
| unknown | 6 | 9 | 90,00% / 0,00% | 83,33% / 0,00% | 83,33% / 0,00% |
| without_largest | 1135 | 2339 | 58,84% / 1,18% | 63,19% / 1,06% | 63,68% / 1,15% |

- Với MOO, 33 trong 40,2 TP tăng ròng đến từ HTTPS gốc. FPR tại đây vẫn 3,77% trên 334 trang hợp lệ.
- Với PLUS, HTTPS ngoài gốc tăng 50,8 TP. Mô hình vẫn bỏ sót trung bình **364/713** ca tại đây, tương ứng 82,2% trong tổng 442,6 FN. HTTPS gốc vẫn báo nhầm 4,25%. Chỉ có 10 trang HTTP gốc và 14 trang HTTP ngoài gốc hợp lệ, nên các ước lượng FPR HTTP rất dễ dao động.
- FPR của PLUS cao nhất ở một fold là 1,974%, rất gần trần. Không dùng tỷ lệ gộp thấp để bỏ qua rủi ro theo nhóm.

## Cách chạy và bằng chứng

- Đã đọc 93 cặp nhật ký 001–092 gồm 075B, hai mục lục và sổ rủi ro. Đăng ký ở `8a12605`, sau [092](kaggle-092.md) tại `9a93bc8`. [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-temporal-controls-093/versions/1) tại `6584da8` dừng trước fit dữ liệu thật vì kiểm tra phân nhóm khác 091. [Log lỗi](kaggle-093/v1-error.json). ID số tạo thứ tự khác ID chuỗi của 006 khi đánh mã nhóm. v2 tại `f1ad00f` khôi phục chuỗi gốc và kiểm lại từng ID. Không nới điều kiện.
- [Kaggle v2 COMPLETE](https://www.kaggle.com/code/thomastedison/phisinglenai-temporal-controls-093/versions/2), private, CPU 2 luồng, tắt Internet và GPU, 119,41 giây tính trong script. Mã tải lại từ Kaggle khớp bản tạo tại máy sau chuẩn hóa xuống dòng. Không tải dữ liệu mẫu hay trọng số về. [Cấu hình và hash đầu vào](kaggle-093/config093.json) · [Log](kaggle-093/kaggle-log.json) · [Tạo script](../phisingml/training/stage_093.py) · [Thí nghiệm](../phisingml/training/temporal_093.py).
- Chỉ dùng train PhreshPhish 005 và chỉ mục 006, nối nhóm 065/070 trước lọc trên 10.889 hàng, 8.321 nhóm. Còn 10.787 trang đủ 62 cột B3. Theo trục metadata [066](kaggle-066.md), bỏ 856 hàng sớm có nhóm chạm đợt từ 01/06/2025. Còn 6.227 hàng sớm cho learn/cal/tune và 3.704 hàng muộn. Mốc thu không xác định ngày tạo website.
- Giữ GroupKFold 8 cho phần sớm và 5 fold theo nhóm cho đích muộn. Mỗi seed kiểm đúng hash 091 trên 9.931 hàng. OOO khớp TP, FP, TN, FN của 091 trên tune và trên toàn bộ đích ở 5/5 seed. Kiểm tách learn, cal, tune, held trước fit. Mỗi trang đợt sau được chấm đúng một lần mỗi seed và cấu hình. Chỉ lấy nhóm thay từ bốn fold còn lại. Không dùng nhãn held để ghép, học, hiệu chuẩn hay chọn ngưỡng.
- Ghép nguyên nhóm theo số âm và dương, tối đa một phần tư số nhóm cũ trong mỗi tầng, không hoàn lại. Với MOO, trung bình thay 989,12/3.987 nhóm, 1.087,08/4.725,60 hàng học, gồm 340,84 dương và 746,24 âm. Khi đổi cal hoặc tune, trung bình thay 167,96 hoặc 161,64 trang tương ứng. [Từng vai trò](kaggle-093/roles.csv) · [Độ phủ](kaggle-093/support.csv).
- CatBoost 1.2.10, 180 vòng, sâu 6, learning rate 0,08, seed 42. Platt dùng LogisticRegression C=10000, max_iter=2000, random_state=42. scikit-learn 1.6.1, NumPy 2.1.3. Có 4 tập học, 6 cặp học và hiệu chuẩn, 10 ngưỡng mỗi fold. Dùng chung kết quả fit khi trùng đầu vào và thứ tự trong fold. 100 lần fit CatBoost trong thí nghiệm, trước đó có kiểm tra CPU bằng dữ liệu giả. Trung bình Logloss trên tập học tại vòng 1, 60, 120, 180 lần lượt là 0,6139, 0,1500, 0,1102 và 0,0838. [100 lịch sử](kaggle-093/history.csv) · [18.000 giá trị loss](kaggle-093/loss.csv) · [150 hiệu chuẩn](kaggle-093/calibration.csv).
- FPR trên tune bắt buộc dưới 1,5%. Khóa điểm cắt sau hiệu chuẩn, ràng buộc với phân hoạch và hash cả hai mô hình, kiểm lại trước chấm held. [250 lần khóa](kaggle-093/pins.jsonl) · [Dữ liệu đối chiếu](kaggle-093/cuts.json). Ngưỡng 047 chỉ là tham chiếu lịch sử.

## Rà nguồn độc lập

Chỉ tra cứu mô tả tác giả, metadata và tên tệp công khai ngày 28/12/2026. [Dấu vết 7 nguồn](kaggle-093/metadata.json). Chưa nhận mẫu hoặc xin quyền. Không có nguồn mới qua [T019](../docs/specs/training/001-ml-ablation-selection/tasks.md). Kết quả tìm kiếm có giới hạn, không loại trừ nguồn khác.

| Nguồn | Kết luận và bằng chứng |
|---|---|
| [LNU-Phish](https://lnu-phish.github.io/) | Alexa tháng 3/2019 và phishing thu tháng 3–4/2019 không cho phép xác nhận theo thời gian sau mốc 2025. Có mô tả URL và HTML. Trang nêu tổng 23.364, trong khi 7.861 + 15.773 = 23.634, lệch 270. [Hash tác giả](https://lnu-phish.github.io/resources/LNU-Phish_noScreenshots-SHA256) khớp ghi nhận 092, chưa kiểm archive. Chân trang trỏ tới [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/legalcode). Chưa xác định phạm vi với dữ liệu thô và bản dẫn xuất trên Kaggle. Chỉ xem xét kiểm tra xuyên nguồn lịch sử sau khi đủ bằng chứng. |
| [PhishVN v5](https://data.mendeley.com/datasets/b97hxbxtpd/5) | Lõi 2.587 phishing và 16.410 hợp lệ. 34.119 bản ghi bronze thêm vào chỉ có phishing. Tác giả xác nhận tệp dữ liệu giữ nguyên từ v4, giao thức bị ảnh hưởng bởi cách thu, HTML cần thỏa thuận nghiên cứu. Chưa chứng minh được nhóm độc lập. |
| [PhishVN content study](https://zenodo.org/records/24149594) | [Metadata](https://zenodo.org/api/records/24149594) ghi 207 trang phishing và 1.712 trang hợp lệ tiếng Việt. Chỉ có văn bản và biến tính sẵn, thiếu HTML gốc, quyền truy cập hạn chế. |
| [PhishFinder](https://github.com/DevVoid-echoi/PhishFinder) | Kho công khai loại các trang thô và danh sách chấm. Chưa đủ bằng chứng hai lớp độc lập. |
| [Kaggle Phishing](https://www.kaggle.com/datasets/nhthongakari/phishing), [VI Fraud Bench](https://www.kaggle.com/datasets/ngovanhh/vi-fraud-bench-vi), [ScamShield VN](https://www.kaggle.com/datasets/pak3k8/scamshield-vn-vietnamese-scam-and-phishing-detection) | Lần lượt thấy gói kết quả PhishVN, văn bản cuộc gọi và tin nhắn, tài liệu và bảng mẫu. Chưa xác minh được bộ website mới đủ hai lớp, giao thức gốc và tách nhóm. Không tải hoặc chấm tệp mẫu. |

## Quyết định và bước tiếp

Giữ B3 016, chuẩn URL 020, baseline 022 và ROOT 083. Không chạy lại B1 quốc tế, B1 Việt Nam hay W50. Trạng thái từng tuyến theo [092](kaggle-092/routes.csv). G2, F9104, F9204 và T019 còn mở. Không dùng CompPhish. Validation, xác nhận và test cuối tiếp tục đóng. Không triển khai hoặc merge.

Lượt tiếp nên kiểm tra xem thay đổi thành phần URL có giải thích phần tăng Recall của MOO hay không. Giữ đối chứng OOO và cách chia của 093. Ghép theo cỡ nhóm, nhãn và cả bốn nhóm URL trong learn. Trên đúng các vị trí ghép được, so thay bằng nhóm cùng đợt có hoặc không ràng buộc cấu trúc URL. Lặp nhiều lần lấy nhóm, giữ cal và tune cũ, khóa lại ngưỡng trước held. Báo độ phủ ghép và biến động khi bỏ nhóm lớn nhất khỏi thống kê. Nếu thiếu đối tác ghép, ghi thiếu bằng chứng. Không nới điều kiện theo kết quả. Vẫn cần tìm nguồn mới cho T019 và F9204.

Đã chạy kiểm tra 082, 087, 092 (gồm 088–091) và 093. **379 kiểm thử đạt**. [Bộ kiểm](../phisingml/training/report_093.py) xác minh tệp và log đã khóa, tính lại các bảng tổng hợp và biểu đồ từ số liệu ngoài fold. Phép kiểm cục bộ không fit lại hoặc chấm lại từng trang.

```powershell
uv run --locked --group ml python -m phisingml.training.history_082 --check
uv run --locked --group ml python -m phisingml.training.report_087 --check
uv run --locked --group ml python -m phisingml.training.gate_092 --check
uv run --locked --group ml python -m phisingml.training.report_093 --check
uv run --locked --group ml pytest -q
```

[Bàn giao](../docs/next_turn/2026-12-28-093-temporal-controls.md) · [Bài học](../docs/rut_kinh_nghiem/2026-12-28-093-temporal-controls.md) · [Checklist](../docs/specs/training/003-b1-b3-lock/tasks.md#sc-093--kiểm-soát-thời-gian-số-lượng-và-ngưỡng)
