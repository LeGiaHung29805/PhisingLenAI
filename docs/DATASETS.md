# Nguồn dữ liệu PhisingLenAI

Ngày rà soát 16/12/2026. Số lượng do tác giả công bố, trước khi loại trùng giữa các nguồn. Mỗi hàng ghi số mẫu theo thứ tự hợp lệ / phishing hoặc lớp dương do tác giả định nghĩa.

[Rà soát 017 ngày 21/12/2026](../reports/kaggle-017.md) · Ba nguồn đã chốt chưa có nhóm mới đủ điều kiện xác nhận. RMIT và PhiUSIIL chỉ dùng chẩn đoán B1.

## Ưu tiên Việt Nam

[Rà soát 075](../reports/independent-sources-075.md) cập nhật tình trạng sử dụng. Giữ v4 đã khóa. PhishVN v5 dùng lại dữ liệu v4. Content Study 1.6.0 bị hạn chế, chưa được nhập. CompPhish v5 chỉ là ứng viên quốc tế cách ly. Chưa xác nhận T019.

| Nguồn | Hai lớp | Cách dùng và giới hạn |
|---|---:|---|
| [PhishVN v4](https://doi.org/10.17632/b97hxbxtpd.4) | 16.410 / 2.587 | Lõi 18.997 URL phục vụ đánh giá B1 tại Việt Nam. Có nhóm thời gian, kịch bản mạo danh và tầng tin cậy. 34.119 mẫu bronze thuộc phần mở rộng. Nhãn dương gồm cả lừa đảo khác. [Kiểm toán nhãn](https://github.com/vuthainguyen1602/phishvn/tree/dib-113195) |
| [PhishVN content study](https://zenodo.org/records/23634300) | 1.712 / 207 | Chọn pages.csv.xz để xem chữ hiển thị tiếng Việt, 21 đặc trưng URL và 33 đặc trưng JavaScript. Phù hợp thử đóng góp của văn bản. Kiểm trùng theo capture và miền với PhishVN. |
| [VNPhish](https://huggingface.co/datasets/wikiepeidia/vnphish-dataset) | 655 / 1.442 | Tin nhắn tổng hợp, ba nhóm lừa đảo và một nhóm lành. Tham khảo cách đánh dấu đoạn nghi vấn và lời giải thích tiếng Việt. Giữ riêng khỏi benchmark website. |

## Bộ quốc tế

| Nguồn | Hai lớp | Mục tiêu |
|---|---:|---|
| [PhreshPhish v1.0.1](https://huggingface.co/datasets/phreshphish/phreshphish) | Train 276.729 / 221.526. Test 91.260 / 76.800 | Nguồn chính theo tài liệu 06. URL, HTML, target, lang, lang_score và ngày. Dùng cùng snapshot cho B1/B2/B3 và đối chiếu văn bản B4. Khoảng 145 GB train và 48 GB test theo tác giả. Có thể xem bằng streaming. |
| [PhiLegit-100K](https://data.mendeley.com/datasets/726pyz4j53/1) | 50.000 / 50.000 | Baseline URL cân bằng. Dùng URL và nhãn, loại source_dataset khỏi feature. Bộ này tổng hợp PhiUSIIL và LegitPhish nên hai nguồn gốc có thể trùng dữ liệu. |
| [PhishDataset](https://github.com/ESDAUNG/PhishDataset) | 10.000 / 10.000 | Bản balanced cho thử nghiệm nhỏ. Nguồn hợp lệ dựa trên giả định của tác giả. |
| [PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) | 134.850 / 100.945 | Đối chiếu mô hình đặc trưng dạng bảng. Để kiểm B1, chỉ lấy URL và tự trích đặc trưng URL. |
| [PhishBench External](https://data.mendeley.com/datasets/2ctjcnm9kn/1) | 500 / 500 | Kiểm tra bổ sung với 27 đặc trưng sau khi xác nhận schema tương thích và loại trùng. |
| [Phishpedia](https://sites.google.com/view/phishpedia-site/home) | 30.649 / 29.496 | Ảnh trang, logo và đối chiếu thương hiệu với miền. Hỗ trợ nghiên cứu T02, OCR và giải thích trực quan. |
| [Phishing and Legitimate Websites v2](https://zenodo.org/records/23477065) | 28.359 / 31.641 | 60.000 URL có đặc trưng, 21.311 ảnh chụp. Cần đếm lại hai lớp trên phần có ảnh trước khi thử mô hình đa phương thức. |

## Thiết kế tập thực nghiệm

1. Ghi revision, checksum, nguồn và quyền sử dụng vào manifest. Phân biệt website hướng đến người Việt với trang có văn bản tiếng Việt. Lọc lang rồi kiểm tay trên văn bản. Bộ lọc trực tuyến của PhreshPhish chỉ trả kết quả một phần khi rà soát.
2. Khóa benchmark của tác giả. Trên phần phát triển, gộp miền đăng ký và cụm nội dung gần trùng, chia nhóm thành train, calibration, validation và test nội bộ. Kiểm giao nhóm và hash giữa các nguồn.
3. So sánh train gốc với train cân bằng 1:1 trên cùng các nhóm đánh giá. Chỉ lấy mẫu lại trong train. Dùng calibration để hiệu chuẩn, validation để chọn ngưỡng. Báo cáo Macro-F1, PR-AUC, recall tại ngân sách FPR và số cảnh báo sai trên 1.000 trang hợp lệ.
4. Tạo tập hợp lệ khó gồm trang ngân hàng thật, hướng dẫn phòng tránh OTP, biểu mẫu dịch vụ và trang thanh toán hợp lệ có nguồn đã xác minh. Gắn locator và đoạn trích cho bằng chứng XAI.
5. Theo [tài liệu 06](specs/v4.1/ml/ENG02_06_Data_and_ML_Experiment_v4.1.docx), hai người gán độc lập 100 trang đầu cho T01–T07. Ghi YES, NO hoặc UNKNOWN ở từng nhãn, đo đồng thuận và Cohen’s kappa. Rà quy tắc khi đồng thuận dưới 85%. Loại UNKNOWN khỏi loss tương ứng. Nhãn nhị phân cân bằng vẫn cần kiểm riêng tỷ lệ từng thủ đoạn.

## Schema PostgreSQL và dataset kiểm thử bàn giao

[Bàn giao tập trung](specs/002-hax-postgresql-handover/HANDOVER.md) quy định app/research dataset, tiếp nhận nguồn và nhãn, split chống rò rỉ, cùng 6 snapshot tổng hợp/42 ô nhãn/26 kịch bản. [Schema và seed](specs/002-hax-postgresql-handover/database/001_schema.sql) dùng cho development; chưa có tập huấn luyện thực trong repository.

## Rà soát 018 · 21/12/2026

| Nguồn Việt Nam | Kết luận trước khi lấy mẫu |
|---|---|
| [PhishVN v5](https://data.mendeley.com/datasets/b97hxbxtpd/5) | Tác giả xác nhận các tệp dữ liệu v4 được giữ nguyên. Bổ sung chỉ mục trùng, không có mẫu độc lập mới. HTML yêu cầu thỏa thuận nghiên cứu. |
| [VNPhish USTH](https://huggingface.co/datasets/wikiepeidia/vnphish-dataset/blob/main/README.md) | 2.097 tin nhắn tạo sinh, CC BY-NC 4.0. Nhãn theo tin nhắn, thiếu cặp URL và HTML. |
| [VN Malicious Domains Blocklist](https://github.com/curbengh/vn-badsite-filter) | Danh sách chặn miền đã ngừng cập nhật hằng ngày từ 03/05/2025. Thiếu mẫu âm đối chiếu và nhãn phishing riêng. |
| [ChongLuaDao trong nghiên cứu đa ngôn ngữ](https://link.springer.com/article/10.1007/s10791-026-10641-9) | 19.446 mẫu sau xử lý trong nghiên cứu, chỉ đối tác được duyệt có quyền truy cập. Nhãn độc hại rộng hơn phishing. Cần xác minh quyền, thời gian, hai lớp đúng nghĩa, HTML gốc, giao nhóm với PhishVN và các nguồn cũ trước khi sử dụng. |

Chỉ rà metadata công khai. Chưa có nguồn đủ điều kiện để tách tập xác nhận mới. Không ghép miền trong danh sách chặn với URL hợp lệ từ nguồn khác.

## Rà soát 019 · 21/12/2026

- [PhishFinder](https://github.com/DevVoid-echoi/PhishFinder/tree/fde21ba658460f187b9ff13af493a883f9be7c52) có danh sách benign_vn.txt do tác giả kiểm tra thủ công. Đọc trong bộ nhớ, không truy cập trang, không chấm điểm. [Kiểm kê](../reports/kaggle-019/vn-screen.json) cho 153 URL khác nhau có giao thức, 150 miền đăng ký, 109 miền đuôi .vn. Loại 14 miền giao chỉ mục PhreshPhish, thêm 7 giao fixture và 6 giao toàn bộ PhiUSIIL. Còn tối đa 123 miền trước khi xét các nguồn khác. Kho MIT, cần xác minh quyền dùng dữ liệu, địa bàn, nhãn, thời điểm, HTML cùng snapshot và giao PhishVN, RMIT, cụm nội dung. Không suy địa bàn chỉ theo TLD, không ghép với RMIT để nghiệm thu.
- [PhishVN Infra](https://github.com/vuthainguyen1602/phishvn-infra) mô tả hai nhóm miền và dữ liệu DNS, TLS, WHOIS. Kho mã không chứa bộ dữ liệu gốc đủ đầu vào B1/B3.
- [PhishVN URL benchmark](https://zenodo.org/records/23338781) công bố các mẫu chuyển nguồn từ PhiUSIIL, ISCX-URL2016 và PhishStorm, không xác lập quần thể Việt Nam mới. [PhishVN QR](https://zenodo.org/records/23333518) dùng định danh băm trong bảng benchmark và ảnh tạo sinh. Chưa đủ URL gốc hai lớp cho phép đo này.

Tách riêng nguồn ứng viên. Để lặp lại kiểm kê, dùng commit và SHA tệp trong JSON, chuẩn hóa bằng normalize và domain, trừ lần lượt hợp miền từ phresh của audit_017, hai fixture vietnam_hard_negatives qua neutral_url và mọi miền chuẩn hóa hợp lệ từ uci.zip theo SHA 017. Chỉ dùng khóa chống trùng đã có, không mở test.

## Sàng lọc Kaggle 037

[Kiểm kê 037](../reports/kaggle-037.md) tách [6 nguồn phát triển](../reports/kaggle-037/development.csv) và [3 nguồn dự phòng](../reports/kaggle-037/reserve.csv) trước khi phân tích. Tất cả chưa được duyệt. Không ghép nguồn dương với danh sách xếp hạng miền để tạo tập xác nhận Việt Nam. Kiểm tra quyền, nguồn, nhãn, thời gian và giao nhóm trước khi nhập dữ liệu.

## Tương thích 038

[Kiểm toán ba nguồn](../reports/kaggle-038.md) · [Ma trận từng biến](../reports/kaggle-038/compatibility.csv). API Zenodo 1.1.0 và 1.6.0 đều hạn chế truy cập khi kiểm ngày 22/12/2026. Không dùng pages.csv.xz khi chưa được cấp quyền. PhishVN 005 là gói trung hòa giao thức. Chưa nhập vào B1 022 hay B3. Ưu tiên kiểm hostname và trùng nhóm trước khi kết hợp.

### CompPhish v5 sau 075B

[Đã đánh giá ngoài nguồn một lần](../reports/kaggle-075b.md) ngày 26/12/2026. Cách ly khỏi train, hiệu chuẩn và lựa chọn mô hình. Không tính là nguồn xác nhận mới cho lần sau hoặc xác nhận riêng Việt Nam. Test dự án vẫn đóng.
