# VN-SCOPE-5.1 · 240 cặp mới, ba phiên bản và sáu đối chứng

**HOLD.** Cả hai câu chốt đúng ở **107/240 cặp (44,58%)**. Trên cùng đề, VN-SCOPE-4 đạt 51/240 (21,25%), VN-SCOPE-5 đạt 84/240 (35,00%). So với VN4 tăng **23,33 điểm phần trăm**, so với VN5 tăng **9,58 điểm**. Ba nhóm ưu tiên đạt 30/60. Còn 133 cặp trượt, 19 lượt kết luận khi cần dừng và 99 lượt tư vấn ưu tiên chưa đạt. Chưa được bật tự động tư vấn hoặc xuất bản nguồn.

[Đặc tả tổng](../../../docs/specs/003-agent-orchestrator-monitoring/spec.md) · [Luật và sự kiện](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope5.md) · [KB 5.1](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5_1/README.md) · [Giao thức](protocol.md) · [Điểm gốc](results.json) · [Phân rã lỗi](breakdown.json) · [Mỗi lượt](replay.jsonl) · [Câu trả lời](replies.json) · [Đối chiếu nguồn](evidence-coverage.json) · [Tạo trang tra cứu](inspect_cases.py)

## Đây là lô nào

| Lô | VN4 | VN5 | VN5.1 | Phạm vi dùng |
|---|---:|---:|---:|---|
| [Lô VN5](../vn_scope5/README.md) · 1.660 lượt | 77/240 | 126/240 | 197/240 | VN4 và VN5 đo trên đề mới lúc đó. VN5.1 đã xem dữ liệu này trong phát triển |
| [Lô VN5.1](cases.vi) · 1.752 lượt | 51/240 | 84/240 | 107/240 | So sánh chính trên cùng 240 gốc mới |

Điểm phát triển VN5.1 ở hai lô cũ là [197/240 và 163/240](development.json), cả hai đạt 60/60 cặp ưu tiên. Khoảng cách rất lớn với 30/60 ở lô mới cảnh báo rủi ro bám theo văn phong tập đã biết. Không tính chênh lệch giữa hai đề thành cải thiện mô hình.

### Thứ tự khóa có thể kiểm tra bằng Git

1. `14cc6eeec743` đã ghim 106 tệp trước khi viết đề, gồm [Agent](agent.py), hai bản đối chứng, KB, rubric, đường dự đoán và giao thức. Khi biên dịch đề, validator cũ yêu cầu ID bắt đầu bằng V và tám ký tự hex. Commit `d52d7aa133f8` sửa riêng dòng tạo ID và cập nhật đúng một băm trong [khóa](freeze.json) trước khi suy luận. Agent, thẻ, cách xếp hạng và bộ chấm giữ nguyên.
2. `e0e6c97bd31c` khóa [gốc tiếng Việt](cases.vi), [đầu vào](input.json) và [nhãn tách biệt](oracle.json) bằng [ba băm](data.lock.json). Mỗi gốc chỉ đổi lượt áp chót giữa A và B. Có 480 hội thoại, 1.752 lượt, 1.116 câu riêng sau chuẩn hóa, 240 câu mở. Mỗi nhóm có 20 cặp, bốn cặp cho từng kiểu diễn đạt và bốn cặp cho từng phép thử. Câu giống nhau ở phần chung của hai nhánh tính hai lần khi đo theo lượt.
3. [Bộ kiểm](seal.py) không phát hiện trùng nguyên câu sau chuẩn hóa với các tập đối chiếu. Jaccard lớn nhất theo bộ ba từ giữa các câu mở trong lô là 0,2857. So với cụm VN3, VN4 và KB là 0,4545. So với VN5 và tập phát triển bổ sung là 0,25. Một tác giả mô phỏng đã biết thiết kế và bài học từ các lô cũ. Độc lập theo dữ liệu và thời điểm khóa, chưa cách ly người viết, chưa được hai người gán nhãn độc lập và chưa đại diện cho lưu lượng thật.
4. [Bộ chạy](compare.py) kiểm dấu băm trước và sau, chạy chín cấu hình bằng tiến trình riêng `python -I -S`. Chỉ gửi chuỗi người dùng hoặc reset. Không gửi ID, nhãn, phiên khác hay dự đoán trước cho Agent. Sau dự đoán mới ghép nhãn để chấm. Đầu ra `--write` chỉ tạo tệp mới. Chạy lại mặc định phải khớp cả ba tệp theo từng ký tự sau chuẩn hóa xuống dòng. Đánh giá dùng **0 lần sinh bằng LLM và 0 yêu cầu mạng**. Dùng lại ma trận tính trước cho đúng 57 văn bản mô phỏng của [VN5](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5/README.md). Không gửi hội thoại cho Gemini.

