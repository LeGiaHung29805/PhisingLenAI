# VN-SCOPE-7 · Kho nghĩa tiếng Việt và câu hỏi ngắn

[Đặc tả KB](../spec.md) · [Luật xử lý](../../02-agent-rules-risk/scope7.md) · [240 cặp thử mới](../../../../../eval/agents/vn_scope7/README.md) · [Lỗi cần duyệt](../../../../../eval/agents/vn_scope7/review-queue.md)

**DRAFT_LOCAL.** Các cụm này giúp diễn giải phát ngôn và chọn câu hỏi. Việc một người nhắc tên dịch vụ, tiền hay thiết bị không đủ để xác nhận đã thanh toán hoặc đã cấp quyền. Tách dữ kiện tự khai trong phiên, dấu hiệu truy hồi, danh sách câu hỏi và nguồn có thể kiểm chứng.

## Dữ liệu bổ sung

| Thành phần | Nội dung | Dùng ở đâu |
|---|---|---|
| [Miền của sự việc](meaning.vi.json) | 177 mục thuộc 12 nhóm, gồm 20 INVEST, 23 JOB và 21 RECOVERY | Nhận diện lĩnh vực ứng viên. Cụm “nhận cọc” dễ xuất hiện ở cả việc làm và lưu trú. |
| [Dấu hiệu về người nói](meaning.vi.json) | 21 cách chỉ người thân, 27 quan hệ khác, 18 kiểu thuật lời, 29 cách nói sở hữu | Xác định ai hành động, thiết bị hay khoản tiền thuộc ai. |
| [Dấu hiệu thay đổi](meaning.vi.json) | 19 cách nói thay đổi, 28 cách diễn đạt không đổi | Chỉ có giá trị khi đi cùng nơi nhận, người nhận hoặc tài khoản liên quan. |
| [Giao dịch](meaning.vi.json) | 20 dấu hiệu thanh toán, 27 dấu hiệu ứng một phần, 15 dấu hiệu phí, 24 cụm về nơi nhận | Tách tiền ứng, phí, tiền đã mất, lương và khoản được nhận. |
| [Quyền và độ chắc chắn](meaning.vi.json) | 16 dấu hiệu điều khiển thiết bị, 30 dấu hiệu chưa chắc | Phân biệt được đề nghị, đã cho phép, từ chối và chưa xác định. |
| [Câu hỏi bổ sung](clarify.vi.json) | 24 câu theo 3 nhóm × 2 trường × 4 lý do, thêm 3 câu chọn vụ và 3 câu phân biệt ý cần bỏ | Chỉ xem trước có kiểm tra điều kiện. Không thay đổi câu trả lời chấm điểm. |

451 mục gồm 177 dấu hiệu miền và 274 dấu hiệu ngôn ngữ. Đây là số mục theo vai trò, một cụm có thể phù hợp nhiều vai trò. Không tính thành 451 bài viết hay 451 tình huống độc lập. Kế thừa [từ vựng cập nhật trường và 24 câu hỏi bản 6](../scope6/README.md), [dấu hiệu vị ngữ 6.1](../scope6_1/README.md) và [48 trạng thái](../dialogue-kb.json). Mã và hash cụ thể được kiểm khi nạp [Agent thử nghiệm](../../../../../eval/agents/vn_scope7/agent.py).

## Cách đọc một lượt

| Nhóm | Câu hỏi nghiệp vụ thứ nhất | Câu hỏi nghiệp vụ thứ hai | Lỗi cần tránh |
|---|---|---|---|
| INVEST | Người hỏi đã thấy tiền về nơi nhận hay mới thấy số trên nền tảng? | Phí được trừ ngay hay có yêu cầu chuyển riêng? | Suy ra đã chuyển phí chỉ từ lời bên kia yêu cầu, coi ảnh chụp là tiền thực nhận. |
| JOB | Người hỏi chưa ứng hay đã ứng một phần để nhận việc? | Nơi nhận cọc có đổi so với trước không? | Đồng nhất đổi người nhắn tin với đổi nơi thu, lẫn tiền ứng và lương, lẫn hàng hóa hoặc phòng nghỉ. |
| RECOVERY | Người hỏi có trả phí cho bên hứa lấy lại tiền chưa? | Trên thiết bị của họ, yêu cầu điều khiển đã được chấp thuận hay bị từ chối? | Dùng số tiền mất ban đầu làm phí dịch vụ, suy từ yêu cầu thành đã cấp quyền, dùng tình trạng máy người khác. |

