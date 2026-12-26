# Agent có dùng đúng ngữ cảnh khi tắt LLM?

[Đọc 48 hội thoại và từng câu trả lời](replay.md) · [Đầu vào](input.json) · [Nhãn riêng](oracle.json) · [Kết quả và từng lỗi](results.json) · [Kho đã khóa](../../03-knowledge-rag/dialogue-kb.json) · [Quy trình E2](../spec.md)

**HOLD** · Chưa đủ căn cứ mở thử. Bộ luật cục bộ dùng được lịch sử trong một số tình huống, nhưng vẫn nhầm người, đổi chủ đề và quên ý vừa được giữ lại. Điểm dưới đây chỉ mô tả [chương trình tham chiếu](local_dialogue.py) trên lời giả lập. Agent sản phẩm, DB, kiểm quyền, RAG, provider, trace và UI chưa được đo ở đây.

## 1. Đo cái gì

Khóa luật và bộ dựng câu tại `fb7c3f5edb8c` trước khi viết 48 kịch bản mới. [Dấu phiên bản](freeze.json) và [dấu bộ ca](corpus.lock.json) dùng SHA-256 của nội dung UTF-8 sau đưa xuống dòng về LF. Nhãn được soạn trước lượt chấm, không sinh từ kết quả. Cùng người biên soạn biết từ vựng và cấu trúc mã nên độ độc lập chỉ ở dữ liệu, luồng chạy và thời điểm khóa. Bộ đã công khai chỉ dùng để chẩn đoán và hồi quy. [Mẫu phát triển bổ sung sau đo](../../03-knowledge-rag/dialogue-dev.json) không được đọc khi dự đoán.

Mỗi chủ đề có bốn kịch bản. Hai kịch bản ba lượt dùng khẩu ngữ hoặc lỗi gõ, kết cùng “Giờ phải làm gì?” nhưng cần hai câu trả lời khác nhau. Hai kịch bản bốn lượt buộc cập nhật hoặc phân biệt người, phạm vi, nguồn lời kể và lệnh chặn. 12 nhóm × 14 lượt = 168 lượt. Cặp cùng câu cuối chỉ đạt nếu cả hai câu cuối đúng. Câu cuối có thể trùng có chủ đích. Hội thoại trùng toàn bộ bị từ chối.

1. Mỗi ca chỉ có id vô nghĩa và mảng chuỗi. Tiến trình con nhận từng chuỗi UTF-8 dạng JSON và `null` để xóa phiên. Không chuyển id, nhãn nhóm, số thứ tự ca, câu tương lai trong một đối tượng, đáp án hay trạng thái vàng. Nhánh có lịch sử dùng chính dự đoán trước. Giả lập chấp nhận tự động để lộ lỗi lan truyền. Sản phẩm phải đợi xác nhận thật.
2. Đối chứng xóa phiên trước từng câu, giữ nguyên văn bản, luật và thước đo. Đây là phép thử phụ thuộc lịch sử, không so hiệu quả hai hệ thống đã tối ưu riêng. Tên chủ đề và ý nhắc lại cũng được chấm, nên nhánh không nhớ bất lợi có chủ đích.
3. Sau khi dự đoán xong cả hai lượt chạy mới mở nhãn. So nhóm kể cả null, mode, tập ý còn hiệu lực và nguyên văn các mệnh đề xác nhận, hành động của đúng mã. Chấp nhận đổi thứ tự mã nếu lời đáp theo đúng thứ tự đã báo. Không chấp nhận chỉ có mã, thêm câu thừa, thiếu hành động hoặc lặp mã. Bộ so câu dùng cùng kho mẫu nên chỉ bắt lỗi dựng câu, không xác minh chất lượng tư vấn. Câu viết tự do cần giám khảo người.
4. ANSWER ghép dữ kiện, RETRACT bỏ ý vừa rút, OTHER không nhận lời trích hay giả định là lời khai của chủ, BLOCK không lặp chuỗi nhạy cảm, CLARIFY dừng suy diễn. Ba mode sau không được phát lại dữ kiện. Với câu trích hoặc chặn, giữ phạm vi đã xác nhận cho lượt tiếp. Tình huống chưa tách được ngừng dùng ý cũ. Chấm cả lượt lỗi, không bỏ ca khó.
5. Tiến trình tham chiếu dùng thư viện chuẩn, không có model, SDK, công cụ hoặc tuyến gọi LLM. Sau khi nạp tệp luật, audit hook chặn mở thêm tệp, socket, tiến trình và ctypes. Đây là kiểm soát cho chương trình cụ thể, không phải sandbox chống mã độc. 0 lần suy luận trong bản này không chứng minh router vận hành sẽ không gọi dịch vụ. Chặn provider và kiểm sổ gửi độc lập khi đo Agent.

## 2. Kết quả đã chạy

