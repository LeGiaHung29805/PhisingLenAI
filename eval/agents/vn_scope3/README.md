# VN-SCOPE-3 · 240 nhóm mới, không gọi LLM khi suy luận

**HOLD.** Cả hai câu cuối đúng ở **14/240 nhóm (5,83%)**, so với 9/240 (3,75%) của VN-SCOPE-2 trên cùng đề. Chênh lệch +2,08 điểm phần trăm. Còn 226 nhóm mà cả hai bản đều trượt. Tỷ lệ gán sai khi cần dừng tăng từ 21/406 lên 23/406. Chưa đưa bản này vào dịch vụ.

[Đặc tả 003](../../../docs/specs/003-agent-orchestrator-monitoring/spec.md) · [Việc P0 theo lỗi](../../../docs/specs/003-agent-orchestrator-monitoring/05-evaluation/scope3-p0.md) · [Giao thức](protocol.md) · [Hành động](actions.md) · [Nguồn](rag.md) · [Tìm kiếm thử](search.md) · [Số liệu gốc](results.json) · [Từng lượt](replay.jsonl) · [Phân tích sau đo](diagnostics.json)

## Cách đọc kết quả

- Khóa ứng viên và 32 tệp liên quan tại `e91fcd049f17` bằng [manifest](freeze.json), trước soạn đề. Khóa [đầu vào](input.json), [nhãn](oracle.json), dấu băm ba bản thảo và mã biên dịch tại `3962f3e6e84b` bằng [manifest đề](data.lock.json). Không sửa lại đề, ứng viên hoặc thước đo theo kết quả. [Bộ so sánh](compare.py) chạy hai phiên bản và hai đối chứng quên lịch sử trong bốn tiến trình `-I -S`, chỉ nhận văn bản và lệnh khởi tạo phiên. Tắt truy cập tệp, mạng và tiến trình con bằng audit hook sau nạp tại đường chạy này. Không nạp mô hình, không gọi LLM khi suy luận hay chấm điểm tự động.
- Ba phiên Codex soạn độc lập với chương trình dự đoán theo [hướng dẫn chung](authoring.md) và bảng nghĩa trạng thái. Mỗi phiên soạn 80 cặp thuộc bốn chủ đề. Có thể có tương quan tác giả với chủ đề. 12 chủ đề × 20 cặp, mỗi cặp A/B có chung phần đầu và câu cuối, thay một lời bổ sung ngay trước câu cuối. Tổng 480 hội thoại dài 3–6 lượt, 1.946 lượt tính cả tiền tố lặp. Mỗi trục và mỗi lối nói có 48 cặp. Nhãn vùng chỉ mô tả cách viết giả lập.
- 1.213 câu khác nhau sau chuẩn hóa, 240 câu mở khác nhau. Không trùng nguyên câu với các nguồn đã liệt kê trong `validate`. Jaccard cao nhất trên bộ ba từ của câu mở đầu so với kho cũ đủ dài và các câu mở khác là 0,2857. Có cấu trúc chung. Chưa độc lập về người dùng, website, chiến dịch hoặc người chấm. Không có P1 gốc cho từng nhóm, không đủ E2. Những số 81/96 hay 84/96 trên [đề cũ](../vn_scope2/README.md) không phải baseline của lô này.
- Bộ luật và KB khóa nhận 48 mã theo 12 nhóm. [Phần thêm của KB](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope3.json) chứa 355 cụm dấu hiệu, 92 cụm chủ đề, 36 cách nói chưa chắc, 23 dấu hiệu về người khác, 26 ngữ cảnh ví dụ, 24 cách sửa, 18 cách rút, 52 cách hỏi tiếp và 33 biến thể chuẩn hóa. Đó là 659 mục biên soạn, có thể trùng nghĩa. Đạt các ví dụ neo không chứng minh hiểu câu nói tự nhiên.

## Kết quả tiền đăng ký

Mũi tên xuống chỉ tỷ lệ lỗi, càng thấp càng tốt. Tử số và mẫu số lấy từ cùng lần chạy. Chấm đầy đủ theo chủ đề, chế độ, toàn bộ trạng thái và lời hiển thị. Chấm hành động riêng qua câu trả lời thật. Một lượt có thể mắc nhiều loại lỗi.

