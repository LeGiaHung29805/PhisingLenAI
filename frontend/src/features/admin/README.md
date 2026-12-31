# Khu vực vận hành M11

[API](../../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Cấp phiếu và xử lý sự cố](../../../../src/phisinglenai/observability/README.md) · [Bàn giao](../../../../reports/m11-monitoring.md) · [Kịch bản trình duyệt](../../../tests/admin.browser.mjs)

Đăng nhập rồi mở **Hướng dẫn → Khu vực vận hành** hoặc `/#/admin`. Giao diện gọi `GET /api/v1/admin/access` lúc chuyển mục, hiện lại tab, làm mới và mỗi phút khi tab đang hiển thị. Máy chủ kiểm vai trong DB trên từng yêu cầu, kể cả liên kết trực tiếp và tải tệp. Token cũ mất hiệu lực đặc quyền khi thay đổi quyền.

## Quyền và luồng làm việc

| Mục ở `/#/admin/` | Người được xem | Hành động |
|---|---|---|
| [overview](Dashboard.tsx) | SUPPORT, AUDITOR | Chọn thời gian, tuyến, p95 hoặc lưu lượng. Mở bộ lọc lỗi trước P1 |
| [traces](TraceView.tsx) | SUPPORT, AUDITOR có phiếu | Tìm, đọc và so hai lần xử lý trong phạm vi |
| [agentops](Dashboard.tsx) | SUPPORT, AUDITOR | Chuyển Agent & RAG / LLMOps, lọc bộ chọn câu, KB, tuyến, model và prompt |
| [incidents](Incidents.tsx) | SUPPORT, RELEASER, AUDITOR | SUPPORT nhận xử lý. RELEASER giảm thiểu, cô lập, mở lại và kết luận. Mỗi lệnh cần phiếu INCIDENT đúng vai |
| [users](Accounts.tsx) | SUPPORT có phiếu theo tài khoản, RELEASER | SUPPORT tra UUID chính xác. RELEASER đổi trạng thái, quyền và duyệt đề xuất theo revision |
| [cards](Editorial.tsx) | KB_REVIEWER, RELEASER | Duyệt hoặc từ chối, phát hành hoặc thu hồi theo vai và phiên bản |
| [jobs](Editorial.tsx) | RELEASER | Đặt lịch trong Nguồn dữ liệu, xem lần chạy, lỗi, hash trùng, thay đổi và dừng lịch |
| [sources](KnowledgeReview.tsx) | KB_EDITOR, KB_REVIEWER, RELEASER | Editor đăng ký tham chiếu HTTPS và hash. Reviewer tra cứu. Releaser đổi trạng thái theo M8 |
| [knowledge](KnowledgeReview.tsx) | Ba vai ở dòng trên và AUDITOR đọc lịch sử | Editor gửi gói. Reviewer khác tác giả duyệt hash. Releaser đủ điều kiện phát hành, thu hồi và quay lui. Chỉ các vai làm KB được đọc tài liệu gói và xem khoảng trống đã che |
| [feedback](Accounts.tsx) | SUPPORT, KB_REVIEWER | Duyệt hoặc từ chối góp ý theo lý do. Không biến góp ý thành nhãn |
| [models](KnowledgeReview.tsx) | ML_ENGINEER, AUDITOR, RELEASER | Releaser chuyển bản hợp lệ hoặc quay lui với phiên bản hiện tại, hash, lý do và khóa lặp |
| [reports](Reports.tsx) | ML_ENGINEER, AUDITOR | Xem chất lượng và hồ sơ run. AUDITOR có phiếu AUDIT tạo và tải tổng hợp |
| [audit](Incidents.tsx) | AUDITOR có phiếu AUDIT | Lọc thao tác, kết quả, mã thao tác và tham chiếu đã che. Chỉ đọc |

USER chỉ dùng khu vực của chính mình. Nhiều vai vẫn phải tách tác giả, người duyệt và người phát hành khi nghiệp vụ yêu cầu. Thêm RELEASER cần người thứ hai duyệt đúng tập vai trong 24 giờ. Cấm tự thay đổi quyền, vô hiệu người phát hành cuối hoặc sửa P1. [A09 và A10](../../../../reports/cards-collection.md) cần schema 0012 và worker riêng.

## Điều tra từ một mã lỗi

1. Nhận UUID `X-Trace-Id` hoặc `trace_id` trên lỗi. Chọn đúng môi trường và giờ UTC. Có 15 phút, một giờ, 24 giờ, 7 ngày và khoảng tùy chọn. Tối đa 7 ngày liên tiếp trong 30 ngày qua, riêng audit có thể tra trong 90 ngày.
2. Mở **Truy vết**, chọn mục đích và nhập phiếu. Phiếu SUPPORT_CASE chỉ dùng cho gốc được cấp và các lượt con cùng gốc. Phiếu tài khoản dùng riêng cho tra người dùng. Không để phiếu trong URL.
3. Tìm UUID chính xác hoặc lọc trạng thái, lỗi trước P1, chưa có đánh giá, bước, lý do, độ trễ, tuyến, định tuyến, lookup, phiên bản và lỗi kiểm soát. Chọn hai dòng để so. Nút quay lại trả focus cho phần tử vừa mở.
4. Xác định bước lỗi đầu tiên và mã nguyên nhân. Với 503 ở `bundle_selected` trước commit, kiểm `ready` và gói đang phục vụ. Nếu có `assessment_committed` mà phản hồi lỗi, kiểm khóa lặp. Không gọi lại LLM. Khi thiếu mốc cuối, ghi nhận PARTIAL và đối chiếu trước khi kết luận.
5. Xem gốc, batch, bản ghim và revision tại thời điểm trả lời. Hộp ngân sách là trạng thái của cả đánh giá tại lúc đọc, có thể mới hơn lượt đang xem. Phân biệt `+ms` từ tiếp nhận với thời lượng từng bước.
6. Ghi mã của thao tác đọc để AUDITOR đối chiếu. Mã đã che chỉ cho phép liên kết hoạt động trong cùng môi trường, không cấp quyền mở dữ liệu gốc.

