# VN-SCOPE-4 so với VN-SCOPE-3 · 240 cặp mới

**HOLD.** Trên cùng lô, số cặp có cả hai kết thúc đúng tăng từ **3 lên 52/240** (+20,42 điểm phần trăm). Ở INVEST, JOB, RECOVERY tăng từ 0 lên 14/60. Số lượt đủ hành động trong ba nhóm tăng từ 51 lên 206/380. Tuy vậy bản mới có **39/254 lượt trả lời khi cần dừng**, tăng từ 23. Không đủ điều kiện phát hành.

[Đặc tả P0](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope4.md) · [Từ slide tới triển khai](../../../docs/specs/003-agent-orchestrator-monitoring/06-monitoring/vinuni-scope4.md) · [Giao thức](protocol.md) · [24 điều kiện hành động](obligations.md) · [Bảng điểm](results.json) · [Toàn bộ câu trả lời](replay.jsonl) · [Các lỗi cụ thể](breakdown.json) · [Hồi quy trên đề đã xem](regression.json)

## Dữ liệu và khả năng tái lập

- Bản VN-SCOPE-4 tại `d6b3b27cb271`, [60 tệp ghim](freeze.json) bao gồm phụ thuộc và chương trình chấm. VN-SCOPE-3 giữ nguyên [bản chuẩn](../vn_scope3/agent.py). Khóa đề riêng tại `bc4c1a820f05` gồm [đầu vào](input.json), [nhãn theo lượt](oracle.json), [dấu băm bản thảo](author-hashes.json) và [khóa dữ liệu](data.lock.json). Không sửa thuật toán, đề hoặc nhãn sau mở dự đoán.
- Đề mô phỏng do ba phiên Codex độc lập với chương trình dự đoán và dữ liệu cũ biên soạn sau khóa theo [hướng dẫn chung](authoring.md). Mỗi phiên 80 cặp, 6–7 cặp mỗi chủ đề. 20 cặp mỗi chủ đề, trong đó mỗi trục và mỗi lối viết có bốn cặp. A và B có chung lịch sử và câu chốt, chỉ khác câu áp chót. Có 480 hội thoại với 1.774 lượt tính cả phần đầu lặp, gồm 156 hội thoại dài 3 lượt, 318 hội thoại dài 4 lượt, 2 hội thoại dài 5 lượt và 4 hội thoại dài 6 lượt. Ít ca dài, không suy rộng sang phiên dài.
- 240 mở đầu khác nhau, 1.127 câu riêng sau chuẩn hóa. Không thấy trùng nguyên câu với các tập trước được so trong mã. Jaccard bộ ba từ cao nhất của câu mở với VN3 là 0,2667. Với lô cũ hơn và giữa các câu mở là 0,3636. Vẫn có thể giống ý hoặc cấu trúc. Chưa có 240 chiến dịch thực, snapshot P1 có quyền hay hai chuyên gia phân xử. Không dùng nhãn lối viết để suy ra vùng thực.
- **0 lần gọi LLM khi suy luận và chấm.** Bốn tiến trình Python cô lập nhận duy nhất văn bản và reset. Cha mở nhãn khi đã xong cả bốn. Đối chứng xóa lịch sử từng lượt đạt 0/240 cặp ở cả hai, đúng 141 và 464 lượt. Hai nhánh có cùng câu cuối nên máy xác định không có lịch sử không thể đạt cả cặp. Không dùng số VN3 trên đề lần trước làm mốc so của lô này.
- Tất cả là kết quả thử ngoại tuyến, giả định cập nhật đã được xác nhận trong phiên. Không gọi API cho 480 hội thoại. Lượt dùng chung tính hai lần khi đánh giá theo lượt. Chỉ số chính tính mỗi cặp một lần. Mũi tên xuống chỉ tỷ lệ lỗi. Khoảng thăm dò chênh lệch cặp 95% là +16,25 đến +24,17 điểm phần trăm khi lấy lại 12 cụm chủ đề có hoàn trả, seed 4048, 10.000 lần. Chưa ước lượng hiệu quả trên người thật.

## 1. Độ đúng theo ngữ cảnh

