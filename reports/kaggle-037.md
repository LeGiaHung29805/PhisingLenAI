# Lượt 037 · Kiểm kê nguồn bổ sung cho B1 và B3

**Chưa đưa nguồn mới vào train hoặc xác nhận độc lập.** Giữ [022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json), B3, FULL x3 và 020. Không fit, chấm điểm, chỉnh ngưỡng hay mở test và nhãn confirmation. Không có Recall/FPR mới. [036](kaggle-036.md) là mốc OOF trước đó.

[Kaggle 153880637](https://www.kaggle.com/code/thomastedison/phisinglenai-data-037) · [29 truy vấn](kaggle-037/search.csv) · [Phát triển](kaggle-037/development.csv) · [Dự phòng xác nhận](kaggle-037/reserve.csv) · [Loại](kaggle-037/exclude.csv)

## Phạm vi và cách ly

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [plan](../docs/specs/training/003-b1-b3-lock/plan.md) đăng ký ở de7d845. Tra trang đầu mỗi truy vấn Kaggle CLI, tối đa 20 kết quả. Chọn 19 nguồn để rà metadata, không tuyên bố tìm hết Kaggle. Mã 5725c4e khóa 6 nguồn phát triển, 3 dự phòng và 10 loại trước khi đọc hàng dữ liệu. Các danh mục ghi phiên bản tại lúc tra cứu, giấy phép tự khai trên Kaggle và một số tên tệp. Tất cả approved=0. Không hiểu giấy phép bản đăng lại là quyền sử dụng tự động với mọi nguồn gốc.

Hai job riêng tư CPU tắt Internet. Chỉ kiểm tra tệp tĩnh trong Kaggle, không truy cập địa chỉ thu được, không tải corpus gốc về repo. Không gắn nguồn dự phòng hay bộ test vào job. Chỉ xem thông tin công bố và tên tệp đối với nguồn dự phòng.

## Nguồn Việt Nam

| Nguồn | Kiểm tra | Quyết định |
|---|---|---|
| [ScamShield VN](https://www.kaggle.com/datasets/pak3k8/scamshield-vn-vietnamese-scam-and-phishing-detection) | 15.648 URL nhãn phishing có giao thức, 8 host .vn. 1.000 hàng benign_url thiếu URL trong cột url, 25 tin nhắn | Đã xem ở 017. Cần kiểm tra nguồn, điều kiện chia sẻ, thời điểm và cách xác định nhắm Việt Nam. Thiếu âm URL so sánh. |
| [ViFiAr-URL](https://www.kaggle.com/datasets/daddychillonkaggle/vifiar-url) | 117.765 URL chuẩn hóa phân biệt, 11 miền đăng ký, 0 query | Tin tài chính, CC BY-NC-SA 4.0. Không tự gán nhãn an toàn. Tập trung ở ít miền. |
| [Tranco Việt Nam](https://www.kaggle.com/datasets/ltngphqu/tranco-list-top-websites-in-vietnam) | 12.179 miền .vn trong vietnam_whitelist_tranco.csv, không có URL HTTP(S) đầy đủ | Chỉ là khung lấy mẫu. Không dùng cột label của bảng xếp hạng như nhãn đã xác minh. Không thêm giao thức giả. |
| [PhishVN trên Kaggle](https://www.kaggle.com/datasets/nhthongakari/phishing) và [Vi-Fraud-Bench](https://www.kaggle.com/datasets/ngovanhh/vi-fraud-bench-vi) | Có gói kết quả PhishVN v3 hoặc văn bản gian lận | Chưa chứng minh được nguồn URL mới độc lập. Không nạp model bên ngoài. |

Dấu .vn chỉ là hậu tố host. Không dùng nó để xác định ngôn ngữ hay đối tượng nạn nhân. Không ghép dương ScamShield với âm tự suy từ báo chí hay bảng xếp hạng vì mô hình có thể phân loại theo cách thu thập.

## Nguồn quốc tế dùng để sàng lọc

- [Mowar và Jain](https://www.kaggle.com/datasets/peyamowar/phishing-and-benign-websites) có 38.800 hàng, 36.285 URL chuẩn hóa phân biệt. Trong 19.400 hàng mang nhãn Benign có 3.816 HTTP gốc, 1.893 có query và chỉ 1 HTTPS ngoài gốc. Ưu tiên kiểm tra nguồn gốc và cách thu thập phần âm trước khi bổ sung. Không dùng cân bằng 50/50 làm bằng chứng đại diện. [Bản gốc do tác giả dẫn](https://doi.org/10.5281/zenodo.5807622).
- [Real-World Phishing URL Classification](https://www.kaggle.com/datasets/dhrubangtalukdar/real-world-phishing-url-classification-data) có 24.406 âm Tranco, 300 dương OpenPhish và 24.106 dương URLhaus. Nguồn quyết định hoàn toàn nhãn trong tệp. Không coi mọi URL độc hại là phishing.
- [Victus Adi](https://www.kaggle.com/datasets/victusadi/phishing-urls-dataset-with-extracted-features) có 820 hàng nhãn 0 nhưng không hàng nào có URL hợp lệ theo 020. Có 159.242 URL hợp lệ mang nhãn 1. Không đủ đối chứng. [Tác giả mô tả các feed](https://www.kaggle.com/general/657239).

## Ứng viên xác nhận cách ly

- [Look-For-Mallory](https://www.kaggle.com/datasets/rmdhirr/look-for-mallory) có urls.xlsx và html.xlsx. Tác giả nêu Majestic Million và PhishTank. Cần kiểm tra khóa ghép URL–HTML, thời gian, nguồn và quyền.
- [HTML URL Metadata](https://www.kaggle.com/datasets/niklaslange/html-url-metadata-for-phishing-sites) có parquet liên quan Common Crawl. Thiếu mô tả đủ để duyệt.
- [Roberts](https://www.kaggle.com/datasets/shadowgibbon6/phishing-and-benign-pre-training-dataset) nêu PhishTank từ 12/2024–08/2025 và Common Crawl từ 10/2024–07/2025. Hai nguồn có thể lộ nhãn qua cách thu thập.

Các ứng viên có thể dùng chung feed với nhau hoặc với dữ liệu phát triển. Chưa xác nhận nguồn Việt Nam đủ hai lớp. Không dùng các nguồn này để chọn feature hoặc ngưỡng. Trước khi duyệt cần khóa nguồn, thời gian và chống giao URL, miền, nội dung, nhóm với dữ liệu cũ qua chỉ mục loại trừ không chứa nhãn. B3 cần HTML đồng thời với URL. V05 còn mở.

## Kết quả giao nhau và giới hạn

[Thống kê](kaggle-037/screen.csv) · [Theo nhãn](kaggle-037/by_label.csv) · [15 cặp](kaggle-037/overlap.csv) · [16 SHA đầu vào](kaggle-037/files.csv) · [SHA đầu ra](kaggle-037/sha256.json)

- [V1](kaggle-037/log-v1.json) kiểm schema, đếm và khóa SHA. [V2](kaggle-037/log-v2.json) khớp 16 SHA, đối chiếu thêm nhãn, nguồn và biểu diễn 024. Log DONE ở giây 31,28 và 429,14. V2 chỉ thêm chỉ mục train 024, kiểm SHA trước khi đọc mảng keys. Không đọc nhãn 024.
- URL được chuẩn hóa 020. Số liệu theo nhãn đếm hàng trước gộp. Tranco chỉ xét miền. Với ViFiAr, duyệt chuỗi HTTP(S) trong 11 JSON có 120.461 lượt, khác con số 119.461 trong mô tả. Không coi số lượt là số bài viết. ScamShield có first_seen đọc được từ 29–30/06/2026 UTC. Các hàng phishing_url không ghi cờ human_reviewed. Không suy thời điểm thu thập từng URL từ ngày đăng Kaggle.
- ScamShield và Victus Adi giao 7.189 URL và 1.104 miền. Real-World và Victus Adi giao 2.975 URL, 2 nhãn trái nhau theo mã công bố. Không tự sửa nhãn. Mowar và Real-World không giao URL nhưng giao 864 miền. ViFiAr và Tranco Việt Nam giao 10 miền.
- Đối chiếu [chỉ mục 024](source-024.json) theo dấu vân tay 28 biến và n-gram sau chuẩn hóa có 430 URL phân biệt ở Victus Adi và 30 ở Real-World khớp biểu diễn. Không cộng hai số vì có thể trùng. Các nguồn URL còn lại chưa thấy khớp. Chỉ mục 024 có 91.748 bản ghi gốc thuộc nhóm phát triển, không đồng nhất với 89.827 hàng train cuối. Dấu vân tay không chứng minh trùng URL tuyệt đối. Job dùng libpsl.so.5 thay cho snapshot tldextract của dự án nên có thể bỏ sót. Chưa kiểm giao đầy đủ với miền, HTML, cụm hoặc test cũ. Không dùng kết quả 0 để chứng nhận độc lập.
- Ghi nhận giấy phép từ metadata, chưa xác minh quyền tái phân phối từng feed. Tái lập bằng `uv run --locked --group ml python -m phisingml.training.stage_037 JOB` với thư mục mới rồi `uvx kaggle kernels push -p JOB -t 900`. Kaggle gắn theo slug, job kiểm SHA đầu vào và dừng nếu thay đổi. Chỉ dùng script đã kiểm tra và các nguồn đã đăng ký.
