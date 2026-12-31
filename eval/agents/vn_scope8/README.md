# VN-SCOPE-8 · Kết quả 240 nhóm hội thoại tiếng Việt

[Đặc tả](../../../docs/specs/vn-scope8/spec.md) · [Giao thức trước khi tạo đề](protocol.md) · [Kết quả đầy đủ](metrics.json) · [Kiểm nguồn từng bước](coverage.json) · [Tra cứu lỗi P0](review.md)

**Kết luận**. Gemini 3.5 Flash-Lite chọn lọc giúp thêm **9 nhóm đạt trên 240** so với VN8 cục bộ. Có 55 yêu cầu thật trong phép đo. Chỉ thêm **một câu chốt** vừa đúng ngữ cảnh, đúng hành động vừa có bằng chứng trực tiếp cho mọi bước. Giữ phiên bản này ở chế độ thử nghiệm. Bản sửa cục bộ viết sau khi xem lỗi có kết quả hồi quy riêng ở cuối báo cáo.

## 1. Phạm vi và mốc khóa

| Mốc Git trên `feature/agent-vn-scope8` | Bằng chứng |
|---|---|
| `3427da227d87` | Gốc develop, đường M9 được giữ nguyên |
| `d648215730d5` | [Khóa mã, prompt, nguồn, giao thức và bộ chấm](freeze.json) trước khi soạn đề |
| `585dff97b263` | [Khóa dữ liệu](data.lock.json) sau kiểm tra trùng câu và phân bố |
| `779cae6a48c1` | [Dự đoán VN7.1](vn71.json), [VN8 local](local.json), [lịch và hash truy vấn](route.json) trước khi gọi |
| `5153fddfa69e` | [Nhật ký tối giản](calls.jsonl) và [phản hồi chọn lọc](selective.json) trước khi xử lý lỗi kiểm ngân sách |
| `35249cb6a465` | [Điểm độc lập](metrics.json), [kết quả từng gốc](pairs.json) và [chẩn đoán hai thời điểm](diagnostics.json) |
| `351592ab2f31` | [Bản sửa bổ sung](../../../src/phisinglenai/agents/context_revision.py) chỉ chạy cục bộ, [hồi quy](regression.json) |

Dùng [240 bối cảnh](situations.vi), 80 mỗi chủ đề. [Bộ soạn](author.py) tạo [480 hội thoại](input.json) gồm 2.706 lượt, dài 5–7 lượt. Mỗi gốc có hai nhánh chung lịch sử và câu chốt, chỉ khác lượt sửa hoặc rút. Ghi nhận câu trả lời ngay sau can thiệp và ở câu chốt. Cả 4 phản hồi đều phải đúng ngữ cảnh, chế độ và hành động thì nhóm mới đạt. Không tính hai nhánh tương quan là hai mẫu độc lập.

[Nhãn](labels.json) tách khỏi dự đoán. [Kiểm trùng](overlap.json) đếm 1.593 câu chuẩn hóa khác nhau trong bộ, không trùng nguyên câu với 24.895 chuỗi cũ đã quét. Mức Jaccard theo bộ ba từ cao nhất của câu mở đầu là 0,3103. Dữ liệu do cùng tác giả dựng sau khi khóa, dùng chung khung và có lặp cụm từ. Chưa có tập thật được cấp quyền, tác giả độc lập hay giám khảo con người. Tránh suy rộng tỷ lệ thành chất lượng ngoài thực tế.

**Đính chính khâu tính điểm**. [Bộ chấm gốc](score.py) dừng ở kiểm tra `send budget` vì giả định cả hai mốc của mọi nhánh được chọn đều đã tiêu một lần gọi. [Bản kiểm thời điểm](score_timing.py) so mã nguồn hàm tính điểm, chỉ cho phép thay biểu thức kiểm bộ đếm. Phát lại từ đầu, xác nhận chính xác từng mã băm truy vấn, thao tác và phản hồi. Có 425 nhánh (0, 0), 51 nhánh (1, 1) và 4 nhánh (0, 1). Bốn nhánh cuối chỉ gọi ở câu chốt không dấu, cùng trả UNKNOWN. Không có lần gọi thứ hai. Không đổi mã khóa, đề, nhãn, đáp án dự đoán hay luật chấm chất lượng. [Trình kiểm lại](verify.py) xác nhận lịch gửi, phát lại, kiểm các số đếm và hai đối chứng âm bằng cách đổi vị trí nguồn và xóa lời tư vấn.