## Xác nhận khắc phục

Khi nhận việc, dùng phiếu INCIDENT của SUPPORT. RELEASER chọn đúng cách khắc phục được máy chủ đề xuất. Ghi lại mã của lệnh cô lập, thu hồi, quay lui hoặc biên bản sửa. Chỉ đóng sau hai khoảng ổn định đủ dữ liệu. Mức P0 và P1 cần mã `RESOLUTION_CHECK` từ AUDITOR độc lập đã kiểm lại ca lỗi sau khắc phục. P0 còn cần người đóng khác cả người nhận và người khắc phục. Khi mở lại RAG hoặc EXPLAIN, dùng riêng mã smoke cho từng thành phần.

## Đối chiếu tri thức

Mở **Kho tri thức → Đối chiếu**. Ứng dụng kiểm SHA-256 của cả hai gói và đối chiếu con trỏ cùng epoch. Thay đổi giữa hai lần đọc làm mất hiệu lực phép so sánh. Tải lại danh sách khi gặp 409. Xem thay đổi trước và sau theo mã hướng dẫn, câu hỏi, cặp chủ đề và mã ngữ cảnh, hạn gói và bộ câu. Việc đổi thứ tự dòng hoặc thuộc tính không tính là sửa nội dung. Mở tài liệu đầy đủ để kiểm lại cả các trường không đổi. Phiên bản cũ thiếu tài liệu gốc được báo riêng. Kiểm nguồn và quyền sử dụng trong mục **Nguồn dữ liệu** trước khi duyệt.

[So sánh trường](knowledgeDiff.ts) · [Luồng bản thảo, duyệt, phát hành và quay lui](KnowledgeReview.tsx).

## Diễn giải số liệu

Ở mục AgentOps, xem **Đề xuất ngữ cảnh** theo thời điểm người dùng tạo bản xem trước. Ví dụ có năm đề xuất, ba đã nhận, một bị thay và một hết hạn. Tỷ lệ xác nhận là 3/3 trên đề xuất hợp lệ. Hết hạn là 1/5 trên các đề xuất đã đối soát. **Ghi ngữ cảnh** theo dõi lúc lệnh tới máy chủ. Nếu có hai lượt lệnh gồm một 503 và một lần thử lại thành công, hiển thị lỗi 1/2 và một thay đổi đã ghi. Tải lại kết quả sau xác nhận chỉ tính tư vấn mới một lần, kể cả mở ở hai tab. Xem [quy ước đầy đủ](../../../../src/phisinglenai/observability/README.md#đọc-vòng-đời-ngữ-cảnh).

- STALE báo thiếu hoặc chậm heartbeat. PARTIAL báo thiếu mốc, vượt giới hạn hay có sự kiện bị loại. Dấu gạch ngang báo thiếu dữ liệu tính. Lượt không có bằng chứng gửi chưa thể kết luận đã gửi hoặc chưa gửi.
- Bỏ lọc tuyến để đối chiếu sổ nhận. Không cộng bộ đếm tích lũy của tiến trình trả lời vào chỉ số theo thời gian. Trục thời gian có 12 khoảng và bảng cho người dùng bàn phím.
- Xem tỷ lệ khớp, trích dẫn, lý do dự phòng theo bản KB. Recall@5 cần truy vấn chuẩn độc lập. HTTP thành công không chứng minh tư vấn đúng.
- Mục Chất lượng và tệp xuất dùng chung kỳ 1 hoặc 7 ngày UTC trọn vẹn. Kỳ này độc lập với bộ lọc theo giờ ở Tổng quan. Đổi kỳ sẽ bỏ biên nhận đang xem. Hộp xác nhận ghi ngày thực xuất. Trình duyệt so SHA-256 trước khi tải.
- Khi gặp 409, đọc lại trạng thái, revision hoặc chứng cứ trước khi lập lệnh mới. Phiếu hết hạn hoặc mất quyền phải dừng truy cập. Khi thiếu audit, trả 503 và chặn tiết lộ dữ liệu. Dùng đúng khóa lặp khi đối chiếu thao tác chưa rõ kết quả.

[Điều hướng](AdminPage.tsx) · [Đọc, phân trang và xác nhận](shared.tsx) · [Tích hợp HTTPS, OIDC, hai worker và PostgreSQL](../../../tests/test_admin_browser.py).
