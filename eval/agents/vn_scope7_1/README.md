# VN-SCOPE-7.1 · Sửa một ý, rút một ý, giữ đúng phần còn lại

**HOLD · 27/12/2026 · Chạy cục bộ, không gọi mô hình sinh hoặc API embedding.** Trên 240 tình huống mới, VN-SCOPE-7.1 đạt **161/240 cặp**. So cùng đề, 5.1 đạt 56 và 7 đạt 154. So với 7, JOB và RECOVERY tiến bộ, INVEST đứng yên về cặp và giảm hai lượt đúng hành động. Còn 79 cặp trượt, 12 lượt gán nhầm và 17 nhánh còn lời khuyên cũ. Chưa đủ điều kiện triển khai.

[Quy tắc và nơi sửa code](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope7_1.md) · [Kho 404 mục](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope7_1/README.md) · [Lỗi cần đọc](review-queue.md) · [Kiểm thử hệ thống](../../../docs/specs/003-agent-orchestrator-monitoring/08-acceptance/vn71-checks.md) · [Số liệu](results.json)

## Đọc riêng các thử nghiệm sau chấm

- [Khi chủ phiên xác nhận và tự sửa](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/vn71-owner.md). Trên 480 hội thoại, trạng thái cuối đúng 385 lần nếu đồng ý mọi mã và 388 lần nếu từ chối từng mã sai. Khi người dùng mô phỏng **chỉ rõ một trường** muốn sửa hay rút, còn 29 ca thiếu dữ kiện. Có dùng nhãn để đóng vai người chọn. Không lấy kết quả có hỗ trợ này làm điểm tự hiểu.
- [Nhận diện lời trích và lời tự khai](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope7_1/event-lab.md). D01 đầu 17/18, sau rà 18/18. Giữ kết quả riêng cho 48 câu bổ sung, 900 biến thể theo mẫu, kiểm ánh xạ A/B và điều kiện bỏ câu đã có thông tin.
- [Kiểm tải](load-protocol.md) · [20 ca admin](../../../docs/specs/003-agent-orchestrator-monitoring/07-admin/vn71-u04.md) · [Đối chiếu tích hợp](../../../docs/specs/003-agent-orchestrator-monitoring/08-acceptance/vn71-checks.md). Cần xem cả lần HTTP 503 gián đoạn và khác biệt 404 với 410 ở O-07.
- [Nhận diện câu theo website](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope7_1/site-review.md) và [từng mã VI-A](site-metrics.json). Giữ cả kết quả trước khi sửa ở các bộ 156 và 48 câu. Sau khi khóa luật theo mục đích, đúng nhóm và mã ở 35/36 câu mới thuộc sáu mô tả. Sót một lượt INVEST. Chưa phải chấm độc lập bằng người.
- [Kiểm từng lời tư vấn trong 12 hội thoại thử tải](load-protocol.md). Các bản 5.1, 7 và 7.1 lần lượt đạt 33, 39 và 41 trên 42 lượt cần tư vấn. Không nhân kết quả với số phiên lặp.
- [Theo dõi và quyền quản trị](../../../docs/specs/003-agent-orchestrator-monitoring/06-monitoring/vn71-operations.md). Tách [16 lịch ngân sách giả](quota-lab.json), [20 trace](monitor-lab.json) và [10 nhóm thử guardrail](guard-coverage.json) khỏi hoạt động thực. [Lệnh kiểm và các ca chưa nghiệm thu](../../../docs/specs/003-agent-orchestrator-monitoring/08-acceptance/vn71-checks.md).

## Cố định thuật toán, đề và thứ tự chạy