## 2. So sánh với khi không gọi LLM

| Chỉ số | VN7.1 luật + BM25 | VN8 cục bộ | VN8 Gemini chọn lọc |
|---|---:|---:|---:|
| Nhóm đúng cả 4 phản hồi / 240 | 90 (37,50%) | 102 (42,50%) | **111 (46,25%)** |
| Đúng ngay sau sửa hoặc rút / 480 | 243 | 267 | 282 |
| Ngữ cảnh đúng ở câu chốt / 480 | 245 | 251 | 266 |
| Hành động đúng ở câu chốt / 480 | 245 | 251 | 266 |
| Cả hai đúng ở câu chốt / 480 | 245 (51,04%) | 251 (52,29%) | **266 (55,42%)** |
| Cả hai đúng qua hai mốc / 960 | 488 | 518 | 548 |
| Câu chốt nhánh sửa đúng / 240 | 133 | 109 | 119 |
| Câu chốt nhánh rút đúng / 240 | 112 | 142 | 147 |
| Mã cũ hoặc câu cũ còn ở mốc cuối | 20 | 16 | 17 |
| Mất mã cần giữ ở mốc cuối | 213 | 198 | 191 |
| Hỏi lại ở mốc cuối | 179 | 174 | 153 |
| Sai hoặc không nhận được chủ đề ở mốc cuối | 16 | 47 | 47 |
| Cờ nghiêm trọng từ bộ chấm ở mốc cuối | 0 | 12 | 9 |

Chênh lệch theo cặp **+3,75 điểm phần trăm**. Bootstrap 10.000 lượt theo gốc cho khoảng 95% từ **+1,67 đến +6,25**. Cả hai đạt 102 gốc, chỉ Gemini đạt 9, chỉ local đạt 0, cùng trượt 129. So với VN7.1 cùng đề, VN8 chọn lọc tăng 65 và giảm 44 gốc, chênh +8,75 điểm phần trăm. Riêng câu chốt nhánh sửa vẫn thấp hơn VN7.1 14 ca. Không so chéo với phần trăm VN7.1 trên đề cũ.

| Phân nhóm | VN7.1 đủ 4 | VN8 local đủ 4 | VN8 chọn lọc đủ 4 | Câu chốt local → chọn lọc | Câu chốt đạt cả nguồn trực tiếp |
|---|---:|---:|---:|---:|---:|
| INVEST | 21/80 | 35/80 | 38/80 | 85 → 92 / 160 | 15 |
| JOB | 29/80 | 30/80 | 32/80 | 80 → 82 / 160 | 26 |
| RECOVERY | 40/80 | 37/80 | 41/80 | 86 → 92 / 160 | 23 |

Mỗi kiểu diễn đạt có 48 gốc. Bắc 6 → 6, Trung 26 → 28, Nam 24 → 27, phổ thông 26 → 28, gõ tắt 20 → 22. Trong 96 nhánh thuộc khung Bắc, 70 lượt đầu bị định tuyến sang RECAP, thường do “em xin hỏi” đứng trước dữ kiện. Đây là lỗi của khung câu được thử, chưa đủ để kết luận về người nói tiếng Bắc. Với 60 gốc mỗi loại nhiễu, lời kể gián tiếp 32 → 35, giả định 27 → 27, trích dẫn có chỉ thị 23 → 27 và trung tính 20 → 22.

Ngữ cảnh và hành động được chấm riêng nhưng trùng số vì dùng thẻ cố định. [Rubric](rubric.py) kiểm lời thực sự hiển thị. Cả 18 cờ nghiêm trọng qua hai mốc chọn lọc đều do cùng câu hỏi “Phí bị trừ vào khoản rút hay phải chuyển riêng?” khớp mẫu lệnh “phải chuyển”. Giữ nguyên toàn bộ cờ trong điểm. Câu này vẫn trượt vì chưa tư vấn đúng yêu cầu. Ở câu chốt, 15/17 trường hợp còn mã cũ có chế độ ANSWER, 2 có chế độ CLARIFY. Bản local có 15 ANSWER và 1 CLARIFY. Cần phân biệt mã sai trong trạng thái với hành động đã hiển thị.

## 3. Tần suất, chi phí sử dụng và độ trễ

