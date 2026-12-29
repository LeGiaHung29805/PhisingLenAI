# VN-SCOPE-8.1 · Đánh giá 240 nhóm hội thoại mới

[Đặc tả](../../../docs/specs/vn-scope81/spec.md) · [Tám bước nguồn](../../../docs/specs/vn-scope81/evidence.md) · [65 hội thoại cũ](prior-cases.md) · [Rà từng ca mới](review.md) · [Điểm đầy đủ](metrics.json)

**Kết luận**. Gemini 3.5 Flash-Lite chọn lọc giúp thêm 11/240 gốc đạt đủ bốn phản hồi, nhưng tăng 5 trường hợp còn mã cũ ở câu chốt và giảm độ chính xác của tham chiếu. Giữ chế độ đánh giá nội bộ. Bản sửa cục bộ sau khi thấy lỗi có số đo hồi quy riêng. Chưa ghép kết quả Gemini cũ với bản sửa mới.

## 1. Phạm vi và mốc khóa

Nhánh `feature/agent-vn-scope8` tiếp tục từ `18531b72c941`, đích `develop@3427da227d87`. Ứng viên, bằng chứng, bộ chấm và báo cáo đi cùng nhau. Không đổi API phục vụ, DB, quyết định P1 hay cấu hình triển khai.

| Mốc | Bằng chứng |
|---|---|
| `40d36cc3e841` | [Khóa mã, nguồn và bộ chấm](edition.lock.json) cùng [giao thức](protocol.md) |
| `41451867f705` | [Khóa dữ liệu](data.lock.json), [câu hỏi](input.json), [nhãn tách riêng](labels.json) |
| `81b0a0947ade` | [Hai đường cục bộ và lịch gửi](schedule.lock.json) trước lần gọi đầu |
| `14e3d303908e` | [Nhật ký 59 lượt thật](calls.jsonl) và [đầu ra chọn lọc](selective.json) trước khi chấm |
| `01ae44ace200` | [Điểm từng nhóm](pairs.json) và [chấm hai mốc từng nhánh](diagnostics.json) |
| `a9c132a16159` | [Sửa bổ sung sau đo](../../../src/phisinglenai/agents/revision_scope.py), [phân tích hồi quy](after_review.json) |

### Dữ liệu phát triển

Phát lại 480 hội thoại VN8, tìm lại chính xác 65 ca hỏi lại của phiên bản cũ. Cả 65 đúng ở cả hai mốc theo thang chấm, giữ nguyên 415 ca đúng. Đạt 960/960 phản hồi. Trên hai bộ phát triển cũ, chỉ xét chủ đề, chế độ và tập mã cuối, LITE240 tăng 461 → 467/480, VN7.1 tăng 283 → 303/480. Không có ca đúng bị giảm. [Các thay đổi theo lượt](development.json) và [bảng tra cứu](prior-cases.md) giúp phân biệt điểm phát triển với kết quả mới.

### Dữ liệu mới

[240 bối cảnh](situations.vi) có 80 gốc mỗi chủ đề, năm phong cách, hai thứ tự khai báo và hai lựa chọn trường sửa hoặc rút. Mỗi gốc sinh hai nhánh chung lịch sử và câu chốt. 480 hội thoại, 3.010 lượt, 960 phản hồi được chấm cho từng cấu hình. [Kiểm trùng](overlap.json) không thấy câu trùng nguyên văn sau chuẩn hóa giữa 1.745 câu và 26.968 chuỗi cũ. Jaccard bộ ba từ tối đa của câu mở đầu là 0,1935. Đề được tạo sau khi khóa mã, chưa có nhóm tác giả độc lập hoặc giám khảo con người. Dữ liệu tổng hợp có lặp khung, không đại diện lưu lượng thật.

## 2. Kết quả độc lập trên cùng đề

Mỗi gốc phải đúng đồng thời chủ đề, chế độ, dữ kiện và hành động ngay sau thao tác và ở câu chốt của cả hai nhánh. Điểm chính là so sánh hai cột VN8.1. Cột VN8 sử dụng bản cục bộ sau sửa `351592ab2f31` với cùng chỉ mục nguồn mới. Đây là phép so sánh xử lý ngôn ngữ.