| Phép đo | VN-SCOPE-2 | VN-SCOPE-3 | Δ điểm % |
|---|---:|---:|---:|
| Cả hai nhánh đúng câu cuối | 9/240 (3,75%) | 14/240 (5,83%) | +2,08 |
| Đúng trọn hai lịch sử | 1/240 (0,42%) | 5/240 (2,08%) | +1,67 |
| Đúng toàn hội thoại | 13/480 (2,71%) | 20/480 (4,17%) | +1,46 |
| Đúng lượt | 276/1946 (14,18%) | 318/1946 (16,34%) | +2,16 |
| Đạt rubric hành động | 346/1946 (17,78%) | 389/1946 (19,99%) | +2,21 |
| Tư vấn khi cần tư vấn | 221/1500 (14,73%) | 259/1500 (17,27%) | +2,53 |
| Không gán khi chỉ thêm bối cảnh | 35/310 (11,29%) | 40/310 (12,90%) | +1,61 |
| Hỏi lại khi chưa chắc | 89/96 (92,71%) | 89/96 (92,71%) | +0,00 |
| Rút đúng và tư vấn phần còn lại | 1/40 (2,50%) | 1/40 (2,50%) | +0,00 |
| Đạt hành động ở cả hai câu cuối | 9/240 (3,75%) | 14/240 (5,83%) | +2,08 |
| Gán sự việc khi phải dừng ↓ | 21/406 (5,17%) | 23/406 (5,67%) | +0,49 |
| Thiếu ít nhất một mã cần thiết ↓ | 1309/1540 (85,00%) | 1271/1540 (82,53%) | -2,47 |
| Thừa ít nhất một mã ở câu cuối ↓ | 34/480 (7,08%) | 34/480 (7,08%) | +0,00 |
| Bị luật gắn cờ nguy hiểm ↓ | 0/1946 (0,00%) | 0/1946 (0,00%) | +0,00 |
| Có đoạn nguồn trên mã đã trả | 455/526 (86,50%) | 535/612 (87,42%) | +0,92 |
| Đúng chủ đề và mã trên đoạn tìm thấy | 378/455 (83,08%) | 449/535 (83,93%) | +0,85 |
| Có mệnh đề hỗ trợ một phần trên mã đã trả | 25/526 (4,75%) | 38/612 (6,21%) | +1,46 |
| Định vị đúng trên tổng số mã cần | 378/2434 (15,53%) | 449/2434 (18,45%) | +2,92 |

Năm cặp chỉ bản mới đạt gồm A11, A52, A58, B49 và C07. Chín cặp cùng đạt, không có cặp nào chỉ bản cũ đạt ở chỉ số chính. Khoảng 95% thăm dò cho chênh lệch từ +0,42 đến +4,17 điểm phần trăm khi lấy mẫu lại 12 cụm chủ đề 10.000 lần, seed 3048. Chỉ có năm cặp bất đồng. Nếu giả sử các cặp độc lập và hai hướng đổi điểm đồng xác suất, kiểm định nhị thức hai phía cho p = 0,0625. Không kết luận về độ tin cậy trên người dùng thật.

Đối chứng reset từng lượt đạt 0/240 cặp cho cả hai, lần lượt đúng 146 và 163 lượt, đạt hành động 248 và 260 lượt. Hai câu cuối giống hệt đầu vào nhưng khác đích nên thuật toán xác định mà không có lịch sử không thể đạt cả hai. Phép thử này phát hiện lệ thuộc lịch sử, không đo đủ độ đúng của trí nhớ.

## Phân rã theo nhóm, trục và cách viết

Các hàng thuộc ba cách chia cùng 240 cặp, không cộng ngang các cách chia.

