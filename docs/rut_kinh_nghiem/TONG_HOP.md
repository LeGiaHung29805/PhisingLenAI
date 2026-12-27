# Sổ rủi ro ML sau 089

Đọc cùng [kiểm kê từng lượt](../../reports/kaggle-082/history.csv), [bàn giao](../next_turn/README.md) và [báo cáo 082](../../reports/kaggle-082.md). Mỗi khi thay đổi bằng chứng, cập nhật trạng thái và lượt kiểm tiếp.

| Lượt | Bài học và rủi ro | Quyết định hoặc kiểm tra |
|---|---|---|
| 001–005 | Trùng miền và thay phân phối làm FPR vượt ngân sách dù validation tốt. | Phân nhóm theo miền, báo riêng nguồn và chi phí. Giữ test đóng. |
| 006–016 | Cùng validation PhishVN đã được xem nhiều lần. Hostname thiếu scheme, ngưỡng giữa các lần chia không chuyển được mặc định. | Tách tuyến VN và ghi độ phủ, giữ 016. Không suy hiệu quả URL đầy đủ từ hostname. |
| 017–022 | Khác biệt path rỗng và / ảnh hưởng điểm. Nguồn chỉ phishing không đo được FPR. Hai mô hình có lỗi chung. | Giữ chuẩn hóa 020 và 022. Kiểm lớp và trùng miền trước xác nhận. |
| 023–028 | N-gram và trọng số nhạy cách chia. 028 đã yêu cầu tách cả calibration. | Giữ bốn vai trò riêng trong mỗi fold, kể cả khi ghép điểm. |
| 029–036 | Độ dài, path, HTTPS có thể đại diện nguồn. Nhóm ít mẫu làm tỷ lệ thiếu ổn định. | Báo cả mẫu số và thay đổi TP/FP. 085 kiểm lại theo nhóm. |
| 037–044 | Phần giao feature giữa PhishVN và PhreshPhish chỉ mô tả hostname. Cân bằng nguồn và calibration đổi đánh đổi. | Không coi .vn là nhãn hay nguồn độc lập. Kiểm chuyển nguồn riêng. |
| 045–051 | B1 và B3 bổ sung nhau nhưng ngưỡng nhạy fold. Bootstrap không loại hết FP. 57 nhóm FP và 327 FN đã được quan sát. | Giữ ngân sách 1,5% của 047 và danh sách 051 để chẩn đoán. Không dùng danh sách để huấn luyện. |
| 052–064 | Thiếu liên kết có thể do thu thập. Số liên kết và query liên quan độ phủ, chưa chứng minh quan hệ nhân quả. | Phân biệt thiếu HTML, thiếu đích và giá trị 0. Báo riêng coverage. |
| 065–070 | 065 cảnh báo đổi nhóm DOM phá độc lập với ngưỡng cũ. 070 nối thêm nhóm. Hard mining chỉ được dùng trong learn. | Đã xác nhận giao ở 082. 083 đo lại ROOT, số cũ chỉ để tham khảo. |
| 071–074 | Thêm HTML và tín hiệu văn bản chưa giải quyết hết FN HTTPS. Pilot đã được dùng để chọn hướng. | Không suy G2 từ pilot. Chưa mở giai đoạn mô hình ngôn ngữ. |
| 075, 075B, 076 | Dịch chuyển nguồn làm lộ rủi ro FPR. Nguồn đã chẩn đoán mất tính mới cho vòng chọn sau. | Cách ly CompPhish. Vẫn thiếu xác nhận VN độc lập đủ hai lớp đúng đầu vào. |
| 077–081 | ROOT, giảm ảnh hưởng HTTPS và ablation so trên cùng pilot. Có cả rủi ro chọn thích nghi lẫn giao tune cũ. | Giữ ROOT để nghiên cứu. Không gán mức chênh FPR cho một nguyên nhân. 084 so cặp, 085 kiểm bias. |
| 082 | 300 dấu vết vai trò khớp lịch sử. Cùng số fold vẫn có thể đổi thành viên. | Đã thêm kiểm tra mã và CI. 083 đã gọi trực tiếp trong job. Còn mở sai lệch do chọn cấu hình và thiếu nguồn mới. |
| [083](2026-12-27-083-root-nested.md) | 75 ngưỡng chọn lại. W50 đạt 5/5 seed nhưng chỉ 16/25 fold đạt cả hai mốc. FPR HTTPS gốc 3,62%, Recall HTTPS ngoài gốc 74,20%. | Không dùng ngưỡng trung bình hay học từ held. 084 so cặp theo nhóm, 085 kiểm bias. G2 còn mở. |
| [084](2026-12-27-084-root-paired.md) | Đổi ngưỡng tái hiện cả 1.228 thay đổi W50. 5 fold vượt trần thêm 80 FP, trong đó 43 HTTPS gốc. Khoảng chênh FPR chứa 0. | 085 tách sai lệch thành phần URL, tỷ lệ lỗi trong nhóm và lỗi lặp. Không học từ held. Lưu cả quyết định tune ở lần fit tiếp. |
| [085](2026-12-27-085-root-bias.md) | Chỉ 5/16 ô có ≥20 nhóm mỗi lớp. Đảo HTTPS đổi 18,61% quyết định W50. Có 179 phishing HTTPS ngoài gốc cả B1 và B3 cùng sai, W50 luôn cách ngưỡng trên 0,10. | Kiểm nguồn và bản chụp cùng thời điểm, tìm đối chứng mới hai lớp. Chưa đủ căn cứ quy cho một feature. Không dùng nhãn ngoài để chỉnh mô hình. Giữ ROOT 083 và test đóng. |
| [086](2026-12-27-086-root-misses.md) | 179 trang thuộc 80 nhóm. 10.889 nhãn khớp nguồn. 55 trang có trường nhạy cảm không gắn được form nhưng chỉ thuộc 7 nhóm. 79 trang chưa thấy đích gửi rõ. | Không đổi nhãn từ cụm văn bản. Cách ly target và lỗi held. Kiểm riêng trạng thái đích trên nhóm mới, chú ý đăng nhập hợp lệ. Chưa có bằng chứng hành vi sau khi chạy trang. G2 mở. |
| [087](2026-12-27-087-feature-audit.md) | Chỉ 7 cột cùng công thức, 5 cột gần nghĩa trùng thực nghiệm và 5 cột hằng. F70 lệch B35 trên 162 trang. F40, F59, F61 thay đổi theo đợt. Không quy cờ khác miền là phishing hoặc coi bản sao số đo là thêm bằng chứng. | 088 tách trạng thái đích của đúng form và đo FP đăng nhập hợp lệ. Giữ Phish360 riêng đến khi rõ quyền, thời điểm và trùng nhóm. |
| [088](2026-12-27-088-form-destination.md) | Tín hiệu hostname rộng hơn cờ form nhạy cảm. Lợi ích F70 giảm từ 4 TP còn 1 khi không tính nhóm lớn nhất, tăng 5,2 TP ở đợt sớm và giảm 1,2 ở đợt muộn. Khoảng bootstrap chênh Recall đi qua 0. Không thể khẳng định hiệu quả bền. | 089 kiểm riêng vùng thương hiệu trên cùng nhóm, không ghép các cờ form vào mô hình gốc. |
| [089](2026-12-27-089-brand-regions.md) | Dấu hiệu thương hiệu khác trong title hoặc H1 tăng TP W50 ở 4/5 seed, trong khi B3 riêng giảm Recall còn 79,22%. Khoảng 95% chênh Recall W50 từ −0,047 đến +0,343 điểm phần trăm. Hiệu quả khác theo tuyến, chưa chứng minh lợi ích độc lập. | 090 kiểm đích và nội dung tĩnh. Giữ nguyên tám tổ hợp 091 đã đăng ký ở aca54f7, không thay bằng cột đứng đầu. |
