# 060 · Đối chứng điều hướng và biểu mẫu

**Navigation tốt nhất trên toàn tập, chưa đủ điều kiện thay bản gốc.** Với W25, Recall tăng 0,642 điểm phần trăm, FPR giảm 0,115 điểm. Cả năm seed đều tăng Recall. Có 9/25 fold tune không giữ ngân sách 1,5% khi dùng ngưỡng số cũ. Cả gốc và Navigation có 6/25 fold held chạm hoặc vượt 2%. Không ứng viên nào qua đủ điều kiện đã đăng ký.

[Kaggle 154140672 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-dom-ablation-060/versions/1) COMPLETE · [Log](kaggle-060/kaggle-log.json) · [Cấu hình](kaggle-060/hyperparameters.json) · [Lịch sử fit](kaggle-060/history.csv) · [SHA-256](kaggle-060/sha256.json) · [Đăng ký trước](../docs/specs/training/003-b1-b3-lock/plan.md)

## Hiệu năng ngoài fold

Trung bình trên năm lần chia cùng tập pilot train. B3 chấm 4.270 phishing và 6.517 trang hợp pháp có HTML. B1 và hai tuyến kết hợp chấm 4.297 phishing và 6.592 trang hợp pháp, dùng B1 khi thiếu HTML. W25 và W50 dành lần lượt 25% và 50% trọng số cho B1. Hai cột cuối đếm số fold vi phạm trong 25 fold. Tune dùng mốc ≥1,5% và held dùng ≥2%.

| Tuyến | DOM | Recall | FPR | Precision | F1-macro | Tune | Held |
|---|---|---|---|---|---|---|---|
| B1 | Gốc | 74,685% | 1,465% | 97,085% | 88,031% | 0 | 4 |
| B3 | Gốc | 81,799% | 1,623% | 97,061% | 91,168% | 0 | 5 |
| B3 | Navigation | 82,932% | 1,507% | 97,303% | 91,746% | 9 | 5 |
| B3 | Form | 81,827% | 1,688% | 96,948% | 91,140% | 8 | 7 |
| B3 | Combined | 82,511% | 1,587% | 97,151% | 91,509% | 6 | 5 |
| W25 | Gốc | 84,222% | 1,632% | 97,113% | 92,249% | 0 | 6 |
| W25 | Navigation | 84,864% | 1,517% | 97,332% | 92,603% | 9 | 6 |
| W25 | Form | 84,007% | 1,614% | 97,137% | 92,165% | 13 | 6 |
| W25 | Combined | 84,724% | 1,556% | 97,260% | 92,517% | 8 | 7 |
| W50 | Gốc | 83,831% | 1,620% | 97,121% | 92,083% | 0 | 5 |
| W50 | Navigation | 84,263% | 1,553% | 97,250% | 92,316% | 10 | 6 |
| W50 | Form | 83,793% | 1,626% | 97,109% | 92,063% | 10 | 6 |
| W50 | Combined | 84,156% | 1,550% | 97,253% | 92,271% | 9 | 6 |

[Theo seed](kaggle-060/metrics.csv) · [Theo fold](kaggle-060/folds.csv) · [Tổng hợp](kaggle-060/summary.csv). B1 Việt Nam không được chấm trong lượt này.

## Bốn nhóm URL

Mỗi ô là Recall / FPR trung bình ngoài fold. Path là đường dẫn ngoài gốc sau chuẩn 020. [Số đếm và thay đổi ghép cặp](kaggle-060/slices.csv).

| Tuyến | DOM | HTTP-path | HTTP-gốc | HTTPS-path | HTTPS-gốc |
|---|---|---|---|---|---|
| B3 | Gốc | 93,692% / 10,000% | 97,978% / 63,846% | 65,898% / 0,596% | 87,663% / 5,274% |
| B3 | Navigation | 94,122% / 7,857% | 98,033% / 53,846% | 68,166% / 0,523% | 88,323% / 5,295% |
| B3 | Form | 94,695% / 8,929% | 98,144% / 63,846% | 65,312% / 0,666% | 88,040% / 5,377% |
| B3 | Combined | 93,835% / 7,857% | 98,061% / 55,385% | 67,057% / 0,607% | 88,323% / 5,315% |
| W25 | Gốc | 96,989% / 12,857% | 99,118% / 77,692% | 69,110% / 0,568% | 89,830% / 4,985% |
| W25 | Navigation | 97,204% / 13,929% | 99,063% / 68,462% | 70,511% / 0,510% | 90,135% / 4,719% |
| W25 | Form | 97,061% / 13,929% | 99,394% / 76,923% | 68,215% / 0,589% | 89,994% / 4,699% |
| W25 | Combined | 96,846% / 12,500% | 99,311% / 69,231% | 70,032% / 0,542% | 90,182% / 4,862% |
| W50 | Gốc | 98,280% / 22,857% | 99,559% / 83,077% | 69,274% / 0,550% | 88,295% / 4,290% |
| W50 | Navigation | 98,638% / 22,143% | 99,614% / 80,769% | 70,069% / 0,495% | 88,565% / 4,249% |
| W50 | Form | 98,423% / 21,786% | 99,614% / 82,308% | 69,009% / 0,560% | 88,401% / 4,351% |
| W50 | Combined | 98,566% / 20,714% | 99,642% / 81,538% | 69,792% / 0,528% | 88,553% / 4,106% |