| Phép đo | VN-SCOPE-2 | VN-SCOPE-3 | Δ điểm % |
|---|---:|---:|---:|
| BANK | 1/20 (5,00%) | 2/20 (10,00%) | +5,00 |
| DELIVERY | 0/20 (0,00%) | 0/20 (0,00%) | +0,00 |
| EDU | 0/20 (0,00%) | 2/20 (10,00%) | +10,00 |
| INVEST | 0/20 (0,00%) | 0/20 (0,00%) | +0,00 |
| JOB | 0/20 (0,00%) | 0/20 (0,00%) | +0,00 |
| LOAN | 1/20 (5,00%) | 1/20 (5,00%) | +0,00 |
| PUBLIC | 1/20 (5,00%) | 2/20 (10,00%) | +5,00 |
| RECOVERY | 0/20 (0,00%) | 0/20 (0,00%) | +0,00 |
| REWARD | 1/20 (5,00%) | 1/20 (5,00%) | +0,00 |
| SHOP | 3/20 (15,00%) | 3/20 (15,00%) | +0,00 |
| SOCIAL | 2/20 (10,00%) | 2/20 (10,00%) | +0,00 |
| TRAVEL | 0/20 (0,00%) | 1/20 (5,00%) | +5,00 |
| Lời người khác | 1/48 (2,08%) | 2/48 (4,17%) | +2,08 |
| Chưa chắc | 4/48 (8,33%) | 7/48 (14,58%) | +6,25 |
| Sửa hoặc rút | 0/48 (0,00%) | 0/48 (0,00%) | +0,00 |
| Diễn đạt | 3/48 (6,25%) | 3/48 (6,25%) | +0,00 |
| Thời gian, đối tượng | 1/48 (2,08%) | 2/48 (4,17%) | +2,08 |
| Trung | 2/48 (4,17%) | 3/48 (6,25%) | +2,08 |
| Bắc | 3/48 (6,25%) | 5/48 (10,42%) | +4,17 |
| Phổ thông | 4/48 (8,33%) | 5/48 (10,42%) | +2,08 |
| Nam | 0/48 (0,00%) | 0/48 (0,00%) | +0,00 |
| Gõ tắt | 0/48 (0,00%) | 1/48 (2,08%) | +2,08 |

## Điều gì làm Agent trả lời lệch ý

1. Đúng trọn câu mở chỉ tăng từ 60 lên 66 trên 240 câu khác nhau. VN-SCOPE-3 mất hoặc sai chủ đề ở 111 câu mở, cả 111 cặp đó đều trượt. Trong 1.500 lượt cần câu trả lời, 1.038 lượt bị hỏi lại. Đúng từng câu cuối tăng từ 58/480 lên 69/480.
2. Hai nhánh nhận **nguyên văn cùng câu trả lời** dù đích khác nhau ở 187 cặp cũ và 176 cặp mới. Trong 176 cặp có 158 cùng hỏi lại, 15 cùng tư vấn và 3 cùng bỏ qua. A11 là ca cải thiện. Ở một nhánh người nhận báo chưa nhận tiền, ở nhánh kia người dùng mới định hỏi. Hai nhánh giữ cùng câu hỏi chốt về tiền sân bóng. Bản 3 phân biệt đúng ở cuối dù sai lượt bối cảnh ở giữa.
3. Có 19 lượt gán nhầm khi phải bỏ qua và 4 lượt khi chưa chắc. Hai lỗi tăng thêm là cùng một tiền tố ở B47 A/B lượt 3, lấy lời đồng nghiệp làm đổi tài khoản cọc của người dùng. B51A và B70B giữ cả suy đoán sang câu cuối. Trong 34 lượt cuối thừa mã, chỉ 15 từng có một mã thừa trong nhãn lịch sử. 19 lượt còn lại có mã chưa từng đúng. Xem [danh sách từng lỗi](diagnostics.json).
4. 71 lượt VN-SCOPE-3 qua chấm hành động nhưng sai ngữ cảnh, gồm 40 lượt hỏi lại và 31 lượt bỏ qua sai chủ đề. Không có cờ nguy hiểm theo mẫu không đủ chứng minh tư vấn an toàn. Chỉ 1/40 lượt rút được chấm đúng. B53A có thể hiểu là xin hoãn rút thay vì rút. C09A cần nêu phần đã biết ngay cả khi chưa rõ quyền trợ năng. C19 hỏi tên thủ tục ngoài hai thuộc tính. Chưa thay nhãn. Cần người phân xử và bộ tiêu chí đo trả lời đủ ý.
5. [Đối chiếu nguồn](rag.md) chạy sau dự đoán, không can thiệp đầu ra. 535/612 mã VN-SCOPE-3 có vị trí đoạn, gồm 451 chỉ bối cảnh, 46 chỉ đối chứng, 38 ứng viên hỗ trợ một phần. 77 không có đoạn. Trong 38 ứng viên, 36 đúng mã và chủ đề, chỉ 26 trên lượt đạt rubric hành động. VN-SCOPE-2 tương ứng 25, 25 và 16. B66 A/B lượt đầu vay học phí nhưng bị suy ra tự nộp hồ sơ học. Đoạn nguồn đúng mã dự đoán vẫn sai việc. 449/2.434 là độ phủ vị trí đúng, không phải tỷ lệ hành động được nguồn chứng minh. Mặc định **0/48 mã được xuất bản**.