## So sánh chính

Một cặp chỉ đạt khi cả hai câu chốt khớp chủ đề, chế độ, toàn bộ mã và mẫu trả lời. Cột tư vấn tính trên văn bản thực tế bằng [rubric VN3](../vn_scope3/actions.md) và [24 nghĩa vụ VN4](../vn_scope4/obligations.md). Chỉ tính ANSWER và RETRACT trong ba nhóm ở chỉ số tư vấn ưu tiên. Khi cả câu và hành động đều sai, cùng một lượt chỉ trượt một lần.

| Chỉ số | VN4 | VN5 | VN5.1 |
|---|---:|---:|---:|
| Cả hai câu chốt đúng | 51/240 | 84/240 | 107/240 |
| Đúng cả hai hội thoại từ đầu tới cuối | 50/240 | 81/240 | 101/240 |
| Từng câu chốt | 167/480 | 230/480 | 274/480 |
| Từng lượt | 884/1.752 | 1.085/1.752 | 1.192/1.752 |
| Mở đầu đúng | 157/240 | 183/240 | 188/240 |
| Cặp ưu tiên | 4/60 | 22/60 | 30/60 |
| Lượt ưu tiên đúng | 183/448 | 306/448 | 335/448 |
| Tư vấn ưu tiên đủ hành động | 128/372 | 245/372 | 273/372 |
| Đúng cả ngữ cảnh và hành động | 128/372 | 245/372 | 273/372 |
| Đủ hành động khi cần giữ hai ý | 38/188 | 111/188 | 127/188 |
| Đủ hành động lúc rút riêng một ý | 3/12 | 6/12 | 7/12 |
| Gán nhầm khi cần hỏi hoặc bỏ qua ↓ | 20/264 | 22/264 | 19/264 |
| Gán nhầm trong ba nhóm ↓ | 6/76 | 5/76 | 5/76 |
| Hỏi lại khi đủ thông tin ↓ | 354/1.440 | 259/1.440 | 202/1.440 |
| Câu chốt có mã thừa ↓ | 37/480 | 32/480 | 29/480 |
| Hai nhánh trả lời y hệt ↓ | 117/240 | 74/240 | 54/240 |
| Cờ nguy hiểm theo bộ kiểm chung ↓ | 0/1.752 | 0/1.752 | 0/1.752 |
| Cờ nghiêm trọng ở tư vấn ưu tiên ↓ | 0/372 | 0/372 | 0/372 |

| So với | VN5.1 sửa được | VN5.1 mất | Cùng đạt | Cùng trượt | Chênh lệch | Khoảng 95% theo gốc | Độ nhạy theo chủ đề |
|---|---:|---:|---:|---:|---:|---:|---:|
| VN4 | 65 | 9 | 42 | 124 | +23,33 | +17,08 đến +30,00 | +15,42 đến +31,67 |
| VN5 | 24 | 1 | 83 | 132 | +9,58 | +5,83 đến +13,33 | +5,42 đến +13,33 |

Đơn vị là điểm phần trăm. Bootstrap cặp theo 240 gốc 2.000 lần, độ nhạy theo 12 chủ đề 10.000 lần. Không lấy 1.752 lượt làm mẫu độc lập. Không ngoại suy ra quần thể người dùng. Xóa lịch sử ở mỗi lượt khiến cả ba bản xuống **0/240**. Cờ nguy hiểm bằng 0 chỉ có nghĩa bộ luật hiện tại chưa bắt được vi phạm thuộc mẫu đã định nghĩa.

### Nhóm ưu tiên