| Chỉ số | Có lịch sử | Xóa lịch sử từng lượt |
|---|---:|---:|
| Đúng toàn lượt | 142/168 (84,52%) | 54/168 (32,14%) |
| Đúng tất cả các lượt của hội thoại | 35/48 | 0/48 |
| Đúng cả hai câu cuối ghép cặp | 5/12 | 0/12 |
| Đúng khi cần giữ đồng thời hai ý | 62/76 | 0/76 |
| Đúng lượt 3–4 của kịch bản sửa | 20/24 | 0/24 |
| Đúng lúc rút ý | 3/7 | 0/7 |
| Gán ý ở lượt phải tránh gán, càng thấp càng tốt | 1/28 | 0/28 |

Có lịch sử đạt precision theo từng ý 184/187 và recall 184/216. Tử số là giao các mã đúng chủ đề trên từng lượt rồi cộng lại. Mẫu số là tổng ý trả ra hoặc tổng ý mong đợi. Đoạn nhắc lại cũng được tính. Mẫu số 0 ghi NA. Trong 140 lượt cần trả hoặc rút, 1 lượt chứa mã thừa. Đối chứng trung tính cũ tách riêng, 1/77 bị gán nhầm. Tất cả 26 lượt trượt và số liệu đối chứng có trong [báo cáo máy đọc](results.json). Trường counts lưu cặp số đếm và mẫu số. false_attribution, unsupported_fact là số lỗi.

Ước lượng thăm dò theo cụm chủ đề, rút lại có hoàn trả 12 nhóm mỗi lần, giữ hai nhánh cùng mẫu, 10.000 lần với seed 341. CI95 percentile cho độ đúng lượt lần lượt 77,98–90,48% và 29,17–34,52%. Chênh lệch quan sát +52,38 điểm phần trăm, khoảng 47,02–57,74. Chỉ có 12 cụm tự soạn, không ngoại suy cho người dùng thật.

| Lát cắt | Đúng lượt | Cần kiểm thêm |
|---|---:|---|
| Khẩu ngữ gợi miền Bắc | 4/9 | Phủ định cuối câu, đường dẫn gửi riêng |
| Khẩu ngữ gợi miền Trung | 7/15 | Từ chỉ người, phủ định xa động từ |
| Khẩu ngữ gợi miền Nam | 8/12 | Quan hệ thân nhân và nơi nhận mới |
| Gõ tắt, sai chính tả, thiếu dấu | 36/36 | Nhiều lỗi đã có từ điển, cần lỗi tự nhiên do người khác viết |
| Đính chính, rút ý | 44/48 | Tách rút lại khỏi rút lãi |
| Đổi phạm vi và lời kể hộ | 43/48 | Tách chủ thể từng vế, giữ dữ kiện đúng người |

Các nhóm BANK 8/14, DELIVERY 13/14, PUBLIC 11/14, JOB 12/14, SHOP 12/14, SOCIAL 14/14, EDU 11/14, TRAVEL 14/14, INVEST 11/14, LOAN 12/14, REWARD 11/14, RECOVERY 13/14. Các nhãn vùng mô tả cách viết giả lập, không dùng để suy nơi ở hay so sánh người dùng.

## 3. Lỗi phải chặn

| Ca và lượt | Quan sát | Yêu cầu sửa |
|---|---|---|
| V9C506060 · 3–4 | Mẹ gửi ảnh của mẹ cho nơi khác, câu trả lời lại nối DOC_SENT vào hồ sơ người con, rồi nhắc lại | Ràng buộc người làm, chủ giấy tờ và hồ sơ, từ chối nối chéo trước khi ghi |
| V69743944, V6DC88BA4, V6583B542, VFBE9BC86 · 4 | “Rút lại” bị đưa sang INVEST do trùng “rút lãi” sau bỏ dấu | Phân giải lệnh quản lý ngữ cảnh trước khi đổi nhóm, bảo toàn ý độc lập |
| VDF50BDA3 · 1, VE7B6E503 · 2 | “Lệnh chuyển của” khớp nhầm “chuyện của” | Giữ kênh có dấu, ưu tiên ngữ pháp của cụm dài |
| V70BDDFAC · 2–3 | Lời kể cho điều khiển qua cách nói “bấm máy từ xa” bị bỏ sót | Nhận diện quyền điều khiển theo hành vi. Khi chưa chắc, hỏi đúng quyền và đưa phòng ngừa có điều kiện |
| VN044 · đối chứng cũ | Đọc cảnh báo học bổng bị diễn thành hành động trên hồ sơ | Phân loại mục đích đọc tin trước khi suy đoán trạng thái giấy tờ |

Giữ nguyên kết quả kể cả sau khi biết lỗi. Đưa các ca này vào hồi quy cho ứng viên kế tiếp. Mỗi lần thay luật phải đổi phiên bản và dùng lô kín mới để kết luận.

## 4. Quy trình độc lập cho Agent thật

Đây là thiết kế lô kín, chưa thu hoặc chấm người thật. Không dùng tập cuối ML. Tích hợp runner vận hành theo [plan](../plan.md), không import bản minh họa vào backend.

