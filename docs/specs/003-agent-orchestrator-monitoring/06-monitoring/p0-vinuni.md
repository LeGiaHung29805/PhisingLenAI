# P0 sau VN-SCOPE-2 · Việc đã làm và phần còn thiếu theo VinUni

**VN-SCOPE-4 · HOLD** · Tách lỗi gán nhầm khi cần dừng khỏi thành công HTTP. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

[Bản đồ 26 bài và trang PDF](vinuni-infra.md) · [Chỉ mục nguồn](vinuni-pdf-index.json) · [Kết quả VN-SCOPE-2](../../../../eval/agents/vn_scope2/README.md) · [Điều kiện E2](../05-evaluation/spec.md) · [Thiết kế dữ liệu đích](../03-knowledge-rag/context-db.md)

**Quyết định hiện tại là HOLD phát hành.** Có thể thử trên máy phát triển bằng dữ liệu giả. Hai nhánh độc lập, chưa merge. Bản thử có API sử dụng PostgreSQL nhưng chưa phải dịch vụ đã bật cho người dùng. Các mức ưu tiên và phép thử dưới đây là đề xuất cho PhisingLenAI dựa trên bài học. Không coi con số minh họa của lớp học là SLA của dự án.

## 1. Bằng chứng mới và ranh giới

| Mục | Đã kiểm chứng | Còn thiếu để đóng P0 sản phẩm |
|---|---|---|
| Phân giải ngữ cảnh | [Bản khóa](../../../../eval/agents/vn_scope2/agent.py) đúng 81/96 cặp theo nhãn gốc, 84/96 sau rà nhãn. Cải thiện cùng 12 cặp với cả hai cách chấm | Bản khóa gán sai 8 lượt trên 228 lượt cần dừng. Bản phát triển xử lý được 8 lỗi đã biết, cần lô mới, đặc biệt câu lưỡng lự, nhiều chủ và câu sửa không rõ ý |
| Xác nhận có lưu bền | Nhánh `feature/agent-context-p0@a931c96baf5e` bổ sung extension SQL trên schema 002, API nhận mã, đề xuất có TTL, kiểm quyền và revision, giao dịch ghi sự kiện, head, biên nhận và outbox | Mapping bản phát hành thật, quy trình pin release theo assessment, xác nhận trên UI, đọc lại sau restart toàn dịch vụ và kiểm khôi phục backup. Chưa thay toàn bộ sổ câu hỏi của 003 |
| Cách ly và chống ghi trùng | PostgreSQL 16.2 tạm, phục hồi qua phiên kết nối và app mới. Tám writer khác khóa chỉ một ghi thành công. Gây xung đột ở outbox làm rollback toàn bộ. Từ chối token đề xuất cũ, nguồn rút, tài khoản bị vô hiệu, role thiếu, session khác hoặc hết hạn | Tích hợp nhà cung cấp danh tính thật và kiểm thu hồi token. Rà quyền DB tối thiểu, xóa cả cache, consumer và lịch sử sao lưu. Không cho admin xác nhận thay chủ |
| Trace và giới hạn mô hình | Có mã trace mới trên HTTP, log ứng dụng theo danh sách trường, số lần gửi trước và sau trong ledger 002, chặn socket ở runner. Thử qua HTTP loopback có 121 trace thành công, không có reservation | Cần cấu hình proxy không lưu URL/Authorization/body, collector có lọc, dashboard, retention và đối soát gateway. Ledger chỉ quan sát sent_count, không phát hiện được kết nối ngoài gateway. Chưa đo nhánh EXPLAIN |
| Nghiệm thu con người | Có [hai mẫu độc lập và chương trình tính κ](../../../../eval/agents/vn_scope2/annotations.py), tách kết quả gốc và sửa nhãn. Đã kiểm tra 89 payload cục bộ của kho hướng dẫn trước đây | Chưa có 240 nhóm gốc có quyền với 60 nhóm mỗi dải P1, hai người chấm độc lập, phân xử, đánh giá hành động hữu ích và lô kín. Những trang đối chứng trước đây không tự trở thành nhãn xác nhận an toàn |

### Giao dịch cụ thể đã thử

