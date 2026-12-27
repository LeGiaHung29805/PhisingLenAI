# 085 · Vì sao ROOT bỏ sót phishing HTTPS và báo nhầm trang gốc?

[Chạy trên Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-root-bias-085/versions/1) · 155358266 COMPLETE · 27/12/2026 · Phase 5 · experiment/ml-root-bias-085 → develop · [Đặc tả](../docs/specs/training/003-b1-b3-lock/spec.md#sc-085--thiên-lệch-https-cấu-trúc-url-và-giới-hạn-feature) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-085) · [Checklist](../docs/specs/training/003-b1-b3-lock/tasks.md#sc-085--thiên-lệch-và-học-tắt).

**Có bằng chứng về thiên lệch dữ liệu và sự phụ thuộc mạnh vào HTTPS. Chưa xác định được một feature cụ thể còn thiếu.** Trong pilot đủ HTML, 92,43% trang HTTP là phishing, so với 33,69% trang HTTPS. Chỉ một URL có query mang nhãn hợp lệ. Khi đảo riêng cờ HTTPS trong cả hai mô hình, 18,61% quyết định của tuyến kết hợp thay đổi. Trong nhóm hay bỏ sót nhất, thêm 166 lần phát hiện đúng đi kèm 412 lần báo nhầm mới. Không áp dụng thay đổi này.

**Nhãn từ nguồn ngoài cho biết trang nào được ghi nhận là phishing.** CompPhish lấy nhãn dương từ PhishTank và OpenPhish. Chưa có dự báo của một mô hình khác trên đúng các trang bị ROOT bỏ sót, cùng thời điểm và cùng đầu vào. Vì vậy chưa thể chỉ ra mô hình kia đã dựa vào dữ kiện gì. Chính các mô hình cũ của dự án cũng bỏ sót nhiều hơn khi chuyển nguồn. [Đối chiếu bên dưới](#đối-chiếu-nguồn-ngoài).

## Kết quả giữ nguyên ROOT 083

B1 ROOT dùng URL. B3 theo fold dùng 28 cột URL và 34 cột HTML. W50 lấy trung bình hai điểm đã hiệu chuẩn, dùng ngưỡng W50 đã khóa của từng fold. Khi thiếu HTML, tuyến dự phòng dùng quyết định B1. B1 ROOT quốc tế khác baseline B1 022. Không chấm lại B1 Việt Nam.

| Tuyến trên pilot train, dự báo ngoài fold | Hàng | TP | FP | FN | TN | Recall | FPR | Precision | Macro-F1 | AP | ROC-AUC | Brier | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 ROOT | 10.889 | 3.555,8 | 97,4 | 741,2 | 6.494,6 | 82,75% | 1,48% | 97,34% | 0,9169 | 0,9723 | 0,9770 | 0,0496 | 0,0105 |
| B3 đủ HTML | 10.787 | 3.410,4 | 97,4 | 859,6 | 6.419,6 | 79,87% | 1,49% | 97,23% | 0,9038 | 0,9629 | 0,9699 | 0,0584 | 0,0145 |
| W50 đủ HTML | 10.787 | 3.684,4 | 91,8 | 585,6 | 6.425,2 | 86,29% | 1,41% | 97,57% | 0,9328 | 0,9805 | 0,9848 | 0,0430 | 0,0341 |
| **W50 có dự phòng** | **10.889** | **3.707,2** | **92,4** | **589,8** | **6.499,6** | **86,27%** | **1,40%** | **97,57%** | **0,9329** | **0,9804** | **0,9847** | **0,0430** | **0,0337** |

Trung bình năm seed, mỗi seed chấm mỗi hàng đúng một lần. Số đếm thập phân là trung bình. Trong 102 hàng thiếu HTML có 27 phishing và 75 hợp lệ, B1 dự phòng có Recall 84,44% và FPR 0,80%. Khoảng 95% từ 2.000 lượt bootstrap theo nhóm cho W50 có dự phòng là 83,24–88,67% Recall và 1,15–1,66% FPR. Mỗi lần lấy lại nhóm giữ cả năm dự báo của cùng hàng. Khoảng này chỉ mô tả độ biến động trên pilot ở mô hình cố định. Vẫn có [5/25 fold FPR ≥ 2%](kaggle-084.md). Chưa đạt mục tiêu Recall 90%, chưa có bằng chứng nghiệm thu G2.

[Tổng hợp](kaggle-085/summary.csv) · [Theo seed](kaggle-085/metrics.csv) · [Khoảng 95%](kaggle-085/intervals.csv) · [Đối chiếu 083](kaggle-083.md).

## Dữ liệu lệch ở đâu?

Có 4.270 phishing và 6.517 hợp lệ đủ HTML. Chia 16 ô theo HTTP/HTTPS, gốc/ngoài gốc, có/không có query và có/không có miền con, tính cả www. Chỉ 5 ô có ít nhất 20 nhóm ở mỗi lớp. Trong 381 URL có query có 380 phishing và 1 hợp lệ. Không thể dựa vào nhóm đó để suy ra FPR ổn định. Ô vắng một lớp để trống tỷ lệ của lớp đó.

| Kiểu URL đủ HTML | Phishing | Hợp lệ | Recall W50 | FPR W50 | Bỏ sót TB | Báo nhầm TB |
|---|---:|---:|---:|---:|---:|---:|
| HTTP gốc | 722 | 26 | 99,50% | 66,92% | 3,6 | 17,4 |
| HTTP ngoài gốc | 279 | 56 | 98,42% | 17,86% | 4,4 | 10,0 |
| HTTPS gốc | 1.699 | 967 | 89,84% | 3,62% | 172,6 | 35,0 |
| HTTPS ngoài gốc | 1.570 | 5.468 | 74,20% | 0,54% | 405,0 | 29,4 |

![Recall và FPR W50 trong bốn nhóm HTTPS không có query, ghi kèm mẫu số từng lớp](kaggle-085/diagnostics.png)

- **Bỏ sót tập trung ở HTTPS ngoài gốc, có miền con, không query** (ô 13). Trong 717 phishing và 4.010 hợp lệ, W50 phát hiện 465, bỏ sót 252, báo nhầm 15,4. Ô này chiếm 62,22% số bỏ sót HTTPS ngoài gốc. Recall 64,85% và FPR 0,38%. Khoảng 95% cho Recall của toàn nhóm HTTPS ngoài gốc là 62,70–81,16%.
- **Báo nhầm tập trung ở HTTPS gốc, không miền con, không query** (ô 08). Trong 309 trang hợp lệ, W50 báo nhầm 22,4 trang, chiếm 64% số FP HTTPS gốc. FPR 7,25% so với 1,91% nếu có miền con (ô 09). Khoảng 95% cho FPR của toàn nhóm HTTPS gốc là 2,66–4,64%.
- **Lỗi lặp lại qua cách chia nhóm.** Trong 1.570 phishing HTTPS ngoài gốc có 266 trang W50 sai cả 5 seed. Trong đó 193 trang cả B1 lẫn B3 đều sai cả 5 lần, 179 trang còn có điểm W50 thấp hơn ngưỡng trên 0,10 cả 5 lần. Riêng ô 13 có 187 và 127 trang thỏa điều kiện đầu và cuối. Có 43 báo nhầm lặp 5/5 trên toàn bộ phần đủ HTML, trong đó 13 HTTPS gốc. Điều chỉnh nhẹ quanh ngưỡng khó cứu được nhóm sai sâu.
- **Năm fold vượt trần ở 084.** Số trang HTTP hợp lệ trung bình ở learn/cal/tune/held là 48,80 / 8,60 / 4,60 / 20,00 so với 50,65 / 7,00 / 8,85 / 15,50 của 20 fold còn lại. Với HTTPS gốc hợp lệ là 585,20 / 90,20 / 95,40 / 196,20 so với 580,05 / 94,60 / 99,65 / 192,70. Lớp âm HTTP thưa trên tune trong khi held gặp nhiều hơn. Chênh số lượng HTTPS gốc nhỏ. Phân tích sau khi biết fold sai chỉ gợi ý rủi ro.
- **Thời gian và ngôn ngữ.** Trước và từ 01/06/2025, Recall toàn phần đủ HTML lần lượt 90,23% và 77,89%, FPR 1,48% và 1,28%. Riêng HTTPS ngoài gốc giảm từ 80,96% xuống 66,09% Recall. Nhóm tiếng Anh đạt 83,28% / 1,31%, ngôn ngữ khác đã biết 89,05% / 1,87%, thiếu ngôn ngữ 97,51% / 7,37% với chỉ 19 âm. Các lát giao nhau và dùng dự báo cùng pilot. Chưa thể quy nguyên nhân riêng cho thời gian hoặc ngôn ngữ.

[Độ phủ và nhóm](kaggle-085/coverage.csv) · [Vai trò theo fold](kaggle-085/support.csv) · [Lỗi 5 seed](kaggle-085/persistent.csv).

## Mô hình có học tắt theo cấu trúc URL?

Chỉ thay đầu vào số khi suy luận trên cùng hàng held. Cờ HTTPS được đảo 0 ↔ 1, số miền con được đặt về 0 nếu có và 1 nếu thiếu. Khi thử thay một khối, lấy ngẫu nhiên một trang thuộc nhóm khác trong cùng fold, có hoàn lại, không dùng nhãn, lặp 5 lần. Với 12 cột cấu trúc URL giữ cùng giao thức, trạng thái query và miền con. Với 34 cột HTML giữ cùng cả bốn điều kiện. Tỷ lệ có đối tác lần lượt 99,98% và 99,90%. Giữ nguyên hàng thiếu đối tác. Không đổi chuỗi URL thực, không truy cập website.

| Can thiệp trên 10.787 hàng | W50 đổi quyết định | Thêm TP | Mất TP | FP mới | Sửa FP | Δ Recall (điểm %) | Δ FPR (điểm %) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Đảo HTTPS ở cả B1 và B3 | 18,61% | 454,0 | 215,8 | 1.315,2 | 22,8 | +5,58 | +19,83 |
| Chỉ đảo ở B1 | 7,22% | 277,6 | 111,8 | 370,4 | 19,0 | +3,88 | +5,39 |
| Chỉ đảo ở B3 | 4,51% | 221,0 | 51,2 | 198,2 | 16,0 | +3,98 | +2,80 |
| Đảo trạng thái miền con | 5,12% | 173,2 | 210,2 | 135,0 | 33,4 | −0,87 | +1,56 |
| Thay 12 cột cấu trúc | 6,46% | 71,68 | 497,64 | 91,16 | 35,84 | −9,98 | +0,85 |
| Thay 34 cột HTML | 9,44% | 84,88 | 728,68 | 171,44 | 33,24 | −15,08 | +2,12 |

Đảo HTTPS làm thay đổi 22,84% quyết định của B1 khi xét riêng và 12,96% của B3 khi xét riêng. Ngay cả B3 cũng dùng thông tin giao thức. Tại ô 13, khi đảo cờ ở cả hai, W50 thêm 166 TP và 412 FP, không mất TP hay sửa FP. Nếu chỉ đặt số miền con về 0 thì thêm 105,4 TP và 89,4 FP. Có bằng chứng mô hình nhạy với tín hiệu bề mặt. Một số tổ hợp số sau can thiệp có thể mâu thuẫn với URL gốc. Không dùng kết quả này để dự đoán hiệu quả khi huấn luyện lại bỏ biến, đổi giao thức thật hay sửa quy tắc suy luận.

[Theo fold và phép thử](kaggle-085/probe.csv) · [Tổng hợp cả ba tuyến](kaggle-085/influence.csv).

## Thiếu feature hay điểm chưa qua ngưỡng?

1. **Vẫn có tín hiệu bên trong từng kiểu URL.** Chỉ so cặp phishing và hợp lệ trong cùng ô, lấy trung bình AUC theo số cặp rồi theo seed. B1 đạt 0,96039, B3 0,94334, W50 0,97286. Phép đo phủ 10.420 hàng, tương ứng 4.751.014/27.827.590 cặp khả dĩ (17,07%). W50 đạt 0,96681 ngay trong ô 13 nhưng Recall chỉ 64,85%. Xếp phishing cao hơn đa số trang hợp lệ vẫn có thể cho điểm dưới ngưỡng chặn. Chưa chứng minh có một ngưỡng khác đạt cả hai mục tiêu.
2. **HTML có ích nhưng tác dụng khác nhau giữa các nhóm.** Trên cùng 10.787 hàng, chuyển từ B1 sang W50 thêm 289,6 TP, mất 138,2 TP, thêm 39 FP và sửa 44 FP. Tại ô 13, B1 đạt 68,23% / 0,61%, B3 53,36% / 0,20%. W50 thêm 34 TP nhưng mất 58,2 TP so với B1, đồng thời giảm ròng 9,2 FP. Khi thay khối HTML của ô này bằng giá trị trang khác, Recall giảm 23,58 điểm phần trăm. Việc kết hợp điểm và dùng ngưỡng riêng từng tuyến cũng góp phần vào chênh lệch.
3. **Không có bằng chứng về giới hạn cứng của toàn bộ biểu diễn.** Chỉ xét 28 cột URL số thì có 29 vector trùng nhau với nhãn đối nghịch, gồm 64 hàng, tối thiểu 29 lỗi nếu chỉ dựa vào 28 cột này. Với B1 kèm n-gram sau lọc, B3 đủ 62 cột hoặc tổ hợp hai bên, không thấy vector trùng mang nhãn trái nhau. Vector khác nhau không bảo đảm mô hình học được đặc điểm phân biệt có thể áp dụng cho nguồn mới. Còn phải kiểm tra nhãn, thời điểm chụp, nội dung động và giá trị tín hiệu bổ sung.

[AUC có điều kiện](kaggle-085/conditional.csv) · [Chi tiết theo seed](kaggle-085/matched.csv) · [So cặp cùng hàng](kaggle-085/paired.csv) · [Trùng biểu diễn](kaggle-085/conflicts.csv).

## Đối chiếu nguồn ngoài

Đọc lại số đếm tổng hợp đã kiểm SHA từ [075B](kaggle-075b.md) và [076](kaggle-076.md). Không nạp lại CompPhish hay dữ liệu xác nhận. Không có kết quả ROOT 083 trên nguồn ngoài trong lượt này. Các hàng dưới là số lịch sử, có thể khác cách chia nhóm và ngưỡng với ROOT. Không dùng để chọn mô hình hoặc chứng nhận hiệu năng.

| Tuyến lịch sử | Nguồn | Phishing / hợp lệ | Recall | FPR |
|---|---|---:|---:|---:|
| B1 022 | PhreshPhish validation đã dùng lựa chọn | 910 / 3.090 | 88,13% | 1,94% |
| B1 022 | PhiUSIIL sau lọc | 59.277 / 119.894 | 81,22% | 1,79% |
| B1 022 | CompPhish đủ HTML | 714 / 3.396 | 71,85% | 22,08% |
| W50 lịch sử | Pilot đủ HTML | 4.270 / 6.517 | 84,96% | 1,47% |
| W50 lịch sử | CompPhish đủ HTML | 714 / 3.396 | 74,64% | 16,08% |
| W50 + 21 biến nội dung 073 | Pilot đủ HTML | 4.270 / 6.517 | 85,52% | 1,37% |
| W50 + 21 biến nội dung 073 | CompPhish đủ HTML | 714 / 3.396 | 74,59% | 17,34% |

**PhiUSIIL.** Với cùng B1 022, chia bốn nhóm theo giao thức và trang gốc. Nếu chỉ đổi tỷ trọng phishing của từng nhóm sang PhiUSIIL nhưng giữ tỷ lệ phát hiện trên PhreshPhish, Recall dự kiến tăng 7,01 điểm phần trăm. Tỷ lệ phát hiện thực tế trong nhóm lại làm giảm 13,92 điểm, tổng thay đổi −6,91 điểm. Chia 16 ô và chỉ xét các ô có ít nhất 20 mẫu cùng lớp mỗi nguồn, 9 ô phủ 94,18% và 94,31% phishing. Kết quả trên phần chung là +7,11 − 14,60 = −7,49 điểm. Ví dụ, HTTPS gốc có miền con và không query đạt 188/214 trên validation và 1.156/2.047 trên PhiUSIIL. Ô 13 đạt 49/72 và 2.163/3.897.

Toàn bộ 119.894 trang hợp lệ PhiUSIIL trong bảng thuộc HTTPS gốc, gồm 119.875 ở ô 09. Chỉ một ô đủ ít nhất 20 âm mỗi nguồn, phủ 11,52% âm validation và 99,98% âm PhiUSIIL. Không suy rộng FPR từ phần giao hẹp này, nhất là cho HTTPS ngoài gốc.

**CompPhish v5.** Trang hợp lệ lấy từ DataForSEO Top-1000. Nguồn có thể thử giao thức từ miền. Lọc trùng và điều kiện nhận mẫu của 075B chỉ giữ 9,91% phishing và 41,73% hợp lệ ban đầu. Tỷ lệ dương của phần đủ HTML là 17,37%, pilot là 39,58%. Khác tỷ lệ lớp có thể làm đổi Precision nhưng tự nó chưa giải thích được thay đổi Recall và FPR. Từ 546,2 FP trung bình trên CompPhish, ngay cả khi cả 114 trang HTTP hợp lệ đều bị báo nhầm, vẫn còn ít nhất 432,2 FP trên 3.282 trang HTTPS hợp lệ, tức 13,17%. Mức cao nhất của hai nhóm HTTPS trong pilot lịch sử chỉ 4,12%. Khác tỷ trọng HTTP/HTTPS không đủ giải thích.

Pilot lịch sử lấy trung bình 5 seed ngoài fold. CompPhish lấy trung bình 25 mô hình trên cùng 4.110 trang. Ngưỡng 047 có vấn đề giao tune đã ghi tại [082](kaggle-082.md). Thêm biến nội dung 073 cải thiện pilot nhưng trên CompPhish giảm 0,32 TP và tăng 42,56 FP trung bình. Bổ sung nhiều biến cùng lúc chưa chứng minh được khả năng chuyển nguồn.

[Số đếm và chỉ số](kaggle-085/source_results.csv) · [Tách tỷ trọng và tỷ lệ trong nhóm](kaggle-085/source_support.csv) · [Từng ô nguồn](kaggle-085/source_cells.csv).

## Quyết định và bằng chứng

Giữ ROOT 083, B1 022, B3 016, chuẩn hóa 020, hồ sơ 047 và 051. Không hạ ngưỡng, không chuyển sang Phase 6. G2 còn mở, không mở 081B. Test cuối và xác nhận vẫn đóng. Không dùng ID hay nhãn lỗi held để học. [Bàn giao](../docs/next_turn/2026-12-27-085-root-bias.md) · [Bài học](../docs/rut_kinh_nghiem/2026-12-27-085-root-bias.md).

- Đã rà 85 cặp nhật ký từ 001–084 gồm 075B, hai chỉ mục và sổ rủi ro. Chốt spec tại `711a62e`, mã Kaggle `7771b7021033cfe61f2b709ea8f77b70a62fb0f4`. CPU riêng tư, không Internet, 77,86 giây trong hàm chính, 0 lần fit, không có epoch. Dùng lại trọng số, hiệu chuẩn và ngưỡng theo fold của 083. Seed 47, 147, 247, 347, 447, mỗi seed 5 fold.
- Khớp 8.321 nhóm, 100 vai trò learn/cal/tune/held, 75 ngưỡng đã khóa. Trên 54.445 lượt dự báo W50, quyết định held khớp hoàn toàn. Sai lệch điểm lớn nhất trên các tuyến 3,33 × 10⁻¹⁶. Không tính năm lần dự báo cùng trang thành năm trang độc lập.
- Kaggle tạo log, cấu hình và bảng thống kê. Máy cục bộ đối chiếu 083, gộp số liệu, vẽ hình và so số tổng hợp cũ. Chỉ lưu số tổng hợp, không xuất URL, HTML, mã hàng hay trọng số. Mã tải lại từ Kaggle khớp SHA sau chuẩn hóa xuống dòng LF.
- Kiểm tra lại bằng `uv run --locked --group ml python -m phisingml.training.report_085 --check`. Kiểm tra lịch sử 082, phát lại 083 và 084 đều đạt. Bộ kiểm thử `uv run --locked --group ml pytest -q` đạt 344 kiểm thử.

[Cấu hình](kaggle-085/config085.json) · [Log Kaggle](kaggle-085/kaggle-log.json) · [SHA của mã và 20 tệp](kaggle-085/sha256.json) · [Vai trò](kaggle-085/splits.csv) · [Phát lại](kaggle-085/replay.csv) · [Mã Kaggle](../phisingml/training/bias_085.py) · [Đối chiếu](../phisingml/training/report_085.py).
