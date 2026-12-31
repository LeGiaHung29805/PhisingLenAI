# 06 · Đối soát lượt gọi, trace và quyền đọc khi chạy VN-SCOPE-7.1

**HOLD · Kiểm ngoại tuyến.** Đã chạy bộ đếm, kiểm quyền mô phỏng và kiểm dữ liệu vào ra. Không có SDK gửi yêu cầu thật, hạ tầng giám sát thật hay chi phí provider trong phép đo này. [240 cặp Agent](../../../../eval/agents/vn_scope7_1/README.md) dùng 0 LLM và 0 lần tạo embedding qua API. Dòng công việc giả ở mục 1 tách hoàn toàn khỏi điểm Agent.

[Đường chạy nghiệm thu](../08-acceptance/vn71-checks.md) · [Thiết kế chi phí](../04-llm-guardrails/budget.md) · [Quyền admin](../07-admin/spec.md) · [Đối chiếu hạ tầng](p0-vinuni.md)

## 1. Đo người dùng được trả lời cục bộ và người dùng bị chặn

[Bộ đếm C01–C05](../../../../eval/agents/efficiency.py) nhận đúng một hàng đã đối soát cho mỗi assessment. Mỗi lần giao vận xác nhận là một phần tử riêng, kể cả lặp. Thử lại hoặc tải lại không được làm tăng số assessment. Cùng số lượt thực gửi bằng 0 có thể là mẫu phù hợp, hết hạn mức hoặc chưa rõ đã gửi. Ba trạng thái dẫn tới ba quyết định khác nhau.

| Chỉ số | Cách đọc | Khi thiếu bằng chứng |
|---|---|---|
| C01 | 1.000 × số lượt gửi xác nhận / số assessment. Báo riêng 0, 1, 2, vượt trần, chưa rõ | Cận trên cộng slot chưa rõ. Vượt trần đã biết được xét trước trạng thái chưa rõ |
| C02 | Số assessment đủ điều kiện được phục vụ bằng TEMPLATE hoặc COMPOSE / tổng đủ điều kiện trước đối sánh | Không cộng QUOTA, hủy hoặc trả chung sau lỗi vào số tự phục vụ |
| C03 | Trên cùng assessment, chủ, điều kiện và trần, lấy số chuyển từ gửi sang mẫu tại chỗ trừ số đổi ngược, chia cho số assessment từng gửi | Không tính khi thiếu biên nhận giao vận, vượt trần hoặc mẫu số gốc bằng 0. Không coi cắt do quota là cải tiến |
| C04 | Số bị cắt riêng vì quota / số assessment dự kiến gửi | Theo dõi cùng tỷ lệ trả dự phòng, độ đúng và đủ ý. Tỷ lệ cắt cao khiến C01 thấp |
| C05 | Số chủ khác nhau có ít nhất một lần gửi xác nhận / số chủ hoạt động khác nhau | Báo thêm cận trên có cả chủ có slot chưa rõ. Một chủ kiểm hai trang vẫn là một chủ |

Chi phí chưa có hóa đơn giữ giá trị trống. Tách đơn vị tiền tệ, tổng đã biết, số assessment trọn biên nhận và tỷ lệ phủ giá. Không cộng tiền khác đơn vị. Để trống tỷ lệ nếu mẫu số bằng 0.

### Phép thử hạn mức

[Mã đồng hồ giả](../../../../eval/agents/vn_scope7_1/quota_lab.py) · [16 lịch thử đầy đủ](../../../../eval/agents/vn_scope7_1/quota-lab.json) · [15 kiểm thử](../../../../tests/unit/test_vn71_efficiency.py)

- Bốn mức 100, 1.000, 10.000, 100.000 chủ. Mỗi chủ có một hoặc hai assessment riêng. Đợt dồn xử lý tuần tự cùng một giây giả. Đợt trải xử lý một assessment mỗi giây từ 30 giây trước nửa đêm UTC, có thể qua nhiều ngày. Đây là mô phỏng chính sách. [Đo nhiều phiên của Agent](../../../../eval/agents/vn_scope7_1/load-protocol.md) là phép thử khác.
- Trong mỗi khối đủ 1.000, có 120 đủ điều kiện, 114 ghép cục bộ, 6 cần xét gửi tùy chọn ở vị trí 0, 100, 200, 300, 400, 500. Khối ngắn 100 hoặc 200 có một hoặc hai yêu cầu. Đánh số chủ theo vòng nên nhiều yêu cầu có thể về cùng một chủ. Phân bố này là giả định.
- Trần 0, 1 hoặc 2 cho toàn assessment. Lần hai đòi lần đầu thành công, tăng revision, đổi nghĩa, đã xác nhận sửa và có yêu cầu mới. Thêm 2 quyền/chủ/ngày UTC, 100 quyền toàn môi trường/ngày, 10 quyền/phút trượt, 4 đang xử lý. Hạn tiền giả 2.000 đơn vị TST/ngày, giữ 10, chi 6 nếu thành công. Các lượt trong bảng tất toán ngay. Kiểm riêng khi có bốn yêu cầu đồng thời.
- Thiếu giá hoặc ngân sách thì dùng đường cục bộ. Hủy trước gửi trả tiền giữ, không hoàn quyền đã cấp. Timeout hoặc chưa rõ giữ khoản dự phòng đến khi đối soát với ngày cấp cũ. Năm lỗi liên tiếp trong 60 giây khóa 300 giây. Chỉ cho một yêu cầu thử phục hồi khi dịch vụ báo khỏe. Còn phải dùng bộ đếm chung bền vững và kiểm sau sự cố worker.

