# VN-SCOPE-5.1 · Dữ kiện, câu hỏi và nguồn

[Đặc tả tri thức](../spec.md) · [Thẻ, BM25 và Gemini](../scope5/README.md) · [96 cụm gợi ý](hints.json) · [Kho câu hỏi khóa trước đánh giá](question-bank.json) · [Bổ sung sau đánh giá](review-context.json) · [Báo cáo 240 cặp](../../../../../eval/agents/vn_scope5_1/README.md)

**DRAFT_LOCAL · HOLD.** Mặc định không mở truy xuất ngoài môi trường mô phỏng. Bản 5.1 dùng lại 12 thẻ, 9 mẫu đối chứng, 36 truy vấn chuẩn và bảng 756 cosine của [chỉ mục VN5](../scope5/index.json). Giữ nguyên văn bản lập chỉ mục BM25 và giá trị của ma trận Gemini. Không gửi thêm nội dung cho nhà cung cấp. 96 cách nói bổ sung chia đều tám cụm cho mỗi mã, có thể trùng nghĩa với cách nói cũ. Đây là từ vựng tra cứu, không phải 96 vụ việc đã xác minh.

## Hai thuộc tính độc lập trong từng nghiệp vụ

| Nghiệp vụ | Thuộc tính thứ nhất | Thuộc tính thứ hai | Ranh giới khi hỏi |
|---|---|---|---|
| INVEST | DISPLAY chỉ có số hiển thị, CREDITED có khoản thực nhận | FEE_EXTRA được yêu cầu nộp riêng, FEE_DEDUCT trừ trong khoản rút | Không lấy ảnh của người cùng nhóm làm biến động số dư của người hỏi. Trạng thái yêu cầu đóng riêng chưa chứng minh đã nộp |
| JOB | UNPAID chưa ứng, PART_PAID đã ứng một phần | CHANGED đổi nơi thu, SAME giữ nơi thu | Tách người giới thiệu, đơn vị tuyển và tài khoản thu tiền. Không gán nơi nhận lương thành nơi thu cọc |
| RECOVERY | FEE_UNPAID chưa trả phí hỗ trợ, FEE_SENT đã trả cho dịch vụ | ACCESS_DENIED chưa cho điều khiển, ACCESS_GIVEN đã cho | Tách khoản gốc bị mất khỏi khoản phí mới. Gửi ảnh, cài ứng dụng và cho điều khiển là các việc riêng |

Đây là các trạng thái có thể biểu diễn trong thí nghiệm. Khi chỉ biết người khác đề nghị, chưa chắc, đã rút ý, nhầm phiên hoặc không thấy dấu hiệu của một trường thì giữ trạng thái thiếu thông tin. Không mặc định trường chưa biết thành phủ định. Trong thực tế còn có trạng thái đã thu hồi quyền, chuyển đủ tiền, tiền quay lại, nhiều đơn vị hoặc thay đổi điều kiện. Cần mô hình hóa thêm trước khi mở đường trả lời thật.

## Từ đầu vào tới câu hỏi

