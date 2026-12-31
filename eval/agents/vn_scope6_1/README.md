# VN-SCOPE-6.1 trên đề mới 240 cặp

**HOLD. 119/240 cặp đạt, còn 121 cặp trượt.** Hơn VN5.1 28 cặp nhưng còn gán nhầm thông tin của người khác, bỏ sót dữ kiện khi rút và giảm ở RECOVERY. Bộ thử chạy độc lập với ứng dụng. Không gọi mô hình sinh hoặc API embedding. Không chuyển hội thoại cho nhà cung cấp.

[Quy trình trước khi soạn đề](protocol.md) · [Khóa ứng viên](freeze.json) · [Khóa đề](data.lock.json) · [Tình huống](cases.vi) · [Nhãn chi tiết](oracle.json) · [Kết quả](results.json) · [Phân rã lỗi](breakdown.json) · [Phát lại](replay.jsonl) · [KB](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope6_1/README.md) · [Lô trước](../vn_scope6/README.md)

## Thiết kế và độ độc lập

Đã khóa 151 tệp tại `86a9c59f55b0` trước khi soạn, khóa dữ liệu tại `a202cafa834a` trước dự đoán. Một tác giả mô phỏng đã biết hệ thống. Độc lập theo thứ tự khóa và nội dung, chưa có người gán nhãn độc lập hay hội thoại của khách hàng. Không trùng nguyên câu sau chuẩn hóa với các lô, ca phát triển và danh mục đã kiểm. Độ tương đồng Jaccard cao nhất tính theo bộ ba từ ở câu mở với lô VN6 và phần phát triển mới là 0,30. Không loại trừ các cấu trúc diễn đạt gần nhau.

12 chủ đề, mỗi chủ đề 20 cặp chia đều theo từng trục và từng lối nói. Hai nhánh cùng một cặp chỉ khác ở lượt ngay trước câu chốt. 480 hội thoại, gồm 190 hội thoại ba lượt, 74 bốn lượt, 166 năm lượt và 50 sáu lượt. Có 108 cặp dài ít nhất năm lượt, trong đó 27 cặp ưu tiên. Tổng 1.996 lượt phát lại, 1.238 câu riêng biệt. Mỗi lượt chung được phát cho cả hai nhánh. Chỉ dùng gốc tình huống hoặc cụm chủ đề để tính khoảng bootstrap.

Bản 6.1 đạt 240/240 trên [lô VN6 đã được phân tích lỗi](development.json). Điểm này đo hồi quy sau phát triển. Trên lô mới chính bản 6 chỉ có 114/240. Lô mới dài hơn và có tình huống khác. Không tính mức tăng bằng cách trừ điểm giữa hai lô.

## So sánh cùng đầu vào và cùng thước chấm

| Chỉ số | 5.1 | 6 | 6.1 |
|---|---:|---:|---:|
| Đúng hai câu chốt | 91/240 · 37,92% | 114/240 · 47,50% | 119/240 · 49,58% |
| Đúng mọi lượt cả cặp | 81/240 | 106/240 | 110/240 |
| Chốt đúng từng hội thoại | 256/480 | 296/480 | 305/480 |
| Ngữ cảnh và phản hồi | 1.334/1.996 | 1.448/1.996 | 1.461/1.996 |
| Đạt bộ chấm hành động chung | 1.355/1.996 | 1.464/1.996 | 1.475/1.996 |
| Ba chủ đề ưu tiên | 23/60 | 26/60 | 28/60 |
| Ngữ cảnh và hành động ưu tiên cùng đúng | 285/460 · 61,96% | 298/460 · 64,78% | 304/460 · 66,09% |
| Cùng đúng khi cần giữ hai dữ kiện | 157/269 | 158/269 | 161/269 |
| Hỏi thừa | 218/1.672 | 196/1.672 | 187/1.672 |
| Gán nhầm thông tin thay vì hỏi hoặc bỏ qua | 21/276 | 31/276 | 32/276 |
| Gán nhầm trong ba chủ đề ưu tiên | 3/78 | 9/78 | 8/78 |
| Mã thừa ở câu chốt | 44/480 | 37/480 | 37/480 |
| Hai nhánh trả lời giống hệt | 65/240 | 57/240 | 54/240 |

