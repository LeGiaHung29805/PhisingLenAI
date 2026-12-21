# Lượt 036 · Thiên lệch dữ liệu và nguồn của B1

**Phân bố nhãn lệch mạnh theo cấu trúc URL ở cả hai đợt lấy mẫu.** Với 28 biến số, mô hình phụ khó phân biệt pilot và fresh khi xét riêng từng nhãn. Cả hai đợt đều từ PhreshPhish. Chưa đo được khả năng tổng quát hóa giữa các nhà cung cấp độc lập. Giữ [022](../docs/specs/training/003-b1-b3-lock/baseline-b1.json), B3, FULL x3 và 020. Không chỉnh ngưỡng, không mở test hay nhãn confirmation.

[Kaggle 153877977 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-b1-bias-036) · [Log](kaggle-036/kaggle-log.json) · [SHA](kaggle-036/sha256.json) · [Tham số](kaggle-036/hyperparameters.json) · [Lịch sử](kaggle-036/FULL_history.csv)

## Kết quả ngoài fold

| Phạm vi | TP | FN | FP | TN | Recall | FPR |
|---|---:|---:|---:|---:|---:|---:|
| 022 toàn train | 19.483 | 3.224 | 1.272 | 65.848 | 85,80% | 1,90% |
| AVG toàn train | 19.499 | 3.208 | 1.240 | 65.880 | 85,87% | 1,85% |
| AVG pilot trong train | 1.765 | 284 | 120 | 5.672 | 86,14% | 2,07% |
| AVG fresh trong train | 17.734 | 2.924 | 1.120 | 60.208 | 85,85% | 1,83% |

[OOF](kaggle-036/pooled.csv) khớp FULL 035, [fold 2](kaggle-036/FULL_metrics.csv) có FPR AVG 2,12%. Không fold nào đạt cả hai mục tiêu. [Replay](kaggle-036/replay.csv) B3 pilot TP/FP/TN/FN 501/12/920/110. Pilot trong bảng là hàng train được giữ lại từ đợt đầu. Tập replay pilot riêng có mục đích và kích thước khác. Chưa có xác nhận V05 mới cho B1 Việt Nam và tuyến kết hợp.

## Đo khả năng nhận biết đợt lấy mẫu

[Manifest 011](scale-011.json) khóa một revision PhreshPhish. [Mã đóng gói](../phisingml/datasets/scale_freeze.py) lưu chỉ mục pilot, giá trị âm cho fresh. [Đối chiếu 024](source-024.json) gộp 50 shard, không giữ mã shard hoặc nguồn thu thập trên từng hàng. Không suy đoán từ nhãn. Pilot có 7.841 mẫu (26,13% dương), fresh có 81.986 (25,20%). Có 2.094 nhóm xuất hiện trong cả hai đợt, vẫn được giữ nguyên trong cùng fold. Không dùng hai đợt làm hai tập xác nhận độc lập.

[ExtraTrees phụ](kaggle-036/probe_folds.csv) 100 cây, min_samples_leaf=5, class_weight balanced, seed 42. Xét riêng từng nhãn, học trên fit và dự đoán pilot=1 trên held. Điểm không đi vào B1.

| Nhãn | AUC gộp | Khoảng 5 fold | Biến đơn lệch xa 0,5 nhất |
|---|---:|---:|---|
| Hợp pháp | 0,4924 | 0,4763–0,5001 | domain_length 0,4925 |
| Phishing | 0,5117 | 0,4918–0,5307 | risky_tld 0,5127 |

[AUC theo biến](kaggle-036/pilot_auc.csv) gần mức ngẫu nhiên cho bài toán nhận dạng đợt. Phép đo chỉ xét 28 biến số. Hai đợt có thể cùng mang thiên lệch thu thập. Chưa loại trừ khác biệt nhỏ hay dấu hiệu trong n-gram và HTML.

## Thiên lệch theo cấu trúc

[Tỷ lệ phishing trong từng nhóm](kaggle-036/cohorts.csv) tính bằng (TP + FN) / n. Các nhóm có thể giao nhau.

| Nhóm | Pilot | Fresh | Sai số AVG gộp đáng chú ý |
|---|---:|---:|---|
| HTTP gốc | 95,32% | 95,82% | 189 FP / 264 âm |
| HTTPS gốc | 46,81% | 46,01% | 1.628 FN / 9.512 dương |
| HTTPS ngoài gốc | 10,39% | 9,82% | 1.540 FN / 6.036 dương |
| Có query | 99,44% | 99,83% | 3 FP / 4 âm |
| Có subdomain | 18,09% | 17,18% | 1.837 FN / 9.980 dương |
| risky_tld=1 | 98,96% | 98,41% | 39 FP / 41 âm |

[Thống kê 28 biến](kaggle-036/feature_stats.csv) cho thấy path ngắn thường đi cùng nhãn phishing trong bộ này. Dùng độ dài path nguyên chiều làm điểm xếp hạng phishing cho AUC 0,1813 ở pilot và 0,1778 ở fresh. Đây là liên hệ mô tả, không chứng minh nguyên nhân hoặc hiệu quả của quy tắc trên web. Chỉ 4 âm có query nên không ngoại suy FPR.

## Trùng biểu diễn và nhãn

- [Đối chiếu](kaggle-036/labels.csv) theo nhóm và dấu vân tay gồm 28 biến cùng n-gram 022 sau chuẩn hóa. 89.816 hàng khớp duy nhất, 11 hàng có nhiều kết quả cùng nhãn. Không thiếu, xung đột hay sai khác với nhãn lưu ở 024. Đây là kiểm tra nhất quán với cùng nguồn, chưa xác minh nhãn thực địa.
- [Trùng lặp](kaggle-036/collisions.csv) có 782 tổ hợp số mang cả hai nhãn trên 2.840 hàng, một biểu diễn n-gram mang hai nhãn trên hai hàng. Kết hợp cả hai có 89.826 biểu diễn khác nhau, một cặp lặp cùng nhãn trong cùng nhóm, không thấy biểu diễn kết hợp trùng giữa các nhóm. 53 nhóm có cả hai nhãn trên 193 hàng. Không tự xóa, sửa nhãn hay đồng nhất trùng biểu diễn với trùng URL.

## Bước kế tiếp và tái lập

Đề xuất 037 kiểm kê nguồn độc lập có thông tin xuất xứ, cách gán nhãn, thời điểm và giấy phép. Ưu tiên âm HTTP gốc, có query hoặc đuôi miền bị gắn cờ và dương HTTPS ngoài gốc. Tách nguồn phát triển khỏi xác nhận Việt Nam đủ hai lớp trước khi dùng. Giữ mốc 90% làm mục tiêu nghiên cứu, tránh học đặc điểm nguồn.

[Spec](../docs/specs/training/003-b1-b3-lock/spec.md) và [plan](../docs/specs/training/003-b1-b3-lock/plan.md) 51c6f15, mã f679530. CPU riêng tư offline, script 219,72 giây, RAM đỉnh 3.900 MiB. Khớp SHA script tải lại, 20 hash chia nhóm, 5 hash x3 và độ phủ 035. Chạy `uv run --locked --group ml python -m phisingml.training.stage_036 JOB` với thư mục mới rồi `uvx kaggle kernels push -p JOB -t 1800`. Đổi tên log tải về thành kaggle-log.json và gọi summarize(Path("reports/kaggle-036")) từ phisingml.training.summary_031 để gộp CSV.