## Lỗi chung 051

B1 và B3 gốc độc lập cùng bỏ sót lần lượt 523, 483, 526, 499 và 496 hàng phishing đủ HTML. Cột chung tính số bắt được trung bình trên nhóm thay đổi theo seed. Các cột khác chỉ xét 327 hàng thuộc 206 nhóm bị cả hai bỏ sót trong cả năm seed. Tuyến kết hợp gốc đã phát hiện một phần dù hai điểm riêng đều dưới ngưỡng riêng. Các cột ≥1, ≥3 và 5 đếm hàng duy nhất, lồng nhau.

| Tuyến | DOM | Chung/seed | TB/327 | ≥1 | ≥3 | 5 |
|---|---|---|---|---|---|---|
| B3 | Gốc | 0.0 | 0.0 | 0 | 0 | 0 |
| B3 | Navigation | 51.6 | 14.0 | 38 | 9 | 3 |
| B3 | Form | 26.8 | 5.0 | 19 | 1 | 0 |
| B3 | Combined | 51.8 | 15.4 | 37 | 10 | 4 |
| W25 | Gốc | 28.4 | 5.0 | 21 | 0 | 0 |
| W25 | Navigation | 57.4 | 14.2 | 36 | 11 | 0 |
| W25 | Form | 38.6 | 6.4 | 25 | 1 | 0 |
| W25 | Combined | 57.6 | 16.2 | 40 | 12 | 1 |
| W50 | Gốc | 43.2 | 7.8 | 28 | 2 | 0 |
| W50 | Navigation | 58.6 | 14.6 | 39 | 10 | 0 |
| W50 | Form | 49.8 | 9.0 | 32 | 1 | 0 |
| W50 | Combined | 59.8 | 15.2 | 42 | 8 | 0 |

[Theo seed](kaggle-060/misses.csv) · [Tần suất](kaggle-060/repeated.csv). Cell −1 là tổng, 0–3 theo thứ tự bốn cột URL trên. Nhóm lỗi chỉ dùng sau dự đoán, có thiên lệch do chọn theo lỗi của bản gốc.

## Đánh đổi của W25

Bốn cột thay đổi đầu tính trung bình mỗi seed trên toàn tập so với W25 gốc. Hai cột cuối là tổng qua năm lần chấm, có lặp hàng.

| DOM | Cứu-TP | Mất-TP | Sửa-FP | Thêm-FP | FP-HTTP-gốc | FN-HTTPS-path |
|---|---|---|---|---|---|---|
| Gốc | 0.0 | 0.0 | 0.0 | 0.0 | 101 | 2448 |
| Navigation | 77.4 | 49.8 | 25.6 | 18.0 | 89 | 2337 |
| Form | 43.2 | 52.4 | 11.8 | 10.6 | 100 | 2519 |
| Combined | 76.0 | 54.4 | 24.4 | 19.4 | 90 | 2375 |

Navigation cứu ròng 27,6 phishing mỗi lần chia, trong đó 22,2 đến từ HTTPS ngoài gốc. Trên HTTP gốc, FPR giảm từ 77,69% xuống 68,46% nhưng chỉ có 26 hàng hợp pháp. HTTP ngoài gốc tăng từ 12,86% lên 13,93% trên 56 hàng hợp pháp. FPR tổng bị chi phối bởi 5.531 hàng hợp pháp HTTPS ngoài gốc. Chưa thể suy rộng sang nguồn khác.

Combined trên W25 bắt được trung bình 16,2/327 mẫu khó, cao hơn Navigation (14,2) nhưng mất nhiều TP hơn trên toàn tập. Chỉ một mẫu được Combined phát hiện cả năm lần. Form riêng giảm Recall W25. Không suy ra một biến cụ thể là nguyên nhân từ phép thử theo khối.

## Tái lập

Phase 5, SC-060, đăng ký 0a8a2f4, code 4f22313. Kaggle CPU offline 176.9 giây tính trong script. 25 lần chia theo nhóm, 25 lần fit B1 dùng chung, 100 lần fit CatBoost × 180 vòng và hiệu chuẩn Platt trên cal riêng. [Hash từng phần](kaggle-060/splits.csv). Dùng ngưỡng số 047 cho B1 và hai tuyến kết hợp, 051 cho B3 riêng. Không chọn lại ngưỡng. PhreshPhish revision `eca603e0ecd4f698f8d4d226c088659e72681239`, split `080de39e8d7bec7fd3bb0e507c21fcbc85fcb548d4b1f3142b20105f2c444d44`. Ma trận 059 `9aaabb84ab04dfdeca80a0109b7a46bc5ccbebcc404ff9011704809f5fcc7171` khớp chữ ký hàng. Các cột hằng và trùng chỉ lọc trên learn đủ HTML. Danh sách thực dùng nằm trong history.csv.

Đóng gói bằng `uv run --locked --group ml python -m phisingml.training.stage_060 <thư-mục-mới>`. Sau khi lấy CSV từ Kaggle, chạy `uv run --locked --group ml python -m phisingml.training.summary_060`. Không xuất weights. Giữ B1 022, B3 016, ngưỡng 047. Pilot validation, confirmation và test đóng. Chưa có bằng chứng G2.