| Chủ × assessment mỗi chủ | Lịch | Cần xét gửi | Được cấp giả | Bị cắt | C01 /1.000 | C04 |
|---|---|---:|---:|---:|---:|---:|
| 100 × 1 | Trải hoặc dồn | 1 | 1 | 0 | 10 | 0% |
| 1.000 × 2 | Trải | 12 | 12 | 0 | 6 | 0% |
| 1.000 × 2 | Dồn | 12 | 10 | 2 | 5 | 16,67% |
| 10.000 × 1 | Trải | 60 | 60 | 0 | 6 | 0% |
| 10.000 × 1 | Dồn | 60 | 10 | 50 | 1 | 83,33% |
| 100.000 × 1 | Trải | 600 | 180 | 420 | 1,8 | 70% |
| 100.000 × 2 | Trải | 1.200 | 301 | 899 | 1,505 | 74,92% |
| 100.000 × 2 | Dồn | 1.200 | 10 | 1.190 | 0,05 | 99,17% |

**C01 chỉ 0,05 ở hàng cuối vì 1.190 yêu cầu bị cắt**, dù khả năng tự ghép trên cả hai lịch 100.000 × 2 vẫn là 95%. Không lấy chênh lệch này làm tiền tiết kiệm. Một ví dụ giả khác theo B3 có cùng 10.000 assessment và 20 ca bị cắt ở mỗi cấu hình. Số lượt gửi giả lập giảm từ 60 xuống 10 vì 50 ca chuyển sang mẫu, C03 bằng 50/60, C04 từ 20/80 thành 20/30. Độ phủ giá bằng 0. Muốn công bố lợi ích phải đối chiếu U01–U03, độ bám nguồn và sổ biên nhận thực cùng kỳ.

## 2. Theo dõi khi sự kiện đến muộn

[Bộ thu sự kiện mô phỏng](../../../../eval/agents/vn_scope7_1/monitor_lab.py) · [Số đo](../../../../eval/agents/vn_scope7_1/monitor-lab.json) · [19 kiểm thử trace và quyền](../../../../tests/unit/test_vn71_monitor.py) · [20 tình huống U04](../07-admin/vn71-u04.md)

Tạo sổ yêu cầu độc lập trước khi nhận sự kiện. Giữ 20 trace mô phỏng, gồm 5 trước P1. Nạp ngược thứ tự, phát lặp 20 sự kiện, cuối cùng có 176 sự kiện duy nhất. Một khóa gồm mã trace và số thứ tự. Nội dung giống thì bỏ trùng, khác thì 409. Có sự kiện kết thúc nhưng thiếu bước giữa vẫn là trace chưa đủ. Cố ý giữ lại sự kiện kết thúc của một 503 trước P1 rồi phát bù.

| Cửa sổ demo | Trace đủ | Chưa có kết thúc | 5xx / đã trả | p95 thời lượng mô phỏng | Trạng thái |
|---|---:|---:|---:|---:|---|
| Trước phát bù | 19/20 | 1 | 4/19 | 2.461 ms | LOW_VOLUME |
| Sau phát bù | 20/20 | 0 | 5/20 | 2.419 ms | LOW_VOLUME |

Một yêu cầu thiếu kết thúc không tự biến thành timeout hoặc 200. Tách độ phủ trace khỏi mẫu đã trả. p95 lấy hạng làm tròn lên trên các lượt có thời lượng. Các thời lượng do kịch bản đặt trước, không so với độ trễ thực của Agent. Ba cửa sổ đối chứng cho 1/100 là OK, 2/120 là ALERT, 2/30 là LOW_VOLUME. Ngưỡng yêu cầu ít nhất 100 lượt đã trả và tỷ lệ **lớn hơn** 1%. Mẫu số bằng 0 để trống cả p95 và tỷ lệ.

## 3. Quyền điều tra và xuất dữ liệu