1. [Bộ nạp câu hỏi](../../../../../src/phisinglenai/knowledge/draft_questions.py) kiểm băm, phiên bản, trạng thái và phạm vi mã. Thêm từ vựng vào một instance chỉ mục còn mới. Mỗi cụm sau chuẩn hóa có từ 2 đến 12 từ, chỉ ánh xạ tới profile đã có. Các từ alias không ghi vào nội dung nguồn, không được dùng làm trích dẫn.
2. [Bộ truy xuất](../../../../../src/phisinglenai/knowledge/hybrid.py) chọn cụm khớp dài, dùng số đo từ embedding của các truy vấn chuẩn. BM25 và Gemini tạo hai bảng riêng. Gộp theo nghịch đảo thứ hạng rồi giữ tối đa năm. Không có profile phù hợp thì nhánh dense rỗng. Câu người dùng không có embedding trực tiếp trong phép thử này.
3. [Luật chủ thể](../../../../../eval/agents/vn_scope5_1/discourse.py), [dấu hiệu hành động](../../../../../eval/agents/vn_scope5_1/claims.py) và [đối chứng ngoài nhóm](../../../../../eval/agents/vn_scope5_1/contrast.py) cùng ràng buộc cập nhật. [Agent](../../../../../eval/agents/vn_scope5_1/agent.py) xét trên bản sao trước khi ghi nhận. Kiểm chủ thể, phủ định, mức chắc chắn, đối tượng, chiều khoản tiền và thời gian. Luật yếu chỉ nhận mã còn trong danh sách cho phép và đủ điều kiện ngôn ngữ. Hai giá trị trái nhau cùng thuộc tính cần hỏi rõ. Các lỗi còn lọt đã được liệt kê trong [phân rã lỗi](../../../../../eval/agents/vn_scope5_1/breakdown.json).
4. `Agent.preview` chỉ dùng khi còn một trường chờ, có sự kiện đang chọn, có quyền, phiên bản hiện hành và thẻ đúng nghiệp vụ, thuộc tính. `variant` nhận 0 hoặc 1, mỗi nghiệp vụ có hai trường nên có 12 câu hỏi. Có thêm 12 câu xác nhận ngắn. Phần nhắc lại chỉ lấy từ trường còn lại đã xác nhận ở cùng sự kiện. Không lặp dữ kiện đang nghi vấn, không nối nguyên văn do người dùng nhập. Nếu không đạt trả về `None`. Bộ dự đoán giữ mẫu cũ để so sánh công bằng, không tính phần xem trước vào điểm.
5. Trước khi hiển thị ở ứng dụng thật phải đọc lại quyền, revision và hiệu lực nguồn, kiểm thay đổi phiên và thu hồi. Thí nghiệm chỉ mô phỏng cờ quyền và phiên bản. Không có ghi dữ liệu thật, quyền phát hành hay bước sinh câu từ LLM.

### Ví dụ đọc từ kho đã khóa

| Khi đang hỏi về | Đã xác nhận ở cùng sự kiện | Câu xem trước có thể chọn |
|---|---|---|
| Cách thu phí | CREDITED | Bạn đã xác nhận thực nhận khoản rút. Phí được khấu trừ từ tiền rút hay bạn phải gửi tiền riêng trước? |
| Nơi nhận cọc | PART_PAID | Bạn đã ứng một phần. Nơi nhận cọc cho công việc này còn như ban đầu hay đã thay đổi? |
| Khoản phí đòi tiền | ACCESS_DENIED | Bạn chưa cho họ truy cập thiết bị. Chỉ tính dịch vụ hứa lấy lại tiền, bạn đã trả khoản phí nào cho họ chưa? |

[Kiểm thử](../../../../../tests/unit/test_vn51_agent.py) bao gồm câu trích, phủ định, sửa lời, hoạt động xem trước, chuyển đối tượng, thu hồi và prompt injection. Khi trượt một ca thử cần cập nhật phiên bản phát triển riêng. Giữ mọi đầu vào, nhãn và khóa của lô mới để đo hồi quy.

## Bổ sung sau khóa · VN51-CONTEXT-1

[Chỉ mục rà bằng tay](review-context.json) bổ sung 12 câu hỏi, mỗi mã một câu, có giới hạn áp dụng, gắn với đúng một bước tư vấn để người duyệt rà tiếp. Khác với kho 12 câu xem trước, bộ này **chưa nạp vào Agent**. Băm của câu hành động phải trùng với `dialogue-kb.json`. Các gợi ý giả định chủ đề đã được chọn và người dùng đang trao đổi về đúng sự kiện. Không tự khẳng định hành động từ câu hỏi. Không phát hành câu hỏi này bằng điểm tương đồng.