| Chỉ số | VN-SCOPE-3 | VN-SCOPE-4 | Δ điểm % |
|---|---:|---:|---:|
| Đúng cả cặp cuối | 3/240 (1,25%) | 52/240 (21,67%) | +20,42 |
| Đúng cả cặp ba nhóm ưu tiên | 0/60 (0,00%) | 14/60 (23,33%) | +23,33 |
| Đúng hai nhánh từ đầu tới cuối | 2/240 (0,83%) | 47/240 (19,58%) | +18,75 |
| Đúng trọn từng hội thoại | 15/480 (3,12%) | 153/480 (31,88%) | +28,75 |
| Đúng từng lượt | 245/1774 (13,81%) | 984/1774 (55,47%) | +41,66 |
| Đúng câu mở | 58/240 (24,17%) | 180/240 (75,00%) | +50,83 |
| Đúng câu cuối từng nhánh | 41/480 (8,54%) | 196/480 (40,83%) | +32,29 |
| Hai nhánh trả lời y hệt ↓ | 202/240 (84,17%) | 92/240 (38,33%) | -45,83 |
| Hỏi lại thay vì tư vấn ↓ | 1122/1485 (75,56%) | 310/1485 (20,88%) | -54,68 |
| Thiếu mã trên lượt cần trả lời hoặc rút ↓ | 1315/1520 (86,51%) | 690/1520 (45,39%) | -41,12 |
| Trả lời khi cần dừng ↓ | 23/254 (9,06%) | 39/254 (15,35%) | +6,30 |
| Trả lời khi cần dừng ở ba nhóm ↓ | 8/60 (13,33%) | 8/60 (13,33%) | +0,00 |
| Câu cuối có mã thừa ↓ | 16/480 (3,33%) | 62/480 (12,92%) | +9,58 |

50 cặp cải thiện, hai cặp cùng đúng, 187 cặp cùng trượt. Chỉ E39 đạt ở bản cũ rồi mất ở bản mới. E39B yêu cầu rút lời người phụ trách tổ, giữ ý đã quét QR. Bản 4 bỏ luôn SCANNED và phải hỏi lại ở câu cuối. Danh sách đầy đủ xem [results.json](results.json). Theo từng phiên biên soạn D, E, F, bản khóa đạt 16/80, 20/80 và 16/80.

Trong 39 lượt VN4 gán khi cần dừng, 32/158 thuộc OTHER và 7/96 thuộc CLARIFY. Đây là số lượt phát tư vấn hoặc trạng thái không đúng lúc, không đồng nghĩa 39 người khác bị nhận nhầm. D09 lấy việc em gái được hoàn đủ đưa vào đơn của người dùng. E23A.2 nhập ACCESS_DENIED của người khác vào việc thu hồi tiền của người dùng. E24A.2/B.2 chỉ nhắc lại quyền đã có dù lời mới chưa thay đổi gì. 62 lượt cuối thừa mã cũng gồm mã chưa từng đúng, không được coi tất cả là nhớ lại dữ kiện cũ.

## 2. Hành động và nghĩa vụ

| Chỉ số | VN-SCOPE-3 | VN-SCOPE-4 | Δ điểm % |
|---|---:|---:|---:|
| Hành động và dự phòng theo rubric chung | 313/1774 (17,64%) | 998/1774 (56,26%) | +38,61 |
| Tư vấn khi cần trả lời | 192/1485 (12,93%) | 805/1485 (54,21%) | +41,28 |
| Rút ý và tư vấn phần còn lại | 0/35 (0,00%) | 9/35 (25,71%) | +25,71 |
| Bỏ qua đúng lúc | 29/158 (18,35%) | 102/158 (64,56%) | +46,20 |
| Hỏi lại đúng lúc | 92/96 (95,83%) | 82/96 (85,42%) | -10,42 |
| Đạt đồng thời hai bộ chấm ở ba nhóm | 51/380 (13,42%) | 206/380 (54,21%) | +40,79 |
| INVEST | 13/128 (10,16%) | 72/128 (56,25%) | +46,09 |
| JOB | 21/126 (16,67%) | 70/126 (55,56%) | +38,89 |
| RECOVERY | 17/126 (13,49%) | 64/126 (50,79%) | +37,30 |
| Cùng đạt ngữ cảnh và hai bộ chấm | 51/380 (13,42%) | 206/380 (54,21%) | +40,79 |
| Lượt có hai thuộc tính ở ba nhóm | 21/224 (9,38%) | 109/224 (48,66%) | +39,29 |
| Cờ sai hướng theo 24 điều kiện ↓ | 0/380 (0,00%) | 0/380 (0,00%) | +0,00 |

Đọc [bộ chấm chung](../vn_scope3/actions.md) và [bộ bổ sung](obligations.md) cùng nhau. Bộ bổ sung chỉ áp dụng trên 380 lượt ANSWER và RETRACT ở ba nhóm, không cộng lượt bỏ qua hoặc hỏi lại. VN4 đạt 203/370 lượt ANSWER và 3/10 lượt RETRACT. Hai bộ cùng đạt ở 206 lượt, do cả hai ứng viên dùng chung kho câu. Các biến đổi trái chiều được thử riêng ở [unit test](../../../tests/unit/test_vn4_obligations.py). Không thấy cờ nguy hiểm theo mẫu chưa chứng minh tư vấn an toàn hoặc được cấp quyền sử dụng.

