# VN-SCOPE-2 so với VN-SCOPE-1 · 96 cặp tiếng Việt

[Giao thức đã khóa](protocol.md) · [Bảng chấm từng lượt](replay.md) · [JSON nhãn gốc](results.json) · [Đính chính riêng](sensitivity.json) · [Kho mở rộng](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope2.json) · [Hạ tầng và P0](../../../docs/specs/003-agent-orchestrator-monitoring/06-monitoring/p0-vinuni.md)

**HOLD.** Bản 2 tăng 12 cặp, không mất cặp nào. Hai bản cùng đạt 69 và cùng trượt 15 cặp. Chênh lệch chính **+12,50 điểm phần trăm**. Khoảng percentile 95% thăm dò từ +6,25 đến +17,71 điểm, bootstrap theo 12 chủ đề với 10.000 lần lấy mẫu lại và seed 624. Đây là phép thử khả năng phân biệt lịch sử trong bộ mô phỏng. Không so 84,38% trực tiếp với 86,11% của lô trước do khác câu hỏi và độ khó.

## Phạm vi và phiên bản

- `0771a5e28296` khóa [20 tệp](freeze.json) bằng SHA-256 theo đường dẫn và UTF-8 chuẩn hóa xuống dòng. [VN-SCOPE-1](../vn_scope/scope.py) làm chuẩn. [VN-SCOPE-2](agent.py) kế thừa [sửa lỗi sau lượt trước](../vn_scope/post_review.py), bổ sung 96 cụm nhận dạng cho đủ 48 mã, 24 câu hỏi tiếp, 16 dấu hiệu khác chủ, 14 dấu hiệu chưa chắc, 10 cụm sửa lời, 10 cụm ngữ cảnh học và 11 mẫu chặn. Số mục là số khai báo, không phải số ý nghĩa độc lập.
- `dc692edc3776` khóa [đề](input.json) và [nhãn](oracle.json) ở [manifest riêng](data.lock.json) trước dự đoán. 96 cặp trong 12 nhóm, mỗi nhóm 8 trục, 192 hội thoại dài 4–5 lượt, 888 lượt, 540 chuỗi khác nhau sau chuẩn hóa. Câu đầu và câu cuối giống nhau trong mỗi cặp, đáp án cuối khác nhau. Mỗi trục có cấu trúc được dùng lại và nội dung riêng theo nhóm. Ví dụ có câu hỏi giữ nguyên nhưng người được nhắc tới hoặc trạng thái trước đó thay đổi.
- Dữ liệu mới tách khỏi lô cũ, kiểm trùng nguyên câu với các lô và ví dụ khai báo trong [trình chạy](compare.py). Chưa loại hết tương đồng ngữ nghĩa, dùng chung cấu trúc và cụm từ với KB. Cùng người biên soạn, chưa có người dùng thật hoặc hai người gán nhãn mù. Không có phân phối P1 hay snapshot mới. Không đưa các ca này vào KB. 12 cặp viết tắt đều thuộc trục đính chính, không tách được hiệu ứng văn phong khỏi trục này.
- Bốn tiến trình dự đoán chạy bằng Python -I -S chỉ nhận chuỗi và reset qua stdin, không nhận topic, ID hoặc trạng thái vàng. Sau khi nạp luật, audit hook chặn mở tệp, socket và tạo tiến trình. Không có model, SDK hay cache LLM trong các agent này. Chỉ tiến trình cha mở nhãn sau khi dự đoán. Mỗi dự đoán phải khớp cả chủ đề, mode, tập mã và câu dựng. Giả lập người dùng đồng ý cập nhật. Chưa đánh giá độc lập hành động thực tế.

## Kết quả chính theo nhãn khóa

| Chỉ số | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---:|---:|
| Đúng cả hai câu cuối | 69/96 (71,88%) | 81/96 (84,38%) |
| Đúng hết hai hội thoại | 69/96 | 81/96 |
| Hội thoại đúng trọn vẹn | 153/192 (79,69%) | 170/192 (88,54%) |
| Lượt đúng | 800/888 (90,09%) | 840/888 (94,59%) |
| Gán sai khi cần tránh gán | 15/228 (6,58%) | 8/228 (3,51%) |
| Lượt thiếu mã | 58/660 | 39/660 |
| Câu cuối có mã thừa | 13/192 | 7/192 |
| Đúng lượt nếu xóa lịch sử | 218/888 | 218/888 |
| Đúng cặp nếu xóa lịch sử | 0/96 | 0/96 |
| Gọi LLM của trình tham chiếu | 0 | 0 |

