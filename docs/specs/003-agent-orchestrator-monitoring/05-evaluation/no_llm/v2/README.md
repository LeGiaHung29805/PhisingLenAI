# Đo thay đổi khi Agent chỉ dùng luật và lịch sử

[Đặc tả KB](../../../03-knowledge-rag/dialogue-v2.md) · [Hồi quy 26 lỗi](regression.md) · [48 hội thoại mới](replay.md) · [24 hội thoại phổ thông](standard.md) · [24 câu trung tính](neutral.md) · [Số liệu](results.json)

**HOLD** · Ứng viên V2 sửa đủ 26 lượt sai cũ. Trên bộ thách thức mới, phần cải thiện tập trung ở khẩu ngữ và cách gõ. Với cách diễn đạt phổ thông, độ đúng theo lượt giữ nguyên. Tập trung tính cho thấy mở rộng nhận diện cũng làm tăng gán nhầm. Chưa có kết quả Agent thật hoặc lô độc lập do người khác biên soạn.

## 1. Cách đọc bằng chứng

| Loại | Đầu vào và nhãn | Mục đích |
|---|---|---|
| Hồi quy cũ | [168 lượt](../input.json) và [nhãn cũ](../oracle.json) | Đã xem khi sửa luật, chỉ kiểm lỗi cũ và số lỗi mới phát sinh |
| Thách thức mới | [240 lượt](input.json) và [nhãn tách riêng](oracle.json) | 24 cặp, 48 hội thoại, 5 lượt mỗi hội thoại. Đo đúng câu cuối khi đổi lịch sử |
| Ca âm mới | [24 câu](neutral.json) và [nhãn](neutral-oracle.json) | Không được gắn lời dịch, trích, đọc tin, học tập hay phủ định thành hành động của chủ |
| Kiểm bổ sung | [120 lượt](standard.json) và [nhãn phổ thông](standard-oracle.json) | 24 hội thoại mới viết sau khi thấy chênh lệch lớn, ưu tiên từ quen thuộc cả hai bản. Kết quả thăm dò |
| REVIEW | [Luật bổ sung](../../../03-knowledge-rag/dialogue-review.json) và [test](test_compare.py) | Đã xem toàn bộ đáp án trước khi sửa. Chỉ dùng để chống tái phát |

V1 dùng [luật cũ](../local_dialogue.py). V2 dùng [luật mới](candidate.py). Khóa ứng viên và [giao thức](protocol.md) tại `aaf63746b7ff` trước khi viết lô thách thức. Cùng người biên soạn nắm từ vựng cả hai bản. Đầu vào và đáp án tách riêng, không có đánh giá mù bởi chuyên gia ngoài nhóm. Không lấy những tỷ lệ này làm độ chính xác thực tế ở Việt Nam.

## 2. So trên cùng điều kiện

| Chỉ tiêu | V1 | V2 |
|---|---:|---:|
| Hồi quy lượt cũ | 142/168 | 168/168 |
| Câu trung tính cũ gán sai, thấp hơn tốt hơn | 1/77 | 0/77 |
| Đúng lượt thách thức | 19/240 (7,92%) | 216/240 (90,00%) |
| Đúng cả hội thoại thách thức | 0/48 | 35/48 |
| Cả hai lịch sử dẫn đến câu cuối đúng | 0/24 | 16/24 |
| Đúng khi cần đồng thời hai ý | 5/148 | 127/148 |
| Đổi một ý ở hai lượt ANSWER liền nhau | 2/30 | 28/30 |
| Rút đúng ý | 0/21 | 20/21 |
| Lượt thách thức đúng khi xóa lịch sử từng câu | 5/240 | 46/240 |
| Gán sai ở ca âm mới, thấp hơn tốt hơn | 7/24 | 8/24 |
| Đúng lượt phổ thông | 114/120 | 114/120 |
| Đúng trọn hội thoại phổ thông | 20/24 | 21/24 |

Lô thách thức tăng 197 lượt đúng, 0 lượt chuyển từ đúng thành sai và 24 lượt cả hai đều trượt. Chênh lệch +82,08 điểm phần trăm, CI95 thăm dò theo chủ đề từ +75,00 đến +88,75. Lấy mẫu lại 12 chủ đề theo cặp 10.000 lần, seed 341. Mỗi cụm giữ đủ các lượt và hai biến thể. Hai cận không hiệu chỉnh thiên lệch chọn tình huống. Không so trực tiếp 90% mới với 84,52% bộ cũ. Không trộn các tập.

Trên 240 lượt, V2 trả đúng 330/330 mã đã phát và tìm đủ 330/366 mã cần có. Mẫu này có 197 lượt ANSWER, 21 RETRACT, 19 OTHER và 3 BLOCK, thiếu CLARIFY. Tỷ lệ đúng trên các mã đã phát không phản ánh lỗi gán nhầm ở 24 ca âm tách riêng. Bộ phổ thông có 7 lượt CLARIFY, hai bản cùng đúng 7. Trên bộ phổ thông, V2 tăng hai lượt ở LOAN nhưng mất hai lượt ở PUBLIC.