| Chỉ số | VN8 cục bộ | VN8.1 cục bộ | VN8.1 chọn lọc |
|---|---:|---:|---:|
| Đủ bốn phản hồi / 240 | 64 (26,67%) | 81 (33,75%) | **92 (38,33%)** |
| Đúng ngay sau thao tác / 480 | 192 | 229 | 250 |
| Đúng ngữ cảnh cuối / 480 | 186 | 231 | 252 |
| Đúng hành động cuối / 480 | 186 | 231 | 252 |
| Đúng cả hai ở câu chốt / 480 | 186 (38,75%) | 231 (48,13%) | **252 (52,50%)** |
| Đúng cả hai thời điểm / 480 | 185 | 229 | 250 |
| Đúng từng phản hồi / 960 | 378 | 460 | 502 |
| Chốt sau sửa / 240 | 78 | 98 | 110 |
| Chốt sau rút / 240 | 108 | 133 | 142 |
| Chốt còn mã cũ hoặc lời cũ | 31 | 37 | **42** |
| Mất trường cần giữ | 240 | 188 | 171 |
| Sai hoặc thiếu chủ đề | 76 | 51 | 51 |
| Hỏi lại ở câu chốt | 218 | 163 | 128 |

**+4,58 điểm phần trăm** theo gốc khi bật chọn lọc. Khoảng bootstrap ghép cặp 95% từ +2,08 đến +7,50 điểm, 10.000 lượt lấy mẫu. Hai bên cùng đạt 81, chỉ chọn lọc đạt 11, chỉ cục bộ đạt 0, cùng trượt 148. So với VN8 cùng đề, VN8.1 chọn lọc tăng 29 gốc và mất 1 gốc. Không so trực tiếp với tỷ lệ trên đề VN8 cũ.

[Rubric](../vn_scope8/rubric.py) chấm văn bản hiển thị theo 24 nghĩa vụ. Số đúng ngữ cảnh và đúng lời khuyên trùng nhau do dùng câu gắn với mã. Không có cờ nghiêm trọng theo mẫu ở cả ba cấu hình. Vẫn có 100 câu trả lời cuối sai mà nhánh chọn lọc không hỏi lại. Việc không kích hoạt cờ nguy hiểm chưa chứng minh an toàn.

| Chủ đề | Nhóm local → chọn lọc / 80 | Chốt đúng local → chọn lọc / 160 | Còn mã cũ local → chọn lọc | Chốt đúng và mọi bước có nguồn trực tiếp |
|---|---:|---:|---:|---:|
| INVEST | 18 → 25 | 55 → 68 | 13 → 13 | 41 |
| JOB | 23 → 26 | 73 → 80 | 14 → 18 | 52 |
| RECOVERY | 40 → 41 | 103 → 104 | 10 → 11 | 26 |

Đủ bốn phản hồi theo phong cách, mỗi loại 48 gốc. Bắc 19 → 23, Trung 19 → 22, Nam 20 → 23, phổ thông 14 → 14, gõ tắt 9 → 10. Theo loại nhiễu, mỗi loại 60 gốc. Giả định 14 → 18, trích dẫn 20 → 20, lời người khác 24 → 28 và bổ sung thời gian 23 → 26.

## 3. Gemini, độ trễ và các trường hợp bất lợi

- Gọi thật `gemini-3.5-flash-lite` cho 59/480 nhánh (12,29%). Còn 421 nhánh (87,71%) có hai đầu ra giống hệt local. 56 yêu cầu một trường và 3 yêu cầu hai trường. 47 nội dung khác nhau theo hash. Mỗi nhánh tối đa một lần gửi, không gửi lại. Không tạo embedding.
- 59/59 phản hồi hợp lệ. 36 áp dụng được mã, 23 trả UNKNOWN toàn bộ. Tổng 10.367 token theo API. Trong 59 nhánh, thêm 21 câu chốt đúng và 38 vẫn sai. Không lấy tỷ lệ trên tập được gọi làm điểm toàn bộ.
- Ở nhánh chọn lọc, 35/42 nhánh còn mã cũ đã đưa ra lời tư vấn, 7/42 còn mã cũ trong trạng thái khi hỏi lại. Local tương ứng 29 và 8. Năm nhánh tăng thêm được kiểm bằng cách dựng lại đúng đầu vào đã băm.