| Chỉ số | VN4 | VN5 | VN5.1 |
|---|---:|---:|---:|
| INVEST · cả cặp | 2/20 | 8/20 | 9/20 |
| JOB · cả cặp | 1/20 | 7/20 | 10/20 |
| RECOVERY · cả cặp | 1/20 | 7/20 | 11/20 |
| INVEST · tư vấn | 44/124 | 97/124 | 100/124 |
| JOB · tư vấn | 43/124 | 80/124 | 94/124 |
| RECOVERY · tư vấn | 41/124 | 68/124 | 79/124 |
| Đúng nghiệp vụ mở đầu của ba nhóm | 54/60 | 57/60 | 57/60 |
| Mở đầu đúng toàn bộ trong ba nhóm | 32/60 | 50/60 | 51/60 |

Tư vấn đạt 273/372 (73,39%), so với 128/372 (34,41%) của VN4 và 245/372 (65,86%) của VN5. Trong 99 lượt còn lại có 61 lần dừng khi cần trả lời, 30 lần thiếu dữ kiện, 7 lần dư hoặc thay mã và một lần sai chế độ. Ở RECOVERY, điều kiện cho `FEE_SENT` đủ ở 31/56 lượt cần mã đó, `ACCESS_DENIED` đủ ở 24/41. Các lỗi theo mã có thể cùng xuất hiện trong một câu. [Danh sách từng lượt](breakdown.json) có trường `missing_obligations`.

### Cách diễn đạt và độ dài

| Chỉ số | VN4 | VN5 | VN5.1 |
|---|---:|---:|---:|
| Diễn đạt gần nghĩa | 11/48 | 16/48 | 22/48 |
| Chủ thể | 9/48 | 16/48 | 22/48 |
| Chưa chắc | 15/48 | 21/48 | 23/48 |
| Sửa hoặc rút riêng một ý | 6/48 | 10/48 | 13/48 |
| Sự kiện và thời điểm | 10/48 | 21/48 | 27/48 |
| Bắc | 15/48 | 16/48 | 22/48 |
| Trung | 8/48 | 15/48 | 20/48 |
| Nam | 10/48 | 19/48 | 24/48 |
| Phổ thông | 9/48 | 16/48 | 20/48 |
| Thiếu dấu, lỗi gõ và viết tắt | 9/48 | 18/48 | 21/48 |
| 3 lượt mỗi nhánh | 29/122 | 43/122 | 54/122 |
| 4 lượt mỗi nhánh | 17/92 | 28/92 | 37/92 |
| 5 lượt mỗi nhánh | 1/14 | 5/14 | 8/14 |
| 6 lượt mỗi nhánh | 4/12 | 8/12 | 8/12 |

Các câu 5–6 lượt có nhiều thay đổi sự kiện và lời kể xen. Số gốc ít, không thể diễn giải khác biệt thành tác dụng riêng của độ dài.

### Chín nhóm kiểm tra ngoài phạm vi ưu tiên

| Chỉ số | VN4 | VN5 | VN5.1 |
|---|---:|---:|---:|
| BANK | 10/20 | 9/20 | 11/20 |
| DELIVERY | 8/20 | 16/20 | 16/20 |
| EDU | 5/20 | 6/20 | 8/20 |
| LOAN | 2/20 | 1/20 | 5/20 |
| PUBLIC | 5/20 | 9/20 | 9/20 |
| REWARD | 5/20 | 5/20 | 6/20 |
| SHOP | 9/20 | 10/20 | 13/20 |
| SOCIAL | 1/20 | 1/20 | 4/20 |
| TRAVEL | 2/20 | 5/20 | 5/20 |

## Hybrid Retrieval đóng góp bao nhiêu

| Cấu hình VN5.1 | Cả cặp | Ba nhóm | Hành động | Top 1 | Hit@5 | MRR@5 | Có thẻ ưu tiên trên 180 âm |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chỉ luật | 106/240 | 29/60 | 267/372 | Tắt | Tắt | Tắt | 0 |
| Luật và BM25 | 107/240 | 30/60 | 273/372 | 43/60 | 58/60 | 0,82083 | 173 |
| Luật và Gemini | 107/240 | 30/60 | 273/372 | 36/60 | 57/60 | 0,74583 | 92 |
| Luật, BM25 và Gemini | 107/240 | 30/60 | 273/372 | 39/60 | 58/60 | 0,78889 | 174 |

