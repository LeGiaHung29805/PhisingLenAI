# 082 · Tổng kiểm toán 001–081

**Phase 5, G2 còn mở.** Không dùng điểm có giao với tune cũ để nghiệm thu. Giữ ROOT, baseline B1 022, B3 016, mốc 051 và bảng 047 lịch sử. Không fit, không chấm mô hình, không đổi nhãn, không mở test hay xác nhận, không nạp CompPhish.

## Phạm vi bằng chứng

- Đọc hai chỉ mục và 82 cặp nhật ký gồm 075B. Khôi phục 003 và 012–015 từ Git, sửa liên kết đến báo cáo theo commit. [Kiểm kê](kaggle-082/history.csv) ghi đường dẫn, SHA chuẩn LF và commit khôi phục. [Sổ rủi ro](../docs/rut_kinh_nghiem/TONG_HOP.md) nối kết luận với hành động.
- 49 lượt có manifest, 554 tệp khớp, gồm các thư mục phụ 058, 066, 071. Trên Windows 423 khớp trực tiếp và 131 khớp sau chuẩn hóa CRLF thành LF. 33 lượt còn lại không có manifest dạng này. Kiểm toàn vẹn tệp không xác thực tính đúng của mô hình. Với 075B chỉ kiểm tài liệu và tính toàn vẹn tệp lưu trữ.
- [Kaggle v1](https://www.kaggle.com/code/thomastedison/phisinglenai-split-audit-082/versions/1) · ID 155266918 · COMPLETE · CPU · spec 7d32ac6 · [log](kaggle-082/kaggle-log.json) · [SHA](kaggle-082/sha256.json) · [cấu hình](kaggle-082/config082.json). Phần kiểm tra mất 5,682 giây. Script kéo về khớp bản dựng sau chuẩn hóa LF.
- Chỉ dựng lại phép chia trên 10.889 mẫu train của pilot theo revision và split đã khóa. ID lịch sử dựa trên chỉ số trong bản dữ liệu cố định. Không so ID đó giữa các revision. 5 seed × 5 fold × 3 cách gộp. Mỗi mẫu thuộc held đúng một lần mỗi seed cho mỗi cách chia. Cả 300 SHA vai trò khớp các bảng 047, 065 grouped và 073. Kiểm tra nhóm trong từng phép chia đạt. Không tái chạy huấn luyện 81 lượt.

## Khi nào mất tính độc lập với 047?

Đối chiếu held với tune 047 cùng seed và fold. Mỗi dòng cộng 54.445 lượt đánh giá, trong đó 53.935 đủ HTML. Cột cùng nhóm bao gồm giao trực tiếp. Không cộng hai cột và không coi lượt lặp là website mới.

| Phép chia | Nhóm | Fold giữ cả 4 vai trò | Giao trực tiếp | Cùng nhóm | Trực tiếp đủ HTML | Cùng nhóm đủ HTML |
|---|---:|---:|---:|---:|---:|---:|
| 047 gốc | 9.169 | 25/25 | 0 | 0 | 0 | 0 |
| 065 gộp DOM | 8.590 | 0/25 | 5.310 | 7.961 | 5.261 | 7.912 |
| 070–073 thêm bridge | 8.321 | 0/25 | 5.457 | 10.143 | 5.404 | 10.086 |

[Chi tiết fold](kaggle-082/overlap.csv) · [Dấu vết](kaggle-082/proofs.json) · [Đối chiếu 081](kaggle-081/splits.csv). Giao trực tiếp từ 184 đến 267 mỗi fold DOM và 162 đến 434 khi thêm bridge. Cả 25 fold bridge khớp 081 về số mẫu, đủ HTML, giao trực tiếp và cùng nhóm.

[065](kaggle-065.md) đã giới hạn phép thử gộp DOM ở phân tích độ nhạy. Phép chia gốc trong cùng lượt vẫn tách biệt với tune 047. Khi mang ngưỡng cũ sang cách chia mới, nhãn từng tham gia chọn ngưỡng có thể xuất hiện trong held. Số giao đo phạm vi tiếp xúc, chưa đo mức thay đổi Recall/FPR. Không có căn cứ kết luận mọi mô hình đã fit trên held hoặc test bị mở.

## Phòng tái diễn

[Kiểm tra runtime](../phisingml/training/leakage_guard.py) và [CI](../phisingml/training/history_082.py) theo [hướng dẫn](../phisingml/training/README.md#kiểm-tra-chống-leakage). Kiểm thử dùng ngưỡng giả lập và thành viên thực để bác bỏ cả 50 lần chuyển từ gốc sang DOM hoặc bridge. 047 thiếu bằng chứng model và calibration theo chuẩn mới, không cấp lại chứng nhận hồi tố.

[083–085](../docs/specs/training/003-b1-b3-lock/plan.md#sc-083) sẽ lần lượt đo lại ROOT, so cặp và kiểm thiên lệch. Vẫn cần một nguồn chưa dùng để lựa chọn. Kiểm tra SHA không chứng minh mã thực sự chỉ học từ learn, hoặc loại trừ trùng lặp ngoài thuật toán gộp nhóm.