1. Agent cục bộ đọc kịch bản giả. Adapter thử chỉ đưa một mã cùng topic và object_key vào POST proposals. API xác thực bearer bằng hàm do ứng dụng chủ cấp. Dùng UUID được tra phía server, khóa hàng phiên, kiểm principal ACTIVE, role USER, liên kết assessment và release. Không nhận owner, P1, E-ID hoặc URL làm dữ kiện. Nguồn phải thuộc release PUBLISHED, đã rà, chưa hết hạn và chưa rút.
2. GET trước xác nhận không thay đổi revision. Chỉ có một proposal đang mở mỗi phiên, tối đa mười phút và không quá hạn phiên. Khi xác nhận, so lại revision, quyền, mã và nguồn. Một sự kiện SET, REPLACE hoặc RETRACT đi cùng cập nhật head, biên nhận và outbox. Nếu mã cùng thuộc tính bị thay, phản hồi đề xuất chỉ rõ mã cũ. Dữ kiện mới là lời tự khai. Chưa có phép tính P2 mới.
3. Retry đúng request_id và payload trả biên nhận cũ, không phát lại thông tin đã rút. Cùng khóa khác nội dung trả 409. Sau khi rút, giữ tombstone để nối lịch sử, bỏ đối tượng rỗng khỏi giới hạn tám việc hiện hành. Lỗi đếm tombstone làm đầy phiên được phát hiện khi chạy xuyên 12 chủ đề và đã có kiểm thử hồi quy.
4. DELETE xóa đề xuất, biên nhận, event và head của phiên, làm phiên hết hiệu lực và phát PURGE. Không xóa P1 hoặc ledger. Đây là xóa ngữ cảnh ở DB thử, không phải quy trình xóa dữ liệu người dùng toàn hệ thống.
5. [Kiểm thử nối hai nhánh](../../../../eval/agents/vn_scope2/test_api_bridge.py) dùng một phiên, 12 tình huống mẫu trong 12 nhóm, mỗi nhóm xác nhận rồi rút một mã, GET xen kẽ và retry. Tổng 120 HTTP thành công và một DELETE, sau đó GET bị từ chối. Kiểm đủ 121 trace và sổ gửi bằng 0. Mã xác thực ngẫu nhiên và mapping nguồn do fixture tạo. Không dùng kết quả này để kết luận 192 hội thoại đã được chạy qua DB hoặc đã kiểm người dùng thực.

### Cách chạy lại

Ở gốc worktree backend `feature/agent-context-p0`, tạo môi trường bằng `uv sync --locked --group ml`. Đặt CONTEXT_TEST_DSN trỏ tới cluster PostgreSQL thử riêng có quyền tạo database. Quy trình tự tạo database tên ngẫu nhiên và gỡ sau khi kết thúc. Chỉ chạy với DB thử. Thay đường dẫn tương đối nếu đổi tên worktree.

```powershell
uv run --locked --group ml pytest -q tests
uv run --locked --group ml pytest -q -s ../PhisingLenAI/eval/agents/vn_scope2/test_api_bridge.py
```

Đọc `src/phisinglenai/api/context.md` trên nhánh backend để xem API, ý nghĩa lỗi và quyền cần cấu hình. CI nhánh backend đã có service PostgreSQL, chưa chạy remote. Không có DSN thì các kiểm thử DB bỏ qua. Không tính các kiểm thử bỏ qua là đã đạt.

## 2. Phase1 · Từ thiết kế đến dịch vụ được phép thử

Tài liệu tại `D:/VinUni/Phase1` có B2–B14, chưa thấy B1. Bảng dưới bổ sung những quyết định sau lượt thử mới. Trang tính theo PDF. Các bài được ghép khi có cùng đầu việc.