Bốn lý do chọn câu hỏi là chưa rõ, lời thuật lại, chưa rõ chủ thể và cần sửa. Chẳng hạn, nếu chưa phân biệt được thay đổi nào ở JOB, câu xem trước là “Họ chỉ đổi người nhắn tin hay đổi cả nơi nhận cọc việc?”. Nếu còn hai thông tin và muốn bỏ một ý ở RECOVERY, câu gợi ý là “Bạn muốn bỏ ý về tiền phí hay về quyền trên thiết bị?”. Không xin OTP, mật khẩu, số thẻ hoặc giấy tờ.

### Ranh giới khi xem trước

- Mỗi lần `step` xóa gợi ý lượt trước. Chỉ tạo khi kết quả cần hỏi rõ, chủ đề thuộc ba nhóm và có dữ kiện trước đó. Không tự điền câu trả lời vào phiên.
- `preview_followup` chỉ trả câu khi cả `authorized` và `current` là giá trị đúng kiểu boolean. Kiểm lại khóa sự kiện, phiên bản, thế hệ chỉ mục, nguồn được bật và chưa thu hồi. Đây là điều kiện trong bộ thử. Khi tích hợp, máy chủ phải cấp các cờ từ quyền thật.
- Khi có nhiều vụ, ưu tiên xác định đúng vụ. Khi chưa biết phải bỏ trường nào và còn cả hai trường, hỏi phân biệt. Không nhắc lại nội dung đã rút. Nếu không xác định được trường phù hợp, trả rỗng.
- Cần chấm riêng việc câu hỏi có đúng phần thiếu, có gây hỏi lại dư thừa và liệu người dùng có sửa được trạng thái ở lượt sau. Điểm 162/240 không bao gồm hiệu quả của 30 câu hỏi này.

## BM25, Gemini và thay nhà cung cấp

[BM25](https://www.elastic.co/docs/reference/elasticsearch/index-settings/similarity) xếp hạng theo từ khóa, có xét độ hiếm, tần suất và độ dài tài liệu. [Gemini Embedding](https://ai.google.dev/gemini-api/docs/embeddings) mã hóa nội dung thành vector để so độ gần nghĩa. Mô hình sinh lời thoại là bước khác. Đợt này chạy hoàn toàn cục bộ. Bản kết hợp dùng bảng cosine của `gemini-embedding-2` 768 chiều từ đợt trước. Không chuyển câu hỏi mới sang Google.

[Bộ dựng](../../../../../src/phisinglenai/knowledge/embedding_provider.py) tách khai báo không gian vector và hàm mã hóa. Khi đổi bộ mã hóa, tạo `Space` khác, chạy `compile_snapshot` cho cả tài liệu và hồ sơ truy vấn, đối chiếu danh mục và hash đã duyệt độc lập rồi cấp chỉ mục từ `make_index`. Không ghép hai không gian khác nhau. [Hướng dẫn chi tiết](../scope6/README.md) có các bước kiểm ngưỡng và quay lui. Có thể thử hai bộ đã ghim từ thư mục gốc.

```powershell
.venv/Scripts/python.exe -I -S -X utf8 eval/agents/vn_scope6/provider_demo.py google
.venv/Scripts/python.exe -I -S -X utf8 eval/agents/vn_scope6/provider_demo.py local
```

`local` dùng bộ ký tự 2.048 chiều để đối chứng. Mã nạp cũ của VN5 còn kiểm tệp Gemini khi khởi động, kể cả khi chọn đối chứng. Hai lệnh đổi bộ điểm truy hồi ngoại tuyến. Chưa có chuyển đổi tự động API chat khi đang phục vụ, chưa kiểm được độ trễ của nhà cung cấp mới.

## Mối liên hệ với bằng chứng

Không dùng riêng thứ hạng để ghi tiền, quyền truy cập hay lời tư vấn. Câu mở `TRAVEL-04` cho thấy kiểm sai lĩnh vực vẫn có thể để thẻ JOB đi qua. Tách rõ `grounded` trong trace, nghĩa là có dấu hiệu trong lời kể, với việc kiểm từng bước theo [bằng chứng bên ngoài](../scope5/evidence.md). Chỉ 69/359 lượt trả lời đạt của bản 7 có bằng chứng trực tiếp dạng nháp cho đủ các bước, chưa có lượt nào được phép công bố. Theo dõi [kết quả kiểm lại](../../../../../eval/agents/vn_scope7/evidence-coverage.json) riêng với điểm ngữ cảnh.
