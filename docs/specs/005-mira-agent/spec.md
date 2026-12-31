# Đặc tả 005 · Mira xác minh theo từng tình huống phishing

**Bản thiết kế tách theo công việc** · 31/12/2026 · `docs/agent-mira-modules` → `develop`. Nền 005 ở `3059a31` đã vào `develop@d9367d1`. Tài liệu này phân việc cho phiên mới. Không thay đổi hệ thống đang phục vụ.

**Bắt đầu tại thư mục của phần mình làm.** Trong mỗi thư mục, `spec.md` là điểm vào. Mỗi phần nêu nơi sửa, đầu vào, kết quả phải giữ và ca kiểm. Để tra hành vi hiện tại, xem [hợp đồng chuyển đổi](contracts.md) và [nghiên cứu ban đầu](research.md). Để phát lại bài đối chứng 12 câu, mở [006](../006-mira-kb-hax/spec.md). Bộ đó có mã và thang chấm riêng.

| Phần độc lập | Vào thẳng tài liệu | Kết quả cần giao | Ca nghiệm thu |
|---|---|---|---|
| [01 · Điều phối](01-flow/spec.md) | [Pipeline từng bước](01-flow/pipeline.md) · [Đối chiếu Vetra, CEO và tác giả](01-flow/research.md) | Quyết định bước kế tiếp, cảnh báo trước truy hồi và điểm tiếp tục | A01–06, A13 |
| [02 · Ngữ cảnh](02-evidence/spec.md) | [Kho riêng, xác nhận và rút](02-evidence/session.md) | Tách sự việc, lưu có quyền, không lẫn chủ thể | A10–13 |
| [03 · Luật và điểm](03-rules/spec.md) | [Đối chứng ưu tiên](03-rules/cases.md) | L01–L14, hành động và điều kiện dừng, P1 bất biến | A01–06, A11 |
| [04 · Câu hỏi](04-questions/spec.md) | [Bộ chọn đọc kho](04-questions/selector.md) · [Danh mục](questions.json) | 49 câu, 194 lựa chọn, 12 nhóm và câu chung, không hỏi lại ý đã biết | A06–12 |
| [05 · Kho tri thức](05-knowledge/spec.md) | [Sổ duyệt](05-knowledge/01-sources/review.md) · [Kết quả từng thẻ](05-knowledge/02-claims/review.md) | 14 kho logic, 6 phần việc từ duyệt tới kiểm thử | A14–17 |
| [06 · Giao diện và lời đáp](06-experience/spec.md) | [Tình huống và mẫu](06-experience/replies.md) | 18 HAX, lời giải thích dễ hiểu và giới hạn diễn giải | A03, A18–22 |
| [07 · Đánh giá](07-evaluation/spec.md) | [Kiểm kho](05-knowledge/06-tests/spec.md) · [Chạy lại 006](../006-mira-kb-hax/09-eval/spec.md) | Bộ đối chứng, điều kiện chặn và báo cáo số ca | A01–24 |
| [08 · Vận hành](08-monitoring/spec.md) | [Phát hành và thu hồi](05-knowledge/04-release/spec.md) | Biên nhận có giới hạn, chỉ báo và xử lý sự cố | A21–24 |

**Thứ tự tích hợp đề xuất.** Chốt phiên bản lệnh ở 02 và hợp đồng trước. Có thể xây luật 03, bộ câu 04 và sổ 05 riêng bằng dữ liệu giả. Nối 01 với đầu ra có kiểu, rồi nối 06. Nhóm 07 và 08 viết đối chứng và biên nhận từ đầu. Chỉ mở phiên mới khi đạt yêu cầu đo bên dưới. [Checklist và lệnh kiểm](checklists/requirements.md).