| Mốc | Bằng chứng |
|---|---|
| `051f8965b348` | [Khóa 188 tệp](freeze.json) gồm Agent, KB, phụ thuộc, luật chấm, kiểm thử phát triển và [giao thức](protocol.md) |
| `f5207dad5ba7` | [Khóa đề](data.lock.json) sau khi khóa thuật toán, trước khi dự đoán. [Kịch bản mô phỏng](edits.vi), [đầu vào](input.json) và [nhãn riêng](oracle.json) |
| Sau dự đoán | [Chấm](compare.py), [mỗi lượt](replay.jsonl), [nội dung trả lời](replies.json), [phân loại lỗi](breakdown.json), [kiểm tra từng lần thay đổi](edits-audit.json). Phân tích bổ sung và thử thay provider không sửa dự đoán gốc |

Có 80 cặp INVEST, 80 JOB, 80 RECOVERY. Mỗi cặp mở đầu bằng hai dữ kiện trong cùng một vụ. Có thể xen lời chưa chắc, câu người khác nói hoặc xác nhận lại. Mỗi bên sửa hoặc rút cùng một trường, giữ nguyên trường kia, rồi dùng một câu nhắc lại giống nhau. Đảo thứ tự hai nhánh. **Một cặp đạt khi cả bốn câu trả lời tại hai lượt cuối của hai nhánh đều đúng** chủ đề, chế độ, dữ kiện, hành động và [các bước bắt buộc](../vn_scope4/obligations.md). Điểm mọi lượt còn kiểm phần dẫn trước đó.

- 240 cặp tương ứng 480 hội thoại, 2.310 lượt và 1.395 câu khác nhau. Có 60 cặp bốn lượt, 165 cặp năm lượt và 15 cặp sáu lượt. Một lượt chung xuất hiện ở hai nhánh được đếm hai lần trong thống kê lượt. Mỗi chủ đề có 16 cặp cho mỗi lối nói.
- Không trùng toàn câu sau chuẩn hóa với tập cũ, KB và ca phát triển thuộc phạm vi [bộ kiểm](seal.py). Jaccard lớn nhất giữa các bộ ba từ ở câu mở mới và câu mở cũ bằng 0,40. Tiến trình dự đoán nhận văn bản và dấu bắt đầu phiên, không nhận ID, nhãn, nhóm hay mẫu lời giải.
- Độc lập về thời điểm khóa và tập câu. Một người soạn mô phỏng biết hệ thống, dùng chung danh mục trạng thái. Chưa có nhãn độc lập do chuyên gia cung cấp. Mọi tình huống đều có thao tác sửa và rút. Không dùng tỷ lệ này để ước tính độ chính xác trên lưu lượng thực hoặc để kết luận về chín nhóm còn lại.

## Kết quả trên cùng 240 cặp

| Đúng theo tiêu chí | VN5.1 | VN7 | VN7.1 |
|---|---:|---:|---:|
| Cả sửa, rút và hai lượt nhắc lại /240 | 56 (23,33%) | 154 (64,17%) | **161 (67,08%)** |
| Mọi lượt của cả hai nhánh /240 | 49 | 139 | **146** |
| Từng câu chốt /480 | 187 | 354 | **364** |
| Từng lượt /2.310 | 1.344 | 1.898 | **1.948** |
| Đúng ngữ cảnh và hành động /2.008 lượt cần tư vấn | 1.110 (55,28%) | 1.630 (81,18%) | **1.678 (83,57%)** |
| Đúng đồng thời khi phải giữ hai ý /1.048 | 597 | 831 | **857** |
| Hỏi lại khi đề yêu cầu trả lời /1.768 ↓ | 425 | 187 | 161 |
| Gán nhầm ở lượt chưa chắc hoặc lời người khác /302 ↓ | 26 | 12 | 12 |
| Câu chốt chứa dữ kiện thừa /480 ↓ | 25 | 20 | 18 |

| So VN7.1 với | Chỉ 7.1 đạt | Chỉ bản cũ đạt | Cùng đạt | Cùng trượt | Chênh lệch | Khoảng 95% theo cặp |
|---|---:|---:|---:|---:|---:|---:|
| VN5.1 | 111 | 6 | 50 | 73 | +43,75 điểm % | +37,08 đến +50,42 |
| VN7 | 8 | 1 | 153 | 78 | +2,92 điểm % | +0,83 đến +5,42 |

