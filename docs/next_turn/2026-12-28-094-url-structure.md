# 094 · Bàn giao · Cấu trúc URL và Recall B3, W50

Phase 5 · `experiment/ml-url-structure-094` → `develop` · [Kaggle 155746997 v1 COMPLETE](https://www.kaggle.com/code/thomastedison/phisinglenai-url-structure-094/versions/1) · [Báo cáo](../../reports/kaggle-094.md) · [Hash](../../reports/kaggle-094/sha256.json) · [Bài học](../rut_kinh_nghiem/2026-12-28-094-url-structure.md) · [Kế hoạch](../specs/training/003-b1-b3-lock/plan.md#sc-094)

Đọc đủ 94 cặp 001–093 gồm 075B, hai mục lục và sổ rủi ro. Kế thừa 093 tại `0079530`, khóa kế hoạch `8226bc6`, script `a3fac9a`. Kaggle CPU riêng tư 360,84 giây. Một lần tái tạo B1 ROOT 083, 25 hiệu chuẩn B1, 325 lần fit B3 và 975 ngưỡng. OOO khớp TP/FP/TN/FN trên tune và held của 093 qua 25 fold. 389 kiểm thử đạt.

## Hai mốc phải giữ riêng

1. W50 toàn pilot 083 **86,27% Recall / 1,40% FPR** trên 10.889 trang. Khi chỉ xét phần 3.704 trang muộn theo cách chia nhóm 091, W50 đạt 77,89% / 1,28%.
2. [Lượt 094](../../reports/kaggle-094/summary.csv) tính riêng 3.704 trang muộn với cal và tune cũ. OOO B3 61,52% / 1,18%, W50 75,66% / 1,48%. B1 ROOT 69,89% / 1,10% không đổi giữa các phương án. Chỉ B3 OOO thuần thời gian. Chưa có chứng cứ thời gian cho toàn pool B1. Chưa đo lại B1 Việt Nam.

FREE thay nguyên nhóm, khớp số trang mỗi nhãn. B3 66,38% / 1,10%, W50 76,01% / 1,31%. BOTH khớp thêm cả giao thức và trạng thái gốc. B3 66,21% / 1,03%, W50 75,40% / 1,26%. [BOTH trừ FREE](../../reports/kaggle-094/contrasts.csv) cho Δ Recall B3 −0,17 điểm với khoảng 95% chứa 0. W50 giảm 0,61 điểm, khoảng từ −0,90 đến −0,27. SCHEME đạt W50 76,23% / 1,30% nhưng 7/75 lượt fold vi phạm và chưa tăng Recall ổn định.

## Lượt tiếp

Lượt sau nên đo vì sao B3 tăng TP nhưng W50 hưởng lợi ít. Trên cùng phân hoạch 094, tái tạo OOO và FREE, giữ nguyên B1 và cách chọn ngưỡng. Đếm riêng các ca B3 phát hiện thêm mà B1 đã bắt, các ca cả hai trước đó bỏ sót và số ca W50 thực sự đổi quyết định. Tách biến động điểm khỏi dịch chuyển ngưỡng bằng phân tích biên điểm trên tune và held sau khóa. Phân tầng HTTPS gốc và ngoài gốc, kiểm ảnh hưởng nhóm lớn. Chỉ báo thống kê tổng hợp. Không dùng ID lỗi, chọn trọng số hay chỉnh ngưỡng theo held.

Đọc lại cả hai bộ nhật ký gồm 094, chạy history_082, report_087, gate_092, report_093 và `uv run --locked --group ml python -m phisingml.training.report_094 --check`. Giữ 016/020/022, ROOT 083 và 047 làm tham chiếu lịch sử. Giữ validation, xác nhận và test đóng, không dùng CompPhish. Chưa G2. T019, F9104, F9204 mở. Rà lại xung đột kế thừa ở `.gitattributes` và hai nhật ký 003 trước tích hợp.
