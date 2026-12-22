# 064 · Vì sao cả B1 và B3 bỏ sót 327 trang phishing?

**Điểm yếu chung là tín hiệu URL của nhóm lỗi giống trang hợp pháp, còn phần HTML trong B3 thường không bù đủ.** 255/327 trang dùng HTTPS ngoài gốc. 284 trang có đích hữu dụng và chỉ 18 trang giao nhóm 723 của lượt 063. Giả thuyết thiếu liên kết không giải thích được phần lớn lỗi. 272/327 trang nằm xa cả hai ngưỡng ở cả năm lần chia.

[Kaggle 154155154 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-miss-audit-064/versions/1) COMPLETE · [Log](kaggle-064/kaggle-log.json) · [Cấu hình](kaggle-064/hyperparameters.json) · [Lịch sử](kaggle-064/history.csv) · [SHA-256](kaggle-064/sha256.json) · [Đăng ký](../docs/specs/training/003-b1-b3-lock/plan.md)

## Lỗi nào lặp lại?

Lần lượt 523, 483, 526, 499 và 496 hàng phishing có HTML bị B1 và B3 riêng bỏ sót cùng lúc. Giao năm lần là 327 hàng thuộc 206 nhóm. Nhóm lớn nhất có 29 hàng, mười nhóm lớn nhất có 103 hàng. Các hàng không độc lập. [Phân bố](kaggle-064/cohort_profile.csv) · [32 tổ hợp](kaggle-064/patterns.csv).

| Nhóm | Hàng | Không thẻ a | Có a thiếu đích | Có đích | Chuyển hướng | Form nhạy cảm | Xung đột thương hiệu | Xa cả hai |
|---|---|---|---|---|---|---|---|---|
| Tổng | 327 | 27 | 16 | 284 | 47 | 97 | 47 | 272 |
| HTTP ngoài gốc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| HTTP gốc | 1 | 0 | 0 | 1 | 1 | 1 | 1 | 0 |
| HTTPS ngoài gốc | 255 | 23 | 13 | 219 | 33 | 85 | 40 | 211 |
| HTTPS gốc | 71 | 4 | 3 | 64 | 13 | 11 | 6 | 61 |

Có 18 hàng thuộc 723 trang thiếu đích ít dấu hiệu HTML thiếu của 063. Có 227 hàng vừa có đích vừa qua bộ lọc chất lượng đó. Ghi nhận 7 cờ meta refresh và 41 cờ chuyển hướng nội tuyến, có thể trùng. 2 hàng có form nhạy cảm khai báo đích ngoài miền.

Năm dấu hiệu gồm chuyển hướng, form nhạy cảm, xung đột thương hiệu theo từ điển, từ khóa nhạy cảm URL (20 hàng) và từ ngữ khẩn cấp (88 hàng). Có 108 hàng không bật dấu hiệu nào. Có 183 hàng bật ít nhất một dấu hiệu nhưng cả hai mô hình vẫn cách ngưỡng hơn 0,05 ở mọi seed. Không suy ra nhãn sai hay số mẫu cần mô hình ngôn ngữ.

## Khoảng cách đến ngưỡng

Ngưỡng trừ điểm đã hiệu chuẩn trên held. Có 35 hàng cách ngưỡng B1 tối đa 0,05 ít nhất một lần và 28 hàng như vậy ở B3. Hai tập có thể giao. Với 272 hàng xa cả hai, giảm mỗi ngưỡng riêng 0,05 vẫn chưa đủ ở bất kỳ seed nào. Không thay ngưỡng. [Phân vị](kaggle-064/distances.csv).

| Tuyến | Khoảng cách từng hàng | P10 | Trung vị | P90 |
|---|---|---|---|---|
| B1 | Gần nhất | 0,048 | 0,333 | 0,674 |
| B1 | Trung bình | 0,243 | 0,517 | 0,777 |
| B3 | Gần nhất | 0,060 | 0,381 | 0,645 |
| B3 | Trung bình | 0,254 | 0,536 | 0,722 |

## Ghép ba nhóm theo cấu trúc