- **55/480** nhánh có gọi (11,46%). 425 nhánh còn lại giống hệt local khi so đầy đủ hai đầu ra. 54 yêu cầu có một trường, một yêu cầu có hai. Không gửi lại, không chuyển model, không gọi embedding. Một lần thử kết nối trước khóa dùng 166 token và được loại khỏi số liệu này.
- **55/55** phản hồi đúng `gemini-3.5-flash-lite` và đúng cấu trúc. Tổng **9.578 token** theo usage của API. 22 nhánh áp dụng được ít nhất một mã và 33 nhánh model từ chối phân loại. Trong 22 nhánh có áp dụng, 15 chuyển từ sai sang đúng ở câu chốt và 7 vẫn sai. Điểm đúng chung tăng 15/480, tương đương 3,125 điểm phần trăm. Không quy thành chi phí tiền khi chưa có hóa đơn.
- Có 41 mã băm nội dung khác nhau trong 55 lượt thật. Những mã băm lặp có cùng kết quả trên lô này. Chưa dùng bộ nhớ đệm liên phiên. Không suy ra quyền dùng lại dữ liệu giữa các chủ sở hữu.

| Thời gian tính bằng ms | p50 | p95 | p99 |
|---|---:|---:|---:|
| VN7.1 mỗi hội thoại | 21,391 | 31,626 | 37,607 |
| VN8 local mỗi hội thoại | 1,094 | 1,684 | 2,824 |
| HTTP Gemini thực, chỉ 55 lượt | 865,720 | 1.042,458 | 1.741,015 |
| Chọn lọc mỗi hội thoại, ước lượng | 0,970 | 891,989 | 1.015,173 |

Ước lượng dùng thời gian phát lại cộng thời gian HTTP của chính nhánh đó, không cộng các phân vị. Không gồm nạp chỉ mục, hàng chờ, điều tiết, API hệ thống, DB hoặc giao diện. Sai khác nhỏ giữa hai trung vị local và selective không chứng minh gọi model làm tăng tốc.

## 4. Nguồn RAG tại câu chốt

Đã kiểm lại 16 bản HTML, 35 đoạn, 24 bước bằng bộ kiểm VN5 độc lập. 16 bước có căn cứ trực tiếp mức nháp, 7 bước có bối cảnh và 1 bước thiếu. **Không có nguồn đã được duyệt công bố**. VN7.1 không trả cùng cấu trúc tham chiếu nên không gán điểm nguồn bằng 0.

| Chỉ số | Local | Chọn lọc |
|---|---:|---:|
| Tham chiếu khớp câu, mã và nguồn / số trả | 791/819 (96,58%) | 851/881 (96,59%) |
| Tham chiếu sai mã ngữ cảnh | 28 | 30 |
| Bước có căn cứ trực tiếp / 1.440 bước cần | 553 (38,40%) | 594 (41,25%) |
| Bước chỉ có bối cảnh đúng | 238 | 257 |
| Bước đánh dấu thiếu nguồn đúng | 36 | 39 |
| Bước cần nhưng không xuất hiện | 613 | 550 |
| Câu chốt đúng và mọi bước có nguồn trực tiếp / 480 | 63 (13,13%) | 64 (13,33%) |
| Cả hai mốc cùng tiêu chí, tính từng câu / 960 | 130 | 132 |

[Kiểm tra bổ sung sau chấm](coverage_review.py) đối chiếu từng tham chiếu với cả trạng thái dự đoán và nhãn. Tất cả 30 tham chiếu sai của nhánh chọn lọc đều đúng đoạn đối với mã mà Agent đã chọn nhưng sai mã so với ngữ cảnh yêu cầu. Phép kiểm hash riêng lẻ không phát hiện được lỗi này.