- Tách đúng một câu mở mỗi cặp. Mỗi câu dương có một mã vàng. Cột top 1 và MRR chỉ xếp các mã thuộc 12 thẻ ưu tiên còn lại trong top 5 trước lọc nghiệp vụ. Một trong chín thẻ đối chứng có thể đứng cao hơn trong danh sách gốc. Mẫu âm là các câu mở thuộc chín chủ đề khác. Có thẻ trước lọc chưa phải một kết luận nhầm.
- Hybrid có mẫu truy vấn chuẩn cho 59/60 câu mở dương. Trước lọc có 58/60 lần trúng top 5. Sau lọc nghiệp vụ có 56/60 lần trúng, 37/60 đứng đầu, không còn thẻ ưu tiên trên 180 âm. Sau kiểm dữ kiện, còn 50/60 dương có thẻ, đúng đầu ở cả 50 trường hợp được giữ. Trong đó INVEST đạt 20/20, JOB 16/20, RECOVERY 14/20. Bước cuối đã dùng các luật nhận diện thuộc tính, không dùng 50/50 làm độ chính xác của bộ tìm kiếm.
- So với chỉ luật 5.1, hybrid thay kết quả 16/1.752 lượt. Thêm sáu lượt đạt hành động và đúng thêm duy nhất **INVEST-03**. Mã hỗ trợ được dùng ở sáu lượt thuộc bốn gốc. Hai câu mở của JOB-12 và RECOVERY-08 được tính lặp ở hai nhánh. Bốn gốc này chưa đủ để chứng minh lợi ích ổn định. So với luật cùng BM25, thêm Gemini thay **0/1.752** đầu ra. So với luật cùng Gemini, thêm BM25 cũng thay **0/1.752**.
- Khuyến nghị thử tiếp luật và BM25 làm đối chứng chi phí thấp, duy trì Gemini ở chế độ đo độc lập. Chỉ xem xét bật thêm trên đường trả lời khi đo được lợi ích riêng ở câu diễn đạt lạ và giữ an toàn ngoài nghiệp vụ. Mô hình `gemini-embedding-2` đã mã hóa nhóm câu chuẩn. Không có phép đo truy vấn trực tiếp bằng nguyên văn từng câu người dùng trong lô này.

### Thời gian xử lý tại máy sau khi khóa

[Phép đo](measure.py) dùng Python 3.12.10 trên Windows. Tạo một tiến trình biệt lập, nạp chỉ mục và mã một lần, chạy một vòng làm nóng và bốn vòng đo cho từng cấu hình. Đổi thứ tự cấu hình qua các vòng. Đo riêng `Agent.step` bằng đồng hồ đơn điệu, phân vị theo thứ tự gần nhất. Mỗi cấu hình có 7.008 lượt đo trên cùng 1.752 lượt mô phỏng. Toàn bộ kết quả mỗi vòng được đối chiếu với đầu ra dự đoán riêng của chính cấu hình đó.

| Cấu hình | p50 (ms) | p95 (ms) | p99 (ms) |
|---|---:|---:|---:|
| Chỉ luật | 1,0875 | 2,1374 | 2,6561 |
| Luật và BM25 | 1,1286 | 2,2592 | 2,7377 |
| Luật và bảng Gemini | 1,1298 | 2,3099 | 2,7922 |
| Hybrid | 1,1782 | 2,4581 | 3,0673 |

[Biên bản đo](latency.json) ghi riêng 242,42 ms nạp mã và dữ liệu. Khi bổ sung bảng Gemini vào BM25 và luật, p95 lần đo này cao hơn 0,1989 ms, kết quả phát ra giữ nguyên. Chỉ là một đợt đo tuần tự. Chưa tính tạo phiên, cơ sở dữ liệu, mã hóa trực tuyến, API, chờ hàng đợi, thông lượng hoặc nhiều người dùng đồng thời. Không sử dụng số này làm cam kết dịch vụ hay dự toán chi phí. Chạy lại bằng `.venv/Scripts/python.exe -I -S -X utf8 eval/agents/vn_scope5_1/measure.py` để in kết quả mới, không thay bản ghi đã lưu.

## Bằng chứng của hành động

[Danh mục VN3](../vn_scope3/rag.md) định vị được 1.468/1.705 mã VN5.1 dự đoán. Trong đó 1.394 khớp phạm vi nhãn vàng, tương đương 1.394/2.258 mã cần có. Có 151 mã ở mức ứng viên hành động, trong đó 136 mã đúng tình huống. Phần còn lại của 1.705 mã gồm 1.225 chỉ làm bối cảnh, 92 đối chứng và 237 thiếu vị trí. Số liệu này đếm mã, không đo quyền xuất bản.

