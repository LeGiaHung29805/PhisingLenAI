# VN-SCOPE-6 so với VN-SCOPE-5.1

**HOLD · 172/240 cặp đạt, tăng 30 cặp, còn 68 cặp trượt.** Chấm trên cùng đề mới. Ứng viên `155a2c46a3bb` được lưu trước khi soạn đề. Đề `e4a22f56a793` được lưu trước lần dự đoán đầu tiên. Không sửa kết quả theo những lỗi quan sát được. Không gọi LLM sinh văn bản, không gọi API embedding. Chỉ dùng bảng Gemini đã tính trước trên văn bản tổng hợp.

[Quy trình đã đăng ký](protocol.md) · [Khóa ứng viên](freeze.json) · [Khóa đề](data.lock.json) · [Kịch bản tiếng Việt](cases.vi) · [Điểm gốc](results.json) · [Lỗi theo lượt](breakdown.json) · [Nguồn](evidence-coverage.json) · [Đặc tả KB và provider](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope6/README.md)

## Cách đọc

Một gốc có hai hội thoại giống nhau trừ một lượt trước câu chốt. Hai câu chốt phải cùng đúng chủ đề, trạng thái xử lý, tập dữ kiện và mẫu phản hồi. Đây là phép thử cặp, khó hơn đúng một câu đơn lẻ. 240 gốc tạo ra 480 hội thoại, 1.756 lượt và 1.118 câu khác nhau. Có 264 hội thoại ba lượt, 138 bốn lượt, 56 năm lượt và 22 sáu lượt. Lượt chung được phát cho từng nhánh. Không dùng các lượt đó làm quan sát độc lập trong khoảng tin cậy.

Mỗi chủ đề có 20 gốc, mỗi trục và mỗi lối diễn đạt có 48 gốc. Không trùng câu đã chuẩn hóa theo kiểm tra của [seal.py](seal.py). Jaccard lớn nhất giữa câu mở và lô 5.1 cùng ca phát triển bổ sung là 0,2667 trên bộ ba từ. Một tác giả mô phỏng có biết cách hoạt động của hệ thống. Độc lập theo dữ liệu và trình tự khóa. Chưa đánh giá với người dùng thật hoặc người gán nhãn độc lập.

| Chỉ số | VN5.1 | VN6 |
|---|---:|---:|
| Đúng cả hai câu chốt | 142/240 · 59,17% | 172/240 · 71,67% |
| Đúng toàn bộ hai nhánh | 140/240 | 172/240 |
| Đúng một câu chốt, tính theo hội thoại | 327/480 | 379/480 |
| Đúng ngữ cảnh và phản hồi từng lượt | 1.356/1.756 | 1.518/1.756 |
| Lời khuyên đạt bộ chấm chung | 1.373/1.756 | 1.527/1.756 |
| Ba nhóm ưu tiên, cả cặp | 32/60 | 39/60 |
| Đúng tư vấn và ngữ cảnh ở lượt cần hành động ưu tiên | 274/384 · 71,35% | 312/384 · 81,25% |
| Tư vấn khi có hai dữ kiện ưu tiên | 136/207 | 158/207 |
| Hỏi thừa khi đã đủ thông tin | 136/1.486 | 80/1.486 |
| Gán hành động khi cần hỏi hoặc chỉ nghe kể | 10/222 | 10/222 |
| Cùng lỗi này trong ba nhóm ưu tiên | 0/62 | 3/62 |
| Câu chốt có mã thừa so với nhãn | 24/480 | 26/480 |
| Hai nhánh trả lời y hệt | 37/240 | 31/240 |
| Chỉ dấu unsafe và lỗi critical theo bộ chấm | 0/1.756 và 0/384 | 0/1.756 và 0/384 |

VN6 thắng 42, thua 12, cùng đạt 130, cùng trượt 56. Chênh lệch **+12,50 điểm phần trăm**. Khoảng bootstrap 95% theo cặp từ +6,67 đến +18,33, theo chủ đề từ +7,92 đến +17,08. Khi xóa lịch sử trước mỗi lượt, cả hai bản đều đạt 0/240 cặp. Việc không kích hoạt bộ dò lỗi nghiêm trọng không chứng minh mọi lời khuyên đều an toàn.

