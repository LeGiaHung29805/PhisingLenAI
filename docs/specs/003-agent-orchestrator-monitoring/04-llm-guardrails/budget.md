# Giảm số lần sử dụng LLM theo quy mô

[Spec](spec.md) · [Gói gửi](inputs.md) · [Bộ ca](cases.json)

## B1 · Chính sách phục vụ

Mặc định `LOCAL_ONLY`. Mọi người dùng đều phải nhận được hành động an toàn, lý do và giới hạn khi provider tắt. Không cần dùng mô hình sinh để ghép câu đã biết. Chỉ bật `EXPLAIN_TRIAL` cho cohort V1 được duyệt để đo lợi ích, hoặc `EXPLAIN_LIMITED` sau khi có bằng chứng trên đúng loại tình huống. Không gọi ngầm khi người dùng tải lại hoặc lượng truy cập tăng.

| Thứ tự | Điều kiện kết thúc | Mã phục vụ | Lượt gửi mới |
|---|---|---|---:|
| 1 | Mất quyền, xóa hoặc phiên không thuộc chủ | DENY | 0 |
| 2 | Kết quả cá nhân còn quyền, đúng revision và không có thu hồi | PRIVATE_REPLAY | 0 |
| 3 | Route cấm, đang hỏi, dừng, thiếu căn cứ hoặc tắt hỗ trợ theo lựa chọn của chủ | LOCAL_POLICY | 0 |
| 4 | Có MATCH, hướng dẫn chuyên biệt hoặc khung công khai đủ ý | APPROVED_TEMPLATE | 0 |
| 5 | HINT, OFF, REVOKED, ERROR, thiếu quyền nguồn hoặc nghi injection | LOCAL_SAFE | 0 |
| 6 | LOCAL_ONLY, chưa đồng ý gửi, chỉ một cách diễn đạt, hoặc thứ tự cục bộ đã đủ và chưa có phép thử được duyệt | LOCAL_COMPOSE | 0 |
| 7 | MISS đủ điều kiện L1, D4 và đúng cohort thí nghiệm hoặc nhóm cho phép, còn mọi hạn mức | EXPLAIN | 0 hoặc 1 |
| 8 | Hết ngân sách, chờ quá hạn, từ chối đầu ra hoặc chưa rõ kết quả | LOCAL_FALLBACK | 0 nếu chưa gửi, tối đa 1 nếu đã gửi |

Thứ tự là ưu tiên khi các điều kiện cùng đúng. Mục 4 chỉ dùng nội dung đã kiểm lại. Nếu trạng thái nguồn không xác định thì mục 4 không hợp lệ. V1 chỉ được bỏ điều kiện “chưa có bằng chứng” ở mục 6 cho thử nghiệm đo lợi ích đã phê duyệt, không bỏ điều kiện duy nhất một cách diễn đạt, đủ ý bằng khung chuyên biệt hoặc guardrail. Ghi riêng `served_by` cuối, `decision_reason` và `send_evidence`, vì fallback sau gửi vẫn tính phí có thể phát sinh.

### Bộ chọn thứ tự tại chỗ

Bản vi-1 cho tối đa ba ý và hai kiểu trình bày. Khi dùng đủ ba ý chỉ có 6 thứ tự × 2 kiểu. Nếu cho phép bỏ ý phụ và có ít nhất một ý bắt buộc thì tối đa 11 danh sách có thứ tự × 2 kiểu. Vì vậy có thể liệt kê toàn bộ lựa chọn hợp lệ tại chỗ mà không gọi LLM. Các giới hạn và hành động luôn do server ghép riêng.

1. Lấy mọi danh sách con có thứ tự, không trùng, chứa đủ ý bắt buộc. Loại cách ghép thiếu nguồn, đổi nghĩa, vi phạm quyền hoặc đặt ý phụ trước cảnh báo cố định. Mọi phương án đều mở đầu bằng hành động bảo vệ.
2. Xếp lần lượt theo đủ các căn cứ cần thiết cho hành động, ưu tiên ý giải thích được hành động chính, giảm trùng nghĩa, đúng sở thích trình bày, rồi thứ tự mã ổn định. Khi hai phương án bằng nhau, chọn phương án ngắn hơn. Nếu không còn phương án, trả mẫu bảo vệ và báo lỗi cấu hình, không gọi ngoài.
3. Ví dụ C2 là lời khai xin mã, C1 là quan sát phí giao lại. Đưa C2 trước C1 vì C2 giải thích trực tiếp PROTECT. Nếu không có C1 hợp lệ, chỉ giữ C2 và giới hạn. Không gửi đi vì thiếu dữ liệu.
4. Khung được duyệt có thể ghim thứ tự loại ý theo mẫu, không ghim ID cá nhân. Khi V1 không làm tốt hơn bộ chọn này trên cùng đầu vào, tiếp tục LOCAL_ONLY. Không tự mở quyền chỉ vì kết quả tra là MISS.