| Bài, trang | Áp dụng cho hệ thống | Việc cần phát triển và tiêu chí kiểm chứng |
|---|---|---|
| B2 tr. 2,14 và B13 tr. 1,12 | Sai chủ, bỏ sót hoặc khuyên lại sau khi rút là các loại tổn thất khác nhau | Sản phẩm phải chọn chi phí cho từng nhóm lỗi. Đo tỷ lệ giải quyết đúng trên phiên có phản hồi. Ghi riêng số lần hỏi lại, bỏ cuộc, khiếu nại. Không coi giảm token là mục tiêu duy nhất |
| B3 tr. 2–4 và B4 tr. 2,14 | Nhiệm vụ nhận dạng cục bộ chỉ dùng văn bản, mã, thời gian và phiên. Công cụ không cần cho tuyến này | Tách khỏi EXPLAIN. Khi thêm công cụ, kiểm schema, owner, whitelist, deadline, số lần thử và trạng thái dừng ở server. Timeout không được tạo yêu cầu thứ ba hoặc tự đổi khuyến nghị |
| B5 tr. 3–4,14 và B11 tr. 9,14 | Phân biệt xác nhận dữ kiện của người dùng với phê duyệt của nhân viên. Trạng thái chờ phải tồn tại khi đổi tiến trình | UI cần cho thấy chính xác ý cũ, ý mới, lý do hỏi và hành động sẽ xảy ra. Đo thời gian chờ, tỷ lệ sửa và từ chối. Thử mất mạng sau commit, xác nhận muộn, ngắt phiên, từ chối và rút đồng ý |
| B6 tr. 1–2,16 và B7 tr. 9,22 | Kho chuẩn, ngữ cảnh cá nhân, phản hồi chờ duyệt và tập đánh giá có quyền, vòng đời khác nhau | Pipeline nhập nguồn lưu locator, hash, thời hạn, reviewer. Lọc quyền trước lấy ứng viên và kiểm lại trước khi trình bày. Khi rút nguồn, đáp án cũ phải mất hiệu lực ngay cả khi nội dung trùng nguồn khác. Đo recall trên nguồn được phép và tỷ lệ trích dẫn sai |
| B8 tr. 6–9,14–16 | Xác nhận và thu hồi là workflow có trạng thái. API đã xử lý trùng và rollback | Cần hàng đợi xử lý hết hạn, nghị quyết khi đồng bộ sai thứ tự, kiểm idempotency liên tiến trình và kiểm một đăng nhập trên nhiều thiết bị |
| B9 tr. 6,10–11,20,24–25 | Đánh giá theo từng bước, ghi lỗi theo nhóm và ghim phiên bản. Bốn cặp sai nhãn cho thấy nguy cơ dùng cùng người viết luật và đề | Chuẩn bị lô thật cách ly theo họ miền, chiến dịch và kịch bản. Hai người chấm trước khi thấy dự đoán, đo κ và phân xử. Báo hành động an toàn, độ đúng nguồn, câu hỏi thừa, hành động bị bỏ sót và từng dải P1 |
| B10 tr. 2–3,22–23 | Phạm vi mở cần tương xứng bằng chứng. Kết quả có lợi trên mô phỏng chỉ cho phép thử có kiểm soát | Ghi người trực, quyền tắt, điều kiện quay lui, nhóm pilot, thời hạn và tiêu chí dừng. Tách thay đổi phân phối tiếng Việt khỏi thay đổi quan hệ giữa dấu hiệu và nhãn |
| B12 tr. 1,13 và B14 tr. 2–3,24,45 | Mỗi thay đổi cần kiểm lại chất lượng, chi phí và trace đồng bộ theo release | CI phải kiểm liên nhánh sau tích hợp, liên kết ca lỗi đã ẩn danh tới regression, bảo đảm log không tiết lộ dữ liệu. Đo thời gian phát hiện và phục hồi sự cố |

## 3. Phase2 · Phần Infra cần xây theo thứ tự