| ID | Nguồn và nội dung dùng để rà | Giới hạn |
|---|---|---|
| B01 | [Đầu tư trực tuyến và lừa đảo lần hai · Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html) · Rút sớm, khoản hiển thị và lời mời lấy lại tiền | Kết luận về rút được tiền chỉ nêu giai đoạn đầu. Không tự gắn mốc thời gian |
| B02 | [Giả tuyển dụng và hứa hẹn chạy việc · Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-nup-bong-tuyen-dung-chay-viec-11350.html) · Xác minh việc tuyển, mục đích khoản thu, liên hệ khi đã chuyển | Không chứng minh một tài khoản cụ thể là hợp lệ |
| B03 | [Thông báo đã chuyển tiền giả · Công an Thanh Hóa](https://conganthanhhoa.gov.vn/phong-chong-toi-pham/thong-bao-tim-chu-so-huu-phuong-tien/canh-bao-thu-doan-lua-dao-lam-gia-hinh-anh-tin-nhan-chuyen-khoan-thanh-cong-de-lua-dao.html) · Kiểm tra tiền thực nhận qua kênh ngân hàng | Nguồn về thanh toán hàng hóa. Không xác minh được một sàn đầu tư |
| B04 | [Đổi tài khoản trong giao dịch với đối tác · xã Hưng Phú, Hưng Yên](https://hungphu.hungyen.gov.vn/canh-giac-voi-thu-doan-lua-dao-nham-vao-doanh-nghiep-ho-kinh-doanh-c21601.html) · Đổi thông tin nơi nhận qua tin nhắn | Trường hợp đối tác kinh doanh. Không tự áp dụng như một quy định tuyển dụng |
| B05 | [Tuyển cộng tác viên lồng tiếng và đọc truyện · xã Đại Phước, Đồng Nai](https://daiphuoc.dongnai.gov.vn/vi/news/an-ninh-quoc-phong/cong-an-xa-dai-phuoc-canh-bao-thu-doan-lua-dao-tuyen-cong-tac-vien-long-tieng-doc-truyen-truc-tuyen-bang-ai-1924.html) · Đối chiếu thông tin tuyển cộng tác viên và giao dịch đã thực hiện | Không xác nhận được danh tính riêng của đơn vị tuyển |

Năm tệp HTML HTTP 200 được lưu cục bộ ngoài Git ở `data/raw/agent-vn/vn51-sources`. [Bộ kiểm](../../../../../eval/agents/vn_scope5_1/review_context.py) dùng lại hàm tách HTML VN5 và ghim băm toàn văn, khối và 19 đoạn riêng. Chỉ số khối và câu từ 0. `begin` tính cả đầu, `end` loại trừ cuối. Có ba trường hợp củng cố căn cứ hiện có, một trường hợp chỉ áp dụng khi xác định rút lúc đầu, bảy trường hợp tham khảo bối cảnh, một trường hợp thiếu biểu phí. Không đủ căn cứ đổi mức của [ma trận 24 bước](../scope5/evidence.md). Không sử dụng các đoạn này làm chỉ dẫn thực thi, mẫu huấn luyện hoặc nguồn PUBLISHED.

[Phép đo sau khóa](../../../../../eval/agents/vn_scope5_1/evidence_coverage.py) chỉ dùng ma trận cũ. Gắn căn cứ ở cấp câu hiển thị phải vượt qua cả kiểm ngữ cảnh và hành động. Mọi bước trong cùng câu đều cần căn cứ đúng phạm vi. Hiện chưa có câu được cấp quyền xuất bản. Sai băm, quyền chưa duyệt, rút nguồn, thay điều kiện hoặc chuyển sang sự kiện khác thì ngừng cấp gợi ý theo phạm vi đó.

## Kiểm tra

```powershell
uv run --locked --group ml python eval/agents/vn_scope5_1/review_context.py --raw
uv run --locked --group ml python eval/agents/vn_scope5_1/evidence_coverage.py --raw
uv run --locked --group ml pytest -q tests/unit/test_vn51_agent.py tests/unit/test_vn51_evidence.py
```

Tùy chọn `--raw` cần bản chụp trên máy. Bỏ tùy chọn này chỉ xác minh bảng mô tả đã ghim, không xác nhận HTML gốc. [Ca chặn](../../../../../tests/unit/test_vn51_evidence.py) kiểm lỗi quyền, thiếu tệp, thiếu câu hành động, băm thay đổi và thu hồi nguồn.
