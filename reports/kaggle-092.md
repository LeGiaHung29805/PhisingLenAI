# 092 · Quyết định sau sáu lượt kiểm tra feature

27/12/2026 · Phase 5 · `experiment/ml-readiness-092` → `develop` · [Spec](../docs/specs/training/003-b1-b3-lock/spec.md#sc-092--xét-g2-từng-tuyến) · [Kế hoạch](../docs/specs/training/003-b1-b3-lock/plan.md#sc-092) · [Bằng chứng](kaggle-092/sha256.json)

Giữ ROOT 083 và baseline 022. Mô hình chưa qua G2. W50 tham chiếu đạt Recall 86,27% và FPR 1,40% trên pilot, 5/25 fold vẫn chạm hoặc vượt trần 2%. Chưa có nguồn mới đủ điều kiện để nghiệm thu.

## Quyết định theo tuyến

Kết quả ngoài fold trên pilot PhreshPhish train. Các dòng là mô hình đối chứng, trung bình 5 seed. Cột số fold tính trên 25 fold. Tất cả các tuyến đều thiếu phép xác nhận độc lập hợp lệ.

| Tuyến | Recall | FPR | Fold FPR ≥ 2% | Còn thiếu |
|---|---:|---:|---:|---|
| B1 ROOT quốc tế | 82,75% | 1,48% | 4 | Nguồn có URL gốc và nhóm mới |
| B1 Việt Nam | Chưa đo lại | Chưa đo lại | — | T019 với nguồn Việt Nam độc lập hai lớp |
| B3 đủ HTML | 79,87% | 1,49% | 4 | Thiếu Recall ngay trên pilot và thiếu nguồn HTML mới |
| W50 có dự phòng | 86,27% | 1,40% | 5 | Chưa có nguồn URL và HTML cùng bản chụp để xác nhận |

B1 quốc tế và W50 vượt mốc phát triển 80% / dưới 2% khi gộp, chưa đủ G2. Không chuyển kết quả giữa các tuyến. Không sửa bất kỳ ngưỡng 083 hoặc cấu hình 022, 016, 020 nào. [Quyết định dạng CSV](kaggle-092/routes.csv).

## Kết quả có thể kiểm tra lại

Lượt 087 đọc định nghĩa của 70 đặc trưng, đối chiếu 62 cột và 87 bản ghi, không dùng hàng CompPhish. Tạo 67 phép đo trên chính bản chụp train. Trên 10.787 trang đủ HTML, 5 cột luôn bằng 0 và 12 cột biến thiên trùng B3. Khác giá trị không đồng nghĩa với có ích.

Các lượt 088–091 có 23 so sánh W50 với đối chứng, tính cả ba cấu hình lặp. Chỉ cờ heading ở 089 qua tiêu chí thăm dò. Tiêu chí này chỉ kiểm TP, FP, fold và đăng nhập, không điều chỉnh cho nhiều phép thử và không duyệt triển khai.

| Lượt | Biến | Recall | FPR | ΔTP | ΔFP | Fold FPR ≥ 2% |
|---|---|---:|---:|---:|---:|---:|
| 088 | base | 86,274% | 1,402% | +0,0 | +0,0 | 5 |
| 088 | orphan | 86,242% | 1,423% | -1,4 | +1,4 | 4 |
| 088 | absent | 86,111% | 1,447% | -7,0 | +3,0 | 5 |
| 088 | empty | 86,190% | 1,456% | -3,6 | +3,6 | 5 |
| 088 | unknown | 85,683% | 1,356% | -25,4 | -3,0 | 3 |
| 088 | external | 85,767% | 1,374% | -21,8 | -1,8 | 3 |
| 088 | hostname | 86,367% | 1,462% | +4,0 | +4,0 | 5 |
| 089 | heading | 86,432% | 1,387% | +6,8 | -1,0 | 4 |
| 089 | path_brand | 86,032% | 1,411% | -10,4 | +0,6 | 4 |
| 089 | footer | 86,079% | 1,393% | -8,4 | -0,6 | 4 |
| 089 | header | 86,023% | 1,356% | -10,8 | -3,0 | 4 |
| 089 | copyright | 86,339% | 1,423% | +2,8 | +1,4 | 4 |
| 089 | social | 86,316% | 1,444% | +1,8 | +2,8 | 4 |
| 090 | download | 86,442% | 1,487% | +7,2 | +5,6 | 4 |
| 090 | short | 86,195% | 1,429% | -3,4 | +1,8 | 4 |
| 090 | hidden | 86,135% | 1,393% | -6,0 | -0,6 | 4 |
| 090 | script | 85,958% | 1,411% | -13,6 | +0,6 | 5 |
| 091 | hostname | 86,367% | 1,462% | +4,0 | +4,0 | 5 |
| 091 | social | 86,316% | 1,444% | +1,8 | +2,8 | 4 |
| 091 | download | 86,442% | 1,487% | +7,2 | +5,6 | 4 |
| 091 | without_form | 86,269% | 1,414% | -0,2 | +0,8 | 3 |
| 091 | without_social | 86,060% | 1,383% | -9,2 | -1,2 | 4 |
| 091 | without_download | 86,153% | 1,417% | -5,2 | +1,0 | 3 |
| 091 | all_three | 85,771% | 1,387% | -21,6 | -1,0 | 3 |

Khi ghép cả ba biến mới, W50 còn 85,77% Recall và 1,39% FPR. Cờ heading từng thử ở 068 cho 86,43% / 1,39% trong 089. Chênh Recall có khoảng 95% từ −0,047 tới +0,343 điểm phần trăm. Cờ F57 đứng đầu Recall theo điểm ước lượng với 86,44% nhưng tăng cả FP tổng và FP đăng nhập. Không có căn cứ thay ROOT.

Trên cùng 3.704 trang đủ HTML thu muộn, B3 gốc đạt 69,57% / 1,23% khi chia theo nhóm và 61,52% / 1,18% khi chỉ học từ các nhóm trước 01/06/2025. Độ giảm 8,04 điểm Recall cùng với thay đổi cỡ mẫu và ngưỡng cho thấy cần tách ảnh hưởng thời gian khỏi quy mô train. Chưa chứng minh nguyên nhân do thiếu feature. Chỉ một nguồn HTML phát triển đủ quyền, chưa đo được độ bền xuyên nguồn.

![Chênh lệch so với ROOT 083](kaggle-092/contrasts.svg)

Khoảng theo nhóm trên pilot không đo bất định do thay nguồn. Các phép thử dùng hai cờ login và payment từ 073 để phân tích báo nhầm. Hàng bị phát hiện lại trên năm seed không phải năm trang khác nhau. Phép kiểm thời gian 091 chỉ dành cho B3. Không dùng kết quả để đổi trọng số, thêm nhãn hoặc dò lại ngưỡng.

### Đường dẫn kiểm toán

[087 · So feature](kaggle-087.md) · [088 · Form](kaggle-088.md) · [089 · Thương hiệu](kaggle-089.md) · [090 · HTML](kaggle-090.md) · [091 · Kết hợp và thời gian](kaggle-091.md) · [Tất cả đối chứng W50](kaggle-092/arms.csv).

092 là kiểm toán cục bộ, không phát sinh job train. Kiểm SHA, vai trò, ngưỡng và số đếm dự báo khi lặp lại F70, F65, F57. Tổng 675 lần fit CatBoost theo nhóm cùng 2.025 pin B1/B3/W50, thêm 45 lần fit CatBoost với 45 pin B3 theo thời gian. Bản 088 v1 dừng trước chấm và không đóng góp số liệu. Chạy `uv run --locked --group ml python -m phisingml.training.gate_092 --check` để kiểm lại.

### Kiểm kê nguồn

- [LNU-Phish](https://lnu-phish.github.io/) báo 7.861 trang phishing và 15.773 trang hợp lệ. Bản không ảnh khoảng 550 MB vẫn có URL, HTML, DNS. Đọc được [SHA-256 tác giả công bố](https://lnu-phish.github.io/resources/LNU-Phish_noScreenshots-SHA256) và trang OneDrive trả về HTML khi kiểm HEAD. Chưa kiểm tệp thực tế. Chân trang trỏ tới CC BY-NC-ND 4.0, chưa có căn cứ xác nhận phạm vi dữ liệu thô và chia sẻ bản dẫn xuất trên Kaggle. Chưa kiểm mốc thu từng mẫu, URL gốc, trùng nhóm hoặc tỷ lệ tiếng Việt. Ưu tiên xác minh nguồn này tiếp theo, chưa dùng để học.
- [Phish360](https://web.cs.hacettepe.edu.tr/~selman/phish360-dataset/) có URL, HTML, ảnh, đăng nhập hợp lệ và hai lớp. Chưa xác minh quyền đưa dữ liệu gốc lên Kaggle hay khóa nhóm. [PhiShark2026](https://phishark2026dataset.com/) cần duyệt truy cập học thuật và thỏa thuận sử dụng. Không gửi đơn nhân danh người dùng. [Zenodo 4922598](https://zenodo.org/records/4922598) chưa có xác nhận khóa URL và HTML cùng lần chụp.
- [T019](../docs/specs/training/001-ml-ablation-selection/tasks.md) cần hai lớp Việt Nam có giao thức gốc và nhóm độc lập. [PhishVN](https://data.mendeley.com/datasets/b97hxbxtpd/5) trùng nguồn phát triển, [Content Study](https://zenodo.org/records/24149594) thiếu HTML gốc và hạn chế quyền. Xem [14 nguồn đã rà](sources-075.csv) và [bảng cập nhật](kaggle-092/sources.csv). Không xem nguồn chưa xác minh là không tồn tại.
- Chưa có nguồn mới được chấp nhận. Không ước lượng FPR ngoài nguồn, không tái dùng CompPhish và không đưa các trang của nguồn khác vào cùng hàng. Khả năng tổng quát hóa xuyên nguồn vẫn chưa được chứng minh.

## Điều kiện tiếp theo

Lượt tiếp nên so hai tập learn có cùng số nhóm, số trang và cơ cấu lớp, cùng tập đích thời gian, một tập chỉ dùng các nhóm cũ, một tập có thêm các nhóm cùng đợt nhưng không giao đích. Kiểm riêng ảnh hưởng thay đổi cal và tune. Giữ các mẫu dùng chẩn đoán tách khỏi nguồn xác nhận. Song song kiểm phạm vi quyền và thời điểm LNU-Phish, tìm nguồn Việt Nam mới hai lớp theo T019. Không chấm lại CompPhish.

Vẫn cần [điều kiện phát hành 074](ml-readiness-074.md), gồm hiệu chuẩn, P1, E-ID và XAI, dự phòng, p95 đầu cuối và bằng chứng độc lập đúng tuyến. Chưa mở Phase 6, PhoBERT, XLM-R hoặc B4.

## Nhánh và bằng chứng

Các nhánh nối tiếp nhau để giữ mã, số liệu và kiểm tra của các lượt phụ thuộc. Đích dự kiến là `develop`. Chưa có nhánh nào đủ căn cứ tích hợp. Không thay đổi `main`.

| Lượt | Nhánh | Bằng chứng |
|---|---|---|
| 087 | `experiment/ml-feature-audit-087` | [Kiểm kê](https://www.kaggle.com/code/thomastedison/phisinglenai-feature-audit-087/versions/1) và [đối chiếu từng cặp](https://www.kaggle.com/code/thomastedison/phisinglenai-feature-pairs-087/versions/1) · [CI](https://github.com/LeGiaHung29805/PhisingLenAI/actions/runs/52091174831) |
| 088 | `experiment/ml-form-destination-088` | [Kaggle v2](https://www.kaggle.com/code/thomastedison/phisinglenai-form-destination-088/versions/2) · [CI](https://github.com/LeGiaHung29805/PhisingLenAI/actions/runs/52093099009) |
| 089 | `experiment/ml-brand-regions-089` | [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-brand-regions-089/versions/1) · [CI](https://github.com/LeGiaHung29805/PhisingLenAI/actions/runs/52094352031) |
| 090 | `experiment/ml-static-links-090` | [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-static-links-090/versions/1) · [CI](https://github.com/LeGiaHung29805/PhisingLenAI/actions/runs/52110408703) |
| 091 | `experiment/ml-feature-stability-091` | [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-feature-stability-091/versions/1) · [CI](https://github.com/LeGiaHung29805/PhisingLenAI/actions/runs/52111689604) |
| 092 | `experiment/ml-readiness-092` | [Kiểm toán cục bộ](../phisingml/training/gate_092.py) · [Điều kiện](../docs/specs/training/003-b1-b3-lock/tasks.md#sc-092--điều-kiện-xác-nhận) |