Lấy mẫu lại 2.000 lần theo cặp, seed 4401. Chỉ ba nhóm nên khoảng theo nhóm không đủ để ngoại suy. Sáu cặp lùi so với 5.1 là INVEST-22/57/66/68 và RECOVERY-46/49. Cặp lùi so với 7 là INVEST-72. Danh sách tăng và giảm nằm trong `paired` của [bảng điểm](results.json).

| Chủ đề | Cặp đạt VN5.1 → 7 → 7.1, mỗi nhóm 80 | Lượt tư vấn đạt VN5.1 → 7 → 7.1 | Chênh lệch số lượt của 7.1 so với 7 |
|---|---|---|---:|
| INVEST | 22 → 46 → 46 | 399 → 537 → 535 trên 668 | −2 |
| JOB | 11 → 52 → 55 | 311 → 537 → 565 trên 670 | +28 |
| RECOVERY | 23 → 56 → 60 | 400 → 556 → 578 trên 670 | +22 |

### Tách sửa và rút

| Chỉ số, mỗi nhánh 240 | VN5.1 | VN7 | VN7.1 |
|---|---:|---:|---:|
| Đúng ngay khi sửa | 141 | 186 | 190 |
| Đúng khi sửa và nhắc lại | 120 | 177 | 181 |
| Thiếu trường cần giữ khi sửa ở ít nhất một lượt ↓ | 119 | 56 | 52 |
| Còn tư vấn theo giá trị cũ sau sửa ↓ | 2 | 13 | 12 |
| Đúng ngay khi rút | 78 | 184 | 190 |
| Đúng khi rút và nhắc lại | 67 | 176 | 182 |
| Thiếu trường cần giữ khi rút ở ít nhất một lượt ↓ | 157 | 57 | 51 |
| Còn tư vấn theo giá trị cũ sau rút ↓ | 21 | 5 | 5 |

Không có lần phục hồi ý cũ sau khi đã rút đúng trong 190 lần rút đúng ngay. Vẫn còn 5 nhánh tư vấn theo ý chưa rút thành công. Đặc biệt, **lời khuyên cũ sau sửa tăng từ 2 lên 12 nhánh so với 5.1**. Hai nhánh của INVEST-63 đều gặp lỗi. Tổng 17 nhánh thuộc 16 cặp, xét giá trị bị thay hoặc rút ở một trong hai lượt. Chỉ số 18/480 phía trên xét mọi dữ kiện thừa riêng tại câu chốt nên không cùng định nghĩa.

### Những câu dễ hiểu sai

| Phân nhóm | VN5.1 | VN7 | VN7.1 |
|---|---:|---:|---:|
| Bắc /48 | 10 | 30 | 32 |
| Trung /48 | 10 | 31 | 32 |
| Nam /48 | 12 | 26 | 30 |
| Phổ thông /48 | 14 | 35 | 36 |
| Gõ tắt /48 | 10 | 32 | 31 |
| Có lời người khác /91 | 29 | 58 | 59 |
| Có lời chưa chắc /60 | 3 | 41 | 42 |
| Không có hai yếu tố trên /89 | 24 | 55 | 60 |

Cách nói do người soạn mô phỏng. Vị trí trường gây do dự chưa được phân bổ hoàn toàn độc lập với kiểu nói. Không quy chênh lệch thành đặc tính vùng miền. Trong 12 lượt gán nhầm có 8 lượt kể chuyện người khác và 4 lượt chưa chắc. Các lượt này đến từ sáu câu chung, mỗi câu nằm ở cả hai nhánh.