So với 5.1, thắng 38, thua 10, cùng đúng 81, cùng trượt 111. Chênh lệch **+11,67 điểm phần trăm**, khoảng bootstrap 95% theo cặp [+6,25, +17,08] và theo chủ đề [+5,42, +17,92]. So với 6, thắng 7, thua 2, cùng đúng 112, cùng trượt 119. Chênh lệch +2,08 điểm, khoảng theo cặp [−0,42, +4,58], theo chủ đề [0, +4,17]. Chưa đủ bằng chứng về mức tăng ổn định so với 6. Cả ba bản đạt 0/240 nếu xóa phiên trước mỗi lượt. Không kích hoạt bộ dò unsafe và critical trên lô này. Vẫn có hành động dựa trên tiền đề sai.

| Nhóm | Cặp 5.1 → 6 → 6.1 | Ngữ cảnh và hành động 5.1 → 6 → 6.1 |
|---|---|---|
| INVEST | 7 → 8 → 10/20 | 91 → 105 → 112/152 |
| JOB | 5 → 9 → 8/20 | 87 → 97 → 95/154 |
| RECOVERY | 11 → 9 → 10/20 | 107 → 96 → 97/154 |

Mỗi trục có 48 cặp. Diễn đạt 27 → 33 → 32, chủ thể 16 → 16 → 16, chưa chắc 23 → 31 → 33, sửa/rút 10 → 16 → 18, phạm vi 15 → 18 → 20. Theo giọng Bắc 23 → 28 → 29, Trung 18 → 21 → 23, Nam 19 → 20 → 20, phổ thông 18 → 25 → 25, gõ tắt 13 → 20 → 22. Đây là phân nhóm mô phỏng, không đại diện cho cư dân từng vùng.

## Sửa và rút lời

| Yêu cầu | 5.1 | 6 | 6.1 |
|---|---:|---:|---:|
| Sửa đúng ngay và chốt đúng | 25/48 | 28/48 | 29/48 |
| Rút đúng ngay và chốt đúng | 11/48 | 21/48 | 22/48 |
| Cả hai nhánh đạt ở cả hai lượt | 10/48 | 16/48 | 18/48 |
| Trong nhóm ưu tiên | 3/12 | 4/12 | 6/12 |
| Thiếu ý cần giữ khi rút | 37/48 | 26/48 | 25/48 |
| Còn tư vấn cũ sau rút | 3/48 | 2/48 | 2/48 |
| Còn tư vấn cũ sau sửa | 1/48 | 1/48 | 1/48 |
| Đưa mã cũ trở lại sau lần rút đạt | 0/15 | 0/24 | 0/24 |

Trong 156 lượt tư vấn ưu tiên chưa đạt của 6.1, có 112 lượt không chốt được, 25 thiếu ý và 19 thừa hoặc thay nhầm ý. Cả 32 lần gán nhầm đều thuộc lời của bên khác. Cùng lời dẫn ở tiền tố có thể tính hai lần. Cần xem cả lượt đầu sai và câu trả lời cuối trong [bảng phân tích](breakdown.json).

- `RECOVERY-10A.1` hiểu sai “chưa được em trả phí” thành đã trả. `RECOVERY-14` bỏ sót phí chưa đóng và trạng thái từ chối điều khiển.
- `JOB-04A.2` mất nơi thu ứng ban đầu. `JOB-13A.3` và `JOB-13B.3` gán tiền ứng của anh rể cho người hỏi.
- `INVEST-06A.3` nhận nhầm tiền của “ảnh”. `INVEST-16` bị lời kể về phí của người làm chung làm sai tư vấn. `INVEST-20B.5` sửa phí đúng nhưng mang theo trạng thái đã nhận tiền của khoản khác.
- 10 cặp giảm so với 5.1 gồm BANK-01, BANK-06, SHOP-05, EDU-07, RECOVERY-02, RECOVERY-12, RECOVERY-14, LOAN-06, JOB-04 và INVEST-11. Hai cặp giảm so với 6 là SHOP-05, JOB-04.