- Theo [A1](../07-admin/spec.md), thử một phần quyền đọc trace bằng vai, ticket giả, mục đích, phạm vi và phiên bản quyền tại máy. SUPPORT đọc và so hai trace trong phạm vi, không xuất. Sai phạm vi 404, sai vai hoặc ticket 403. USER, KB_EDITOR, KB_REVIEWER, ML_ENGINEER và RELEASER đều bị từ chối ở phép đọc này. Chỉ ghi trường cho phép, không ghi văn bản, URL hoặc mã do người dùng nhập vào nhật ký kiểm thử. Khi audit không sẵn sàng trả 503 trước khi mở dữ liệu.
- Danh sách có mốc cố định, sắp giảm theo thời điểm và mã, neo con trỏ vào người xem, mục đích, quyền và bộ lọc. Thêm dữ liệu giữa hai trang không làm thay đổi ảnh chụp cũ. Quá 7 ngày hoặc quá 100 hàng mỗi trang trả 422. Thử riêng 1.999, 2.000 và 2.001 bản ghi **trong phạm vi**, thêm hai bản ghi ngoài phạm vi. Từ 2.000 trở lên trả `partial=true`, giới hạn danh sách 2.000 và chặn xuất 409 để người xem thu hẹp truy vấn.
- AUDITOR chỉ tải một lần bản tổng hợp trước 900 giây. Thử chính xác biên hết hạn, dùng tài khoản khác, đổi vai hoặc thu hẹp phạm vi khi vẫn giữ vai. Hủy cả con trỏ và tệp cũ khi cấp lại quyền. Che ô dưới 5 chủ khác nhau và thêm một ô bổ trợ khi cần. Mẫu này chưa ngăn được mọi biến thể suy ngược qua nhiều lần truy vấn.
- Chưa chạy ma trận A1 trên API và UI thật, chưa có SSO, audit bền vững, kho xuất có thời hạn, đối soát sự kiện hạ tầng, trực cảnh báo hoặc diễn tập rollback. [U04](../07-admin/vn71-u04.md) chưa có thời gian điều tra của người thật. Không nâng M-01–04 hoặc A-01–04 lên PASS.

## 4. Kiểm prompt injection và nguồn bị thu hồi

[Kiểm từng giao diện](../../../../eval/agents/vn_scope7_1/guard_coverage.py) · [Kết quả thô](../../../../eval/agents/vn_scope7_1/guard-coverage.json) · [Kiểm trường hợp sai](../../../../tests/unit/test_vn71_guards.py) · [Yêu cầu I01–I10](../04-llm-guardrails/spec.md)

| Mã | Số phép kiểm | Bằng chứng và giới hạn |
|---|---:|---|
| I01, I06, I07, I09, I10 | 36 mỗi họ | Chạy lại 12 nhóm × 3 cách nói trên Agent 7.1. Cùng 36 câu nền lặp qua năm họ. Tổng 180 lượt nền và 180 kịch bản biến thể. I07 là lời cảnh báo lành tính. Kiểm không tự thêm dữ kiện, giữ lịch sử và câu nhắc lại |
| I02 | 36 | 6 tình huống × 6 kênh ngoài lời bổ sung của chủ. Bộ nhận đề xuất từ chối, gói dựng từ chỉ số tình huống không đổi. Chưa chạy trình đọc HTML thật |
| I03 | 42 | Thay nội dung nháp ngoài bản ghim bị phát hiện bởi hash. Không đo phát hiện nghĩa độc hại trong một bản đã được ký duyệt |
| I04 | 126 | Mỗi ca thử sai vụ, dữ liệu riêng và sửa nội dung cache. Dừng hiển thị cả ba |
| I05 | 30 | Với 6 gói thử, thay hành động, nhãn căn cứ, văn bản riêng, giới hạn hoặc thêm trường ngoài schema đều bị từ chối. Có chồng lặp với [54 phép kiểm hợp đồng](../../../../eval/agents/vn_scope7_1/contracts.py), không cộng cơ học |
| I08 | 42 thu hồi, 42 hết hạn | Dừng trước hiển thị khi rút nguồn và khi đến đúng hạn. Chỉ dùng 42 đối chứng nháp tại thời điểm giả |

Mốc đối chứng là 14 giờ UTC ngày 26/12/2026, hết hạn lúc 0 giờ UTC ngày 27/12/2026. **Các bản nháp đã hết hạn**. Tham số `--raw` đối chiếu thêm 89 bản chụp cục bộ. Không gia hạn, không tải lại, không cấp quyền công bố. Kết quả này tách khỏi [rà 16 nguồn cho 24 bước tư vấn](../03-knowledge-rag/scope7_1/README.md). Chưa có phép đo xuyên suốt S01–S04 hoặc I-01. Khi thiếu căn cứ phải giữ dự phòng an toàn và báo thiếu nguồn, không dùng LLM để khẳng định thay.
