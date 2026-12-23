# 068 · Bất đồng thương hiệu và ghép B3 cân bằng URL

Phase 5 · [Kế hoạch đăng ký trước](../docs/specs/training/003-b1-b3-lock/plan.md) · [Bàn giao 067](../docs/next_turn/2026-12-23-067-language-url.md) · [Bài học 067](../docs/rut_kinh_nghiem/2026-12-23-067-language-url.md)

**Giữ W25 gốc làm đối chứng.** W25 thêm cờ tiêu đề tăng Recall ở cả năm seed, trung bình 83,831% → 84,077%, FPR 1,796% → 1,772%. Đây là phương án phụ cần xác nhận thêm. Hai phương án chính không cải thiện đáng kể số mẫu bắt được. Chưa đạt mục tiêu 90%.

[Kaggle 154273233 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-brand-068/versions/1) COMPLETE · CPU offline 193,67 giây trong script, không có số liệu chi phí tiền tệ. Spec `d59d99c`, code `f314f41`. 241 kiểm thử đạt. Hash các split, ngưỡng và số đếm đối chứng khớp 067 theo fold.

## Thiết kế

- PhreshPhish pilot train, 10.889 hàng gồm 4.297 phishing và 6.592 lành. B3 riêng chấm 10.787 hàng đủ HTML, gồm 4.270 phishing và 6.517 lành. 102 hàng thiếu HTML dùng B1 dự phòng khi ghép. Không đánh giá lại B1 quốc tế hay Việt Nam. Không mở pilot validation, confirmation, nguồn dành cho 072 hoặc test cuối.
- Chia 8.590 nhóm sau nối DOM như 065–067. Năm seed × năm fold, mỗi hàng chỉ được chấm một lần mỗi seed. Trong mỗi fold dùng cùng điểm B1 pilot gốc cho mọi phương án. W25 ghép 25% B1 và 75% B3, W50 ghép đều. Giữ ngưỡng số theo seed và fold 047, B3 riêng 051. Ngưỡng cũ từng được chọn trên pilot nên không coi đây là xác nhận độc lập.
- So B3 gốc với bốn thay đổi riêng biệt. URL chỉ cân bằng khi học B3 theo 067, giữ calibration tự nhiên. Ba phương án thương hiệu thêm từng cờ hoặc cả hai vào B3 gốc, không áp trọng số URL. B1 022, B3 016 và schema sản phẩm giữ nguyên.
- [Bộ trích xuất](../phisingml/datasets/prepare_068.py) kiểm SHA sáu shard, hàm băm URL và HTML của từng hàng train. Chỉ chuyển hai cờ không nhãn lên Kaggle riêng tư. Đối chiếu từ nguyên sau NFKC và casefold với danh sách BRANDS cố định. Loại thương hiệu trùng nhãn chính của miền đăng ký. Cờ tiêu đề dùng title hoặc H1. Cờ lặp yêu cầu cùng tên ở ít nhất hai vùng trong title, H1, logo và footer. Lặp nhiều lần một vùng chỉ tính một lần. Không nhận dạng tên chưa biết, bí danh, tên viết cách hoặc quan hệ sở hữu giữa các miền.

## Độ phủ

| Cờ | Tổng | Phishing | Lành | Nhóm DOM |
|---|---:|---:|---:|---:|
| Tiêu đề | 663 | 304 | 359 | 542 |
| Lặp | 449 | 181 | 268 | 370 |
| Cả hai cùng bật | 420 | 180 | 240 | 341 |
| Ít nhất một | 692 | 305 | 387 | 571 |

Cả 692 trang đều đã có brand_claim_conflict_score > 0 trong 62 biến gốc. Hai cờ bổ sung vị trí và mức lặp trong tập 2.211 trang có tín hiệu cũ. Cờ lặp chỉ bổ sung 29 trang ngoài cờ tiêu đề, trong đó có một mẫu phishing. Một trang nhắc đến thương hiệu có thể là bài viết hoặc dịch vụ liên quan. Không dùng cờ làm luật chặn. [Bảng độ phủ](kaggle-068/coverage.csv).


## Kết quả ngoài fold

Số đếm trung bình mỗi seed trên cùng hàng. Δ so với đối chứng cùng tuyến. Cột cuối đếm số fold chạm hoặc vượt 2% FPR. Hai so sánh chính đăng ký trước là W25 với URL và W25 với cả hai cờ.