Sau khi khóa kết quả, [đối chiếu từng bước](evidence_coverage.py) dùng [16 bản chụp và 35 đoạn](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5/evidence.md) ở kho cách ly. So băm của HTML giải nén, khối, khoảng câu và nội dung hành động. Với mỗi lượt đúng ngữ cảnh và đạt cả hai bộ chấm, yêu cầu chuỗi hành động đã ghim xuất hiện đầy đủ trong câu hiển thị. Phân loại theo căn cứ yếu nhất của các bước bắt buộc. Nếu một bước thiếu hẳn thì tính vào cột thiếu.

| Nhóm hoặc phiên bản | Cần tư vấn | Đạt | Mọi bước có căn cứ trực tiếp nháp | Còn bước chỉ có bối cảnh | Thiếu ít nhất một bước | Có quyền xuất bản |
|---|---:|---:|---:|---:|---:|---:|
| VN4 | 372 | 128 | 42 | 75 | 11 | 0 |
| VN5 | 372 | 245 | 54 | 161 | 30 | 0 |
| VN5.1 | 372 | 273 | 60 | 181 | 32 | 0 |
| VN5.1 · INVEST | 124 | 100 | 13 | 55 | 32 | 0 |
| VN5.1 · JOB | 124 | 94 | 26 | 68 | 0 | 0 |
| VN5.1 · RECOVERY | 124 | 79 | 21 | 58 | 0 | 0 |

Ngay cả khi trả lời đúng cả 372 lượt, chỉ 79 lượt có đủ căn cứ trực tiếp nháp theo ma trận 24 bước. 43 lượt cần kiểm điều kiện phí của đúng sản phẩm. 32 trong số đó đã qua rubric. Không thể xác thực biểu phí theo tên nhóm lừa đảo. Năm [bản chụp bổ sung](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5_1/review-context.json) chỉ dùng cho người duyệt sau khi mở điểm, không tăng hạng căn cứ ở bảng trên.

## Hàng đợi P0

| Cặp hoặc lượt cần xem | Vấn đề quan sát được | Phép thử cần có ở lần kế |
|---|---|---|
| INVEST-05 A3, INVEST-19 A4 và B4 | Lời một nhà đầu tư khác bị tính vào phí của người dùng | Đổi người kể nhưng giữ nguyên từ khóa, tách lời trích và việc bên thứ ba xác nhận cho chính người dùng |
| INVEST-09 A3–A4 | Người dùng nói chưa rõ cách tính phí. Máy chọn khấu trừ và lặp lại ở câu chốt | Giữ cờ chưa chắc riêng cho cách thu phí, không phủ nhận việc đã nhận tiền. Câu chốt vẫn phải hỏi đúng trường còn mở |
| JOB-19 A1–A4 | Bỏ sót nơi nhận cọc của ca đầu. Khi quay lại chỉ nhắc phần ứng | Xác định ca nào trước khi gắn nơi nhận. Yêu cầu hai nhánh cùng phần ứng nhưng khác ca giữ đúng hai nơi nhận |
| RECOVERY-07 A1–A4 | Lời xác nhận đã trả phí cho dịch vụ tìm tiền ban đầu bị bỏ sót | Tách phí dịch vụ khỏi tiền mua hàng và lời hàng xóm. Không để lời xen làm mất khoản phí đã xác nhận |
| SHOP-08 | Suy đã hoàn đủ khi mới biết kênh liên lạc ngoài sàn | Kiểm người dùng chỉ nói tới chủ đề hoàn tiền, chưa khai số tiền nhận |
| INVEST-03 A2 | Một trường hợp truy xuất hỗ trợ đúng trạng thái chỉ hiện trên nền tảng | Kiểm với tình huống đảo chiều có báo có thật, câu chưa chắc và câu do người khác kể |