**Ví dụ để duyệt.** Trang có ô mã xác thực. Điều đó chỉ chứng minh có ô nhập. Nếu người dùng nói có người nhắn riêng, Mira có thể hỏi [Q03](04-questions/spec.md#q03). Chọn “Chỉ nhập trên trang họ gửi” mô tả *yêu cầu*. Khi người dùng xác nhận **đã nhập trên trang họ gửi**, Mira chuyển sang hướng dẫn bảo vệ tài khoản. Chọn “Đọc cho họ” thì cảnh báo ngay, không ép trả lời tiếp.

## User Scenarios & Testing

### User Story 1 — Nhận hướng dẫn đúng lúc (ưu tiên P1)

**Lý do** Một lời khuyên chậm có thể đến sau lúc người dùng chia sẻ mã. **Kiểm độc lập** Cho kho hướng dẫn mất kết nối khi xem một lượt có yêu cầu đọc mã.

1. **Khi** có kết quả cho liên kết, **thì** Mira chỉ đúng phần đã xét, căn cứ mở được và giới hạn. Điểm thấp không bảo đảm an toàn.
2. **Khi** người dùng xác nhận đang bị đòi đọc mã, **thì** Mira yêu cầu dừng chia sẻ ngay, không đợi kho, không hỏi hết danh sách. Nếu đã lộ mã, ưu tiên bảo vệ tài khoản.
3. **Khi** chưa phân tích thành công, **thì** chỉ hiện hỗ trợ chung và cách thử lại. Không có điểm giả.

### User Story 2 — Trả lời bằng tình huống thật (ưu tiên P1)

**Lý do** “Có” không phân biệt bị yêu cầu với đã thực hiện. **Kiểm độc lập** Mở cùng lời nhắn trên điện thoại và máy tính, thử Q03, Q49 và sửa một ý.

1. Mỗi lần chỉ thấy một câu có ích, lý do hỏi, lựa chọn riêng, ô nhập cùng bước và cách bỏ qua hoặc dừng. Không có đáp án mặc định.
2. Khi chọn hai thao tác trong cùng tin nhắn, Mira đọc lại cả hai trước khi lưu. Nếu chuyển sang “Tôi chưa rõ”, không giữ ngầm hai lựa chọn cũ.
3. Khi sửa “đã nộp cọc” thành “chưa nộp”, hướng dẫn về tiền đã chuyển biến mất. Dữ kiện về bên nhận còn nguyên. Mở lại trên thiết bị khác chỉ thấy điều đã xác nhận còn quyền xem.

### User Story 3 — Kiểm tra lời khuyên và quyền riêng tư (ưu tiên P1)

**Lý do** Người dùng cần tự kiểm tra nguồn và làm chủ dữ liệu. **Kiểm độc lập** Rút nguồn và quyền diễn giải trong lúc chờ trả lời.

1. Từng nhận định dẫn về đúng dấu hiệu trên trang, lời tự khai hoặc tài liệu được phép. Nếu tài liệu hết quyền, gỡ nội dung phụ thuộc và ghi lý do.
2. Từ chối chia sẻ vẫn xem được lời khuyên cục bộ. Tải lại không phát sinh lượt gửi khác. Xóa phần xác minh giữ kết quả ban đầu, xóa cả lượt chặn mọi đường đọc lại.

### User Story 4 — Biên tập và vận hành có trách nhiệm (ưu tiên P2)

**Lý do** Một thay đổi về nguồn có thể làm sai nhiều hướng dẫn cùng lúc. **Kiểm độc lập** Thử đưa một bản nháp vào sử dụng, sau đó rút nguồn của bản đủ điều kiện.

1. Biên tập viên thấy những câu, đáp án và thẻ bị ảnh hưởng. Người khác duyệt nội dung trước khi người phát hành kích hoạt. Người soạn không thể tự duyệt.
2. Người vận hành có quyền biết vì sao đã hỏi, im lặng, đổi hướng dẫn hay từ chối. Không xem được lời nhập gốc. Người đánh giá phân biệt tập thử đã xem và tập độc lập.

### Edge Cases

Hai liên kết trong một danh sách, hai bên nhận tiền, người kể hộ, lời cảnh báo trích dẫn, hành động chưa xảy ra, thông tin mâu thuẫn, bản chụp quá ngắn, rút quyền giữa hai lần đọc, gửi lặp sau mất mạng, hết hạn lúc sửa và hai thẻ cho lời khuyên trái nhau đều có [ca nghiệm thu](07-evaluation/spec.md).

## Requirements

### Functional Requirements

| Mã | Yêu cầu bắt buộc | Ca kiểm |
|---|---|---|
| FR01 | Giữ duy nhất điểm ban đầu, phạm vi và bằng chứng của đúng lượt. Không hiển thị điểm thử nghiệm. | A01–A03 |
| FR02 | Đặt Mira trong luồng kiểm tra, đối chiếu, xác minh và hướng dẫn. Hỗ trợ bàn phím, điện thoại, đọc lại và thử lại. | A03, A18 |
| FR03 | Cảnh báo trước khi tra tài liệu nếu người dùng đang đứng trước nguy cơ cấp thiết. Ưu tiên xử lý hậu quả nếu hành động đã xảy ra. | A04–A06 |
| FR04 | Chọn câu theo thông tin còn thiếu, chỉ hỏi khi câu trả lời có thể đổi bước tiếp theo, tôn trọng trần từng lượt. | A06–A09 |
| FR05 | Hiện nhãn riêng theo câu. Tách chưa rõ, không phù hợp, bỏ qua và dừng. Kiểm số lựa chọn và ý loại trừ. | A07–A09 |
| FR06 | Hiểu câu tiếng Việt trong phạm vi hỗ trợ, tách người, việc và thời điểm. Cho xem trước, xác nhận, sửa và rút từng ý. | A10–A12 |
| FR07 | Ngăn ghi đè giữa các thẻ trình duyệt, gửi lặp, dùng chéo tài khoản hoặc hồi sinh dữ liệu đã xóa. | A12, A13 |
| FR08 | Chỉ dùng thẻ đúng tình huống, thời điểm, phạm vi và quyền. Không trích gợi ý thiếu dữ kiện. | A14–A16 |
| FR09 | Quản lý phiên bản đồng bộ, quyền nguồn, rà soát độc lập, thu hồi, quay lui và đề nghị bổ sung. | A15–A17 |
| FR10 | Tách quyền lưu, đóng góp, diễn giải ngoài. Tối đa một lần gửi cho cả lượt kiểm tra. Luôn có hướng dẫn khi từ chối hoặc lỗi. | A19–A21 |
| FR11 | Phân biệt điều quan sát, điều tự khai, nội dung nguồn và giới hạn. Không xin bí mật hoặc tự mở liên kết. | A01, A04, A16, A22 |
| FR12 | Đo và truy vết được từng quyết định, vẫn che nội dung riêng tư. Phân biệt số hồ sơ với số lần thao tác. | A21–A24 |

### Key Entities

**Lượt kiểm tra** gắn một kết quả với một liên kết. **Phiên** giữ các lần hỏi và phiên bản đã dùng. **Sự việc** tách đối tượng, hành động và thời điểm. **Dữ kiện** có nguồn, trạng thái xác nhận và lịch sửa. **Câu hỏi** chứa những lựa chọn hợp lệ. **Thẻ hướng dẫn** ghép điều kiện với các nhận định có nguồn. **Bản phát hành** xác định bộ câu, luật, nguồn, mẫu và phạm vi được phép. **Biên nhận** cho biết quyết định và lý do đã xảy ra.

## Success Criteria

### Measurable Outcomes

- **SC01** Trong toàn bộ ca bắt buộc, không đổi điểm, không hỏi vượt trần, không ghi nhầm chủ thể, không để lộ bí mật và không trích nguồn mất quyền.
- **SC02** 100% tình huống khẩn trong bộ đối chứng có bước bảo vệ đúng trước khi hỏi thêm. Ít nhất 95% cảnh báo khẩn hiện trong một giây từ lúc nhận đủ dữ kiện trên môi trường đo đã công bố.
- **SC03** Trong bài thử 24 người, ít nhất 21 người hoàn thành kiểm tra và chọn được bước tiếp theo trong hai phút không cần trợ giúp. Ít nhất 20 người phân biệt tự khai với bằng chứng và chấm mức dễ hiểu từ 4/5.
- **SC04** Từng đáp án có phép kiểm ý nghĩa, từng thẻ có ca áp dụng và loại trừ. Ít nhất 95% tình huống cần nguồn trong tập độc lập giữ đủ căn cứ khi đến mắt người dùng. Không gán nguồn ở ca phải từ chối.
- **SC05** Không có lượt gửi ngoài trái phép hoặc lặp. Toàn bộ tình huống mất kết nối vẫn có hướng dẫn cục bộ nếu đã nhận đủ dữ kiện và còn quyền. Người kiểm toán tái dựng đúng cả 24 ca bắt buộc.

## Assumptions

Đây là yêu cầu cho bản kế tiếp. Phạm vi là website và tin nhắn liên quan do chính người dùng mô tả bằng tiếng Việt. Giữ nguyên cách tính điểm và hạn xác minh hiện có. Không xác minh danh tính, thực hiện giao dịch, truy cập trang đích, huấn luyện mô hình hay tự cấp quyền xuất bản. Các quy mô và ngưỡng nghiệm thu mới là đề xuất, chưa có kết quả thử người dùng. Bản này thay phần thiết kế tương tác Mira cho phiên mới khi được duyệt. [004](../004-frontend-backend-integration/spec.md) tiếp tục mô tả nền tích hợp.