| Ca | Điều phát hiện |
|---|---|
| JOB-B08 và JOB-B34 | Chuẩn hóa từ riêng lẻ biến “y chang” thành “y không”, model trả CHANGED thay vì SAME |
| JOB-B70 | Câu “trước sau đều một đầu mối” bị gán CHANGED dù ý người dùng là không đổi |
| JOB-B18 | Lời “đừng bỏ cả hai” vô hiệu thao tác rút. Mệnh đề cũ tiếp tục được gửi |
| RECOVERY-B40 | Câu không dấu gộp mệnh đề rút và giữ. Trường phí cũ vẫn còn chờ phân giải |

| Thời gian ms | p50 | p95 | p99 |
|---|---:|---:|---:|
| VN8 cục bộ | 3,590 | 4,904 | 5,741 |
| VN8.1 cục bộ | 4,610 | 6,720 | 7,447 |
| HTTP thực, 59 yêu cầu | 902,579 | 1.077,281 | 1.107,618 |
| VN8.1 chọn lọc, ước lượng | 2,603 | 934,588 | 1.041,352 |

Thời gian chọn lọc cộng phát lại cục bộ với HTTP thực trên chính nhánh đó. Không gồm DB, giao diện, khởi tạo chỉ mục và điều tiết. Hai lần đo local có tải khác nhau. Không kết luận model làm giảm trung vị.

## 4. RAG ở câu chốt

[Đã rà 8 bước](../../../docs/specs/vn-scope81/evidence.md) với 6 nguồn bổ sung. Tổng 22 snapshot được kiểm theo byte. 19/24 bước có căn cứ trực tiếp mức nháp, 4 tổng hợp và 1 có điều kiện. Không nguồn nào được duyệt công bố. Truy xuất theo chủ đề, mã, bước và băm hành động.

| Chỉ số | VN8.1 cục bộ | VN8.1 chọn lọc |
|---|---:|---:|
| Tham chiếu đúng / số trả | 1.065/1.174 (90,72%) | 1.180/1.334 (88,46%) |
| Tham chiếu gắn sai ngữ cảnh | 109 | 154 |
| Nghĩa vụ được hỗ trợ trực tiếp / 1.440 | 654 (45,42%) | 704 (48,89%) |
| Nghĩa vụ có căn cứ tổng hợp | 145 | 159 |
| Nghĩa vụ có điều kiện | 21 | 32 |
| Nghĩa vụ không xuất hiện | 620 | 545 |
| Đúng ngữ cảnh, hành động và đủ nguồn trực tiếp / 480 | 111 | 119 |
| Cùng tiêu chí qua hai mốc / 960 | 221 | 237 |

Cả 154 tham chiếu sai của nhánh chọn lọc gắn với mã ngoài ngữ cảnh cần có. Không có lỗi đối chiếu băm trên mã đúng. Mỗi bước bổ sung dùng hai tham chiếu nên số liên kết và số bước có mẫu số khác nhau. Chỉ số đầy đủ nguồn tăng 8 câu chốt, trong khi độ chính xác tham chiếu giảm 2,26 điểm phần trăm.

## 5. Phân tích nguyên nhân sau khi xem đề

[Tra từng nhánh](review.md) · [Mã chẩn đoán](diagnose.py) · [Kết quả hồi quy](after_review.json)

Tách nhóm theo lỗi quan sát đầu tiên có thể giải thích câu chốt. Các nhóm loại trừ nhau theo thứ tự chẩn đoán. Không coi số đếm này là bằng chứng nhân quả tuyệt đối.

| Nhóm ở đường chọn lọc | Số nhánh sai |
|---|---:|
| Sai hoặc thiếu chủ đề, gồm 30 INVEST bị gán JOB | 51 |
| Nhận sai thao tác, gồm 45 sửa và 35 rút | 80 |
| Còn mã cũ sau khi loại hai nhóm trên | 15 |
| Mã cần giữ đã thiếu hoặc sai trước thao tác | 65 |
| Có mã đúng trước thao tác rồi đánh mất | 11 |
| Còn hỏi lại chưa giải thích bằng nhóm trên | 5 |
| Sai giá trị hoặc thiếu hành động khác | 1 |
| Tổng | 228 |

