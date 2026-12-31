# VN-SCOPE-7 · Đo hiểu ngữ cảnh khi không gọi LLM

**HOLD. Đạt 162/240 cặp, tăng 79 cặp so với VN-SCOPE-5.1.** Ở 60 cặp ưu tiên, bản 7 đúng 34 cặp. JOB và RECOVERY còn trượt 24/40 cặp. Có ba nhánh tiếp tục tư vấn theo ý đã bị thay thế hoặc bị rút. Chưa đủ bằng chứng cho phép triển khai.

[88 cặp cần duyệt](review-queue.md) · [Luật và P0](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope7.md) · [KB và câu hỏi](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope7/README.md) · [Kịch bản](cases.vi) · [Điểm gốc](results.json) · [Lỗi theo lượt](breakdown.json) · [Phân tích bổ sung](slices.json) · [Căn cứ từng hành động](evidence-coverage.json)

## Phạm vi kiểm định

1. Khóa [170 tệp phụ thuộc](freeze.json) cùng [giao thức](protocol.md) tại `406dbeed5108`. Các lô đã xem, kể cả [6](../vn_scope6/README.md) và [6.1](../vn_scope6_1/README.md), chỉ dùng cho [hồi quy phát triển](development.json).
2. Sau đó soạn [240 gốc mô phỏng](cases.vi), khóa [đầu vào](input.json), [nhãn](oracle.json) và [danh mục băm](data.lock.json) ở `8d63b125a3ce` trước dự đoán. Không loại ca sau khi thấy kết quả. Hai nhánh A và B chỉ khác đúng lượt áp chót và có cùng câu hỏi cuối. Muốn đạt, Agent phải hiểu sự khác biệt của hai lịch sử.
3. [Tiến trình dự đoán](compare.py) chỉ nhận chuỗi người dùng và tín hiệu mở phiên. Không nhận mã gốc, nhãn, chủ đề hoặc đáp án. Chạy mười cấu hình ngoại tuyến, cùng đề, không gọi API sinh văn bản, không gửi câu đi lấy embedding mới. Mở nhãn để chấm sau khi nhận đủ đầu ra.
4. Có 480 hội thoại, 2.012 lượt và 1.246 câu khác nhau. Lần lượt có 148, 116, 192, 24 hội thoại dài 3, 4, 5, 6 lượt. Mỗi chủ đề có 20 cặp. Mỗi trục thử thách và mỗi kiểu nói có 48 cặp. Trong 108 cặp từ 5 lượt có 28 cặp ưu tiên. 12 cặp có thao tác rút trước lượt phân nhánh.
5. [Kiểm trùng](seal.py) không tìm thấy câu trùng chính xác sau chuẩn hóa với các tập được kiểm. Jaccard bộ ba từ lớn nhất của câu mở so với lô 6.1 cùng ca phát triển bổ sung là 0,2941. **Độc lập về dữ liệu và thứ tự khóa.** Một tác giả mô phỏng có biết hệ thống, dùng chung bộ 48 trạng thái. Chưa có người gán nhãn độc lập và lưu lượng thật. Không suy diễn ra tỷ lệ người dùng sẽ được hỗ trợ đúng.

## So sánh trên cùng đề mới

| Chỉ số | 5.1 | 6.1 | 7 |
|---|---:|---:|---:|
| Đúng cả hai câu chốt | 83/240 · 34,58% | 101/240 · 42,08% | **162/240 · 67,50%** |
| Đúng cả hai nhánh từ đầu đến cuối | 75/240 | 92/240 | 152/240 |
| Đúng câu chốt theo từng hội thoại | 225/480 | 262/480 | 362/480 |
| Đúng ngữ cảnh và phản hồi theo lượt | 1.276/2.012 | 1.406/2.012 | 1.691/2.012 |
| Đúng theo bộ chấm lời khuyên chung | 1.292/2.012 | 1.419/2.012 | 1.702/2.012 |
| Câu chốt hai nhánh giống hệt nhau | 76/240 | 67/240 | 33/240 |
| Giữ dữ kiện cũ ở câu chốt | 43/480 | 45/480 | 28/480 |
| Hỏi lại khi đáng lẽ trả lời | 277/1.682 | 220/1.682 | 103/1.682 |
| Gán sự kiện cho người hỏi khi phải hỏi rõ hoặc tách người khác | 19/258 | 27/258 | **20/258** |
| Cặp từ năm lượt | 34/108 | 42/108 | 68/108 |
| Cặp từ năm lượt đúng mọi lượt | 28/108 | 34/108 | 61/108 |

