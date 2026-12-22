# 058 · Kiểm soát thiên lệch theo HTTPS và cấu trúc URL

**Giữ cách học gốc.** Cân bằng một phần trọng số học B1 giảm hai loại lỗi ưu tiên, nhưng chuyển một phần lỗi sang nhóm khác. Với 25/75, Recall tổng giảm 0,070 điểm phần trăm. Bốn fold vượt ngân sách 1,5% trên phần chọn ngưỡng khi áp dụng nguyên giá trị 047. Không đạt tiêu chí đổi trọng số đã đăng ký.

[Kaggle 154131814 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-url-bias-058/versions/1) · [Đối chiếu v2](https://www.kaggle.com/code/thomastedison/phisinglenai-url-bias-058/versions/2) · [Log](kaggle-058/kaggle-log.json) · [Cấu hình](kaggle-058/hyperparameters.json) · [SHA](kaggle-058/sha256.json) · [Lịch sử](kaggle-058/history.csv)

## Cùng ngưỡng, cùng B3, chỉ đổi cách học B1

Mỗi seed chấm ngoài fold 4.297 phishing và 6.592 hàng hợp pháp. Trung bình năm seed trên cùng dữ liệu phát triển, không gộp thành năm mẫu độc lập. Ngân sách 1,5% dùng khi chọn ngưỡng ở 047. Giữ nguyên ngưỡng số nên hiệu năng của bản thử có thể vượt ngân sách này. Vi phạm trên phần chấm xét theo mốc 2%.

| Tuyến | Trọng số | Recall | FPR | Fold chọn ngưỡng ≥1,5% | Fold chấm ≥2% |
|---|---|---:|---:|---:|---:|
| B1 | Gốc | 74,68% | 1,465% | 0/25 | 4/25 |
| B1 | Cân bằng | 75,03% | 1,417% | 11/25 | 2/25 |
| 25/75 | Gốc | 84,22% | 1,632% | 0/25 | 6/25 |
| 25/75 | Cân bằng | 84,15% | 1,602% | 4/25 | 5/25 |
| 50/50 | Gốc | 83,83% | 1,620% | 0/25 | 5/25 |
| 50/50 | Cân bằng | 83,82% | 1,538% | 9/25 | 5/25 |

[Tổng hợp](kaggle-058/summary.csv) · [Từng seed](kaggle-058/metrics.csv) · [Từng fold](kaggle-058/folds.csv) · [Trọng số](kaggle-058/weights.csv) · [Chia nhóm](kaggle-058/splits.csv)

## Lỗi dịch chuyển ở đâu?

Bảng cho 25/75, quy ước gốc là path dài một ký tự sau chuẩn hóa 020. Số lượng là hàng mỗi seed. Các cột cuối tính thay đổi số lần dự đoán trên cả năm seed, dấu dương nghĩa là tăng.

| Nhóm | Phishing / hợp pháp | Recall gốc → thử | FPR gốc → thử | Δ TP | Δ FP |
|---|---:|---:|---:|---:|---:|
| HTTPS ngoài gốc | 1.585 / 5.531 | 69,11% → 69,46% | 0,568% → 0,622% | +28 | +15 |
| HTTPS gốc | 1.707 / 979 | 89,83% → 89,40% | 4,985% → 4,740% | −37 | −12 |
| HTTP ngoài gốc | 279 / 56 | 96,99% → 96,92% | 12,86% → 12,50% | −1 | −1 |
| HTTP gốc | 726 / 26 | 99,12% → 98,98% | 77,69% → 68,46% | −5 | −12 |

HTTP gốc chỉ có 26 hàng hợp pháp thuộc 26 nhóm. Tổng 89 FP trên 130 lượt chấm lại không đại diện 130 website riêng. Nhóm này chỉ chiếm 0,39% số âm, nên FPR tổng thấp vẫn che khuất vấn đề. Cấu hình 50/50 cũng tăng 105 TP HTTPS ngoài gốc nhưng mất 91 TP HTTPS gốc và 17 TP HTTP. B1 riêng tăng 74 TP và giảm 16 FP, vẫn dưới mục tiêu Recall 80%.

[Theo cấu trúc](kaggle-058/by_structure.csv) · [Số đếm từng seed](kaggle-058/slices.csv) · [Đổi quyết định ghép cặp](kaggle-058/changes.csv)

## Khi so các URL có cấu trúc tương đồng

[Ghép tầng](kaggle-058/matched.csv) riêng theo nhãn. Mỗi tầng có trọng số bằng số hàng bên ít hơn. Chỉ so nơi có cả hai phía, nên tỷ lệ sau ghép khác tỷ lệ toàn tập.

- Giữ tương đồng độ dài và độ sâu path, độ dài hostname, có query, subdomain và HTML. Bao phủ 1.002/1.005 phishing HTTP và 3.077/3.292 phishing HTTPS. Tỷ lệ bỏ sót 25/75 gốc là 1,78% với HTTP và 18,26% với HTTPS. Sau cân bằng là 1,92% và 18,50%. Chênh lệch vẫn còn.
- Với hàng hợp pháp, ghép được 81/82 HTTP và 5.167/6.510 HTTPS. FPR HTTP và HTTPS sau ghép giảm từ 32,59% và 1,72% xuống 29,38% và 1,62%. Khối lượng ghép hiệu dụng theo quy tắc lấy phía nhỏ hơn chỉ là 81 hàng mỗi bên.
- Giữ cùng giao thức, độ dài hostname, query, subdomain và HTML. Tỷ lệ bỏ sót ngoài gốc cao hơn gốc 18,81 điểm phần trăm ở đối chứng và 18,13 điểm sau cân bằng. Đây là liên hệ có điều kiện. Phép thử chưa tách tác động của nguồn thu thập, nội dung trang hoặc từng đặc trưng.

## Tái lập

Đăng ký 6d0bdc0. Dùng stage_058 để đóng gói Kaggle CPU riêng tư offline, report_058 để tổng hợp. Chỉ tính hệ số cân bằng từ phần học theo kế hoạch. Khớp nhóm ngoài fold, học lại bản đối chứng, dùng chung điểm B3 trong từng fold. Không đổi artifact 022, B3 016 hay ngưỡng 047. Chưa đánh giá Việt Nam hoặc G2. Giữ pilot validation, confirmation và test đóng.

### Đối chiếu ranh giới quyết định

Kaggle v1 (bf21c49, 150,12 giây) và v2 (d1a5138, 176,84 giây) đều COMPLETE, không có số liệu phí. [Bằng chứng v1](kaggle-058/v1/sha256.json) và [kiểm sai số v2](kaggle-058/boundary.csv). Cả hai dùng đúng 75 hằng số của 047 cho quyết định chính. V1 có 40/75 dòng chọn ngưỡng gốc giảm một TP so với 047. V2 đo thêm ngưỡng khi phát lại quy tắc trong bộ nhớ, lệch tối đa 6,51 × 10⁻¹⁴ so với hằng số. Điều này làm đổi đúng một quyết định dương sát ngưỡng trong 41/75 dòng chọn ngưỡng v2, không đổi FP và không đổi bất kỳ quyết định chấm nào của đối chứng. Phát lại quy tắc khớp số TP và FP chọn ngưỡng 047. Không dùng dung sai khi phân loại. Số đếm chấm của hai lần chạy khớp nhau ở cả cấu hình gốc và thử.