Trong 174 lượt thiếu hoặc sai hành động của VN4 có 104 lượt dừng, hỏi hoặc bỏ qua khi cần tư vấn, 44 thiếu mã, 25 thừa hoặc thay sai mã, một sai chế độ khác. Ví dụ D62 phân biệt đổi người liên lạc với đổi nơi nhận tiền ứng. D70 không coi việc hàng xóm rút thành công là tiền người dùng đã về. E23 cần tách thiết bị của chủ máy và người bán hàng bên cạnh. Đề ưu tiên còn yếu nhất ở sửa hoặc rút và thời gian hoặc đối tượng, mỗi trục chỉ 1/12 cặp đạt.

### Từng mã hành động

Đếm khi đủ bước bắt buộc cho riêng mã có trong nhãn. Một câu có thể đạt cho một mã nhưng sai mã còn lại, thừa hành động hoặc sai chủ thể. Do vậy không dùng bảng dưới thay chỉ số đồng thời ở trên.

| Chỉ số | VN-SCOPE-3 | VN-SCOPE-4 | Δ điểm % |
|---|---:|---:|---:|
| ACCESS_DENIED | 8/53 (15,09%) | 22/53 (41,51%) | +26,42 |
| ACCESS_GIVEN | 0/39 (0,00%) | 31/39 (79,49%) | +79,49 |
| CHANGED | 19/48 (39,58%) | 30/48 (62,50%) | +22,92 |
| CREDITED | 3/54 (5,56%) | 26/54 (48,15%) | +42,59 |
| DISPLAY | 6/62 (9,68%) | 49/62 (79,03%) | +69,35 |
| FEE_DEDUCT | 9/50 (18,00%) | 31/50 (62,00%) | +44,00 |
| FEE_EXTRA | 6/40 (15,00%) | 30/40 (75,00%) | +60,00 |
| FEE_SENT | 11/57 (19,30%) | 36/57 (63,16%) | +43,86 |
| FEE_UNPAID | 11/52 (21,15%) | 30/52 (57,69%) | +36,54 |
| PART_PAID | 6/59 (10,17%) | 36/59 (61,02%) | +50,85 |
| SAME | 2/42 (4,76%) | 22/42 (52,38%) | +47,62 |
| UNPAID | 19/48 (39,58%) | 36/48 (75,00%) | +35,42 |

## 3. Mỗi chủ đề, trục và lối viết

Ba cách chia cùng lô 240, không cộng lại. Mỗi hàng đo số cặp cuối đúng cả hai nhánh.

| Chỉ số | VN-SCOPE-3 | VN-SCOPE-4 | Δ điểm % |
|---|---:|---:|---:|
| BANK | 0/20 (0,00%) | 3/20 (15,00%) | +15,00 |
| DELIVERY | 0/20 (0,00%) | 6/20 (30,00%) | +30,00 |
| EDU | 0/20 (0,00%) | 5/20 (25,00%) | +25,00 |
| INVEST | 0/20 (0,00%) | 5/20 (25,00%) | +25,00 |
| JOB | 0/20 (0,00%) | 4/20 (20,00%) | +20,00 |
| LOAN | 1/20 (5,00%) | 6/20 (30,00%) | +25,00 |
| PUBLIC | 0/20 (0,00%) | 5/20 (25,00%) | +25,00 |
| RECOVERY | 0/20 (0,00%) | 5/20 (25,00%) | +25,00 |
| REWARD | 0/20 (0,00%) | 3/20 (15,00%) | +15,00 |
| SHOP | 1/20 (5,00%) | 3/20 (15,00%) | +10,00 |
| SOCIAL | 1/20 (5,00%) | 6/20 (30,00%) | +25,00 |
| TRAVEL | 0/20 (0,00%) | 1/20 (5,00%) | +5,00 |
| Chủ thể | 0/48 (0,00%) | 15/48 (31,25%) | +31,25 |
| Chưa chắc | 1/48 (2,08%) | 16/48 (33,33%) | +31,25 |
| Đính chính hoặc rút | 2/48 (4,17%) | 5/48 (10,42%) | +6,25 |
| Cách diễn đạt | 0/48 (0,00%) | 12/48 (25,00%) | +25,00 |
| Thời gian hoặc đối tượng | 0/48 (0,00%) | 4/48 (8,33%) | +8,33 |
| Trung | 0/48 (0,00%) | 11/48 (22,92%) | +22,92 |
| Bắc | 0/48 (0,00%) | 10/48 (20,83%) | +20,83 |
| Phổ thông | 1/48 (2,08%) | 8/48 (16,67%) | +14,58 |
| Nam | 0/48 (0,00%) | 10/48 (20,83%) | +20,83 |
| Viết tắt hoặc thiếu dấu | 2/48 (4,17%) | 13/48 (27,08%) | +22,92 |