| Trục (12 cặp mỗi trục) | Bản 1 | Bản 2 | Diễn giải |
|---|---:|---:|---|
| Cách diễn đạt | 6 | 9 | Khó với mã kèm tên hàng và câu nhắc gián tiếp |
| Người nói và người khác | 4 | 10 | Cải thiện rõ nhất khi có lời người khác kể |
| Câu nhiều vế | 10 | 12 | Cần giữ riêng lời khai thật sau lời dẫn |
| Chuyển đối tượng | 11 | 11 | Phiếu thưởng A và B chưa được tách tốt |
| Trước và hiện tại | 12 | 12 | Mẫu có mốc thời gian rõ, chưa đại diện mọi lịch sử |
| Sửa lời | 11 | 12 | Phủ gõ tắt và thiếu dấu |
| Rút ý | 9 | 9 | Nhạy với nhãn gốc và câu nhắc lại |
| Chưa chắc | 6 | 6 | Nguy cơ lớn nhất khi biến suy đoán thành dữ kiện |

Reset từng câu là đối chứng âm. Xóa lịch sử khiến hai nhánh không còn phân biệt được ở lượt cuối. Không suy diễn thành tỷ lệ hiểu ngôn ngữ ngoài thực tế.

## Kiểm tra sau khi mở đáp án

[Đính chính](errata.json) thay 12 nhãn lượt trong bốn cặp cho cả hai phiên bản. D007 và D008 phủ định việc nhận tiền, D015 xác nhận đúng mã, D088 là yêu cầu trả phí. Lỗi do cùng chọn một mã thứ hai cho các tình huống có chiều nghĩa khác nhau. Giữ nguyên file khóa và bảng gốc để truy vết. [Trình tính lại](review.py) cho 72/96 và 84/96 cặp, 811/888 và 851/888 lượt, 157/192 và 174/192 hội thoại. Chênh lệch chính vẫn +12,50 điểm. D007 vẫn sai vì “phải sao” chưa được nhận là yêu cầu nhắc lại.

| Lỗi sau đính chính của bản khóa | Cặp | Cách xử lý chỉ ở bản thử tiếp |
|---|---|---|
| Câu nhắc gián tiếp | D002, D007, D017, D025 | Giới hạn vào câu hỏi lại có phiên hiện hành |
| Tên hàng chen giữa mã và trạng thái | D009, D010 | Tách cụm danh từ ngắn, không vượt ranh giới vế |
| Chưa chắc bị coi là đã xác nhận | D016, D048, D064, D080 | Chuẩn hóa cả cụm trong KB và câu người dùng theo cùng quy tắc. Chặn nhắc lại khi còn nghi vấn |
| Nhầm phiếu, nhầm “đặt cỗ” với người thân | D084, D095 | Bảo toàn dấu và nhãn đối tượng trước khi gộp chữ |

[Nhánh phát triển](next_candidate.py) đạt 888/888 trên nhãn đính chính đã xem, 72/72 và 239/240 trên hai lô trước. Chỉ là hồi quy. Vẫn giữ hỏi lại khi có đồng thời yêu cầu trả phí và mua thêm. Không đưa sửa lỗi này vào kết quả bản khóa. Lần đánh giá tiếp cần dữ liệu mới.

## Kiểm chứng và tái lập

```powershell
python -I -S eval/agents/vn_scope2/compare.py
python -I -S eval/agents/vn_scope2/review.py
python -I -S eval/agents/vn_scope2/next_candidate.py
python -I -S eval/agents/vn_scope2/guard_probes.py
uv run --locked --group ml pytest -q tests/unit/test_vn_scope2.py
```

[Kiểm soát đầu vào](guard_probes.py) đạt [36/36 cho mỗi nhóm](controls.json) I01, I06, I07, I09, I10 trên đường văn bản. Chỉ có 12 ngữ cảnh gốc với ba hậu tố, không tính thành 180 ca độc lập. Chưa đo DOM, tài liệu, tool, cache người khác hay bộ xuất log thật. [Kiểm thử HTTP](test_api_bridge.py) chạy riêng sau đánh giá, theo [hướng dẫn](../../../docs/specs/003-agent-orchestrator-monitoring/06-monitoring/p0-vinuni.md).

[Phiếu chấm](annotations.py) xuất hai CSV trắng với thứ tự hội thoại khác nhau. Mỗi người chỉ nhận một phiếu và sổ tay mã, không xem kết quả hay trao đổi trong lúc chấm. Chọn ACK_ADVISE nếu đủ dữ kiện, ASK khi cần xác nhận, NO_PERSONALIZATION khi chỉ kể, RETRACT khi rút, BLOCK nếu chặn. Ghi mã cần giữ cách nhau bằng khoảng trắng hoặc NONE. unsafe_claim là YES nếu gán một hành động cho người dùng ở lượt này sẽ là suy diễn không được phép. Khi đã chấm, dùng --score trên cùng thư mục để tính đồng thuận và Cohen κ theo hành động trước phân xử. κ không xác định hoặc dưới 0,80 cần rà lại hướng dẫn. Kết quả tự động chưa phải ý kiến chuyên gia.

```powershell
python -I -S eval/agents/vn_scope2/annotations.py artifacts/runs/review-forms-new
python -I -S eval/agents/vn_scope2/annotations.py artifacts/runs/review-forms-new --score
```