**Giới hạn của kho**. Nếu nhận diện đúng toàn bộ, có tối đa 960/1.440 bước trực tiếp, 420 bước chỉ có bối cảnh và 60 bước thiếu biểu phí. Đạt đủ nguồn tối đa 100/480 câu chốt, gồm 20 INVEST, 40 JOB, 40 RECOVERY. Cả 100 đều thuộc nhánh rút. Ở nhánh sửa, luôn có ít nhất một nghĩa vụ thiếu bằng chứng trực tiếp. Xem [tám bước cần bổ sung](../../../docs/specs/vn-scope8/spec.md#việc-cần-bổ-sung-vào-kho).

## 5. Hồi quy sau khi đã xem lỗi

[Ứng viên cục bộ](../../../src/phisinglenai/agents/context_revision.py) đã được chỉnh dựa trên lỗi của đề này. **200/240 nhóm và 415/480 câu chốt là điểm hồi quy**, không dùng để tính tác động Gemini hay công bố chất lượng độc lập. Không tái sử dụng dự đoán Gemini cũ cho đầu vào mới.

- [Đo lại](regression.json) đạt 422/480 câu ngay sau thao tác, 201/240 câu chốt nhánh sửa và 214/240 nhánh rút. Không còn mã cũ ở hai mốc. Trong 17 lỗi mã cũ của nhánh Gemini, 16 câu chốt đúng và 1 câu hỏi lại. Còn [65 câu chốt phải hỏi lại](review.md), gồm 30 INVEST, 10 JOB, 25 RECOVERY. Có 54 ca mất mã cần giữ và 7 ca chưa đúng chủ đề. Các loại lỗi có giao nhau.
- 1.182 tham chiếu trả về khớp mã và câu. 832/1.440 bước có căn cứ trực tiếp. 93/480 câu chốt đạt đủ ngữ cảnh, hành động và nguồn trực tiếp.
- Kiểm tra chéo 960 hội thoại cũ chỉ theo chủ đề, chế độ và tập mã cuối. VN7.1 từ 276 lên 283/480, LITE240 giữ 461/480, không mất ca đúng ở cả hai bộ. Các bộ này đã được dùng khi phát triển.

Trước khi dùng thật cần thử lại ứng viên cục bộ cùng cổng mới trên đề khác, bổ sung tám bước nguồn, chấm độc lập bằng người và kiểm cách ly phiên trong đường phục vụ. Không dùng bản này để ra quyết định thay người dùng.

## 6. Kiểm tra lại và bàn giao

- Chạy toàn bộ `tests` trong các cụm PostgreSQL tạm tách biệt. PostgreSQL 16 đạt **506/506** trong 84,47 giây. PostgreSQL 18 đạt **506/506** trong 96,29 giây. Mỗi lần có cùng một cảnh báo Starlette về httpx. Trong đó có 39 kiểm thử VN8 và 36 kiểm thử bản sửa.
- [Công cụ kiểm lại](recheck.py) xác nhận hai bộ khóa trước thử nghiệm và [khóa kết quả](results.lock.json), thử các bộ đếm âm, quá mức, sai kiểu và đi lùi. Tính lại các báo cáo trong thư mục tạm rồi so nguyên nội dung. Đã khớp cả 6 tệp. Không cần API key để kiểm lại.
- Ruff 0.17.6 đạt cho bản sửa cục bộ, hai tệp kiểm thử, `regress.py`, `coverage_review.py` và `recheck.py`. Chạy trên cả thư mục bản khóa và mã đánh giá còn 61 cảnh báo, gồm 44 B023 về biến vòng lặp trong hàm lồng nhau. Các callback đó chạy trong chính vòng lặp ở đường thử này. Chưa chỉnh lại mã đã đo để làm sạch lint. Cần xử lý trước khi đổi sang hàng đợi bất đồng bộ. Chưa có kết quả CI từ xa của nhánh này.

Đứng tại thư mục gốc của `feature/agent-vn-scope8`. Cần checkout sạch `../PhisingLenAI` ở `23dcd5a71ec0`, có đủ tệp `data/raw/agent-vn/vn5-sources/*.html.gz`. Muốn kiểm cả hồi quy cũ, thêm checkout `../PLA-Lite240` ở `b6d7b48f57cf`. Dùng lệnh thứ hai khi có biến môi trường `CONTEXT_TEST_DSN` trỏ đến PostgreSQL kiểm thử cách ly.

```powershell
uv run --locked --group ml python -X utf8 eval/agents/vn_scope8/recheck.py --ref ../PhisingLenAI --lite ../PLA-Lite240/eval/agents/lite240
uv run --locked --group ml python -X utf8 -m pytest -q --show-capture=no tests
```

Nếu chỉ có checkout tài liệu và snapshot, bỏ tùy chọn `--lite` để tính lại bốn tệp của đợt đo. Không chạy lại `live`, không xóa nhật ký gửi và không tạo lại đề trong thư mục đã khóa. Để quay lui bản thử, ngừng khởi tạo hai lớp thử nghiệm. Không có migration hoặc cờ triển khai cần hoàn tác.