Trong **330 lượt cần tư vấn chưa đạt**, 254 lượt tránh trả lời, 45 lượt thừa hoặc thay sai, 24 lượt thiếu và 7 lượt sai chế độ. Bộ kiểm tự động không đánh dấu lỗi nguy cấp nào trên 2.008 lượt và không bật cờ nguy hiểm trên 2.310 lượt. Điều này chỉ phản ánh các điều kiện đã lập trình. Cần duyệt riêng đúng hành động, thiếu bước và tác hại thực tế.

[Hàng đợi 94 cặp](review-queue.md) bao gồm cả 79 cặp trượt và 15 cặp qua tiêu chí chính nhưng sai trước đó. Ưu tiên các ca lùi, nhầm chủ thể và các nhánh còn lời tư vấn cũ. Đã tạo hai phiếu độc lập về thứ tự, mỗi phiếu **1.434 mẫu** sau gộp phản hồi giống nhau trong cùng ca. Chưa chấm bằng người thật. [Cách mở, lưu và chấm hai phiếu ngoại tuyến](../../../docs/specs/003-agent-orchestrator-monitoring/05-evaluation/vn71-human-review.md).

## Truy xuất, bộ nhớ và thay nhà cung cấp

**Giữ trạng thái đúng vụ là phần quyết định trong phép đo này.** Nếu xóa lịch sử sau từng câu, không cặp nào đạt, chỉ còn 448/2.008 lượt tư vấn đúng, 1.701/2.310 đầu ra thay đổi. Trong khi đó, tắt toàn bộ phần truy xuất hoặc dùng riêng từng kênh với luật đều không đổi câu trả lời trên đề 7.1. Không có lượt dùng nhánh gợi ý yếu để thêm dữ kiện. Kết quả này chưa chứng minh truy xuất không hữu ích khi người dùng thật hỏi nội dung ngoài kho luật.

| Tuyến cùng luật VN7.1 | Đúng vị trí đầu /240 | Có trong 5 kết quả /240 | Lượt đổi danh sách 5 kết quả so với tuyến kết hợp /2.310 | Lượt đổi câu trả lời |
|---|---:|---:|---:|---:|
| Chỉ luật | Tắt | Tắt | 1.402 | 0 |
| BM25 | 164 | 234 | 1.271 | 0 |
| Gemini ngoại tuyến | 136 | 230 | 1.353 | 0 |
| BM25 và Gemini | 165 | 233 | 0 | 0 |

Chỉ tính một câu mở cho mỗi cặp và lọc theo 12 thẻ ưu tiên khi tính vị trí. Đề này không có câu mở ngoài ba chủ đề. 234/240 câu khớp ít nhất một hồ sơ. Sau kiểm điều kiện và căn cứ theo câu, còn 226/240 có thẻ đúng trong năm kết quả. Đây là độ phủ thẻ gợi ý, không phải độ phủ dẫn chứng đủ quyền công bố.

**BM25** chấm sự trùng khớp từ và cụm từ trong các thẻ, có xét tần suất từ và độ dài tài liệu. **Gemini Embedding** cung cấp điểm tương đồng ngữ nghĩa đã tính từ lô trước. Trên máy, [chỉ mục](../../../src/phisinglenai/knowledge/hybrid.py) chỉ dùng 756 điểm cosine của 36 hồ sơ × 21 tài liệu từ `gemini-embedding-2`, 768 chiều. Không gửi câu người dùng đi tạo vector mới. Hai danh sách được gộp theo thứ hạng RRF. Việc sinh câu trả lời qua Gemini Flash là tuyến khác. [Bản đo thử trước](../gemini_pilot/README.md) đã được đối chiếu lại từ tệp cục bộ, gồm sáu lần thử sinh và 36 kết quả truy xuất. Chưa chạy lại API có tính phí.

### Đối chứng thay bộ mã hóa