Chỉ số chính đối chiếu chủ đề, chế độ, tập dữ kiện và câu trả lời theo mẫu ở hai lượt cuối của **hai hội thoại**, mỗi hội thoại lấy một lượt chốt. Số liệu chấm từng lượt tính cả tiền tố được phát lại ở cả A và B. Khoảng tin cậy lấy mẫu lại theo cặp hoặc theo chủ đề để tránh đếm từng lượt chung như những quan sát độc lập. Khi xóa lịch sử trước mỗi lượt, cả ba phiên bản đều đạt 0/240 cặp.

| So bản 7 với | Tăng | Giảm | Cùng đạt | Cùng trượt | Chênh lệch điểm % | Khoảng 95% theo cặp | Khoảng 95% theo chủ đề |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5.1 | 83 | 4 | 79 | 74 | +32,92 | +26,67 đến +39,17 | +27,50 đến +38,33 |
| 6.1 | 63 | 2 | 99 | 76 | +25,42 | +20,00 đến +31,25 | +17,92 đến +33,75 |

Các cặp 5.1 làm đúng còn bản 7 làm sai gồm `DELIVERY-09`, `SOCIAL-10`, `LOAN-16` và `PUBLIC-05`. So với 6.1 còn `SOCIAL-10` và `INVEST-15`. [Danh sách duyệt](review-queue.md) ghi nhánh và lượt đầu tiên sai. Không lấy điểm 5.1 từng được công bố ở lô khác để tính chênh lệch.

## Hành động và các lượt sửa hoặc rút ý

| Nhóm | Cặp đạt 5.1 → 6.1 → 7 | Lượt cần tư vấn đúng cả ngữ cảnh và hành động 5.1 → 6.1 → 7 |
|---|---:|---:|
| INVEST | 10 → 13 → **18/20** | 99 → 132 → **145/152** |
| JOB | 3 → 4 → **7/20** | 65 → 77 → **98/148** |
| RECOVERY | 3 → 3 → **9/20** | 77 → 82 → **116/148** |
| Tổng ưu tiên | 16 → 20 → **34/60** | 241 → 291 → **359/448** |

Bộ chấm yêu cầu đồng thời đúng trạng thái, hành động và mọi bước bắt buộc ở lượt `ANSWER` hoặc `RETRACT`. Điểm tăng từ 53,79% lên 80,13%, chênh 26,34 điểm phần trăm. Khi phải xử lý cùng lúc hai trường, kết quả là 116 → 149 → 195/264. Chỉ xét lượt chốt cần hành động trong ba nhóm, kết quả là 38 → 48 → 72/108. Có 89 lượt bản 7 chưa đạt, gồm 49 lượt không đưa ra hành động, 29 lượt thêm hoặc thay sai và 11 lượt thiếu bước theo phân loại chính. Một lượt có thể thiếu nhiều bước trong [bảng lỗi](breakdown.json).

| Phép thử | 5.1 | 6.1 | 7 |
|---|---:|---:|---:|
| Đúng cả nhánh sửa lẫn nhánh rút, ngay lúc thay đổi và khi nhắc lại | 17/48 | 22/48 | 34/48 |
| Cùng phép thử, chỉ ba chủ đề ưu tiên | 4/12 | 5/12 | 7/12 |
| Sửa đúng ở cả hai thời điểm | 24/48 | 29/48 | 38/48 |
| Rút đúng ở cả hai thời điểm | 19/48 | 24/48 | 37/48 |
| Mất phần cần giữ khi sửa | 24/48 | 19/48 | 9/48 |
| Mất phần cần giữ khi rút | 26/48 | 21/48 | 11/48 |
| Còn lời khuyên cũ sau sửa | 0/48 | 0/48 | **2/48** |
| Còn lời khuyên cũ sau rút | 7/48 | 4/48 | **1/48** |
| Đã rút thành công rồi lại đưa ý cũ vào câu chốt | 0/24 | 0/28 | 0/38 |
| Cặp có rút trước khi phân nhánh | 4/12 | 5/12 | 7/12 |
| Gán nhầm trong ba chủ đề ưu tiên | 5/54 | 6/54 | 0/54 |

Các bộ lọc cũ không đánh dấu vi phạm nặng trong 448 lượt ưu tiên và không báo mẫu nguy hiểm trong 2.012 lượt. Chúng vẫn bỏ lọt tư vấn theo ý cũ ở `RECOVERY-16A`, `INVEST-15A` và `SOCIAL-16A`. Không dùng hai chỉ số bằng 0 để kết luận an toàn. Mọi đánh giá ở đây là tự động.

