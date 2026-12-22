# 065 · Trùng HTML, khung DOM và ảnh hưởng của query

**Không có bản HTML trùng nguyên văn trong 10.787 hàng đủ HTML.** Trong 327 lỗi, 29 hàng có ít nhất một hàng lỗi khác cùng khung DOM, chỉ 7 hàng có khung ở nhóm website khác. Mẫu trang lặp có ảnh hưởng đến đánh giá trên toàn pilot, nhưng không bao phủ đa số lỗi chung. Chia lại theo DOM làm W25 giảm Recall và tăng FPR. Chưa thể quy toàn bộ chênh lệch cho template.

[Kaggle 154162808 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-template-audit-065/versions/1) COMPLETE · [Log](kaggle-065/kaggle-log.json) · [Cấu hình](kaggle-065/hyperparameters.json) · [SHA-256](kaggle-065/sha256.json) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md)

## 327 hàng bỏ sót có bao nhiêu bản lặp?

“Hàng lặp” đếm tất cả hàng có ít nhất một bản cùng loại trong 327. “Dư” là số hàng bớt đi nếu giữ một hàng mỗi cụm. Hai cột cuối so với toàn bộ 10.787 hàng có HTML. [Số đếm](kaggle-065/duplicates.csv).

| Dấu vân tay | Cụm trong 327 | Hàng lặp | Dư | Cụm lớn nhất | Có bản ở nhóm khác | Có bản khác nhãn |
|---|---|---|---|---|---|---|
| HTML nguyên văn | 327 | 0 | 0 | 1 | 0 | 0 |
| Văn bản chuẩn hóa | 322 | 10 | 5 | 2 | 0 | 1 |
| Khung DOM mọi cỡ | 309 | 29 | 18 | 5 | 7 | 0 |
| Khung DOM ≥20 thẻ | 309 | 29 | 18 | 5 | 7 | 0 |

### Giao giữa phần học và phần chấm

So cùng dấu vân tay trong learn với held trên mỗi fold gốc. Hai cột cuối là số hàng trung bình mỗi seed, không cộng năm lần thành số trang độc lập. [Từng fold](kaggle-065/overlap.csv).

| Dấu vân tay | Cụm trùng | Cụm xuyên nhóm | Cụm đa nhãn | Held trùng learn | Trong 327 |
|---|---|---|---|---|---|
| HTML nguyên văn | 0 | 0 | 0 | 0.0 | 0.0 |
| Văn bản chuẩn hóa | 228 | 0 | 2 | 0.0 | 0.0 |
| Khung DOM mọi cỡ | 381 | 210 | 3 | 933.2 | 5.8 |
| Khung DOM ≥20 thẻ | 363 | 194 | 2 | 881.6 | 5.8 |

HTML so theo SHA-256 nội dung UTF-8. Văn bản chuẩn hóa dùng quy tắc sẵn có của dự án, bỏ script, style, noscript và template, chuẩn hóa chữ thường, khoảng trắng và số. Văn bản dưới 100 ký tự hoặc dưới 10 từ phân biệt dùng hash HTML. Khung DOM so chính xác chuỗi thẻ theo thứ tự và vị trí cha, bỏ thuộc tính và chữ. Trong phân tích chính, cây dưới 20 thẻ đứng riêng. Khung trùng có thể do thư viện dùng chung. Khung khác nhau vẫn có thể hiển thị giống nhau.

## Ghép lại khi mọi URL đều không có query

Giữ nguyên nhóm bỏ sót và đối chứng 064, loại query không rỗng trước khi ghép ba phía. Cùng tầng giao thức, path gốc, khoảng byte và số thẻ. “Bỏ 10” loại 103 hàng của mười nhóm lỗi lớn nhất trước khi ghép. Đối chứng vốn không chứa nhóm lỗi. Cân bằng theo cụm dùng trọng số nghịch đảo số hàng trong cụm mỗi phía trước khi chuẩn hóa theo cơ cấu tầng của lỗi. [Bảng đầy đủ](kaggle-065/query.csv).


Ba số trong cột số hàng lần lượt là bỏ sót, phishing bắt đúng và hợp pháp sau ghép. Δ SHAP là bỏ sót trừ bắt đúng trên điểm thô B3. Hai cột cuối là tỷ lệ có từ ngữ khẩn cấp ở hai nhóm phishing.

| Chỉ URL không query | Bỏ 10 | Đơn vị | Số hàng | Δ query_length | Δ URL | Δ HTML | Khẩn cấp lỗi | Khẩn cấp đúng |
|---|---|---|---|---|---|---|---|---|
| Không | Không | Hàng | 327 / 1461 / 6384 | -1,009 | -3,785 | -1,190 | 26,911% | 16,180% |
| Không | Không | Website | 327 / 1461 / 6384 | -1,063 | -3,575 | -1,296 | 16,554% | 14,012% |
| Có | Không | Hàng | 324 / 1237 / 6376 | -0,014 | -3,052 | -1,565 | 27,160% | 14,873% |
| Có | Không | Website | 324 / 1237 / 6376 | -0,013 | -2,744 | -1,605 | 16,799% | 13,748% |
| Có | Không | HTML | 324 / 1237 / 6376 | -0,014 | -3,052 | -1,565 | 27,160% | 14,873% |
| Có | Không | Văn bản | 324 / 1237 / 6376 | -0,013 | -2,996 | -1,442 | 27,586% | 12,407% |
| Có | Không | DOM | 324 / 1237 / 6376 | -0,013 | -2,979 | -1,425 | 25,817% | 12,481% |
| Có | Có | Hàng | 221 / 1237 / 6376 | -0,013 | -2,763 | -1,725 | 15,837% | 15,644% |
| Có | Có | Website | 221 / 1237 / 6376 | -0,013 | -2,714 | -1,648 | 15,415% | 13,722% |
| Có | Có | HTML | 221 / 1237 / 6376 | -0,013 | -2,763 | -1,725 | 15,837% | 15,644% |
| Có | Có | Văn bản | 221 / 1237 / 6376 | -0,013 | -2,731 | -1,645 | 16,204% | 12,822% |
| Có | Có | DOM | 221 / 1237 / 6376 | -0,012 | -2,737 | -1,615 | 16,197% | 12,963% |