## B2 · Giới hạn chung ngoài giới hạn một assessment

Đề xuất pilot tách theo môi trường, cấu hình minh họa. Không tự kích hoạt. Mỗi hàng B1 tính trên một revision. Suốt đời assessment có [trần 0, 1 hoặc 2](two-calls.md). Mỗi chủ tối đa 2 quyền mới/ngày UTC, toàn môi trường tối đa 100 quyền/ngày UTC, 10 quyền/phút trượt và tối đa 4 yêu cầu đang gửi. Thêm hạn tiền ngày do chủ ngân sách cấu hình. Thiếu cấu hình giá hoặc hạn tiền thì tắt gửi. Giới hạn chỉ tác động phần diễn giải tùy chọn.

- Kiểm điều kiện cục bộ trước rồi thử giữ đồng thời các bộ đếm theo thứ tự môi trường, cửa sổ, chủ, assessment cùng khóa duy nhất và sổ chi phí. Nếu tranh chấp, xử lý như đã hết ngân sách, trả ngay mẫu. Không xếp hàng gửi sau. Dùng đồng hồ máy chủ. Các worker dùng chung nguồn đếm bền vững.
- Số tiền cần giữ bằng `(input_tokens × input_price_per_million + 192 × output_price_per_million) / 1.000.000` cộng phí cố định nếu có, làm tròn lên đơn vị thanh toán nhỏ nhất. Kiểm `đã_chi + đang_giữ + khoản_mới ≤ trần`. Khóa phiên bản giá, đồng tiền và ngày cấp. Một lệnh qua nửa đêm vẫn tính cho ngày cấp.
- Khi có biên nhận, chuyển phần giữ sang số thực và trả phần thừa. Timeout hoặc không rõ gửi giữ dự phòng đến đối soát, không tính 0. Hủy chắc chắn trước mạng giải phóng tiền và chỗ chạy, không hoàn quyền theo assessment hoặc bộ đếm cấp ngày. Chỗ chạy có lease và cơ chế dọn sau crash, không tái gửi.
- Dừng gửi khi có lỗi an toàn, không đọc được hạn, mất quyền, vượt trần hoặc circuit mở. Sau 5 lỗi provider liên tiếp trong 60 giây mở circuit 5 phút. Kiểm phục hồi bằng trạng thái dịch vụ, chỉ cho một lượt đủ điều kiện thật đi trước khi mở lại. Lỗi tiếp tục thì đóng đường gửi thêm 5 phút. Không dùng dữ liệu thật để tạo yêu cầu thử nhân tạo.

## B3 · Đo giảm lượt thực

Với N assessment online duy nhất đã commit trong kỳ, đếm số lần giao vận có bằng chứng S và số slot chưa rõ U. Phân lớp mỗi assessment một lần theo số lần gửi đã biết 0, 1, 2, vượt trần hoặc chưa rõ. Ưu tiên vi phạm đã biết rồi chưa rõ. Với hồ sơ đủ bằng chứng và đúng trần, `N = N0 + N1 + N2` và `S = N1 + 2 × N2`. Gắn lượt sau với cohort assessment ban đầu, ghi mốc chốt số liệu và tách cửa sổ chi phí thực. Báo `1000 × S / N` lượt gửi xác nhận trên 1.000 assessment và cận bảo thủ `1000 × (S + U) / N`. Báo song song theo người dùng hoạt động duy nhất và nhóm VERIFY đủ điều kiện. Không đưa request tải lại hoặc lỗi trước P1 vào N.

Kịch bản giả cùng 10.000 assessment có 1.200 ca có thể xét EXPLAIN trước đối sánh mẫu. Bản đầu có 900 ca khớp hướng dẫn, 220 ghép được cục bộ, 20 bị chặn bởi ngân sách, 60 gửi. Bản cải tiến có 1.040 khớp, 130 ghép cục bộ, 20 bị chặn, 10 gửi. Lượt trên 1.000 giảm từ 6 xuống 1. Giảm 50/60 trên cùng cohort nếu không có lượt chưa rõ. Cần xác minh U01, U02, U03 và độ bám nguồn trước khi coi cải tiến đạt. Không báo đây là số đã tiết kiệm thực tế.

Nếu số người và lượt tăng gấp 10, trần ngày 100 vẫn giữ nguyên nhưng số lần gửi tuyệt đối có thể tăng. Muốn giảm cả số tuyệt đối phải hạ trần hoặc mở rộng độ phủ khung đã duyệt. Đo riêng số lượt bị chặn do quota để tránh nhầm cắt dịch vụ với tối ưu thực. Không cho chi phí được ưu tiên hơn chất lượng hành động hoặc bảo vệ dữ liệu.