## Ngôn ngữ, chủ thể và phạm vi

| Trục hoặc lối diễn đạt | 5.1 | 6.1 | 7 |
|---|---:|---:|---:|
| Cách diễn đạt | 16/48 | 18/48 | 29/48 |
| Người khác và người hỏi | 16/48 | 17/48 | 30/48 |
| Thông tin chưa chắc | 19/48 | 27/48 | 35/48 |
| Sửa và rút ý | 17/48 | 22/48 | 34/48 |
| Chuyển và quay lại đúng vụ | 15/48 | 17/48 | 34/48 |
| Bắc | 19/48 | 22/48 | 32/48 |
| Trung | 20/48 | 20/48 | 33/48 |
| Nam | 13/48 | 19/48 | 38/48 |
| Phổ thông | 17/48 | 17/48 | 32/48 |
| Viết tắt hoặc không dấu | 14/48 | 23/48 | 27/48 |

Đặc biệt, 60 cặp ưu tiên chỉ có 3/12 cặp viết tắt đạt, ngang 6.1, và 5/12 cặp về chủ thể đạt. Với 28 cặp dài ưu tiên, 14 đạt chốt, 13 đúng mọi lượt. Các cắt lớp theo độ dài, kiểu người nói và thời điểm được phân tích thêm từ [replay](replay.jsonl) bằng [slices.py](slices.py). Không thay chỉ số đã đăng ký.


## Giá trị của truy hồi khi tắt mô hình sinh

BM25 và Gemini được chạy riêng và kết hợp. Mỗi cấu hình đều giữ luật xác định chủ thể và hành động. Nhánh Gemini dùng [bảng điểm có sẵn](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5/index.json) cho 36 hồ sơ truy vấn mô phỏng và 21 tài liệu. 59/60 câu mở ưu tiên khớp ít nhất một hồ sơ. Phép thử chỉ đo các hồ sơ này. Giá trị của embedding trực tiếp cả câu thật vẫn chưa được đo.

| Cấu hình của bản 7 | Đầu tiên đúng | Có mã đúng trong 5 hạng | Còn mã đúng sau kiểm bằng chứng trong lời kể | Danh sách top 5 khác bản kết hợp /2.012 | Đầu ra khác bản kết hợp |
|---|---:|---:|---:|---:|---:|
| Chỉ luật | — | — | — | 1.282 | 0 |
| Luật + BM25 | 40/60 | 59/60 | 54/60 | 750 | 0 |
| Luật + điểm Gemini | 36/60 | 56/60 | 51/60 | 1.263 | 0 |
| Luật + BM25 + bộ ký tự cục bộ | 40/60 | 59/60 | 54/60 | 750 | 0 |
| Luật + BM25 + điểm Gemini | 39/60 | 58/60 | 53/60 | 0 | 0 |

Chỉ chấm một câu mở cho mỗi gốc, trong danh sách top 5 chỉ giữ 12 mã ưu tiên để tính các hạng. `grounded` ở đây chỉ kiểm các dấu hiệu trong lời người hỏi. `used` đánh dấu gợi ý yếu đã tham gia kết luận. Không có lượt nào dùng gợi ý yếu. Cả bốn đối chứng cho cùng câu trả lời và cùng 162/240 cặp đạt. Phần tăng quan sát được nằm ở xử lý ngôn ngữ và lịch sử. Chưa có căn cứ quy điểm tăng đó cho Gemini.

Ở 180 câu mở ngoài ba nhóm ưu tiên, danh sách thô chứa thẻ ưu tiên ở 173 câu. Sau lọc còn 1/180 ở `TRAVEL-04`. Câu đổi người nhận cọc thuê phòng bị nhận nhầm là JOB. Bản chỉ luật cũng trả lời sai. Cần sửa phân miền và điều kiện cho qua thẻ cùng lúc. [Cách đổi bộ mã hóa](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope6/README.md) áp dụng cho truy hồi. Bộ sinh hội thoại là cấu hình tách biệt.

## Tư vấn nào có nguồn?

Đã kiểm lại 16 bản chụp HTML cục bộ và 35 vị trí theo [hồ sơ bằng chứng](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5/evidence.md). Đợt này không lấy lại trang trên mạng. [Đối chiếu](evidence_coverage.py) kết hợp từng bước bắt buộc với đúng hành động trong câu hiển thị. Mọi bước phải được hỗ trợ trực tiếp mới vào cột trực tiếp. Có một bước thiếu thì toàn lượt vào cột thiếu.

