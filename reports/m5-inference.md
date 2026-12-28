# M5 · Kết nối B1 và B3 với Assessment

**Phạm vi** · `feature/ml-bundle-inference` từ `develop@706365b`. Kiểm chứng suy luận bằng trọng số Phase 5, run 016. Không huấn luyện, đổi ngưỡng, đọc test cuối, duyệt G2 hoặc phát hành. [Cách chạy và điều kiện nạp](../src/phisinglenai/inference/README.md) · [Kiểm tra trực tiếp trên PostgreSQL](../tests/integration/test_model_replay.py) · [CSV phát lại](m5-pilot-016.csv)

## Vì sao dùng 016

Cặp đã đóng gói của [kernel riêng 153626778 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-calibration-016) có đủ hai bộ trọng số, hệ số hiệu chuẩn và ngưỡng đúng [Training 003](../docs/specs/training/003-b1-b3-lock/spec.md). Báo cáo [016](https://github.com/LeGiaHung29805/PhisingLenAI/blob/9a93bc8bcd73c94252fa7589fce7ef499acaaab0/reports/kaggle-016.md) và [rà soát 092](https://github.com/LeGiaHung29805/PhisingLenAI/blob/9a93bc8bcd73c94252fa7589fce7ef499acaaab0/docs/next_turn/2026-12-27-092-readiness.md) ở nhánh nghiên cứu riêng. Các đánh giá theo fold về sau chưa cung cấp cặp đủ điều kiện phát hành. Chọn 016 để đối chiếu phép tính, không suy rộng sang các ứng viên khác.

| Đối tượng | Giá trị khóa |
|---|---|
| Mã nguồn 016, seed | `9c2852984ac120ceae62b562e0d8bea9d91b21bb`, 42 |
| PhreshPhish 1.0.1, CC BY 4.0 | `eca603e0ecd4f698f8d4d226c088659e72681239` |
| Split 011 cho B1 | `dc543caa2412db6f1f97874caf3aed44f29763d9a70b8a136250bd3a3c8cc2a9` |
| Split pilot | `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44` |
| Nguồn research016.joblib | `d6cdc6e59ee3deb7ad2bbe5d036762d37120e2c873d9bf484cd4c3e8328443b3` |
| B1 sau xuất | `75ccc24a5a28a91e9dcec7e08ed32bc7541d0425c60375e6233bc8a3f1247b38` |
| B3 frozen016.cbm | `3695ef3787a1bbfad2f5ff1d1214b20de6f3f8738965cd355366fa91d2df4e4b` |
| Manifest B1 | `f5a75b20185504c4ccb0b6f35b04935aab3b20f98d07bfebca1368d540cf21c2` |
| Manifest B3 | `49e196c41bb6e5c03b2221c1c516eddffa0db5aa1b8608e75fd12907ea82df5f` |

## Kiểm tra tính nhất quán

Trên 12 URL tổng hợp có IDN, tiếng Việt, IPv4, IPv6, query, fragment, path dài và HTML tĩnh, so trực tiếp với sklearn 1.6.1, NumPy 2.1.3 và CatBoost 1.2.10. Bản phục vụ dùng môi trường khóa trong `uv.lock`. Các cột A và F07, chỉ số và giá trị TF-IDF, 28 số sau chuẩn hóa khớp từng phần tử. Hai thành phần B1 và xác suất thô B3 lệch dưới 10⁻¹². Khi tạo điểm đối chiếu bằng hai luồng, thứ tự cộng của Extra Trees làm thay đổi chữ số cuối ở hai mẫu. Đã cố định một luồng cho bước này. Hai lần xuất độc lập trên cùng máy trùng cả 6 tệp, kể cả `reference.json` có SHA-256 `705418bac30c428e2f1fa419e2332c8753aa8abd172c0de156eff63afd43643a`. Sau hiệu chuẩn, sai số tuyệt đối lớn nhất B1 là 2,23 × 10⁻¹⁶ hoặc nhỏ hơn, B3 là 0. Quyết định theo ngưỡng khớp 24/24.

Mỗi phiên bản PostgreSQL ghi 24 P1 qua ASGI với token ký tạm, kiểm lại manifest, phát lại cùng khóa và đọc lịch sử. Sai số qua JSON và DB tối đa 6,67 × 10⁻¹⁶. Không thay đổi route hay điểm khi đọc lại. Thời gian tính từ POST đến phản hồi gồm kiểm quyền, điều phối và ghi P1 sau khi nạp gói. Mỗi ô có 12 mẫu, trong khi máy chạy cả kiểm thử khác.

| Máy Windows, PostgreSQL tạm | B1 p95 | B3 p95 |
|---|---:|---:|
| 16 | 79,76 ms | 68,40 ms |
| 18 | 86,72 ms | 71,74 ms |

[Trình duyệt](../frontend/tests/test_assessment_browser.py) chạy React qua HTTPS, OIDC tạm, hai worker Uvicorn và hai phiên bản PostgreSQL. Khi bật kiểm tra riêng 016, Chromium 1440 px và Firefox 390 px gửi URL và HTML rồi tải lại. Đối chiếu DB, bundle, số điểm, nhãn và một sự kiện commit cho mỗi P1. Kiểm luồng chuẩn M4 riêng. [Kiểm thử quản trị](../tests/integration/test_model_deployment.py) bao gồm mất quyền, thu hồi giữa lúc chấm, sai URI, hỏng tệp, tranh revision, lặp yêu cầu và quay lui.

## Phát lại validation và độ phủ

[Chương trình](../eval/ml/replay_016.py) xác minh SHA ba tệp phát triển do nhóm dẫn xuất từ [PhreshPhish](https://huggingface.co/datasets/phreshphish/phreshphish). Dùng ma trận n-gram và vector đã trích, kiểm khớp nhóm, nhãn và thứ tự. Không lấy URL hay HTML thật vào API. Chấm lại 1.554 mẫu validation, ngưỡng B1 `0.5768211260464604` và B3 `0.8097757217068369`. Số đếm khớp bản gốc ở cả bốn phép đo.

| Lát đo | n | TP | FP | TN | FN | Recall | FPR | ECE | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 trên mọi URL | 1.554 | 490 | 9 | 932 | 123 | 79,93% | 0,96% | 0,0576 | 0,0672 |
| B3 đủ HTML | 1.543 | 501 | 12 | 920 | 110 | 82,00% | 1,29% | 0,0321 | 0,0451 |
| B1 dự phòng | 11 | 2 | 0 | 9 | 0 | 100% | 0% | 0,0027 | 0,00002 |
| Toàn tuyến | 1.554 | 503 | 12 | 929 | 110 | 82,06% | 1,28% | 0,0319 | 0,0448 |

B3 chiếm 99,29%, B1 dự phòng 0,71%, không chấm được 0. CSV có PR-AUC, CI 95% theo 2.000 lần lấy mẫu lại theo nhóm, seed 42. Toàn tuyến có 1.314 nhóm, CI recall 74,46–88,22% và FPR 0,63–2,03%. Dự phòng chỉ có 2 ca dương, 227 lượt lấy mẫu thiếu một lớp. Không dùng kết quả 11 mẫu để kết luận chất lượng dự phòng.

## Điều kiện còn thiếu

- G2 chưa đạt. B1 thiếu 1 TP trên pilot, ECE vượt 0,05. Chưa có tập xác nhận độc lập đủ hai lớp cho đúng cặp, B1 Việt Nam, B3 Việt Nam và toàn tuyến Việt Nam. Không thay số liệu thiếu bằng trung bình quốc tế.
- T029 cần hai người gán độc lập và người phân xử trên 100 mẫu thật đúng quyền sử dụng. T031 chờ bằng chứng XAI M6, nhóm âm khó và đánh giá độc lập. Chưa chạy nghiệm thu tải 90 phút. Chưa cấu hình hạ tầng người dùng thật.
- Mặc định `ready` trả 503 nếu thiếu cấu hình. API chặn 016 ngoài test/replay dù DB tạm đánh dấu APPROVED. CI dùng trọng số số học và CBM viết tay, không có quyền đọc kho riêng. Các bản phát lại thật chạy riêng trên máy phát triển.
