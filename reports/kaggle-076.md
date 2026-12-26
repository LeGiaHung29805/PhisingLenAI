# 076 · Vì sao báo nhầm tăng khi đổi nguồn?

Ngày 26/12/2026 · Phase 5 · experiment/ml-source-fpr-076 → develop. [Đăng ký 9fee6c6](../docs/specs/training/003-b1-b3-lock/plan.md#sc-076). [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-source-fpr-076/versions/1) · kernel 155194196 · COMPLETE · CPU, tắt mạng, 38,50 giây trong hàm chính. Không fit, không hiệu chuẩn, không thay ngưỡng. G2 mở, test đóng.

## Kết luận và giới hạn

Báo nhầm tập trung ở trang gốc và mô hình nhạy với cờ HTTPS. Tỷ lệ các kiểu URL thay đổi **không đủ** để giải thích mức tăng 075B nếu giữ nguyên tỷ lệ lỗi từng kiểu của pilot. Có dấu hiệu lệch ngay trong cùng kiểu URL. Chưa xác định được phần do cách thu trang, chọn miền, nội dung HTML, nhãn hay do lấy trung bình 25 mô hình ngoài nguồn so với dự đoán ngoài fold trong pilot.

**Kiểm tra số học bổ sung sau chạy** chỉ dùng số tổng hợp đã công bố ở [075B](kaggle-075b.md). Trong 3.396 trang hợp lệ đủ HTML có 114 HTTP và 3.282 HTTPS. Ngay cả nếu báo nhầm toàn bộ HTTP, để tạo ra trung bình 546,2 FP, W50 vẫn phải báo nhầm ít nhất (546,2 − 114) / 3.282 = **13,17% trang HTTPS**. Trong pilot, tỷ lệ cao nhất của hai nhóm HTTPS là 39,8 / 967 = 4,12%. Nếu giữ mức đó cho mọi trang HTTPS và cho phép sai toàn bộ HTTP, FPR chung tối đa chỉ 7,33%. Đây là cận mô tả có điều kiện trên các giá trị trung bình, không phải ước lượng xác suất quần thể hay phép xác nhận mới. Không đọc mẫu, điểm hoặc dự đoán riêng lẻ của CompPhish.

## 1. B1 quốc tế 022 khóa

| Nguồn phát triển | TP / FP / TN / FN | Recall | FPR | FPR đều nhóm |
|---|---|---:|---:|---:|
| PhreshPhish validation | 802 / 60 / 3030 / 108 | 88,13% | 1,94% | 2,06% |
| PhiUSIIL 017 | 48145 / 2152 / 117742 / 11132 | 81,22% | 1,79% | 1,80% |

Số đếm khớp 022 và 066. Cả 119.894 trang hợp lệ PhiUSIIL sau xử lý đều là HTTPS ở gốc. Nhóm tương ứng chỉ chiếm 535/3.090 trang hợp lệ PhreshPhish. FPR riêng nhóm lần lượt 1,79% và 5,79%. Chia thêm query và miền con thì phần giao còn 11,52% bên PhreshPhish. Độ phủ dưới 80% nên không suy rộng phép phân rã. B1 Việt Nam chưa có nguồn hai lớp mới, không có FPR mới.

[Thử đảo cờ số HTTPS](kaggle-076/sensitivity.csv) trên 535 trang HTTPS gốc hợp lệ của validation làm FP tăng từ 31 lên 416, TP trên 372 phishing cùng kiểu tăng từ 317 lên 372. Với 15 trang HTTP gốc hợp lệ, chiều ngược lại giảm FP từ 10 xuống 0 và giảm TP từ 244 xuống 176. Các biến còn lại giữ nguyên nên đây là phép đo độ nhạy của mô hình với một biến, không mô phỏng đổi giao thức thực tế. Không dùng làm quy tắc sửa đầu vào.

## 2. Pilot train PhreshPhish ngoài fold

10.787 trang đủ HTML, 6.517 hợp lệ và 4.270 phishing. Mỗi seed ghép dự đoán held từ 5 fold, báo trung bình 5 seed. B1 và B3 trong bảng là thành phần pilot của lượt 073. Hai artifact đơn 022 và 016 vẫn khóa. Ngưỡng 047 theo seed và fold.

| Tuyến | TP / FP / TN / FN trung bình | Recall | FPR | FPR đều nhóm | FP vượt ngưỡng hơn 0,10 |
|---|---|---:|---:|---:|---:|
| B1 fold | 3438,4 / 87 / 6430 / 831,6 | 80,52% | 1,33% | 1,34% | 43,6 |
| B3 pilot | 3437,8 / 128,4 / 6388,6 / 832,2 | 80,51% | 1,97% | 1,98% | 75,2 |
| W50 | 3627,8 / 96 / 6421 / 642,2 | 84,96% | 1,47% | 1,49% | 56,2 |
| W50 + 073 | 3651,6 / 89,6 / 6427,4 / 618,4 | 85,52% | 1,37% | 1,39% | 52,6 |

| W50 | Hợp lệ | FP trung bình | FPR | Recall |
|---|---:|---:|---:|---:|
| HTTP gốc | 26 | 18,2 | 70,00% | 99,42% |
| HTTP ngoài gốc | 56 | 9,2 | 16,43% | 97,71% |
| HTTPS gốc | 967 | 39,8 | 4,12% | 89,64% |
| HTTPS ngoài gốc | 5468 | 28,8 | 0,53% | 70,98% |

HTTP có quá ít âm để ước lượng ổn định. W50 có 39 trang hợp lệ bị báo nhầm cả 5 seed. Trong 96 FP trung bình, 26 vượt cả hai ngưỡng thành phần, 23,8 chỉ vượt B1, 31,2 chỉ vượt B3 và 15 không vượt ngưỡng riêng nào vì ngưỡng phối hợp khác. 56,2/96 vượt ngưỡng W50 trên 0,10. Chỉ xử lý vùng sát ngưỡng sẽ bỏ qua nhiều lỗi.

## 3. Thời gian và ngôn ngữ

- Trước và từ 01/06/2025, FPR W50 giảm 1,54% → 1,35% nhưng Recall giảm 89,20% → 75,93%. Chia lát theo ngày trong pilot chưa kiểm chứng dự báo tương lai.
- Tiếng Anh và ngôn ngữ khác đã biết có FPR W50 1,41% → 1,63%. Với 073 là 1,22% → 2,15%. 073 giảm trung bình 6,4 FP trên toàn pilot, nhưng tăng 4,8 FP ở nhóm khác tiếng Anh. Không đồng nhất nhóm này với tiếng Việt.
- Trong phần giao của 16 kiểu URL, chênh lệch khác tiếng Anh trừ tiếng Anh của W50 là +0,44 điểm %, gồm −0,16 do cơ cấu và +0,60 do sai khác trong nhóm. Với 073 tương ứng +1,08, −0,19 và +1,26 điểm %. Phần giao bao phủ 98,80% và 98,37% số âm. Không suy ra tác động nhân quả của ngôn ngữ.

Mã nhóm 4 ô theo thứ tự bảng từ 0 đến 3. Mã 16 ô bằng 4 × mã gốc + 2 × có query + có miền con. Giữ các ô có ít nhất 20 âm mỗi bên, chuẩn hóa lại tỷ trọng trong phần giao. Thành phần cơ cấu bằng tổng chênh lệch tỷ trọng nhân tỷ lệ lỗi trung bình hai bên. Thành phần trong nhóm bằng tổng chênh lệch tỷ lệ lỗi nhân tỷ trọng trung bình. FPR đều nhóm là trung bình FPR của các nhóm có âm.

## Bằng chứng và hướng cải thiện

[Log](kaggle-076/kaggle-log.json) · [Cấu hình](kaggle-076/config076.json) · [SHA](kaggle-076/sha256.json) · [100 dòng đối chiếu](kaggle-076/replay.csv) · [Chỉ số](kaggle-076/metrics.csv) · [Nhóm URL](kaggle-076/cells.csv) · [Phân rã](kaggle-076/effects.csv) · [Bất đồng](kaggle-076/paired.csv) · [Lặp lỗi](kaggle-076/repeat.csv).

Chạy module phisingml.training.stage_076 để dựng script. Chỉ gắn các đầu vào phát triển cũ, kernel 022 và kernel tái tạo train cũ. Kiểm SHA trọng số, 25 tập held và đối chiếu ngưỡng cùng số đếm. Không gắn job chấm hoặc dataset CompPhish. Không chọn ứng viên.

Phép thử cải thiện đề xuất trên train cũ là cân bằng riêng trang hợp lệ gốc trong fold học, có giới hạn trọng số và đối chứng trọng số cũ. Theo dõi đồng thời FPR trang gốc, Recall phishing HTTPS ngoài gốc, ngôn ngữ, thời gian và sai số theo nhóm. Cần đăng ký trước và giữ nguồn mới độc lập. Chưa chạy can thiệp, chưa có bằng chứng giảm FPR ngoài nguồn.