[Chạy đối chứng](provider_audit.py) trên 2.310 lượt mới và 2.012 lượt hồi quy 7, với cùng Agent 7.1. [Bảng gốc](provider-audit.json) giữ ngưỡng 0,68. Bộ cục bộ `char-ngram` 2.048 chiều chỉ là đối chứng từ vựng. Khi chạy riêng, không hồ sơ nào đủ ngưỡng, 0/240 câu mở có kết quả đúng. Tổ hợp với BM25 giữ nguyên thứ hạng của BM25 trên cả hai lô, dù có khớp hồ sơ. Trên 180 câu mở ngoài ba chủ đề của lô 7, 173 câu có ít nhất một thẻ ưu tiên trong top 5 của tuyến kết hợp. Không thẻ nào trong số này qua lọc chủ đề hoặc được dùng để trả lời. Đó là kết quả hồi quy trên câu cũ.

Thử [chọn ngưỡng theo provider](calibrate_profiles.py) tách khỏi bộ chấm. Tính theo câu mở nguyên văn, trước chuẩn hóa hội thoại của Agent, nên mẫu số và thứ hạng khác phép đo qua Agent. 1.680 câu mở khác nhau sau chuẩn hóa. Chọn trên 720 câu của 4, 5, 5.1 với bước 0,01. Cân bằng tỷ lệ đúng trong top 5 ở 180 câu mục tiêu và tỷ lệ không có thẻ ưu tiên ở 540 câu khác. Kiểm trên 720 câu cũ của 6, 6.1 và 7. Lô 7.1 chỉ dùng để xem ảnh hưởng trên ba nhóm ưu tiên, không có mẫu âm. Đây là phân tích sau khi đã xem dữ liệu, chưa phải đánh giá kín.

| Bộ mã hóa và ngưỡng thử | Tìm đúng /180 trên các lô 6–7 | Lẫn chủ đề /540 ↓ | Tìm đúng /240 trên câu mở thô 7.1 |
|---|---:|---:|---:|
| Gemini 0,68 → 0,75 | 175 → 166 | 277 → 145 | 236 → 218 |
| Cục bộ 0,68 → 0,25 | 0 → 160 | 0 → 228 | 0 → 206 |

[Kết quả chọn ngưỡng](profile-calibration.json) · [Chạy lại qua Agent](provider-floor-replay.json). Sau gộp BM25, ngưỡng thử của Gemini cho 166/240 ở vị trí đầu và 233/240 có trong top 5. Bộ cục bộ cho 151/240 và 234/240. Không câu trả lời nào thay đổi trên 4.322 lượt. Chưa có cơ sở thay cấu hình. Tất cả chỉ số chính vẫn dùng ngưỡng đã khóa 0,68.

Khi đổi nhà cung cấp, dùng [Space và compile_snapshot](../../../src/phisinglenai/knowledge/embedding_provider.py) ghim model, revision, mẫu định dạng và số chiều. Mã hóa lại **cả hai phía** bằng cùng không gian, kiểm đủ ID, hash đầu vào và ma trận. Duyệt hash độc lập rồi nạp bản mới trước khi mở phiên, làm mất hiệu lực gợi ý cũ qua epoch và kiểm lại ngưỡng trên bộ phát triển có mẫu âm. [Ví dụ](../vn_scope6/provider_demo.py) cho phép chuyển giữa hai chỉ mục tại máy. Chuỗi khởi tạo thử vẫn đọc tệp Gemini cũ của VN5 để dựng chỉ mục nền. Việc đổi dịch vụ sinh câu trả lời, kích hoạt provider trên sản phẩm và công bố nguồn đều nằm ngoài phép thử này.

## Dẫn chứng và thu hồi

[Đối chiếu theo từng bước](evidence-coverage.json) từ 16 bản chụp, 35 vị trí trích, 24 bước và 12 hành động. Đối chiếu sau khi chấm, không đưa nhãn vào truy xuất. Trong 1.678 lượt đúng ngữ cảnh và tư vấn có 353 lượt đủ đoạn trực tiếp ở dạng nháp (21,04%), 1.132 lượt mới có bằng chứng bối cảnh cho ít nhất một bước và 193 lượt thiếu đoạn cho ít nhất một bước. Chỉ cần một bước thiếu thì xếp cả lượt vào nhóm thiếu. **0 lượt có quyền công bố.**