Đối chứng dương phải được cả hai mô hình bắt đúng 5/5. Đối chứng âm gồm trang hợp pháp đủ HTML bất kể dự đoán. Loại toàn bộ nhóm website chứa lỗi khỏi đối chứng. Chỉ giữ tầng có cả ba phía theo giao thức, path gốc hay ngoài gốc, khoảng byte và số thẻ như 063. Chuẩn hóa hai đối chứng theo phân bố tầng của các hàng lỗi được ghép. Cột cuối kiểm độ nhạy khi mỗi nhóm có tổng trọng số một trước khi giới hạn vùng chung. [Đối chiếu đầy đủ](kaggle-064/contrasts.csv).

| Nhóm | Trước ghép | Sau ghép | Nhóm website sau ghép | Số tầng |
|---|---|---|---|---|
| Bỏ sót | 327 | 327 | 206 | 22 |
| Bắt đúng | 2386 | 1461 | 1040 | 22 |
| Hợp pháp | 6515 | 6384 | 6062 | 22 |

| Chỉ số | Bỏ sót | Bắt đúng | Hợp pháp | Bỏ sót cân bằng nhóm |
|---|---|---|---|---|
| Có đích | 86,85% | 71,61% | 93,97% | 80,58% |
| Giao 063 | 5,50% | 20,00% | 1,05% | 7,77% |
| Có query | 0,00% | 35,57% | 0,00% | 0,00% |
| Chuyển hướng | 14,37% | 25,59% | 17,73% | 18,85% |
| Form nhạy cảm | 29,66% | 28,58% | 15,73% | 31,07% |
| Form nhạy cảm khác miền | 0,61% | 0,39% | 0,28% | 0,97% |
| Xung đột thương hiệu | 14,37% | 25,33% | 22,03% | 17,15% |
| Từ khóa URL | 6,12% | 9,46% | 4,34% | 8,18% |
| Khẩn cấp | 26,91% | 16,18% | 13,42% | 16,55% |
| Không bật cờ nào trong năm | 33,03% | 32,31% | 44,73% | 35,24% |
| Biên SVM | -0,394 | 1,520 | -1,065 | -0,342 |
| Điểm ExtraTrees | 0,329 | 0,824 | 0,262 | 0,377 |
| SHAP URL | -0,935 | 2,851 | -1,235 | -0,705 |
| SHAP HTML | 0,054 | 1,244 | -1,210 | 0,025 |
| SHAP nhất quán | -0,005 | 0,067 | -0,069 | -0,032 |

### Những cột làm điểm B3 khác biệt nhiều nhất

SHAP trung bình trên điểm thô trước Platt, số âm đẩy điểm về phía hợp pháp. Chọn tám cột có trị tuyệt đối chênh lệch lớn nhất giữa phishing bỏ sót và bắt đúng sau ghép. Tổng đóng góp và hằng số khớp điểm thô mỗi lần fit với sai số dưới 10⁻⁶.

| Cột | Bỏ sót | Bắt đúng | Hợp pháp | Chênh với bắt đúng |
|---|---|---|---|---|
| query_length | -0,101 | 0,908 | -0,100 | -1,009 |
| external_link_ratio | 0,085 | 0,697 | -0,406 | -0,611 |
| is_suspicious_tld | -0,086 | 0,444 | -0,083 | -0,530 |
| uppercase_ratio_url | -0,021 | 0,460 | -0,058 | -0,481 |
| path_length | -0,195 | 0,124 | -0,231 | -0,319 |
| subdomain_count | -0,023 | 0,296 | -0,126 | -0,318 |
| path_depth | -0,145 | 0,130 | -0,158 | -0,274 |
| digit_ratio_url | -0,012 | 0,147 | -0,048 | -0,159 |

Trong 22 tầng ghép, phần URL của B3 có đóng góp SHAP trung bình −0,935 ở mẫu bỏ sót, gần −1,235 của trang hợp pháp và thấp hơn +2,851 của phishing bắt đúng. Phần HTML của mẫu bỏ sót gần trung tính (+0,054). Khi cân bằng nhóm website, hai số của mẫu bỏ sót lần lượt là −0,705 và +0,025. SVM và ExtraTrees của B1 cũng cho điểm thấp hơn rõ rệt so với phishing bắt đúng. Hai tuyến cùng dùng tín hiệu URL nên lỗi có thể trùng nhau.

