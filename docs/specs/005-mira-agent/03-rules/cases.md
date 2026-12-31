# Phân xử khi nhiều luật cùng đúng

[Luật gốc và phép tính](spec.md) · [Tách sự việc](../02-evidence/session.md) · [Mẫu người dùng](../06-experience/replies.md)

Đầu vào là trạng thái sau xác nhận. Đầu ra gồm hành động chính, bước bảo vệ bổ sung tương thích, mã luật, tập căn cứ tối thiểu, lý do dừng và phần phải gỡ khi sửa. Mã kỹ thuật chỉ vào biên nhận vận hành.

## Cách tính

1. Dựng từng trường đúng phiên, người, việc, đối tượng và thời điểm. Bản sửa đã xác nhận thay bản trước. Nếu hai trường khác nhau vẫn trái nghĩa thì cách ly khỏi mọi phép tính có sử dụng chúng.
2. Duyệt L01–L14 trên từng việc độc lập. Ghi mọi luật có căn cứ để giữ hành động khẩn thứ hai. Chọn hành động ưu tiên cao nhất rồi lấy mã nhỏ hơn khi hòa. Không cho lời nhắc phòng ngừa thay thế xử lý sau sự cố.
3. Bước phụ chỉ tồn tại khi có căn cứ độc lập và tương thích với bước chính. Tránh hai câu cùng nghĩa. Nếu có hai vụ, nêu rõ hành động dành cho khoản nào. Tách việc làm ngay và việc sau khi đã an toàn.
4. Không tăng P1 hoặc mức khẩn chỉ vì có nhiều thẻ tương tự. Xóa hoặc sửa thì tính lại từ đầu, đối chiếu phiên bản trước khi hiển thị.
5. Khi có L01–L09, trả bước bảo vệ ngay, dừng câu chủ động và chặn gửi ngoài. Vẫn nhận sửa, rút theo quyền. Nếu không đủ điều kiện, kiểm trần và ích lợi câu tiếp theo. Không suy ra an toàn từ luật không kích hoạt.

## Cặp kiểm độc lập

| Mã | Điều kiện đã xác nhận | Kết quả tối thiểu | Chỉ đổi một ý |
|---|---|---|---|
| P01 | Q03.READ, chưa gửi | L04, không đọc mã | Thêm Q14.DONE thì L01 đứng trước, ngừng dùng mẫu “nếu chưa gửi” |
| P02 | Q46.VIEW, không điều khiển | L10, xét thông tin đã lộ | Đổi ACCESS_GIVEN thì L02, không chờ KB |
| P03 | Q43.PART_PAID và Q44.CHANGED cùng khoản | L03, bảo vệ giao dịch đã có | Chuyển Q44 sang việc khác thì không đủ L03 ở khoản cũ |
| P04 | Q13.NOT_DONE và Q43.FULL cùng khoản, cùng thời điểm | Cách ly hai trường, không dùng chúng cho L03, L11 nếu không có ưu tiên cao hơn | Có Q14.DONE độc lập thì L01 vẫn chạy |
| P05 | Q36.TRANSFER, chưa nộp | L07, dừng chuyển riêng | Đổi thành Q36.DEDUCT thì bỏ lý do đòi chuyển riêng và K18 |
| P06 | Q45.FEE_UNPAID ở B, Q42.ASKED ở B, đã mất tiền ở A | L07 ở B, không cho rằng đã mất phí B | Q45.FEE_SENT xác nhận đã trả B, không tự đủ L03 khi chưa có điều kiện thứ hai |
| P07 | Q24.FILE, chỉ mới tải | L06 trước khi cài | Q15.DONE thì không giữ lời nhắc trước cài, chuyển L10 khi không có nguy cơ cao hơn |
| P08 | Q47.PAGE và Q46.ACCESS_GIVEN | L01 chính, giữ bảo vệ thiết bị L02. Hành động trên thiết bị tin cậy | Rút Q47 thì L02 vẫn còn |
| P09 | Q26.WAIT và chưa nộp cọc | Không suy bị khóa tiền công | Đổi thành Q26.LOCKED thì L07 khi chưa chi |
| P10 | Chỉ có báo cáo về ô nhập mật khẩu trong HTML | Không tạo Q14.DONE hay Q47.PAGE từ quan sát | Xác nhận đã nhập trên trang họ gửi mới có L01 |

Đối chiếu P1 trước và sau mọi ca. Thử riêng biên liền trước, đúng và liền sau 0,35, 0,65, 0,85. Số lượt phát dựa trên P1 chưa làm tròn. Đổi P2 không đổi câu đã tiêu, điểm hiển thị hay ngân sách mô hình.