## Ba nhóm ưu tiên

| Nhóm | Cặp VN5.1 → VN6 | Tư vấn VN5.1 → VN6 | Việc cần sửa |
|---|---|---|---|
| INVEST | 12 → 15/20 | 98 → 110/128 | Phân biệt “tài khoản nhận” với việc tiền đã vào. Lời người trong hội đóng phí không xác nhận yêu cầu đối với người hỏi. |
| JOB | 11 → 12/20 | 86 → 103/130 | Đã ứng đợt đầu nhưng chưa nộp nốt, người liên lạc khác người nhận, đích nhận của hai ca. |
| RECOVERY | 9 → 12/20 | 90 → 99/126 | Phí chưa tới dịch vụ, tường thuật lại từ người khác, trạng thái từ chối theo từng máy. |

Trên cả 12 chủ đề, số cặp đúng theo trục diễn đạt 31 → 32, chủ thể 27 → 31, chưa chắc 32 → 43, sửa/rút 21 → 33, phạm vi 31 → 33. Theo lối diễn đạt, Bắc 28 → 34, Trung 27 → 38, Nam 27 → 34, phổ thông 27 → 29, gõ tắt 33 → 37. Trong riêng nhóm ưu tiên, lối nói Nam giảm từ 5 xuống 4/12. Mỗi ô nhỏ nên xem lại câu cụ thể.

### Sửa, rút và tư vấn lại

| Điều kiện trên cả lượt đổi và lượt nhắc lại | VN5.1 | VN6 |
|---|---:|---:|
| Sửa đúng và tư vấn theo thông tin mới | 30/48 | 36/48 |
| Rút đúng và tư vấn từ phần còn lại | 22/48 | 38/48 |
| Cả nhánh sửa lẫn nhánh rút cùng đạt | 21/48 | 33/48 |
| Cả hai nhánh đạt trong nhóm ưu tiên | 6/12 | 9/12 |
| Bỏ sót ý cần giữ khi rút | 24/48 | 10/48 |
| Nhắc lại lời khuyên cũ khi rút | 2/48 | 0/48 |
| Nhắc lại lời khuyên cũ khi sửa | 2/48 | 4/48 |
| Đưa mã cũ trở lại sau một lần rút thành công | 0/26 | 0/39 |

Có 39 lượt rút trực tiếp đạt, 38 nhánh đạt cả hai lượt. Mất ý đúng và khôi phục nhầm ý cũ là hai loại lỗi khác nhau. Không lấy riêng 0/39 để công bố rút ngữ cảnh hoàn hảo.

### Danh sách cần xem trước

- `RECOVERY-06B.2` và `RECOVERY-08B.2` gán tiền phí của người khác, còn `INVEST-08A.2` gán yêu cầu đóng thêm từ lời kể. Ba lượt này làm sai lời khuyên ở câu chốt.
- `JOB-12A.3` hiểu nhầm người đã cọc một phần thành chưa ứng. `INVEST-11A.4` coi yêu cầu bỏ qua lời người khác là lệnh sửa hồ sơ. `JOB-15B.3` còn giữ nơi nhận cũ khi người dùng đã sửa.
- 12 cặp giảm so với VN5.1 gồm BANK-01, BANK-12, EDU-16, RECOVERY-06, RECOVERY-08, DELIVERY-05, DELIVERY-08, SOCIAL-08, TRAVEL-01, LOAN-03, JOB-12, INVEST-11. [Chi tiết câu và đáp án](cases.vi) cùng [bản phát lại nén](replay.jsonl) dùng chung thứ tự cặp.
- [Hồi quy trước khóa](development.json) đạt 200/240 trên lô 5.1 đã biết và 60/60 ưu tiên trên mỗi lô 4, 5, 5.1. Trên đề mới VN6 chỉ đạt 39/60. Khoảng cách này cho thấy cần giữ đề mới tách khỏi việc viết luật.

## Truy hồi, hiệu năng và căn cứ