| Lối diễn đạt mô phỏng | V1 | V2 |
|---|---:|---:|
| Bắc | 5/60 | 60/60 |
| Trung | 3/60 | 50/60 |
| Nam | 3/60 | 48/60 |
| Gõ tắt hoặc thiếu dấu | 8/60 | 58/60 |

Mỗi nhóm có hai cặp, mỗi kiểu diễn đạt có sáu cặp. Kiểu diễn đạt không được phân bổ đầy đủ trên từng chủ đề. Không suy ra mức khác biệt giữa các vùng dân cư.

## 3. Vì sao không thể công bố đã đạt

- V1 thiếu từ khóa mới nên thường trượt ngay lượt đầu, dẫn đến sai nhóm hoặc mất ngữ cảnh cả chuỗi. Lô thách thức thiên về phần vừa mở rộng. Bộ phổ thông cho thấy mức tăng 82,08 điểm không đại diện cho câu hỏi nói chung.
- V2 bỏ sót 8 lượt giao hàng, 4 mạng xã hội, 4 đặt phòng, 2 ngân hàng, 2 tuyển dụng, 2 hồ sơ học và 2 vay. Số lượt bao gồm lỗi lan truyền. “Sạp” bị đồng nhất với “sắp”, “ban tổ chức” khớp “bạn tớ”, “gọi hỏi họ” bị nhận là hỏi hộ. Cách nhờ nhắc lại biến đổi qua hai lần chuẩn hóa khiến cụm sau chuẩn hóa không còn khớp.
- [Đối chứng âm](neutral.md) cho thấy bốn câu mới bị gán nhầm dù V1 bỏ qua và ba câu được sửa. Ví dụ người đang dịch tài liệu ngân hàng bị gán có giao dịch treo. Trên [tập phổ thông](standard.md), câu “đã cài tệp vừa tải” kích hoạt hai trạng thái trái ngược, làm rơi cả thông tin quyền đã nói.
- [REVIEW](review.py) sửa các lỗi đã quan sát sau đo. Kiểm hồi quy đạt 168/168 cũ, 240/240 thách thức, 120/120 phổ thông, không gán nhầm trên 77 + 24 câu trung tính. REVIEW không tham gia số đo của V2. Không thay thế ứng viên đã khóa bằng bản này trong báo cáo. Cần lô mới chưa từng xem cho lần đánh giá tiếp.
- Muốn xét mở thử phải có [240 họ độc lập theo E2](../README.md), hai người gán nhãn mù và đối soát telemetry của sản phẩm. Cần bổ sung câu vừa kể chuyện vừa xác nhận hành động thật, thay thiết bị hoặc đổi kiện trong cùng nhóm, rút một ý xa hơn lượt gần nhất, lỗi gõ chưa có trong từ điển và câu hỏi không đủ thông tin.

## 4. Kiểm tra độc lập và chạy lại

[Trình so sánh](compare.py) ghim [hash ứng viên](freeze.json), [hash đề](corpus.lock.json) và [hash phần bổ sung](standard.lock.json) theo UTF-8 LF. Mỗi tiến trình chỉ nhận chuỗi và ký hiệu reset. Không nhận mã nhóm, ID, đáp án, lựa chọn đúng vòng trước hoặc nhãn vùng. Chạy cả hai ứng viên trước khi mở nhãn ở tiến trình chính. V1 và V2 dùng cùng renderer, cùng hàm chấm yêu cầu đúng nhóm, mode, tập ý và lời dựng, chưa chấm chất lượng tư vấn độc lập với mẫu.

So với cụm nhận dạng và các tập lời thoại phát triển đã rà, không trùng nguyên câu sau bỏ dấu. Với câu từ năm từ trở lên, Jaccard lớn nhất trên bộ ba từ so với câu V1 và mẫu phát triển trong bước rà bổ sung là 0,5714 cho thách thức kèm ca âm và 0,3750 cho phổ thông. Khác chuỗi không chứng minh khác ý. Hai lịch sử cùng câu cuối được giữ cùng cụm. Không đưa bất cứ tệp đề, nhãn, báo cáo hay replay nào vào RAG.

Cả hai ứng viên và bản REVIEW không nạp mô hình, không có client provider. Sau khi nạp luật, audit hook từ chối mở tệp, tạo socket, tiến trình và ctypes. Kiểm thử gây lỗi có chủ đích để xác nhận điều này. Đây là kiểm tra cho mã tham chiếu, không phải cách ly OS. Chưa có bằng chứng kiểm toán số lần gọi của dịch vụ đang vận hành.

```powershell
$base = 'docs/specs/003-agent-orchestrator-monitoring/05-evaluation/no_llm'
python -I -S "$base/evaluate.py" --check
python -I -S "$base/v2/compare.py"
python -I -S "$base/v2/test_compare.py"
```

Lệnh giữa tái lập báo cáo và so khớp từng tệp, không ghi đè. Chỉ dùng `--write` khi chủ động dựng lại báo cáo từ đúng phiên bản đã ghim. Test xanh chứng minh khả năng tái lập và kiểm hồi quy. Quyết định mở thử vẫn tách riêng.