Không URL nào trong 327 hàng có chuỗi truy vấn khác rỗng. Trước ghép, 279/2.386 phishing bắt đúng và chỉ 1/6.515 trang hợp pháp đối chứng có query. Tỷ lệ có trọng số sau ghép ở phishing bắt đúng là 35,57%. Chênh lệch SHAP query_length lớn nhất nhưng đối chứng chưa khớp theo query. Không kết luận thiếu query gây lỗi, cũng không biến nó thành quy tắc cảnh báo.

Form nhạy cảm xuất hiện gần ngang nhau ở hai nhóm phishing sau ghép. Cờ khẩn cấp ở nhóm lỗi giảm từ 26,91% xuống 16,55% khi cân bằng nhóm, so với 14,01% ở nhóm bắt đúng cân bằng nhóm. Nên kiểm sự lặp lại của giao diện trước khi quy lợi ích cho văn bản. 89 hàng xa ngưỡng và không bật cả năm cờ, 183 hàng xa ngưỡng dù bật ít nhất một cờ. Không suy ra 89 hàng hoàn toàn thiếu tín hiệu trong 62 cột.

Trong CSV, near_b1 và near_b3 kiểm điều kiện ngưỡng trừ điểm ≤0,05, có cả điểm đã vượt ngưỡng ở đối chứng. Chỉ diễn giải là sát ngưỡng cho nhóm bỏ sót, nơi mọi chênh lệch đều dương.

## Kiểm tra các tuyến kết hợp trên 327 hàng

Số hàng được phát hiện theo tần suất qua năm lần chia, các cột lồng nhau. W25 và W50 dùng 25% và 50% điểm B1. Ngưỡng của các tuyến độc lập với nhau.

| Cấu hình | Tuyến | Ít nhất 1 | Ít nhất 3 | Cả 5 | Recall toàn pilot train | FPR toàn pilot train |
|---|---|---|---|---|---|---|
| Gốc | W25 | 21 | 0 | 0 | 84,22% | 1,63% |
| Gốc | W50 | 28 | 2 | 0 | 83,83% | 1,62% |
| Số đếm | W25 | 35 | 7 | 1 | 84,72% | 1,53% |
| Số đếm | W50 | 36 | 6 | 0 | 84,11% | 1,53% |
| Khoảng + tỷ lệ tách thiếu | W25 | 34 | 8 | 0 | 84,78% | 1,54% |
| Khoảng + tỷ lệ tách thiếu | W50 | 45 | 6 | 0 | 84,34% | 1,57% |

[Theo seed](kaggle-064/metrics.csv) · [Theo fold](kaggle-064/folds.csv) · [Số nhóm phát hiện lại](kaggle-064/repeated.csv). Kết quả phát lại 063. B1 riêng 74,68% / 1,47%, B3 riêng 81,80% / 1,62%. Không chấm B1 Việt Nam.

## Tái lập và giới hạn

Phase 5, SC-064, đăng ký 6dde2fb, mã 74604c7. Kaggle CPU offline 162.3 giây trong script. 25 lần fit B1 dùng chung và 75 lần fit CatBoost 180 vòng. Platt trên cal riêng. PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`, DOM 059 `9aaabb84ab04dfdeca80a0109b7a46bc5ccbebcc404ff9011704809f5fcc7171`. [Hash từng phần](kaggle-064/splits.csv). Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_064 <thư-mục-mới>`.

Đây là nhóm được chọn theo lỗi của mô hình. Đối chứng dương cũng được chọn theo dự đoán. Chênh lệch SHAP diễn giải cách B3 cho điểm, không chứng minh quan hệ nhân quả hay đo hiệu năng ngoài nguồn. Không dùng lỗi để chọn mẫu học. Giữ B1 022, B3 016 và ngưỡng số 047, B3 riêng dùng ngưỡng 051. Pilot validation, confirmation và test đóng. Chưa xét G2.