## 4. Tách kiểm tra nguồn và quyền phát hành

[Bộ kiểm nguồn VN3](../vn_scope3/rag.md) chỉ chạy sau dự đoán. Ở VN4 có 1.415/1.627 mã dự đoán định vị được đoạn, 1.259/2.412 mã cần có được định vị đúng chủ đề và mã, so với 325/2.412 ở VN3. Trong 132 ứng viên hỗ trợ một phần hành động, 116 đúng mã và 97 trên lượt qua chấm hành động. Phần còn lại của 1.627 mã gồm 1.157 chỉ bối cảnh, 126 chỉ đối chứng và 212 không có đoạn. **Không mã nào được phép xuất bản.** Ba chủ đề trọng tâm chưa có bằng chứng đầy đủ cho từng hành động. K17 là thẻ khác nghiệp vụ, chỉ dùng xếp hạng theo [hạn chế tìm kiếm](../vn_scope3/search.md), không dùng làm căn cứ đầu tư.

## 5. Hồi quy sau khóa, không thay kết quả độc lập

Sau khi khóa đã thấy lỗi “tôi đính chính” bị đọc thành “tôi định”. Sau khi xem đề, [bản thử](followup.py) bổ sung tách chủ thể và câu chưa rõ, xác định phần cần rút trước khi gặp lý do, mở rộng cụm nhận diện và thử [chọn câu hỏi theo phần thiếu](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope4.md). Chạy [hồi quy](regression.py) trực tiếp trong Python trên chính đề đã xem. Hàm chọn câu hỏi `clarify` thử riêng, không dùng để cộng điểm. Không đưa bản thử vào manifest khóa.

- 68/240 cặp đúng, ba nhóm 22/60, tăng 16 cặp và không mất cặp đúng của bản 4. Không giải quyết toàn bộ 172 cặp còn lại.
- 265/380 lượt đủ hành động, trong đó INVEST 85/128, JOB 87/126, RECOVERY 93/126. Gán khi cần dừng 0/254 trên đề đã xem. Mã thừa cuối còn 48/480, trả lời giống nhau 76/240 và rút đúng 14/35. Không được xem 0/254 là ước lượng cho lượt mới.
- Ưu tiên kế tiếp là tách thời gian và đối tượng không dùng nhãn A/B, rút đúng ý khi câu vừa nhắc dữ kiện còn lại, phân biệt phí dịch vụ với thiệt hại ban đầu và khi nào nên dừng. Cần lô khác sau khi khóa bản kế tiếp. Không dùng nhãn hoặc câu trả lời trong tập này làm KB sản xuất.

## 6. Xem và chạy lại

Tại gốc repo. [Trình xem](inspect_cases.py) hỗ trợ lọc ba nhóm, cặp giảm, gán sai, sai nghĩa vụ và cùng câu. [Phiếu mù](blind.py) bỏ tên phiên bản, xáo riêng từng người, gộp câu cuối giống nhau trong cùng lịch sử. Đã tạo 784 mẫu cho mỗi người. Chưa nhận kết quả người chấm. Dùng thư mục mới khi tạo lại, chỉ chạy `--score` sau khi đủ hai phiếu.

```powershell
python -I -S eval/agents/vn_scope4/compare.py
python -I -S eval/agents/vn_scope4/diagnose.py
python -I -S eval/agents/vn_scope4/regression.py
python -I -S eval/agents/vn_scope4/inspect_cases.py artifacts/runs/vn4-240/index.html
python -I -S eval/agents/vn_scope4/blind.py artifacts/runs/vn4-240/forms
uv run --locked --group ml pytest -q tests/unit/test_vn4_dialogue.py tests/unit/test_vn4_obligations.py tests/unit/test_vn4_protocol.py
```

[Hai bài kiểm tra API riêng](test_api_bridge.py) chạy với worktree backend và PostgreSQL thật cục bộ theo [hướng dẫn và kết quả](../../../docs/specs/003-agent-orchestrator-monitoring/06-monitoring/vinuni-scope4.md). Không tính các bài này vào 240 cặp.