| Bài, trang | Mối liên hệ trực tiếp | Hạng mục phát triển và cách kiểm |
|---|---|---|
| B1 tr. 4,7,19 và B2 tr. 2,24–25 | Worker luật dùng CPU. Suy luận ML và LLM có đặc tính tải khác | Tách ingress, API và worker. Thiết lập giới hạn request, quota, timeout và số kết nối DB. Đo tài nguyên với tải đồng thời trước khi chọn số replica. Không cần cấp GPU để chạy VN-SCOPE |
| B3 tr. 3,6,9 | Outbox giải quyết ghi cùng transaction. Consumer vẫn có thể nhận trùng | Publish event_id và revision. Consumer cập nhật theo revision lớn nhất, khử trùng theo ID. Thử phát hai lần, đảo thứ tự, crash giữa commit và ACK. Kiểm queue không tái tạo dữ kiện sau PURGE |
| B4 tr. 3–4,9 và B5 tr. 1,17,25,47 | Tái lập release khác với lưu mọi dữ liệu vô thời hạn | Hợp đồng schema có version. Tách manifest bất biến khỏi dữ liệu cá nhân có thể xóa. Thử thêm cột tùy chọn, mã mới chưa biết, khôi phục backup và áp lại nhật ký xóa trước khi mở đọc |
| B6 tr. 1,6,8 | Tìm mã chính xác là đường hiện có. Chưa có bằng chứng cần vector ở mọi lượt | Xây tập hỏi có và không có nguồn, kiểm lookup và lexical trước. Khi thử vector, đo Recall@k, nDCG, độ trễ, chi phí, tỷ lệ rò và tỷ lệ phát nguồn đã rút. Không cho embedding chứa lời khai cá nhân vào kho chung |
| B7 tr. 1,11 | Hàng đợi mô hình không nên làm tê liệt việc rút hoặc xóa lời khai | Cách ly pool xử lý LOCAL_ONLY. Thử làm đầy hàng đợi inference, lỗi mạng tới provider, kiểm timeout và quyền xóa. Không xếp nội dung lỗi sang model tự động |
| B8 tr. 3,10–14 và B9 tr. 1,4,9 | Prompt và công cụ không thể tự cấp quyền. Hook Python là kiểm tra thử | Kiểm tool theo vai trò và tham số, token theo phạm vi, giới hạn egress tại hạ tầng. Không chạy mã từ web. Thử chặn đường tải bên ngoài ở môi trường triển khai độc lập |
| B10 tr. 3,6–11 | Availability và chất lượng câu trả lời có thể đi ngược chiều | Theo dõi tỷ lệ HTTP hợp lệ và tỷ lệ đúng trên mẫu có quyền riêng. Tách lỗi DB, lỗi xác nhận, rò PII, sai chủ và nhắc lại sau rút. Phải định nghĩa mẫu số, cửa sổ, error budget, người nhận cảnh báo và hành động khi vượt |
| B11 tr. 2,8,12–13,17–20 | Trace có ích khi dẫn tới điều tra và sửa có kiểm chứng | Tạo dashboard theo release và nhóm, không dùng user_id làm nhãn. Ca sai được phép xử lý phải qua làm sạch, phân xử và tạo fixture riêng. Đo drift, MTTD, MTTR. Không đưa raw trace vào prompt hoặc KB |
| B12 tr. 3,5,11–12 | Chi phí gồm CPU, DB, cache, log, hỗ trợ và token | Tính tổng chi phí chia số phiên được xác minh giải quyết đúng. Mẫu số bằng 0 báo NA. Thử kịch bản tải tăng, cache miss và provider lỗi. Chỉ tối ưu khi cùng đạt chất lượng và SLO |
| B13 tr. 5,9,13,20–22 | Phân tách bộ nhớ ngắn theo phiên và dữ liệu dài hạn theo người | Hiện giữ dữ kiện theo session. Chưa có opt-in dùng lại xuyên phiên. Khi triển khai cần xác thực từ identity provider, ràng buộc owner, kiểm revoke, giới hạn thời gian lưu và thử switching account, session fixation, logout và thiết bị thứ hai |

## 4. Thứ tự đề nghị trước pilot

1. **P0 Agent và dữ liệu** · Đóng băng một ứng viên sau khi sửa, lấy đề mới chưa xem, ưu tiên câu “nhớ mang máng” ở nhiều miền và lỗi đối tượng A/B. Hai reviewer chấm độc lập. Còn gán sai chủ hoặc hành động nghiêm trọng thì dừng. Cần 30 cặp độc lập mỗi họ I01–I10 theo đặc tả. [Kết quả kiểm soát văn bản](../../../../eval/agents/vn_scope2/controls.json) mới là kiểm tra phát triển của năm họ.
2. **P0 danh tính và dữ liệu** · Tích hợp API với auth thật, xác nhận và thu hồi trên giao diện, kết nối release đã duyệt. Tách khóa ứng dụng khỏi tài khoản migration. Thử khôi phục sau mất tiến trình, hết hạn, thu hồi quyền giữa hai lượt, dọn proposal tồn và xóa dứt điểm.
3. **P0 quan sát và kiểm soát gọi** · Đặt bộ đếm attempt, sent, refused, timeout ở gateway duy nhất, đối soát provider bằng mã yêu cầu. LOCAL_ONLY có bất kỳ attempt nào là lỗi. Thiếu dữ liệu là UNKNOWN. Kiểm tra cả log proxy và exception. Phân quyền quan sát chỉ xem trường đã lọc, audit truy cập tách riêng. Schema 002 hiện giới hạn sent_count tối đa một, cần migration và kiểm thử cạnh tranh trước khi cho phép tuyến hai lần.
4. **P1 mở rộng có điều kiện** · Sau khi ba cổng trên đạt, đo tải, thêm consumer, cache khi có nhu cầu, kế hoạch rollback, chi phí, dashboard và pilot có quyền. Nếu dùng cache hoặc nhiều replica ngay trong pilot, các kiểm tra invalidation và xử lý lại sự kiện phải hoàn tất trước khi bật chúng.