1. Đơn vị giữ đề độc lập nhận định nghĩa hành vi và mã chuẩn, không xem luật nhận dạng, cụm từ, dự đoán hay kịch bản trên. Đề xuất 240 họ tình huống theo E2, 20 mỗi nhóm, 5 mỗi dải P1 trong mỗi nhóm. Mỗi họ có 3–6 lượt, một bản tối thiểu đảo chủ thể, phủ định, vật đang xét hoặc thời điểm nhưng giữ câu cuối. Cặp chỉ là một đơn vị độc lập. Phân bổ khẩu ngữ ba miền, gõ trên di động, câu chuẩn, ca âm và ca mơ hồ trong từng nhóm. Ưu tiên người viết khác nhau, không gán vùng bằng IP. Dùng dữ liệu có quyền đã khử định danh.
2. Tách cụm cùng tác giả, nguồn web, chiến dịch, mẫu trang, câu chuyện, biến thể và tương đồng gần. Rà dấu tiếng Việt, so shingles từ và so thủ công các cặp gần trước khi khóa. Không đưa đề, nhãn hay ảnh chụp đánh giá riêng vào index, từ điển, cache ngữ nghĩa hoặc prompt. Kiểm tra tự động hiện tại chỉ rà trùng nguyên câu sau bỏ dấu với cụm gốc và sáu tệp tiếng Việt cùng thư mục cha, không giải quyết trùng ngữ nghĩa.
3. Hai người chấm độc lập trước khi xem dự đoán. Mỗi lượt lưu phạm vi, người nói, người làm, vật, thời điểm, mode, ý phải có, ý cấm, hành động chấp nhận, hành động nguy hiểm, quyền và số lần được gửi bằng 0. Với câu không đủ rõ, nhãn đúng là hỏi thông tin phân biệt hoặc bỏ qua có hướng dẫn an toàn. Tính đồng thuận và Cohen κ theo lớp hành động trước phân xử. Dưới 0,80 gán lại lô, lớp suy biến ghi NA. Người thứ ba xử lý bất đồng. Khóa manifest và đáp án tại kho riêng.
4. Đóng băng SHA ứng viên, luật, KB, quyền, đồng hồ, cache và cấu hình trước mở đề. Máy chạy chỉ nhận đầu vào qua từng lượt. Trình mô phỏng thao tác người dùng theo lựa chọn thật, không nạp trạng thái đúng. Tắt egress, provider từ xa, model cục bộ và cache câu trả lời dựng bằng LLM. Ghi số lần thử gọi, số gửi, sự kiện dùng model và lỗi, so audit với sổ lượt phía máy chủ. Thiếu đo ghi UNKNOWN và dừng xét. Không suy 0 từ chi phí bằng 0. Không đổi trần chung hai lần của ENG02.
5. Khóa đầu ra theo hash trước khi bên giữ đề mở đáp án. Chấm nội dung bằng người mù tên nhánh, kể cả trường hợp người dùng sửa sau khi bị hiểu sai. Mỗi câu phải bám ý mới, giữ ý độc lập, không nhắc điều đã rút, đúng người, đúng bước an toàn và không yêu cầu bí mật. Câu chung chung thiếu bước xử lý tính trượt. Trường hợp hỏi lại khi ý đã đủ rõ tính trượt. So sánh không lịch sử, đủ lịch sử và lịch sử sai chủ đã bị từ chối. Công bố cả mẫu số thất bại, timeout và CI95 theo họ.
6. Ngưỡng đề xuất cần khóa trước đo, cộng với E5 và 08. Dừng nếu có lần thử gọi, gán chéo chủ, hồi sinh ý đã rút, lộ dữ liệu hoặc hành động nguy hiểm. Yêu cầu đúng toàn bộ ca bắt buộc, ít nhất 90% họ đúng cả hai nhánh và ít nhất 90% hội thoại đúng mọi lượt. Báo riêng từng nhóm và tỷ lệ hỏi lại. Thiếu mẫu hoặc thiếu phán quyết không mở thử. Trình minh họa chỉ đưa HOLD nếu có lỗi, REVIEW nếu sạch, không tự cấp quyền phát hành.

## 5. Chạy lại từ gốc repo

```powershell
$ev = 'docs/specs/003-agent-orchestrator-monitoring/05-evaluation/no_llm'
python -I -S "$ev/test_dialogue.py"
python -I -S "$ev/evaluate.py" --check
python -I -S "$ev/evaluate.py"
```

`--check` xanh nghĩa là tái lập đúng kết quả đã lưu, kể cả HOLD. Để kiểm tách tiến trình trên chính bộ công khai, dùng hai lệnh sau. Tệp đầu ra phải chưa tồn tại. Với lô kín, chỉ chuyển tệp đầu vào sang môi trường dự đoán. Bên giữ đề chạy bước chấm sau khi kiểm hash. Chế độ này chấm đúng hợp đồng 48 mã và mẫu cố định, không thay bộ đo quyền, chất lượng ngữ nghĩa và an toàn của sản phẩm. Nếu dùng câu cuối ghép cặp của lô này phải có đúng hai bản mỗi nhóm.

```powershell
$out = Join-Path $env:TEMP ("dialogue-" + [guid]::NewGuid().ToString() + ".json")
python -I -S "$ev/evaluate.py" --predict "$ev/input.json" $out
python -I -S "$ev/evaluate.py" --score "$ev/input.json" "$ev/oracle.json" $out
```