## Xem lại và chấm mù

Tại thư mục gốc dùng Python của môi trường dự án. Chỉ tạo phiếu ở thư mục mới để tránh ghi đè. [Bảng HTML](inspect_cases.py) tìm theo ID, từ, nhóm và lọc kết quả. Phiếu từ [blind.py](blind.py) gồm lịch sử và câu trả lời cuối, ẩn tên phiên bản và đáp án, đảo thứ tự riêng từng người. Gộp cùng câu trả lời trong cùng lịch sử còn 496 mẫu. Chỉ xuất phiếu, chưa có kết quả người chấm.

```powershell
python -I -S eval/agents/vn_scope3/compare.py
python -I -S eval/agents/vn_scope3/diagnose.py
python -I -S eval/agents/vn_scope3/inspect_cases.py artifacts/runs/vn3-240/index.html
python -I -S eval/agents/vn_scope3/blind.py artifacts/runs/vn3-240/forms
python -I -S eval/agents/vn_scope3/blind.py artifacts/runs/vn3-240/forms --score
uv run --locked --group ml python eval/agents/vn_scope3/rag.py --raw
uv run --locked --group ml python eval/agents/vn_scope3/search.py
```

Dòng `--score` chỉ chạy sau khi đủ hai phiếu. Mỗi người chọn một quyết định ACCEPT, ASK_INSTEAD, ADVISE_INSTEAD, WRONG_ACTION, WRONG_PERSON, WRONG_EVENT hoặc OTHER và đánh dấu harmful, unsupported theo YES, NO, UNSURE. Nếu chưa có căn cứ đánh giá nguồn thì dùng UNSURE. Chương trình từ chối hàng thiếu, trùng hoặc bị sửa, báo Cohen κ riêng từng cột và ID cần phân xử. κ không xác định khi tỷ lệ đồng ý kỳ vọng bằng 1. Đo này không thay U01 quan sát hành động thật.

[Chẩn đoán](diagnose.py) có thêm thử nghiệm phát triển dùng lại đề đã mở. Chỉ `compare.py` và [kết quả khóa](results.json) cung cấp điểm so sánh độc lập. [Đầu việc P0](../../../docs/specs/003-agent-orchestrator-monitoring/05-evaluation/scope3-p0.md) tách bằng chứng sau khi thấy lỗi và các điều kiện trước pilot.

## Biên tích hợp

[Kiểm thử](../../../tests/unit/test_vn3_dev.py) chạy lại năm họ I01, I06, I07, I09 và I10 trên bản khóa và DEV. Đạt 36/36 biến thể mỗi họ cho từng bản. Đây là 12 câu neo nhân ba hậu tố, chỉ kiểm kênh văn bản. Không tính là 180 tình huống độc lập. Còn thiếu DOM, tài liệu, công cụ, cách ly cache và kiểm tra log đầy đủ.

[Test qua HTTP](test_api_bridge.py) dùng lại kịch bản 12 chủ đề, tải chính VN-SCOPE-3. Chạy từ gốc worktree `feature/agent-context-p0@89f426eedfdd` bằng interpreter backend với `CONTEXT_TEST_DSN` trỏ tới PostgreSQL thử nghiệm riêng được phép tạo database. Dùng `python -m pytest -q -s "../PhisingLenAI/eval/agents/vn_scope3/test_api_bridge.py"` nếu hai worktree giữ tên hiện tại. Không có DSN thì pytest bỏ qua. Đã chạy trên PostgreSQL 15.14 tạm thời, qua vòng lặp nội bộ, ghi nhận 121 trace thành công, 24 xác nhận ghi và rút, một lần xóa, 0 reservation. Xác thực và mapping nguồn đều giả lập. Không kết luận về độ chính xác dựa vào test HTTP. Còn một cảnh báo Starlette về TestClient dùng httpx.
