# 05.2 · Từ tài liệu sang mệnh đề và thẻ hướng dẫn

[Đề bài 40 thẻ](cards.md) · [Kết quả từng thẻ](review.md) · [Sổ nguồn](../01-sources/review.md) · [Điều kiện truy xuất](../03-retrieval/spec.md)

**Đầu ra bàn giao** gồm [JOB, INVEST, RECOVERY](money.json), [chín nhóm còn lại](sites.json) và [các ý dùng chung](base.json). Chỉ mức độ hỗ trợ ý chính đã được rà. Cả 40 bản đều `DRAFT_ONLY`.

| Nhãn đối chiếu | Số thẻ | Người biên tập làm tiếp |
|---|---:|---|
| DIRECT | 4 | K07, K10, K31, K38 có nguồn trực tiếp cho ý thu hẹp ở cột `claim`. Rà phần còn lại, quyền và kiểm độc lập |
| PARTIAL | 29 | Tách vế được chứng minh khỏi câu ghép. Bỏ hoặc bổ sung chứng cứ cho vế thiếu, không gắn một trích dẫn cho cả hai |
| GAP | 7 | K02, K05, K20, K25, K26, K37 và K39 không có bằng chứng trực tiếp đủ cho ý cần nói. Không dùng cả khi độ tương tự cao |

`sources` chỉ trỏ tới tài liệu hỗ trợ mệnh đề giới hạn, có thể thuộc các trường hợp khác nhau. `leads` là tài liệu liên quan nhưng không chứng minh ý đó. Hai trường đều không cấp quyền phát hành. Cột `exception` bổ sung điều kiện cấm bằng tiếng Việt để biên tập. Phải chuyển thành điều kiện có kiểu trước triển khai. Không dùng so khớp chuỗi hoặc cho LLM diễn giải cột này khi chạy.

## Hợp đồng lưu đề xuất

| Thực thể | Khóa và bất biến |
|---|---|
| Tài liệu | `(source_id, document_version, locale)`, nơi phát hành, nguồn gốc, ngày ban hành nếu xác minh được, thời điểm đo, hiệu lực, hash nội dung được phép, sổ quyền. Không ghi đè |
| Đoạn | `(document_version_id, span_id)`, mục, trang hoặc khoảng ký tự trong bản chuẩn, hash đoạn, loại văn bản. Từ chối khoảng rỗng, ra ngoài tài liệu hoặc dịch không có phiên bản |
| Mệnh đề | `(claim_id, version)`, một chủ thể, hành động, giai đoạn, phạm vi sản phẩm và địa bàn, ngôn ngữ, diễn giải đã duyệt. Mỗi ý thay đổi phải có phiên bản mới |
| Bằng chứng | `(claim_version_id, span_id, relation)`, quan hệ SUPPORT, LIMIT hoặc CONTRADICT, lý do, người rà, danh tính nguồn gốc, hạn dùng. LIMIT không tăng số hỗ trợ |
| Thẻ | `(card_id, version)`, mã nhóm, việc, điều kiện bắt buộc, điều cấm, giai đoạn, hành động tương thích, mã câu gợi ý tùy chọn, mệnh đề bắt buộc và phụ. Mọi mã thuộc cùng phiên bản từ điển |
| Phụ thuộc | Từ phiên bản đoạn tới mệnh đề, thẻ, câu, mẫu và bản. Lập chỉ mục chiều ngược khi soạn, so sánh lại lúc phát hành. Không cho phép cạnh trỏ sang bản chưa duyệt |

**Luật qua cửa.** Một nhận định được dùng khi đủ hỗ trợ trực tiếp đúng ngữ cảnh, có quyền diễn giải và hiện căn cứ, không có phản chứng chưa giải quyết. Hướng dẫn xử lý sự cố tiền hoặc tài khoản phải có ít nhất hai họ thực sự độc lập cho **từng mệnh đề**, một bên có thẩm quyền về dịch vụ và địa bàn. Thiếu nguồn bắt buộc thì loại cả thẻ. Thiếu ý phụ thì chỉ bỏ được nếu câu còn lại đủ nghĩa và mẫu rút gọn đã được duyệt. Không ghép hai thẻ để lách điều kiện.

## Biên tập ba trường hợp dễ sai

| Thẻ | Tách ý và ví dụ đối chứng | Kết luận |
|---|---|---|
| K08 | G05 hỗ trợ cảnh giác dùng tiền cá nhân để làm nhiệm vụ. G01 mô tả trả bằng tiền mã hóa. Không nguồn nào tự chứng minh cách lưu hợp đồng trong vụ Việt Nam. “Chưa đến kỳ trả” là Q26.WAIT | Giữ bước bảo vệ L07 khi có LOCKED. Không đưa hướng dẫn hậu quả của cọc đã nộp vào trường hợp mới bị yêu cầu |
| K18 | G02 nêu đòi nộp thêm để mở rút. G04 cùng họ. G07 nêu rút khó, không chứng minh yêu cầu nộp phí. Q36.INFO và Q36.DEDUCT phải bị loại | Tách nhận diện thủ đoạn khỏi câu đối chiếu hợp đồng. Kiểm riêng việc nộp thêm ở cùng khoản trước L03 |
| K24 | V05 mô tả phí dịch vụ, G03 nói về tài sản số. G10 hỗ trợ liên hệ ngân hàng nếu tài khoản bị ảnh hưởng. Đây là ba phạm vi khác nhau | Không gắn cả ba cho câu khẳng định sẽ lấy lại tiền. Nếu mới mất tiền ở vụ gốc, không dùng K28 cho phí chưa trả |

**Nghiệm thu mỗi thẻ.** Đổi lần lượt người, việc, thời điểm, bộ câu, quyền tài liệu và điều cấm trong cùng ví dụ. Ca dương chỉ được xem là phù hợp về ngữ nghĩa. Vẫn phải loại nếu là bản nháp. Đổi sang `negative` luôn loại kể cả có từ khóa trùng. Khi sửa thông tin, bỏ nhận định mất căn cứ trên cả màn hình và lịch sử. Dùng một bộ thử có quyền giả lập biệt lập cho ca dương khi phát hành, tuyệt đối không sửa cờ của sổ này.
