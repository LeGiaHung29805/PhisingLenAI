# RAG 001 · Chạy kiểm thử từ thư mục gốc

[Spec](spec.md) · [Cách chấm](04-evaluation/spec.md) · [Báo cáo](report.md) · [Tasks](tasks.md)

Dùng Python 3.12 hoặc 3.13 theo lockfile. Nhánh `feature/rag-public-replay` phải có [29 bản gốc](../../../../data/raw/agent-vn/v1-sources/README.md). Không cần API key, PostgreSQL hay trình duyệt để chạy bộ ngoại tuyến. Lần thiết lập môi trường có thể cần mạng để tải dependency.

## Một lệnh xem ngay

```sh
uv run --locked python -B -X utf8 -m eval.agents.rag_quality --suite audit --agent
```

Đầu ra đầu tiên là sáu bộ số cho tìm đoạn trên 36 câu. Đầu ra thứ hai là phép đo EV04 độc lập. Thêm `--gate` nếu cần mã thoát theo chất lượng. Với bản đã đo, mã 2 là đúng vì còn điều kiện trượt.

## Tái lập đủ và lưu bằng chứng trong PowerShell

```powershell
uv sync --locked --inexact
$py = (Resolve-Path ./.venv/Scripts/python.exe).Path
$run = "artifacts/runs/rag001-" + (Get-Date -Format "yyyyMMdd-HHmmss-fff")
New-Item -ItemType Directory -Path $run -ErrorAction Stop | Out-Null
& $py -B -X utf8 -m eval.agents.v1_quality.verify_sources
if ($LASTEXITCODE -ne 0) { throw "Kho EV04 sai bản" }
foreach ($suite in 'dev','challenge','audit') {
    $extra = @()
    if ($suite -eq 'audit') { $extra = @('--agent') }
    $dest = "$run/$suite.json"
    & $py -B -X utf8 -m eval.agents.rag_quality --suite $suite --out $dest --gate @extra
    $code = $LASTEXITCODE
    if (($code -notin 0,2) -or !(Test-Path -LiteralPath $dest)) { throw "Thiếu báo cáo $suite" }
    Write-Output "$suite gate=$code"
    Get-FileHash -LiteralPath $dest -Algorithm SHA256
}
& $py -B -X utf8 -m pytest -q -p no:cacheprovider tests/unit/test_rag_quality.py tests/unit/test_v1_rag_replay.py tests/unit/test_v1_agent_quality.py tests/unit/test_mira_hax.py
```

Đối chiếu `file_sha256` theo từng bộ ở [results.json](results.json). Lần tái lập phải dùng đúng cờ, cùng mã và cùng lock. Nếu hash khác, so `pins`, từng ID ở `predictions` và `ranking` trước. Đừng ghi đè tệp có sẵn. Xem danh sách đoạn còn thiếu ở `ranking.intent.missed`, sai hạng đầu ở `ranking.intent.wrong_first`, lỗi phạm vi ở `ranking.intent.all.scope_violations`. Ca âm trả kết quả cũng xuất hiện ở wrong_first.

- Khi dùng `--gate`, mã 0 nghĩa là mọi điều kiện của `intent` hoặc bài nộp đều đạt trên bộ đã chọn. Nếu có `--agent` thì còn phải qua 12 điều kiện EV04. Mã 2 kèm báo cáo mới nghĩa là có điều kiện trượt. Lỗi cú pháp cũng có thể trả 2 nhưng không có báo cáo mới.
- Không bật cờ thì chỉ kiểm hoàn tất phép đo. Luôn xem từng gate. `release_authorized` luôn là false. Chế độ này không kiểm chứng đầy đủ hệ thống thật.
- Chạy bộ EV04 gốc theo [hướng dẫn](../../../../eval/agents/v1_quality/README.md) nếu cần cả 480 dấu vết từng ca, CSV và phân tích chẩn đoán.

Với `--agent`, xem `ev04.slices.ALL.failed_by_mode` để tách bước thiếu khi hỏi thêm khỏi bước thiếu khi đã tư vấn. Xem `ev04.slices.ALL.indirect_groups` để biết số ca cần từng tổ hợp căn cứ, kể cả hai bước cùng bắt buộc. Thay ALL bằng JOB, INVEST hoặc RECOVERY để kiểm từng miền. Tra [phân tích](report.md) trước khi quyết định chỉnh retriever.

## Chấm một retriever khác

Chỉ đưa `topic`, `product`, `utterance` cho ứng viên. Giữ ID để ghép trong bộ chạy. Dùng danh sách đoạn có sẵn, không đưa `qrels`, kết quả cũ hoặc ID ca vào mô hình. Tạo JSON ánh xạ **mọi** ID truy vấn của một bộ sang 0–5 ID đoạn, thứ tự từ tốt nhất. Ví dụ minh họa một phần giao diện là `{"Q01":["J01"],"Q19":[]}`. Phải có đủ 72 dòng cho dev, 48 cho challenge hoặc 36 cho audit.

Đoạn lệnh sau kiểm tra vòng xuất và chấm lại cùng kết quả BM25. Có thể thay tệp nộp bằng dự đoán của ứng viên sau đó.

```powershell
& $py -B -X utf8 -c "import json,sys,pathlib; p=pathlib.Path(sys.argv[1]); print(json.dumps(json.loads((p/'audit.json').read_text(encoding='utf8'))['predictions']['bm25']))" $run | Set-Content -Encoding ascii -LiteralPath "$run/bm25.json"
& $py -B -X utf8 -m eval.agents.rag_quality --suite audit --submission "$run/bm25.json" --out "$run/regrade.json"
```

Đối chiếu `ranking.submitted` ở tệp mới với `ranking.bm25` ở tệp cũ. Chế độ bài nộp không chạy mã ứng viên ngoài và không biết số lần gọi LLM của bên nộp. `--agent` luôn gọi bộ kiểm 8.2 đã khóa độc lập, không thay retriever của Agent bằng dữ liệu nộp.
