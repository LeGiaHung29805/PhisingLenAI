# Đo phản hồi theo ngữ cảnh không gọi mô hình

[Thẻ và ví dụ](../03-knowledge-rag/grounded-guides.md) · [Nhật ký chụp](../03-knowledge-rag/snapshots.md) · [Runner](check_guides.py) · [Bộ dò cục bộ](../03-knowledge-rag/context-lexicon.json)

## Dữ liệu phát triển mới

| Tệp | Nội dung | Cách dùng |
|---|---|---|
| [context-vi-input](context-vi-input.json) | 120 câu, 10 mỗi nhóm. Mỗi hướng dẫn có một câu trực tiếp, một lời diễn giải, bản không dấu của diễn giải, một lời trích hoặc kể hộ, một câu chưa rõ | Bộ dò chỉ thấy nhóm đã được xác lập và câu. ID chỉ nối kết quả |
| [context-vi-expected](context-vi-expected.json) | Mã đề xuất, ý cấm, quyết định và thẻ sau khi xác nhận | So sau dự đoán. Kiểm câu trái nghĩa cần chấm ngữ nghĩa, kiểm chuỗi chỉ là bước sàng lọc |
| [context-vi-probes](context-vi-probes.json) | 36 ca, mỗi nhóm một cách nói khác và hai ca cần tránh suy diễn | Chỉ chuyển group và text vào hàm đề cử. Sau khi đã sửa theo lỗi, xếp cả bộ này vào phát triển |
| [context-vi-edits](context-vi-edits.json) | 12 cuộc trao đổi, mỗi nhóm đổi một ý và giữ một ý | Runner dùng mã đính chính đã xác nhận, không tự giải nghĩa lời sửa bằng NLP. Điều thử là ngừng dùng thẻ cũ, thay rồi rút |
| [snapshot-index](../03-knowledge-rag/snapshot-index.json) | 98 đích, 89 bản chụp HTML khác hash. Quarantine ngoài Git | Đối chiếu byte, không phát hành theo mã 200 |

Mỗi nhóm có 13 câu thử mới và một diễn biến sửa. Câu không dấu cùng gốc có dấu, không cộng thành mẫu độc lập khi suy rộng. Cả dữ liệu thử và lời giải chỉ dùng ngoại tuyến. Không đưa chúng vào RAG, cache, prompt, huấn luyện hoặc tập kín. Đầu vào thật cần qua lọc riêng tư và phân quyền trước khi nhận diện.

## 52 đoạn đối chứng trên HTML thật

[Danh sách và mã vị trí](block-controls.json) nằm ngoài 23 trang trực tiếp hỗ trợ thẻ. Chỉ gán nhãn sơ bộ ở mức khối. MENU, INDEX và HEADLINE không cung cấp bằng chứng một người đang bị yêu cầu thao tác. WARNING có thể chứa ví dụ hoặc lệnh phòng vệ, không tự chuyển thành hành vi của người dùng. PRODUCT và SERVICE có thể là lời mời thao tác công khai, cần xem đích và ngữ cảnh. NOTICE cần phân biệt thông báo chung với yêu cầu cá nhân. Ví dụ khối VN031 có đề nghị quét QR tải ứng dụng, không chứng minh gửi mã cho người lạ. Không ép toàn trang thành nhãn âm.

Bộ kiểm so lại 52 hash đoạn ngoài 45 locator thẻ. Tách theo chủ xuất bản trước khi đánh giá kín vì khác URL có thể cùng tổ chức. Chưa có đánh giá độc lập của người thứ hai hoặc đo bộ phân tích DOM. Bản ghi trên Git chỉ có nhãn, chủ đề biên soạn và hash. Tái hiện trên bản gốc theo chỉ mục cục bộ.

## Kiểm chứng

Chạy ở gốc repo. Lệnh đầu dùng thư viện chuẩn, kiểm cấu trúc và mô phỏng cục bộ. Lệnh sau dùng nhóm dependency ml đã khóa để phân tích tĩnh bằng selectolax, không huấn luyện, không truy cập mạng khi replay.

```powershell
python docs/specs/003-agent-orchestrator-monitoring/validate_spec.py
uv run --offline --locked --group ml python docs/specs/003-agent-orchestrator-monitoring/05-evaluation/check_guides.py --raw data/raw/agent-vn/20261226
```

Mỗi dòng thẻ liên kết source tới snapshot.sha256 của đúng batch. Đọc file gzip giới hạn 2 MiB sau giải nén, đối chiếu chiều dài và SHA-256. Dựng lại cây bằng Lexbor 1.0.2, bỏ script, style, svg, noscript, iframe và template. Lấy h1–h4, p, li, td, article, section, main và body theo thứ tự DOM. Nối văn bản bằng khoảng trắng, chuẩn hóa khoảng trắng, bỏ chuỗi ≤15 ký tự, khử trùng chính xác theo thứ tự đầu tiên. Locator là index từ 0 trong danh sách này và SHA-256 UTF-8 của đoạn. Mất tệp hay thay một byte phải báo lỗi. Không dùng locator của lô này trên HTML vừa tải lại.

## Kết quả và giới hạn

- Đối chiếu trực tiếp 89 payload và 45 vị trí của 24 thẻ trên 23 trang. Mỗi thẻ có hai điều kiện riêng tư bắt buộc. Thử loại nguồn, sai sự kiện, thiếu một ý, bản cũ và quyền rỗng. Dùng quyền giả duy nhất cho kiểm logic. Không thay đổi trạng thái nháp hoặc hàng cách ly.
- Bộ 120 câu ban đầu sai T004 khi nhận nhầm lời kể về bạn. Sau khi bổ sung dấu hiệu chủ thể, khớp tập mã 120/120. Trên 12 câu diễn đạt thêm, lần đầu nhận đủ 7/12, 24/24 ca loại không gán dữ kiện. Bổ sung cụm từ và xử lý “không nhớ” với “không nhờ”. Sau chỉnh sửa đạt 12/12 câu và 24/24 ca loại. ASCII “khong nho” mơ hồ phải dừng. Các số cuối là kết quả hồi quy sau khi đã xem đáp án.
- Runner đọc đúng nhóm đã cấp. Không tự tìm nhóm từ URL, không tự ghi head, không gọi provider. 12 ca sửa kiểm trạng thái trong bộ nhớ. Không đo độ hiểu của người dùng, giao dịch DB thật, thu hồi đa tiến trình hay độ chính xác trên câu chưa thấy. Không có số liệu tiết kiệm tiền thật. 0 lượt ở đây là thuộc tính của luồng thử ngoại tuyến.
- Trước thử nghiệm, tách họ website, khuôn trang, biến thể cùng gốc và thời gian. Dùng câu mới do người độc lập biên soạn, bao gồm giọng địa phương, lỗi gõ, nhiều chủ thể, cụm phủ định lồng, đổi sự việc và trường hợp nghĩa gần. Đo riêng recall đề xuất, tỷ lệ gán nhầm chủ thể, tỷ lệ giữ đủ ý sau sửa, số lần hỏi lại, số câu cần người xác nhận lại, độ đúng từng trích dẫn, fallback thiếu ý và lượt gọi thực. Chưa có mẫu độc lập thì HOLD theo E5.