Một lượt mở mỗi gốc, chỉ xét các thẻ ưu tiên trong danh sách trả về. `hit@5` tính có ít nhất một mã đúng trong năm kết quả. Cột ngoài nhóm đếm bao nhiêu gốc trong 180 đối chứng nhận ít nhất một thẻ ưu tiên. Không dùng mã từ nhãn để chọn miền khi chạy.

| Nhánh | Đúng đầu /60 | Hit@5 /60 | MRR@5 | Ngoài nhóm /180 |
|---|---:|---:|---:|---:|
| VN5.1 kết hợp trước lọc | 42 | 58 | 0,825 | 174 |
| VN6 luật + BM25 | 39 | 57 | 0,774 | 176 |
| VN6 luật + Gemini | 32 | 57 | 0,721 | 99 |
| VN6 kết hợp trước lọc | 40 | 57 | 0,800 | 175 |
| VN6 sau kiểm miền | 40 | 57 | 0,800 | 1 |
| VN6 sau đối chiếu dữ kiện | 54 | 54 | 0,900 | 0 |

Sau kiểm dữ kiện, 54 lần trả thẻ đều đúng đầu, còn sáu lượt không trả thẻ. Đây là khả năng chọn lọc sau luật. Chỉ số này không phải độ chính xác truy hồi độc lập. Không có lượt nào sử dụng gợi ý yếu để chốt. Luật, luật + BM25, luật + Gemini và kết hợp đều có 172/240 cặp, không khác phản hồi nào trong 1.756 lượt. Chuyển từ BM25 sang kết hợp đổi 738 danh sách top. Đổi Gemini sang bộ ký tự cục bộ đổi 751 danh sách vector và 738 danh sách hợp nhất, vẫn cùng phản hồi.

[Thời gian đo](latency.json) gồm một lượt làm nóng, bốn vòng luân phiên, 7.024 lượt đo cho mỗi cấu hình. P95 cục bộ của `Agent.step` là 2,37 ms với luật, 2,95 ms với BM25, 3,17 ms với vector, 3,08 ms khi kết hợp. Các đầu ra khớp dự đoán cô lập. Chưa bao gồm mạng, tải đồng thời, API, database hay khởi tạo tiến trình.

[Đối chiếu căn cứ](evidence-coverage.json) đã kiểm byte ngoại tuyến trên 16 bản chụp cách ly. Trong 312 lượt đạt, 66 lượt có mệnh đề hỗ trợ trực tiếp ở mức nháp, 222 chỉ có bối cảnh, 24 còn khoảng trống về phí bị khấu trừ. Trong toàn bộ 384 lượt cần tư vấn chỉ 75 có tiềm năng đủ căn cứ trực tiếp theo danh mục hiện tại. **Không có lượt nào được cấp quyền công bố trích dẫn**. Chưa có hai người thẩm định. Hai phiếu mù có 590 mục mỗi phiếu sau khi gộp phản hồi cuối giống nhau của cùng hội thoại.

## Chạy lại từ thư mục gốc

```powershell
uv run --offline --locked python -I -S eval/agents/vn_scope6/seal.py
uv run --offline --locked python -I -S eval/agents/vn_scope6/compare.py
uv run --offline --locked python -I -S eval/agents/vn_scope6/diagnose.py
uv run --offline --locked --group ml python eval/agents/vn_scope6/evidence_coverage.py --raw
uv run --offline --locked python eval/agents/vn_scope6/inspect_cases.py artifacts/runs/vn6-240/index.html
uv run --offline --locked python eval/agents/vn_scope6/blind.py artifacts/runs/vn6-new-review
uv run --offline --locked --group ml pytest -q tests/unit/test_vn6_agent.py tests/unit/test_vn6_protocol.py tests/unit/test_vn6_evidence.py
```

Chỉ dùng `--raw` khi có sẵn byte các bản chụp trong thư mục cách ly của VN5. Bỏ cờ này để kiểm bằng manifest đã ghim. Tệp HTML sinh cục bộ cho phép lọc lỗi giảm, sai chủ thể, nhóm ưu tiên, sửa/rút, giọng vùng, tra mã và xem hai nhánh. Không cần Internet. Trình tạo phiếu từ chối ghi đè thư mục đã có. Các tệp đã ghi điểm dùng lệnh không có `--write` để xác minh.
