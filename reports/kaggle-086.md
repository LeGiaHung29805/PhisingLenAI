# 086 · Vì sao ROOT bỏ sót 179 trang phishing HTTPS?

[Job Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-root-misses-086/versions/1) · 155370019 COMPLETE · 27/12/2026 · Phase 5 · experiment/ml-root-misses-086 → develop · [Spec](../docs/specs/training/003-b1-b3-lock/spec.md#sc-086--nhãn-html-và-tín-hiệu-còn-thiếu-trong-179-ca-sai) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-086--kiểm-toán-179-ca-bỏ-sót-lặp) · [Tasks](../docs/specs/training/003-b1-b3-lock/tasks.md#sc-086--kiểm-toán-179-ca-bỏ-sót).

**Mô hình đã thấy ô mật khẩu ở 104/179 trang nhưng vẫn bỏ sót.** Các trang này có thể bị đánh giá thấp trong bối cảnh HTML giống trang hợp lệ. Trung vị số thẻ của 179 trang là 747, gần với 766 của trang hợp lệ và cao hơn nhiều so với 64 của phishing luôn được phát hiện. Bằng chứng hiện tại ủng hộ việc kiểm tra cách mô hình kết hợp dấu hiệu yêu cầu thông tin với cấu trúc trang. Chưa xác định được nguyên nhân nhân quả hay mức tăng Recall khi sửa.

- Toàn bộ 10.889 nhãn pilot khớp nguồn PhreshPhish. Trong 179 trang có một trang chung cụm văn bản chuẩn hóa với lớp đối diện. Chưa đủ chứng cứ độc lập để xác nhận hoặc bác bỏ từng nhãn.
- 106 trang có ô mật khẩu, OTP hoặc thẻ. 21 trang khác chỉ có dấu hiệu hỏi định danh. Trong 127 trang đó, 79 không có đích gửi HTTP(S) khai báo rõ ở biểu mẫu liên quan. Cần dữ liệu hành vi cùng thời điểm để biết đích gửi thật.
- Chỉ 8 trang có dấu hiệu lỗi, bị chặn hoặc rất ít chữ. Các dấu hiệu này không giải thích phần lớn 179 trang.
- Tất cả chỉ số mô hình khớp [085](kaggle-085.md). Lượt này có 0 lần fit. Không đổi ROOT 083, ngưỡng, baseline 022 hoặc B3. Test cuối vẫn đóng.

## Cách tái hiện đúng 179 trang

Chỉ dùng PhreshPhish pilot **train**, dự báo ngoài fold của [ROOT 083](kaggle-083.md). Trong 10.787 trang đủ HTML, chọn phishing HTTPS có đường dẫn ngoài gốc. Kiểm từng điều kiện ở cả 5 seed trên cùng trang và đúng ngưỡng của fold tương ứng.

| Điều kiện tích lũy | Trang | Nhóm website cuối |
|---|---:|---:|
| Phishing HTTPS ngoài gốc | 1.570 | 603 |
| W50 bỏ sót cả 5 lần | 266 | 127 |
| Cả B1 và B3 cũng bỏ sót cả 5 lần | 193 | 86 |
| Điểm W50 thấp hơn ngưỡng trên 0,10 cả 5 lần | **179** | **80** |

Cả 179 đều không có query. Có 52 trang không có miền con và 127 có miền con, tính cả www. Nhóm lớn nhất có 30 trang, năm nhóm lớn nhất có 69 trang (38,55%). Có 59 nhóm chỉ góp 1 trang. Sau khi lấy trung bình 5 seed theo từng trang, trung vị điểm B1 là 0,0856, B3 là 0,1627 và W50 là 0,1565. Trung vị khoảng thiếu so với ngưỡng W50 là 0,4482. Một điều chỉnh nhỏ quanh ngưỡng khó xử lý các ca này.

[Quá trình lọc](kaggle-086/flow.csv) · [Độ tập trung](kaggle-086/groups.csv) · [Lỗi lặp](kaggle-086/persistent.csv) · [Phân vị](kaggle-086/distributions.csv).

## Kiểm tra nhãn và bản chụp

Đối chiếu sáu tệp train ở revision đã khóa. Trước khi lấy nhãn, kiểm shard, số dòng, ID bản chụp, hash URL chuẩn hóa, hash HTML, ngày, ngôn ngữ và số byte với hàng đủ HTML. Trên Kaggle, nhãn gốc trùng 10.889/10.889 nhãn dùng ở 083. Kiểm tra này phát hiện lỗi ghép dữ liệu. Tính đúng đắn ngoài đời của nhãn vẫn cần bằng chứng độc lập.

| Khóa kiểm tra trong pilot | Trang đích có khóa lặp | Trang đích chung khóa với nhãn khác |
|---|---:|---:|
| ID bản chụp | 0 | 0 |
| URL chuẩn hóa | 0 | 0 |
| Nội dung HTML giống hệt | 0 | 0 |
| Cụm văn bản hiển thị sau khi chuẩn hóa số và khoảng trắng | 9 | 1 |
| Khung DOM | 21 | 0 |
| Nhóm cuối sau khi nối các thành phần liên quan | 129 | 12 |

Một website hoặc cụm nội dung có thể chứa cả trang hợp lệ lẫn trang phishing. Không cộng dồn các hàng trong bảng. Ưu tiên đối chiếu độc lập ca có cụm văn bản hai nhãn khi có thêm bằng chứng đúng thời điểm. Chưa sửa hay loại mẫu nào.

**Đối chiếu trường target của nguồn.** 141/179 có tên mục tiêu dùng được theo quy tắc đã đăng ký. Trong 141 trang này, 90 có tên mục tiêu xuất hiện nguyên cụm trong tiêu đề, H1, nội dung hoặc alt ảnh (63,83%). Có 87 trang thấy cụm trên trang nhưng không thấy trong hostname. 51 trang không khớp và 38 trang còn lại trong 179 thiếu tên dùng được. Bên phishing được phát hiện ổn định, tỷ lệ tương ứng có tên trên trang là 234/392 (59,69%). Không suy nhãn sai khi thiếu khớp. Viết tắt, tên khác, hình ảnh và nội dung động đều có thể làm mất dấu. Target là chú thích của nguồn, chỉ dùng rà nhãn. Không dùng làm feature, chọn mẫu hay tính điểm.

[Kiểm tra xung đột](kaggle-086/consistency.csv) · [Dấu hiệu từ thông tin nguồn](kaggle-086/evidence.csv).

## HTML cho thấy điều gì?

Chia trang theo thứ tự từ trên xuống, mỗi trang thuộc đúng một hàng. Cờ lỗi dựa trên từ khóa giới hạn trong tiêu đề hoặc nội dung ngắn. Có 3 trang khớp dấu hiệu lỗi và 0 khớp dấu hiệu chặn. Có 6 trang dưới 50 ký tự văn bản trong thân trang, một trang đồng thời có cờ lỗi.

| Nhóm ưu tiên | Trang | Nhận xét |
|---|---:|---|
| Dấu hiệu lỗi hoặc bị chặn | 3 | Không có xác nhận mã phản hồi HTTP |
| Ít chữ sau khi loại nhóm trên | 5 | Cả 5 có script, 2 có iframe |
| Mật khẩu, OTP hoặc thẻ | 106 | 69 trang không tìm thấy đích HTTP(S) khai báo rõ cho các trường được kiểm tra |
| Email hoặc tên đăng nhập, chưa thấy trường nhạy cảm | 21 | 10 trang không thấy đích khai báo rõ |
| Còn lại | 44 | 22 có iframe, 12 có dấu chuyển hướng, 12 có tên mục tiêu trên trang. Các dấu hiệu có thể giao nhau |

Tổng cộng **79/127 (62,20%)** trang có trường cần kiểm tra nhưng thiếu đích gửi rõ ràng. Có 62 trang với ít nhất một trường định danh hoặc nhạy cảm không ghép được vào biểu mẫu. Có 26 trang với form liên quan thiếu action hoặc action rỗng. Các cờ có thể giao nhau, kể cả khi một form khác có đích. Chỉ 1/179 trang khai báo đích khác miền cho trường cần kiểm tra. Không thể kết luận 79 trang đã gửi dữ liệu qua JavaScript. Form có thể gửi về chính trang, được xử lý tại chỗ hoặc thay đổi sau khi hiển thị. Không có bản ghi mạng hay DOM sau khi chạy trang trong nguồn đã kiểm tra.

![Tỷ lệ quan sát thô trong 179 trang sai, 562 phishing được phát hiện và 5.461 trang hợp lệ](kaggle-086/diagnostics.png)

[Phân nhóm loại trừ nhau](kaggle-086/categories.csv) · [Tần suất và trọng số theo nhóm](kaggle-086/frequency.csv).

## So với trang hợp lệ và phishing được phát hiện

Cùng phạm vi HTTPS ngoài gốc đủ HTML. Loại khỏi từng đối chứng mọi nhóm website có mặt trong 179 ca. Còn 562/1.039 phishing W50 phát hiện đủ 5 lần và 5.461/5.468 trang hợp lệ. Tỷ lệ loại khỏi nhóm phishing khá lớn nên cần giữ đúng phạm vi so sánh này.

| Trung vị thô | Bỏ sót sâu | Phát hiện ổn định | Hợp lệ |
|---|---:|---:|---:|
| HTML theo byte | 126.318 | 16.892 | 154.003 |
| Số thẻ DOM | 747 | 64 | 766 |
| Tỷ lệ văn bản trên HTML | 3,31% | 2,40% | 4,02% |
| Liên kết dùng được | 5 | 1 | 85 |
| Điểm W50 trung bình theo trang | 0,1565 | 0,9600 | 0,0237 |

Để giảm ảnh hưởng cơ cấu, chia theo cấu trúc URL của 085, trước/từ 01/06/2025 và ngôn ngữ Anh/khác/không biết. Mỗi tầng cần ít nhất 5 nhóm ở từng đối chứng. Đủ 7/9 tầng, phủ **170/179 trang (94,97%) thuộc 72/80 nhóm**, 388 phishing phát hiện ổn định và 5.230 trang hợp lệ. Hai tầng thiếu gồm 1 trang tiếng chưa xác định và 8 trang thuộc nhóm ngôn ngữ khác ở giai đoạn sau. Bảng dưới chuẩn hóa mỗi đối chứng theo tỷ trọng trang đích trong 7 tầng. Đây là tần suất quan sát, không phải chỉ số phân loại.

| Dấu hiệu | Bỏ sót sâu | Phát hiện ổn định | Hợp lệ |
|---|---:|---:|---:|
| Lỗi, chặn hoặc ít chữ | 4,12% | 20,04% | 2,27% |
| Ô mật khẩu có sẵn trong B3 | 57,65% | 22,02% | 17,05% |
| Mật khẩu, OTP hoặc thẻ | 58,24% | 39,78% | 17,22% |
| Trường nhạy cảm chưa gắn được với form | 32,35% | 20,98% | 2,80% |
| Có trường định danh hoặc nhạy cảm, không thấy đích gửi rõ | 44,12% | 29,63% | 14,69% |
| Chỉ thấy yêu cầu định danh | 12,35% | 9,91% | 25,53% |
| Có đích gửi khai báo khác miền cho trường liên quan | 0,59% | 0,39% | 4,56% |
| Cờ xung đột thương hiệu của B3 | 15,88% | 11,00% | 26,25% |

**Nguy cơ học theo nhóm website.** Trên cả 179 trang, 55 có trường nhạy cảm không ghép được vào form. Chúng chỉ thuộc 7 nhóm. Tỷ lệ thô 30,73% giảm còn 8,75% khi mỗi nhóm website có cùng trọng số. Hai đối chứng khi cân đều nhóm lần lượt là 4,75% và 3,05%. Với cờ có yêu cầu nhưng thiếu đích gửi rõ, 79 trang thuộc 24 nhóm. Tỷ lệ 44,13% khi đếm trang còn 27,88% khi cân đều nhóm, so với 17,37% và 15,97%. Phép cân đều nhóm dùng toàn bộ từng tập, tách biệt với chuẩn hóa theo tầng ở bảng trên.

[Độ phủ theo tầng](kaggle-086/strata.csv) · [Đối chiếu sau chuẩn hóa](kaggle-086/comparison.csv).

## Có thiếu feature không?

1. **Dấu hiệu đã có nhưng vẫn bỏ sót.** B3 đã đếm ô mật khẩu trên 104 trang và có cờ form khác miền trên 5 trang. Khi gắn đúng trường cần kiểm tra với form, chỉ còn 1 trang có đích khác miền. Số đếm toàn trang không mô tả được trường nào thuộc biểu mẫu nào. Cờ chỉ có trường định danh còn phổ biến hơn ở trang hợp lệ.
2. **Khoảng trống có thể đo trong HTML tĩnh.** B3 gốc chưa biểu diễn trực tiếp quan hệ giữa trường, form sở hữu và trạng thái đích gửi. [059](kaggle-059.md) đã định nghĩa một phần và [060](kaggle-060.md) đã thử cả khối form. 086 mở rộng sang trường định danh và tách trạng thái đích gửi. Dấu hiệu có tiềm năng cũng tập trung ở một số nhóm. Không dùng riêng một cờ để chặn trang.
3. **Khoảng trống cần dữ liệu mới.** Chưa thấy đích gửi sau khi trang hoạt động, nội dung bên trong iframe hay bằng chứng xác minh độc lập cùng thời điểm. Nếu có bản ghi lịch sử đúng quyền sử dụng, có thể đối chiếu trên tập train tách nhóm. Không suy đích thực từ việc thấy script. Không cần mở test cuối để làm việc này.

Tập đích được chọn chính vì mô hình đã sai nên chưa thể ước lượng tác động của feature mới lên Recall hoặc FPR. [Bàn giao sau 086](../docs/next_turn/2026-12-27-086-root-misses.md) · [Bài học](../docs/rut_kinh_nghiem/2026-12-27-086-root-misses.md).

## Phát lại mô hình và kiểm chứng

Từng hàng pilot có một dự báo ngoài fold mỗi seed. Các số đếm dưới đây lấy trung bình 5 seed. B1 là ROOT quốc tế. B3 là bản dựng theo fold, W50 là trung bình hai điểm đã hiệu chuẩn. Tuyến có dự phòng dùng B1 cho 102 hàng thiếu HTML.

| Tuyến | Hàng | TP | FP | TN | FN | Recall | FPR | Precision | Macro-F1 | AP | ROC-AUC | Brier | ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 ROOT | 10.889 | 3.555,8 | 97,4 | 6.494,6 | 741,2 | 82,75% | 1,48% | 97,34% | 0,9169 | 0,9723 | 0,9770 | 0,0496 | 0,0105 |
| B3 đủ HTML | 10.787 | 3.410,4 | 97,4 | 6.419,6 | 859,6 | 79,87% | 1,49% | 97,23% | 0,9038 | 0,9629 | 0,9699 | 0,0584 | 0,0145 |
| W50 đủ HTML | 10.787 | 3.684,4 | 91,8 | 6.425,2 | 585,6 | 86,29% | 1,41% | 97,57% | 0,9328 | 0,9805 | 0,9848 | 0,0430 | 0,0341 |
| **W50 có dự phòng** | **10.889** | **3.707,2** | **92,4** | **6.499,6** | **589,8** | **86,27%** | **1,40%** | **97,57%** | **0,9329** | **0,9804** | **0,9847** | **0,0430** | **0,0337** |

Kết quả bằng 085. 5/25 fold W50 vẫn có FPR ≥ 2%. B1 Việt Nam chưa có phép đo mới. Chưa đạt mục tiêu Recall 90%. Không dùng pilot đã thăm dò làm xác nhận độc lập, G2 còn mở. Không mở test, xác nhận hay CompPhish.

- Rà 86 cặp nhật ký 001–085 gồm 075B, hai mục lục và sổ rủi ro. Spec `a3859db`, quy tắc trích xuất `44a02ad`, mã job `eed8c0652fc894fbdf5c27582591b6a9222a46d1`. PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`.
- Máy cục bộ đóng gói bảng kiểm train từ sáu shard 000/001/014/028/042/054 đã khớp SHA. Chỉ bảng số và manifest lên [dataset Kaggle riêng tư v1](https://www.kaggle.com/datasets/thomastedison/phisinglenai-snapshots-086/versions/1). Tệp train tải tạm và bản bảng số cục bộ đã xóa sau khi xác minh. Không đưa bản chụp, URL, nhãn hay dự báo từng hàng vào Git.
- Kaggle riêng tư, không Internet, CPU hai luồng, không GPU, không mua tài nguyên. 36,49 giây trong hàm chính, không tính tải và đóng gói. Không có epoch, không fit, không hiệu chuẩn hay chọn ngưỡng mới. Giữ 022, B3 016, ROOT 083, chuẩn 020 và đối chứng lịch sử 047/051. Các pin và tham số dùng lại từ [083](kaggle-083.md).
- Seed 47, 147, 247, 347, 447 × 5 fold. Khớp 8.321 nhóm cuối, 100 vai trò, 75 pin và 54.445 lượt dự báo W50. Không sai quyết định, sai lệch điểm tối đa 3,33 × 10⁻¹⁶. Mã tải lại từ Kaggle khớp sau chuẩn hóa LF. Kiểm tra 082–086 đạt. Bộ kiểm thử cục bộ đạt 354. Kiểm lại từ gốc repo bằng `uv run --locked --group ml python -m phisingml.training.report_086 --check`.

[Tổng hợp](kaggle-086/summary.csv) · [Từng seed](kaggle-086/metrics.csv) · [Vai trò](kaggle-086/splits.csv) · [Phát lại](kaggle-086/replay.csv) · [Cấu hình](kaggle-086/config086.json) · [Manifest bảng kiểm](kaggle-086/snapshot086.json) · [Log Kaggle](kaggle-086/kaggle-log.json) · [SHA](kaggle-086/sha256.json) · [Trích xuất](../phisingml/datasets/snapshot_086.py) · [Đóng gói](../phisingml/datasets/prepare_086.py) · [Mã kiểm toán](../phisingml/training/misses_086.py) · [Đối chiếu](../phisingml/training/report_086.py).