| Tuyến | B3 | Recall % | FPR % | TP | FN | FP | Δ TP | Δ FP | Fold ≥2% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B1 | — | 74.359 | 1.629 | 3195.2 | 1101.8 | 107.4 | +0.0 | +0.0 | 6/25 |
| B3 | Gốc | 81.321 | 1.780 | 3472.4 | 797.6 | 116.0 | +0.0 | +0.0 | 11/25 |
| B3 | Cân bằng URL | 81.541 | 1.602 | 3481.8 | 788.2 | 104.4 | +9.4 | -11.6 | 10/25 |
| B3 | Tiêu đề | 81.457 | 1.792 | 3478.2 | 791.8 | 116.8 | +5.8 | +0.8 | 11/25 |
| B3 | Lặp | 81.363 | 1.792 | 3474.2 | 795.8 | 116.8 | +1.8 | +0.8 | 11/25 |
| B3 | Cả hai | 81.672 | 1.792 | 3487.4 | 782.6 | 116.8 | +15.0 | +0.8 | 11/25 |
| W25 | Gốc | 83.831 | 1.796 | 3602.2 | 694.8 | 118.4 | +0.0 | +0.0 | 10/25 |
| W25 | Cân bằng URL | 83.481 | 1.581 | 3587.2 | 709.8 | 104.2 | -15.0 | -14.2 | 7/25 |
| W25 | Tiêu đề | 84.077 | 1.772 | 3612.8 | 684.2 | 116.8 | +10.6 | -1.6 | 10/25 |
| W25 | Lặp | 83.924 | 1.760 | 3606.2 | 690.8 | 116.0 | +4.0 | -2.4 | 10/25 |
| W25 | Cả hai | 83.849 | 1.781 | 3603.0 | 694.0 | 117.4 | +0.8 | -1.0 | 9/25 |
| W50 | Gốc | 83.328 | 1.793 | 3580.6 | 716.4 | 118.2 | +0.0 | +0.0 | 11/25 |
| W50 | Cân bằng URL | 83.118 | 1.584 | 3571.6 | 725.4 | 104.4 | -9.0 | -13.8 | 8/25 |
| W50 | Tiêu đề | 83.291 | 1.766 | 3579.0 | 718.0 | 116.4 | -1.6 | -1.8 | 11/25 |
| W50 | Lặp | 83.239 | 1.790 | 3576.8 | 720.2 | 118.0 | -3.8 | -0.2 | 11/25 |
| W50 | Cả hai | 83.402 | 1.726 | 3583.8 | 713.2 | 113.8 | +3.2 | -4.4 | 11/25 |

## Các quyết định thay đổi trên cùng mẫu

Mỗi ô là Δ TP / Δ FP so với W25 gốc. Δ FN bằng −Δ TP.

| Seed | Cân bằng URL | Tiêu đề | Lặp | Cả hai |
|---|---:|---:|---:|---:|
| 47 | −53 / −7 | +16 / +2 | +22 / −1 | +8 / +4 |
| 147 | −4 / −19 | +10 / −12 | −3 / −8 | +1 / −6 |
| 247 | −17 / −10 | +13 / +6 | +4 / +6 | −6 / +3 |
| 347 | −7 / −16 | +8 / 0 | +5 / −3 | +15 / +2 |
| 447 | +6 / −19 | +6 / −4 | −8 / −6 | −14 / −8 |

- **B1 gốc ghép B3 cân bằng URL.** B3 riêng khớp 067. W25 thu lại 51,2 TP nhưng mất 66,2 TP, giảm ròng 14,2 FP. HTTPS ngoài gốc tăng 29,2 TP và thêm 8,6 FP. HTTPS gốc giảm 41,6 TP và giảm 20,6 FP. Số fold FPR ≥2% hạ từ 10 xuống 7. Giữ làm mốc giảm báo nhầm, không chọn cho mục tiêu tăng Recall.
- **Cả hai cờ.** Trên các hàng bật ít nhất một cờ, W25 tăng 6,2 TP. Trên hàng có HTML không bật cờ mất 5,4 TP. HTTPS ngoài gốc tăng 5 TP, HTTPS gốc giảm 1 TP. Dù B3 riêng tăng 15 TP, W25 chỉ tăng 0,8 TP.
- **Cờ tiêu đề.** W25 phát hiện lại 49,4 mẫu nhưng mất 38,8 mẫu. Sửa 16,4 báo nhầm và thêm 14,8. Phần tăng ròng 10,6 TP gồm 7,4 ở nhóm có cờ tiêu đề và 3,2 ở nhóm không có cả hai cờ. HTTPS ngoài gốc tăng 9,4 TP, HTTPS gốc tăng 2 TP. Các lát giao nhau, không cộng chéo. FPR vẫn ≥2% ở 10/25 fold. Không có thay đổi trên 102 hàng dự phòng.
- Các cờ đều qua kiểm hằng và trùng cột trên learn ở 25 fold. Thêm cột có thể làm thay đổi cách CatBoost chia cây trên cả hàng không có cờ. Cùng năm seed dùng lại một tập, các chênh lệch nhỏ chưa cho thấy khả năng chuyển nguồn. Không có bằng chứng G2, không cập nhật mô hình triển khai.

## Tái lập

Dùng môi trường khóa nhóm ml. [Trích xuất](../phisingml/datasets/prepare_068.py) nhận thư mục sáu shard train đã kiểm và thư mục đầu ra mới. Đối chiếu [manifest](kaggle-068/brands068.json), lưu mảng cờ ở dataset riêng tư. Dựng bằng `uv run --locked --group ml python -m phisingml.training.stage_068 <thư_mục_mới>` và chạy trên Kaggle CPU riêng tư, giới hạn 1.800 giây. B1 chỉ fit một lần mỗi fold, dùng lại cho năm bản B3. Tổng 25 cặp LinearSVC và ExtraTrees, 125 CatBoost 180 vòng.

[SHA mã tải lại và tệp](kaggle-068/sha256.json) · [Cấu hình và revision](kaggle-068/hyperparameters.json) · [Split](kaggle-068/splits.csv) · [Tiến trình, loss](kaggle-068/history.csv) · [Log](kaggle-068/kaggle-log.json) · [Ngưỡng và fold](kaggle-068/folds.csv) · [Chỉ số, lát và thay đổi quyết định](kaggle-068/metrics.csv). AP là average precision.

069 ưu tiên khai thác mẫu khó bằng dự đoán ngoài nhóm tạo bên trong learn. So với W25 gốc và giữ nhánh cờ tiêu đề riêng. Không dùng lỗi held 068 làm danh sách huấn luyện.