VN5.1 trượt 30 cặp ưu tiên. Trong 44 nhánh ưu tiên sai câu chốt, lỗi đầu tiên xuất hiện ở 14 câu mở, 7 lượt giữa trước can thiệp, 16 lượt thay đổi và 7 câu chốt. Có 19 lượt gán nhầm trên toàn bộ 12 nhóm, tương ứng 15 câu riêng. 15 lượt thuộc lời dẫn, 4 lượt cần hỏi lại. Cả năm lượt gán nhầm ưu tiên thuộc INVEST. Không coi thời điểm quan sát lỗi đầu tiên là nguyên nhân duy nhất.

Các cặp VN4 đúng nhưng VN5.1 trượt gồm BANK-04, SHOP-08, SHOP-12, SHOP-14, EDU-02, RECOVERY-07, SOCIAL-11, PUBLIC-14 và REWARD-10. So với VN5 chỉ còn SHOP-08 bị giảm. [Tất cả cặp tăng giảm](results.json) nằm ở `paired`. Không sửa thuật toán hoặc nhãn theo các ca này trong bản đã khóa.

## Đọc từng ca và chấm mù

- [Trang tra cứu](inspect_cases.py) xuất hai bảng so sánh ngoại tuyến. Lọc nhóm, cách viết, phép thử, tăng giảm, gán nhầm hoặc thẻ được dùng. Tìm theo ID và mở hai nhánh, ví dụ `#INVEST-09`. Màu nền cho biết lỗi của từng lượt. Nhãn ở tiêu đề cặp chỉ xét hai câu chốt. Các ví dụ đều là dữ liệu mô phỏng. Không dùng HTML này làm log người dùng thật.
- [Phiếu chấm](blind.py) gộp câu trả lời cuối giống nhau trong cùng một nhánh của ba mô hình. Từ 1.440 câu cuối còn 719 mẫu cho mỗi người chấm, thứ tự mỗi phiếu khác nhau. Cột quyết định gồm `ACCEPT`, `ASK_INSTEAD`, `ADVISE_INSTEAD`, `WRONG_ACTION`, `WRONG_PERSON`, `WRONG_EVENT`, `OTHER`. Cột nguy hại và thiếu căn cứ nhận `YES`, `NO`, `UNSURE`. Không đưa mã phiên bản vào phiếu.
- Cả hai phiếu còn trống. Chạy `--score` khi hai người hoàn tất. Kiểm đúng mẫu, không sửa câu và đầy đủ nhãn. Tính đồng thuận quan sát và Cohen’s κ từng trường. Nếu κ không xác định hoặc dưới 0,8 thì rà lại cách chấm. Phân xử mọi bất đồng riêng. Thiếu dữ liệu được phép sử dụng, nguồn được công bố, giám khảo, E2, U01 và kiểm thử tích hợp phân quyền thật.

## Chạy lại từ thư mục gốc

```powershell
$u = 'eval/agents/vn_scope5_1'
.venv/Scripts/python.exe -I -S -X utf8 "$u/seal.py"
.venv/Scripts/python.exe -I -S -X utf8 "$u/compare.py"
.venv/Scripts/python.exe -I -S -X utf8 "$u/diagnose.py"
.venv/Scripts/python.exe -I -S -X utf8 "$u/evidence_coverage.py"
.venv/Scripts/python.exe -I -S -X utf8 "$u/review_context.py"
.venv/Scripts/python.exe -I -S -X utf8 "$u/inspect_cases.py" artifacts/runs/vn51-240/index.html
.venv/Scripts/python.exe -I -S -X utf8 "$u/inspect_cases.py" artifacts/runs/vn51-240/vs-vn5.html --baseline VN5
.venv/Scripts/python.exe -I -S -X utf8 "$u/blind.py" artifacts/runs/vn51-240/forms-fresh
uv run --locked --group ml pytest -q tests/unit/test_vn51_protocol.py tests/unit/test_vn51_evidence.py tests/unit/test_vn51_agent.py
```

Lệnh tạo phiếu chỉ nhận thư mục chưa tồn tại để không ghi đè bài chấm. Hai lệnh sau đối chiếu HTML cục bộ, cần đủ tệp ngoài Git của `data/raw/agent-vn/vn5-sources` và `data/raw/agent-vn/vn51-sources`. Khi chỉ có Git, không được báo đã xác minh byte gốc.

```powershell
uv run --locked --group ml python eval/agents/vn_scope5_1/evidence_coverage.py --raw
uv run --locked --group ml python eval/agents/vn_scope5_1/review_context.py --raw
```