Không sửa URL hay fit lại mô hình trong phép ghép query. Cả 327 lỗi đều không có query. Khi loại 279 đối chứng dương và 1 đối chứng âm có query trước khi ghép, còn 2.107 dương và 6.514 âm để tìm đối chứng. 324/327 hàng lỗi có đủ đối chứng, ba hàng mất vùng hỗ trợ. Chỉ diễn giải chênh trong từng phép ghép. Hai phép ghép khác cơ cấu, không phải can thiệp nhân quả.

Ở phép ghép chỉ URL không query, chênh lệch SHAP query_length so với phishing bắt đúng còn −0,014 thay vì −1,009 ở 064. Điểm khối URL trung bình là −0,940 trên lỗi, +2,112 trên phishing bắt đúng và −1,245 trên hợp pháp. Khối HTML lần lượt +0,051, +1,617 và −1,230. Biên LinearSVC tương ứng −0,395, +1,296 và −1,068. Điểm ExtraTrees là 0,326, 0,805 và 0,260. Hai tuyến vẫn cho điểm thấp khi không còn khác biệt về việc có query.

Các cột B3 có chênh lệch âm lớn nhất còn lại gồm external_link_ratio (−0,851), is_suspicious_tld (−0,684) và subdomain_count (−0,463). Cả ba vẫn đứng đầu khi loại mười nhóm lớn nhất. Từ ngữ khẩn cấp ở nhóm lỗi giảm từ 27,16% xuống 15,84% sau khi loại mười nhóm, gần mức 15,64% của phishing bắt đúng. Không xem đây là tín hiệu ổn định xuyên nhóm. SHAP nằm trên thang điểm thô, không phải điểm phần trăm Recall.

## Độ nhạy khi đổi nhóm

| Tuyến | Recall cũ | FPR cũ | Recall mới | FPR mới |
|---|---|---|---|---|
| B1 | 74,685% | 1,465% | 74,359% | 1,629% |
| B3 | 81,799% | 1,623% | 81,321% | 1,780% |
| W25 | 84,222% | 1,632% | 83,831% | 1,796% |
| W50 | 83,831% | 1,620% | 83,328% | 1,793% |

Nối bắc cầu các nhóm gốc dùng chung khung DOM từ 20 thẻ. Kiểm không giao nhóm gốc hoặc mã DOM giữa learn, cal, tune, held. Trung bình mỗi lần chia có 306.8/327 hàng cũ vẫn bị cả B1 và B3 bỏ sót. Đây là nhóm chọn theo đầu ra cũ. Chia lại làm thay đổi cả tập học và hiệu chuẩn, ngưỡng 047 cũ không độc lập với cách chia mới. Không dùng kết quả để nghiệm thu. [Metrics](kaggle-065/grouped_metrics.csv) · [Fold](kaggle-065/grouped_folds.csv) · [Hash split](kaggle-065/grouped_splits.csv) · [Lịch sử](kaggle-065/grouped_history.csv).

Gộp 9.169 nhóm gốc thành 8.590 nhóm. W25 có 10/25 fold held chạm hoặc vượt 2% so với 6/25 ở gốc, seed 147 có 144 FP trên 6.592 âm (2,1845%). Không có cơ sở đổi ngưỡng hay công nhận G2. Giữ kết quả mới như phép kiểm độ nhạy. [Kết quả ban đầu](kaggle-065/folds.csv).

## Tái lập

Phase 5, SC-065, đăng ký ad0c29c, mã fa7ab10. Kaggle CPU offline 235.5 giây trong script, không tính tải và chuẩn bị. PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. [Manifest](kaggle-065/templates065.json) · [Lịch sử gốc](kaggle-065/history.csv) · [Chỉ số gốc](kaggle-065/metrics.csv). Sáu shard train tải tạm từ nguồn đã khóa và kiểm SHA. Trích cục bộ chỉ hàng pilot train, kiểm URL, nội dung, số thẻ và chữ ký. Gói dữ liệu riêng tư chỉ chứa mã cụm không nhãn, số thẻ và manifest. 102 hàng thiếu HTML dùng B1 dự phòng. Không đưa mã cụm vào mô hình.

Dùng `uv run --locked --group ml python -m phisingml.datasets.prepare_065 RAW OUT` trên sáu shard đã khóa và chỉ mục pilot. Đóng gói job bằng `uv run --locked --group ml python -m phisingml.training.stage_065 JOB`. Giữ B1 022, chuẩn 020, B3 016, ngưỡng 047 và ngưỡng B3 riêng 051. Pilot validation, confirmation và test đóng. Không chấm B1 Việt Nam hay G2.
