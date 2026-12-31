# VN-SCOPE-8.2 · Phiên đo đã đóng

[Đặc tả](../../../docs/specs/vn-scope82/spec.md) · [Kết quả](../../../docs/specs/vn-scope82/evidence.md) · [Giao thức](protocol.md) · [Câu chốt chưa đạt](review.md)

## Kiểm lại không gọi mạng

Dùng Python trong môi trường đã cài theo `uv.lock` với nhóm `ml`. Chạy từ gốc nhánh `feature/agent-vn-scope8`. Trong ví dụ, bản đặc tả Agent và các snapshot nền ở thư mục cùng cấp `PhisingLenAI`, bộ kiểm cũ ở `PLA-Lite240`.

```powershell
$trial = 'eval/agents/vn_scope82'
$ref = '../PhisingLenAI'
$lite = '../PLA-Lite240/eval/agents/lite240'
uv run --locked --group ml python -X utf8 "$trial/check.py" --ref $ref
uv run --locked --group ml python -X utf8 "$trial/regression.py" --ref $ref --lite $lite
uv run --locked --group ml python -X utf8 "$trial/audit.py" $ref
uv run --locked --group ml python -X utf8 "$trial/compatibility.py"
uv run --locked --group ml python -m pytest -q tests/unit/test_vn_scope82.py
```

- [check.py](check.py) kiểm tra hash mã, dữ liệu và định tuyến. Tái tạo kết quả với phản hồi đã ghi, kiểm 22 snapshot, mọi mức nguồn và chạy phép thử cố tình làm sai. Nếu thiếu snapshot hoặc sai hash, kết quả phải bị từ chối.
- [regression.py](regression.py) và [audit.py](audit.py) tạo lại các bảng phát triển và sổ chẩn đoán. Chúng không được dùng thay thế bộ chấm. [Lịch sử phát triển](development.json) có câu trả lời cũ và kết quả mới. [Từng chuyển đổi](fixed.json) có câu người dùng và thời điểm đầu tiên hai máy trạng thái khác nhau.
- [Đầu vào](input.json) chỉ có mã ẩn và câu, [nhãn](labels.json) ở tệp khác. [Kiểm trùng](overlap.json) dựa trên câu đã chuẩn hóa. [Từng kết quả](diagnostics.json) theo nhánh và thời điểm. [Kết quả ghép cặp](pairs.json) theo nhóm.
- [Đường cũ](prior.json), [cục bộ](local.json) và [Gemini](selective.json) tham chiếu nội dung phản hồi qua hash. [Lịch gọi](route.json) khớp [biên nhận](calls.jsonl). Không thực hiện lại lệnh `live` trên phiên đã đóng. Một phép đo mới cần thư mục mới và các khóa mới.
- Kho [VN8.1](../vn_scope81/README.md) và [mã nguồn nền](../../../src/phisinglenai/agents/vn_scope81/evidence.py) giữ mức chứng cứ gốc. Không đưa câu trên đề vào kho truy xuất. Danh sách câu mới trong thư mục này chỉ phục vụ đánh giá.