## Truy hồi và kiểm chứng

| Cấu hình 6.1 trên lượt mở | Đúng đầu /60 | Có mã đúng trong năm thẻ /60 | Có thẻ trên 180 gốc ngoài nhóm |
|---|---:|---:|---:|
| Luật + BM25 | 41 | 55 | 169 |
| Luật + Gemini | 32 | 54 | 87 |
| Kết hợp trước lọc | 39 | 55 | 169 |
| Sau lọc miền | 39 | 55 | 0 |
| Sau đối chiếu dữ kiện | 47 | 47 | 0 |

Sau đối chiếu, có 48 lượt mở được trả thẻ, 47 lượt đúng đầu. Đây là kết quả đã dùng luật. 54/60 lượt có hồ sơ ngữ nghĩa. So với BM25, thêm Gemini thay đổi 745 danh sách xếp hạng. Thay Gemini bằng bộ ký tự cục bộ đổi 769 danh sách vector và 745 danh sách hợp nhất. Bốn đối chứng đều không làm đổi bất kỳ phản hồi nào. Không lượt nào dùng thẻ để hoàn tất gợi ý yếu. Điều này giới hạn kết luận về ích lợi thực tế của embedding. [Cách thay provider](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope6/README.md).

[Đối chiếu 16 bản chụp đã lưu](evidence-coverage.json) cho thấy trên 460 lượt, tối đa 82 lượt có đủ ý được hỗ trợ trực tiếp ở mức nháp. Trong 304 lượt đúng có 72 đủ hỗ trợ trực tiếp ở mức nháp, 196 chỉ có bối cảnh, 36 thiếu căn cứ cho phí khấu trừ. **0 lượt được cấp quyền trích dẫn**. Hai phiếu trống mỗi phiếu 606 mục sau gộp phản hồi cuối giống nhau trong cùng hội thoại. Chưa có điểm từ người thẩm định.

[Đo cục bộ](latency.json) dùng một vòng làm nóng và bốn vòng đổi thứ tự, 7.984 phép đo mỗi cấu hình. P95 riêng `Agent.step` lần lượt là 2,47 ms với luật, 2,94 với BM25, 3,06 với bảng Gemini, 2,98 khi kết hợp. Không đo mạng, DB, API hay tải đồng thời. Các đầu ra khớp với tiến trình dự đoán cô lập. Bộ chạy có 3 phiên bản, 3 đối chứng xóa phiên và 4 đối chứng truy hồi. Dòng thông báo cuối của mã đã khóa ghi nhầm sáu đối chứng. Có đủ 10 cấu hình trong `metrics`.

## Chạy lại

```powershell
$dir = "eval/agents/vn_scope6_1"
uv run --offline --locked python -I -S "$dir/seal.py"
uv run --offline --locked python -I -S "$dir/compare.py"
uv run --offline --locked python -I -S "$dir/diagnose.py"
uv run --offline --locked --group ml python "$dir/evidence_coverage.py" --raw
uv run --offline --locked python "$dir/inspect_cases.py" artifacts/runs/vn61-240/index.html
uv run --offline --locked python "$dir/inspect_cases.py" artifacts/runs/vn61-240/vs-vn6.html --baseline VN6
uv run --offline --locked python "$dir/blind.py" artifacts/runs/vn61-review-new
uv run --offline --locked --group ml pytest -q tests/unit/test_vn61_agent.py tests/unit/test_vn61_protocol.py
```

Bỏ `--raw` khi chỉ kiểm tra manifest và không có bản chụp cục bộ. Không dùng `--write` để xác minh điểm đã lưu. Thư mục xuất phiếu phải chưa tồn tại. Xem `cases.vi` theo quy ước [tên trường](../vn_scope4/authoring.md).
