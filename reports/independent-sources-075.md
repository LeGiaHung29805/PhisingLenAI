# 075 · Nguồn xác nhận độc lập và hai lớp tại Việt Nam

**Tìm được hai nguồn có số đếm hai lớp liên quan Việt Nam, chưa duyệt nguồn nào cho T019.** PhishVN v5 trùng dữ liệu phát triển. Content Study có nhãn trang và chữ tiếng Việt nhưng hạn chế truy cập và không phát hành HTML gốc. Ưu tiên hỏi khả năng cung cấp đợt thu mới có URL gốc và snapshot, thay vì xin lại đúng các hàng đã dùng.

26/12/2026 · Phase 5 · [Đăng ký df27842](../docs/specs/training/003-b1-b3-lock/plan.md#sc-075) · [Bàn giao 074](../docs/next_turn/2026-12-24-074-readiness.md) · [Bài học](../docs/rut_kinh_nghiem/2026-12-24-074-readiness.md) · [14 nguồn](sources-075.csv) · [7 hồ sơ metadata](metadata-075.json).

## Phạm vi kiểm tra

Tra cứu tên bộ dữ liệu và mô tả tác giả bằng tiếng Việt và tiếng Anh trên web, DataCite, Mendeley, Zenodo, Figshare, GitHub, Hugging Face và Kaggle. Nhóm từ khóa gồm Vietnamese phishing legitimate URLs, website lừa đảo hợp pháp, Vietnam phishing, PhishVN, Vietnamese scam và phishing HTML. Đối chiếu [017](kaggle-017.md), [037](kaggle-037.md), [038](kaggle-038.md), [066](kaggle-066.md) và [074](ml-readiness-074.md). Không tuyên bố đã tìm hết các kho. Một số trang Zenodo không tải qua trình duyệt, đã kiểm bằng API công khai của Zenodo.

Chỉ đọc metadata, README và kết quả tổng hợp cũ. Không tải corpus, mở nhãn từng hàng, truy cập website trong bộ mẫu, gửi thư, train hay chấm điểm. Giữ nguồn dự phòng, xác nhận, pilot validation và test đóng. SHA trong JSON là SHA-256 của phản hồi metadata tại thời điểm kiểm, không phải hash corpus. Trong CSV, NA là chưa có số thích hợp, 0 ở cột negative là không có âm URL dùng được trong phạm vi ghi ở unit. Các bản 017, 037, 066 ở cột version chỉ mốc kiểm kê nội bộ khi không ghi phiên bản phát hành. Không cộng các nguồn hoặc suy tỷ lệ phishing thực tế từ số đếm.

## Việt Nam

| Nguồn | Bằng chứng | Quyết định |
|---|---|---|
| [PhishVN v5, 16/11/2026](https://data.mendeley.com/datasets/b97hxbxtpd/5) | Lõi 2.587 dương và 16.410 âm, không cộng 34.119 bronze. Tác giả xác nhận file dữ liệu v4 không đổi, thêm danh sách 16.855 hàng lặp khi bỏ scheme và www. Cờ HTTPS phụ thuộc cách thu. Có âm Tranco toàn cầu. | [038](kaggle-038.md) đã dùng v4 thiếu giao thức. Không đổi revision đang khóa hoặc lấy v5 làm nguồn độc lập. CC BY 4.0 của gói công khai không cấp quyền tự động cho HTML và ảnh theo thỏa thuận riêng. Tệp lặp chỉ hữu ích cho kiểm kê. |
| [PhishVN Content 1.6.0](https://zenodo.org/records/24149594) · [API](https://zenodo.org/api/records/24149594) | 207 phishing và 1.712 hợp lệ trong 1.919 trang nội dung Việt. Có chữ, 21 biến URL, 33 biến JS, mã capture. Không có HTML gốc, mã script hoặc ảnh. Không tính SMS mô phỏng. | Hạn chế truy cập, chỉ nghiên cứu, không phân phối lại. Chưa xác minh URL nguyên bản hoặc giao với PhishVN. Chỉ xem xét cho văn bản sau khi được phép. Không tải lên Kaggle. |
| [PhishVN-Infra](https://github.com/vuthainguyen1602/phishvn-infra/tree/bb80d49ffd590cec3e4f66be56e06a74d857a9f6) | Hai nhánh miền từ feed và Certificate Transparency. README nêu nhãn phụ thuộc nguồn và tình trạng xác minh còn hạn chế. | Không thay snapshot bằng DNS/TLS, không suy giao thức gốc từ chứng chỉ. Chưa có cơ sở dùng làm âm đã xác minh cho B1. |
| [RMIT 2022–2024](https://doi.org/10.25439/rmt.32644527.v1) | 178 URL dương đủ điều kiện từ 607 bản ghi theo 017, đã đo 066, 146 TP. | Recall 82,02% là số lịch sử. FPR không xác định. Không ghép thêm âm từ nguồn khác để nhận là tập mới. |
| [ScamShield VN](https://www.kaggle.com/datasets/pak3k8/scamshield-vn-vietnamese-scam-and-phishing-detection), [Tranco VN](https://www.kaggle.com/datasets/ltngphqu/tranco-list-top-websites-in-vietnam), [VNPhish](https://huggingface.co/datasets/wikiepeidia/vnphish-dataset/blob/main/README.md) | Theo 037, ScamShield có 15.648 URL dương có giao thức nhưng 1.000 hàng benign_url thiếu URL ở cột cần dùng. Tranco là danh sách miền. VNPhish là tin nhắn tổng hợp. | Không suy tiếng Việt từ tên bộ, nhãn an toàn từ thứ hạng, hoặc nhãn website từ tin nhắn. |

## Nguồn quốc tế và B3

**Ưu tiên kiểm toán [CompPhish DOI v5](https://data.mendeley.com/datasets/fmbs4kp9wz/5) ở chế độ cách ly.** Tác giả mô tả 7.204 phishing và 8.154 hợp lệ, ghép URL và HTML cùng số thứ tự, thu từ 09/2024 đến 08/2025. DOI v5 nhưng mô tả ghi v4, cần khóa đúng manifest và hash. PhishTank/OpenPhish cung cấp dương, DataForSEO Top-1000 cung cấp âm. Cần kiểm sai lệch nguồn, giao miền với tập cũ và quyền xử lý nội dung bên thứ ba. Chưa biết tỷ lệ URL đủ giao thức, ghép đúng thời điểm, độ phủ 62 biến hay số hàng Việt Nam. Không dùng 70 biến của tác giả thay extractor của dự án.

- [URL Benchmark 1.6.0](https://zenodo.org/records/24301295) lấy lại PhiUSIIL, ISCX và PhishStorm, có host và 24 biến. Không phải nguồn Việt Nam mới. [PhiUSIIL](kaggle-066.md) đã dùng phát triển.
- [Phishing and Legitimate Websites](https://zenodo.org/records/23477065) có nhãn, thông tin URL và ảnh. Chưa có bằng chứng HTML gốc cho B3. [Ba ứng viên 037](kaggle-037/reserve.csv) vẫn cách ly. Không thay trạng thái bằng cách coi giấy phép đăng lại là đủ.
- PhreshPhish tiếp tục là nguồn phát triển. Không dùng test của PhreshPhish hoặc phần giữ lại của PhishVN thay một đợt xác nhận mới.

## Điều kiện trước xác nhận

| Tuyến | Khoảng trống cần giải quyết |
|---|---|
| B1 Việt Nam · [T019](../docs/specs/training/001-ml-ablation-selection/tasks.md) | Cần hai lớp không trùng phát triển, URL gốc có HTTP(S), nhãn phishing được kiểm tra, định nghĩa nhắm Việt Nam riêng với ngôn ngữ văn bản. |
| B1 quốc tế | Kiểm giao và quyền trước khi nhận CompPhish. PhiUSIIL đã sử dụng. |
| B3 · F6603 | Cần HTML cùng capture, kiểm khóa ghép, thời gian, tính nguyên vẹn và tỷ lệ trích đủ 62 biến. |
| Toàn tuyến · L07e, V05 | Giữ cả trường hợp thiếu HTML, đo dự phòng B1 cùng các ca không chấm được. Tách Việt Nam, quốc tế và tổng. W50 không thay tuyến đã khóa. |

1. Xin metadata của đợt thu mới trước khi xin mẫu. Cần thời gian và múi giờ, nguồn từng lớp, quy tắc nhãn, số miền độc lập, xác nhận giữ nguyên scheme, đường dẫn, query, ID ghép snapshot và quyền xử lý, lưu, tính trên hạ tầng dự kiến. Nếu dùng PhishVN, yêu cầu chỉ rõ phần chưa có trong v4/v5 và Content. Chưa gửi yêu cầu ra ngoài.
2. Chỉ sau khi rõ quyền và quy trình cách ly, người giữ dữ liệu kiểm giao với manifest phát triển bằng miền đăng ký, URL chuẩn 020, hash nội dung, cụm gần trùng và template. Loại cả thành phần giao, kiểm xung đột nhãn. Không cần mở test. Báo tổng hợp số còn lại theo lớp, thời gian, nguồn, nhóm và độ phủ. Nếu thiếu khóa đối chiếu, ghi chưa xác minh.
3. Kiểm âm khó gồm đăng nhập, thanh toán, cảnh báo OTP, HTTPS gốc và ngoài gốc. Tránh để nguồn hoặc thời gian thu xác định nhãn. Chốt cỡ mẫu theo độ chính xác mong muốn và CI theo nhóm trước khi chấm. Không điều chỉnh ngưỡng trên xác nhận.
4. Giữ B1 022, B3 016, ngưỡng nghiên cứu 047 và 051. T019, F6603, V05 và G2 tiếp tục mở. Có thể thực hiện 076 bằng fixture phát triển trong khi chờ nguồn.