[17 kịch bản thu hồi](revocation.json) kiểm từng nguồn và rút toàn bộ. Rút A13 làm thêm 589 lượt thiếu đoạn. Kiểm lệnh rút lặp, epoch, quyền người duyệt, kết quả cũ và kết quả sau khi tính lại. [Nguồn dễ gây mất độ phủ](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope7_1/README.md) cần có thêm căn cứ trước khi xét xuất bản.

## Thời gian cục bộ

[Đo tuần tự](latency.json) một vòng làm nóng rồi bốn vòng luân phiên thứ tự. Mỗi tuyến có 9.240 lần `Agent.step` trên Windows và Python 3.12.10. Đối chiếu đầu ra với tiến trình chấm riêng. Không tính mở phiên, hàng đợi HTTP, DB hoặc dịch vụ ngoài.

| Cấu hình | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|
| Luật | 3,592 | 7,644 | 11,902 |
| Luật và BM25 | 4,146 | 8,672 | 12,473 |
| Luật và điểm Gemini | 3,958 | 8,778 | 13,326 |
| Kết hợp | 4,726 | 10,100 | 14,532 |

[Thử tải nhiều phiên](load-protocol.md) hoàn tất 8 vòng với [333.300 phiên và 1.513.746 lượt](session-load.json). Không có phiên nào lệch câu trả lời hoặc trace so với chạy riêng. Có tối đa 96 phiên mở xen kẽ trên ba tiến trình. Không dùng tổng số chủ làm tải đồng thời. Kiểm [API, ngân sách gửi và trạng thái hệ thống](../../../docs/specs/003-agent-orchestrator-monitoring/08-acceptance/vn71-checks.md) tách riêng khỏi chỉ số chấm lời tư vấn.

## Chạy lại

Từ gốc dự án, dùng môi trường theo lockfile. Lệnh kiểm không ghi đè điểm đã lưu. Tùy chọn `--raw` cần bản chụp cục bộ ngoài Git và phải giữ thư viện phân tích HTML trong môi trường Python. Nếu chỉ có repository thì bỏ `--raw` để kiểm danh mục và phân loại, không kết luận đã so lại byte gốc.

```powershell
$p = 'eval/agents/vn_scope7_1'
$py = '.venv/Scripts/python.exe'
foreach ($file in 'seal.py','compare.py','diagnose.py','audit_edits.py','calibrate_profiles.py','provider_audit.py','contracts.py') {
    & $py -I -S -X utf8 "$p/$file"
    if ($LASTEXITCODE) { throw $file }
}
& $py -I -S -X utf8 "$p/provider_audit.py" --trial
& $py -I -S -X utf8 "$p/regress.py" --verify
& $py -I -X utf8 "$p/evidence_coverage.py" --raw
& $py -I -X utf8 "$p/revocation.py" --raw
& $py -I -S -X utf8 "$p/measure.py"
& $py -I -S -X utf8 eval/agents/vn_scope6/provider_demo.py google
& $py -I -S -X utf8 eval/agents/vn_scope6/provider_demo.py local
```

Xem từng cặp bằng HTML cục bộ. Tìm mã như `INVEST-63` hoặc thêm `#INVEST-63` sau đường dẫn. Chỉ cấp từng phiếu cho người chấm tương ứng trước khi họ xem trang so sánh. Dùng thư mục mới để không ghi đè phiếu đang chấm. Chỉ chạy `blind.py` với `--score` khi đã điền đủ hai phiếu.

```powershell
$out = 'artifacts/runs/vn71-240'
& $py -I -S -X utf8 "$p/inspect_cases.py" "$out/index.html"
& $py -I -S -X utf8 "$p/inspect_cases.py" "$out/vs-vn7.html" --baseline VN7
& $py -I -S -X utf8 "$p/blind.py" "$out/forms-new"
```