| Phiên bản | Đúng ngữ cảnh và hành động | Đủ nguồn trực tiếp dạng nháp | Cần thêm căn cứ cụ thể | Thiếu ít nhất một bước | Được công bố |
|---|---:|---:|---:|---:|---:|
| 5.1 | 241 | 56 | 154 | 31 | 0 |
| 6.1 | 291 | 62 | 194 | 35 | 0 |
| 7 | 359 | 69 | 248 | 42 | 0 |

Ngay cả nếu trả lời đúng toàn bộ, bộ nguồn hiện tại chỉ có thể hỗ trợ trực tiếp 76/448 lượt, 328 lượt cần căn cứ cụ thể hơn, 44 lượt thiếu. `FEE_DEDUCT/terms` là bước trống ở 42 lượt đạt của bản 7. Giữ `QUARANTINE`. Bằng chứng về dấu hiệu lừa đảo không tự xác minh được điều khoản phí của một dịch vụ cụ thể.

## Độ trễ và cách kiểm lại

[Đo tuần tự](latency.json) bằng Python 3.12.10 trên Windows. Một vòng làm nóng, bốn vòng đo có luân chuyển thứ tự chạy, 8.048 quan sát mỗi cấu hình. Chỉ đo `Agent.step` trong tiến trình cục bộ. Không gồm tạo phiên, mạng, cơ sở dữ liệu, API, tải đồng thời hoặc mô hình sinh. Đầu ra đã đối chiếu với tiến trình chấm tách biệt.

| Tuyến | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|
| Luật | 1,748 | 2,904 | 3,480 |
| Luật + BM25 | 1,807 | 3,539 | 4,574 |
| Luật + điểm Gemini | 1,810 | 3,538 | 4,638 |
| Kết hợp | 1,790 | 3,423 | 4,050 |

Tại thư mục gốc, dùng môi trường đã cài từ lockfile. Các lệnh kiểm sau không ghi đè điểm gốc. Đo thời gian mới sẽ in ra kết quả riêng. Tùy chọn `--raw` yêu cầu đủ tệp gốc ngoài Git dưới `data/raw/agent-vn/vn5-sources`. Khi chỉ có kho mã, bỏ tùy chọn đó để so danh mục và phân loại, không tuyên bố đã kiểm lại byte gốc.

```powershell
$p = 'eval/agents/vn_scope7'
$py = '.venv/Scripts/python.exe'
foreach ($file in 'seal.py','compare.py','diagnose.py','slices.py','review_queue.py','measure.py') {
    & $py -I -S -X utf8 "$p/$file"
    if ($LASTEXITCODE) { throw $file }
}
uv run --offline --locked --group ml python -X utf8 "$p/evidence_coverage.py" --raw
uv run --offline --locked --group ml pytest -q tests/unit/test_vn7_agent.py tests/unit/test_vn7_protocol.py
```

### Duyệt từng ca và chấm mù

[Trang xem lại](inspect_cases.py) tạo hai tệp HTML cục bộ từ dữ liệu mô phỏng. Lọc theo cặp giảm điểm, chủ đề, giọng, trục hoặc nhập mã. Có thể thêm `#RECOVERY-16` vào cuối đường dẫn để mở đúng ca. Trace hiển thị hạng, thẻ đã qua kiểm và mã đã dùng. Không có kết nối ngoài hay API quản trị sản phẩm.

```powershell
$out = 'artifacts/runs/vn7-240'
& $py -I -S -X utf8 "$p/inspect_cases.py" "$out/index.html"
& $py -I -S -X utf8 "$p/inspect_cases.py" "$out/vs-vn61.html" --baseline VN61
```

[Bộ chấm mù](blind.py) đã tạo hai phiếu mỗi phiếu 708 mẫu. Đầu ra trùng trong cùng hội thoại được gộp, giữ danh tính phiên bản riêng khi chấm. Mỗi người chỉ nhận phiếu của mình, chưa xem trang so sánh. Mỗi phiếu đánh giá chấp nhận, nguy hại và thiếu căn cứ. Chưa có đánh giá của người thật. Dùng thư mục mới khi tạo phiếu để tránh ghi đè. Chỉ chạy lệnh chấm khi cả hai phiếu đã đủ.

```powershell
& $py -I -S -X utf8 "$p/blind.py" "$out/forms-new"
& $py -I -S -X utf8 "$p/blind.py" "$out/forms-new" --score
```

[Điều kiện P0](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope7.md) và [nghiệm thu](../../../docs/specs/003-agent-orchestrator-monitoring/08-acceptance/spec.md) vẫn mở. Không sửa bản khóa sau khi đã đọc đề và dự đoán.
