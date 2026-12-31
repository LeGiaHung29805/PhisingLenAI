# Training 002 · Quy mô dữ liệu B1 quốc tế

[Plan](plan.md) · [Tasks](tasks.md) · [Bài học 010](../../../rut_kinh_nghiem/2026-12-20-010-b1-confirmation.md)

## Mục tiêu

Đo tác động của số mẫu fit đối với B1 chỉ dùng URL. Giữ kiến trúc 008, seed 42 và phần cứng CPU Kaggle. Mốc pilot từng có 10.889 mẫu fit. Mục tiêu tiếp theo là 50.000, 100.000 và toàn bộ phần train đủ điều kiện. Báo số thực sau cách ly và loại trùng, không bù bằng lặp mẫu. Nếu phần fit nhỏ hơn mốc, ghi thiếu và vẫn chạy toàn bộ phần hợp lệ.

## Điều kiện

- Nguồn PhreshPhish theo revision và giấy phép ở Training 001. Chỉ lấy các shard train. Giữ test nội bộ và test tác giả đóng. Chỉ dùng chỉ mục chống trùng đã có cho test.
- Không dùng lại nhóm xác nhận 004 hoặc 010, không điều chỉnh theo lỗi từng mẫu xác nhận. Khóa một bộ chia dùng chung cho toàn thí nghiệm. Fit từ đầu cho từng mốc, không học thêm trên calibration hoặc validation.
- Chọn duy nhất một ứng viên trước khi chấm xác nhận. Yêu cầu recall ≥ 80% và FPR < 2% theo số đếm trên xác nhận mới. Báo khoảng tin cậy theo nhóm và chi phí. Nếu sai điều kiện, giữ nhánh riêng. Không suy rộng kết quả sang B1 Việt Nam, B3 hoặc G2.
- Hướng Việt Nam T019 của [Training 001](../001-ml-ablation-selection/tasks.md) vẫn mở. Không coi URL có giao diện tiếng Việt là bằng chứng đủ về thị trường mục tiêu.