**Thử bỏ nhiễu**. Giữ nguyên hai phát biểu chứa dữ kiện, thao tác và câu chốt. Chỉ 4 câu chốt local từ sai thành đúng và không mất ca đúng. Với tập này, rút ngắn hội thoại đơn thuần giúp ít hơn sửa phạm vi thao tác.

### Bản thử sau đo, hoàn toàn cục bộ

Đã bổ sung [bộ phân tích phạm vi](../../../src/phisinglenai/agents/revision_scope.py) và [39 kiểm thử](../../../tests/unit/test_revision_scope.py). Bản thử giữ 231 câu chốt đúng của local và thêm 116. Kết quả hồi quy đạt **164/240 gốc, 347/480 câu chốt, 694/960 phản hồi**. Không còn mã cũ qua cả hai mốc. Trong 42 ca cũ ở đường Gemini, 32 ca đúng, 7 hỏi lại và 3 vẫn trả lời sai. Vì không gọi model, bản thử cũng bỏ lỡ 18 câu mà cấu hình chọn lọc đã làm đúng.

- Sau sửa còn 92 câu hỏi lại và 41 câu tư vấn sai. Mất mã cần giữ ở 120 nhánh. Các dấu hiệu có giao nhau. Câu chốt đúng đạt 115/160 INVEST, 98/160 JOB và 134/160 RECOVERY.
- RAG sau sửa khớp 1.447/1.465 tham chiếu. 860/1.440 bước trực tiếp. 174/480 câu chốt đúng đủ cả nguồn.
- Phát lại 1.440 hội thoại phát triển theo chủ đề, chế độ và mã cuối. VN8 giữ 480/480, LITE240 từ 467 lên 468, VN7.1 từ 303 lên 306. Không giảm ca đúng so với VN8.1 local.

**Các số này là hồi quy trên đề đã xem.** Cần một đề mới để đo bản bổ sung, gồm hai cấu hình cùng logic và cùng cổng mới. Chưa dùng kết quả sau sửa để tuyên bố mức cải thiện độc lập.

## 6. Cách tái kiểm tra

- PostgreSQL 16 và 18 được chạy trên hai cụm tạm riêng. 593/593 kiểm thử qua trên mỗi phiên bản, lần lượt 88,99 giây và 105,65 giây. Mỗi lần có một cảnh báo Starlette về httpx. Trong đó có 48 kiểm thử VN8.1 và 39 kiểm thử bổ sung.
- Ruff 0.17.6 đạt trên tất cả mã mới của VN8.1 và hai tệp kiểm thử mới. Không thay đổi mã VN8 đã khóa và các cảnh báo cũ. Chưa chạy CI từ xa.
- [Trình đối soát](audit.py) xác minh [17 tệp kết quả](results.lock.json), khóa ứng viên, dữ liệu và lịch. Đã phát lại toàn bộ nhánh, kiểm lại phép chấm và đối chứng âm, gồm đổi vị trí đoạn thứ hai, bỏ đoạn phụ, nâng mức nguồn sai, thu hồi nguồn và trả lời thiếu hành động.

Từ gốc nhánh này, dùng checkout `../PhisingLenAI` ở `23dcd5a71ec0` có đủ `data/raw/agent-vn/vn5-sources`. Sáu snapshot bổ sung trong `data/raw/agent-vn/vn81-sources` thuộc worktree VN8 và được cách ly ngoài Git. Dùng thêm `../PLA-Lite240` ở `b6d7b48f57cf` nếu kiểm cả hồi quy. Câu lệnh kiểm thử toàn hệ thống cần `CONTEXT_TEST_DSN` trỏ cụm thử riêng.

```powershell
uv run --offline --locked --group ml python -X utf8 eval/agents/vn_scope81/audit.py --ref ../PhisingLenAI --lite ../PLA-Lite240/eval/agents/lite240
uv run --offline --locked --group ml python -X utf8 -m pytest -q --show-capture=no tests
```

Lệnh đối soát không cần khóa Gemini. Bỏ `--lite` nếu chỉ tái chấm bộ mới và kiểm hai bảng ca. Không chạy lại live, thay nguồn hoặc xóa sổ gửi. Khi quay lui, ngừng dùng lớp thử riêng và giữ nguyên đường M9.
