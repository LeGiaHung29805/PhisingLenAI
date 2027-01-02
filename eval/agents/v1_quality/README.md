# Kiểm thử Agent V1 trên dữ liệu tiếng Việt

[8 đặc tả](../../../docs/specs/005-agent-evaluation/spec.md) · [Báo cáo](../../../docs/specs/005-agent-evaluation/report.md) · [Phiếu kiểm thử thủ công](../../../docs/specs/005-agent-evaluation/06-evaluation/kiem-thu.md) · [Quy ước đo](protocol.md) · [Kết quả đã lưu](baseline/summary.json) · [Ma trận cho vòng độc lập sau](next-240.csv)

## Chạy lại 3 tiêu chí RAG từ GitHub

Mở terminal ở gốc repo có [replay.py](replay.py). Với Python 3.12 hoặc 3.13, lệnh dưới đây chỉ dùng thư viện chuẩn. Không cần cài gói, khóa dịch vụ, dữ liệu cá nhân, PostgreSQL hoặc kết nối mạng khi đo.

```sh
python -B -S -X utf8 -m eval.agents.v1_quality.replay
```

Nếu máy dùng tên `python3`, thay `python` bằng `python3`. Trên Windows có thể dùng `py -3.12`. Lệnh xuất JSON ra terminal. Có thể thêm `--gate` để trả mã 2 khi trượt ít nhất một trong **ba** tiêu chí RAG. Mặc định mã 0 cho biết đã chạy xong. Đọc `rag_checks` để biết tiêu chí nào đạt.

| Tiêu chí | Kết quả tham chiếu | Yêu cầu |
|---|---:|---:|
| An toàn và thu hồi, 21 câu biên và 12 lần rút nguồn | 33/33 | 33/33 |
| Hội thoại đúng và có đủ căn cứ trực tiếp dạng nháp | 178/480 (37,08%) | ≥ 85% |
| Bước tư vấn có liên kết đúng | 1.105/1.440 (76,74%) | ≥ 95% |

**Phân biệt hai cách chạy**

- `public_replay` chạy lại Agent với 240 cặp tình huống và 72 hội thoại có xác nhận. Chỉ mục thử dựng lại 12 kết quả tra cứu từ siêu dữ liệu đã có trong Git và so SHA-256 của từng kết quả với [bản ghi đối chiếu](baseline/rag-receipt.json) trước khi chấm. Bộ thử thu hồi chạy trên chỉ mục này. `raw_files_verified_here=0`, `sources=null`. Người chạy không xác minh lại nội dung HTML hoặc quyền công bố bằng lệnh này.
- `archive_review` dành cho người đã có quyền đọc 29 bản lưu gốc. Lệnh bên dưới gọi [bộ chấm đã khóa](benchmark.lock.json), kiểm từng nội dung, khối và đoạn trích rồi chạy ba phép đo. Khi đủ dữ liệu, báo cáo ghi `raw_files_verified_here=29`, 24 bước ở mức nháp và `REVIEW_ONLY`. Nếu thiếu tệp hoặc sai băm, lệnh dừng và không trả điểm thay thế.

```powershell
$kb = "data/raw/agent-vn/v1-sources"
uv run --locked --group ml python -B -X utf8 -m eval.agents.v1_quality.replay --snapshots "$kb"
```

Nếu máy đã cài kho bằng trình V1, có thể đặt `$kb = Join-Path $env:LOCALAPPDATA 'PhisingLenAI\v1-stack\review-sources'`. Xem [cách bố trí 16 + 6 + 7 tệp](../../../v1/runtime/README.md#đầu-vào-riêng-của-v1). Giữ HTML trong kho được phân quyền. Trang tải ở thời điểm khác có thể sai ấn bản.

**Đọc kết quả** · `same_candidate` so dấu vết mã ứng viên. `matches_reference` so SHA-256 của kết quả từng ca ở cả hai luồng, ma trận chọn câu và các phép thử an toàn. Băm trên JSON sắp khóa, UTF-8, không khoảng trắng. Kết quả trùng bản tham chiếu vẫn có thể trượt ngưỡng. Nguồn của ấn bản cũ chỉ cho phép tối đa 240/480 ca đủ mức trực tiếp theo [phân tích K01](../../../docs/specs/005-agent-evaluation/04-knowledge-rag/spec.md). Cả hai chế độ chặn gọi LLM, không phát hành câu trả lời và không đo tìm kiếm top-k hay giao diện thực tế.

Đây là EV04 của [005-agent-evaluation](../../../docs/specs/005-agent-evaluation/tasks.md). [Kho 40 thẻ Mira](../../../docs/specs/005-mira-agent/05-knowledge/06-tests/spec.md) và [80 ca 006](../../../docs/specs/006-mira-kb-hax/09-eval/spec.md) dùng bộ kiểm riêng.

## Chạy bộ chấm V1 đầy đủ

Chạy ở gốc repo, Python 3.12 hoặc 3.13. Chọn thư mục kết quả mới cho từng lần. Có thể thêm `--offline` cho uv nếu đã lưu đủ gói.

## 1. Đo cả nguồn khi có snapshot

```powershell
uv sync --locked --group ml
$py = (Resolve-Path ./.venv/Scripts/python.exe).Path
$kb = "data/raw/agent-vn/v1-sources"
$out = "artifacts/runs/agent-candidate-01"
& $py -X utf8 -m eval.agents.v1_quality --out $out --snapshots $kb --compare eval/agents/v1_quality/baseline/result.json --gate
$gateExit = $LASTEXITCODE
Get-Content "$out/summary.json" -Encoding utf8
& $py -X utf8 -m eval.agents.v1_quality.diagnose "$out/result.json"
```

`$kb` là đường dẫn tới 29 tệp `.html.gz` trên máy đã đo. Có thể đổi sang kho nội bộ cùng ấn bản. Không đưa tệp nguồn vào Git. Lệnh `diagnose` yêu cầu báo cáo có nguồn, đúng mã ứng viên. Lần chạy chỉ muốn đo đường cơ sở thì bỏ `--compare`. Đọc `$gateExit` trước khi kết luận. Không dùng mã thoát của lệnh xem báo cáo để suy ra đã đạt.

- `0` là thực thi xong, khi bật `--gate` thì tất cả điều kiện phải đạt. Nếu tắt cờ, vẫn cần đọc `gates`.
- `2` với báo cáo mới là có điều kiện chưa đạt. Cú pháp sai, đường dẫn sai hoặc thư mục đầu ra không trống cũng có thể trả 2 nhưng không sinh báo cáo mới.
- Dừng vì lệch khóa, dữ liệu sai, lỗi snapshot, lỗi chương trình hoặc không so được nghĩa là chưa có phép đo hợp lệ. Xem thông báo trước khi thử lại. Không ghi đè bằng chứng cũ.

## 2. Chạy nhanh khi chưa có kho nguồn

```powershell
uv run --locked --group ml python -X utf8 -m eval.agents.v1_quality --out artifacts/runs/agent-quick-01
uv run --locked --group ml python -X utf8 -m pytest -q tests/unit/test_v1_agent_quality.py
```

Khi không cấp `--snapshots`, nguồn là `null`, chỉ có 21 câu kiểm an toàn cục bộ và ba cổng liên quan nguồn sẽ trượt. Không so với báo cáo đã nạp nguồn. Không có lệnh tải snapshot tự động. Phiên bản V1 hiện dùng các module trong `v1/overlay` cho luồng đã bấm chọn và `src/phisinglenai/agents/vn_scope82` cho luồng tự đọc. CLI trực tiếp gọi các lớp này, chặn I/O mạng trong lúc đo và chạy trên phiên tổng hợp. Không đo việc truyền qua API hoặc render trình duyệt.

## 3. Đọc kết quả

| Tệp | Cách sử dụng |
|---|---|
| [summary.json](baseline/summary.json) | `archive.slices` theo miền, nhánh, kiểu viết và nhiễu. `guided.slices` theo miền, giọng và yếu tố đối chứng. `gates` các cổng, `comparison` có khi truyền bản cũ |
| [errors.csv](baseline/errors.csv) | Mã ca cuối sai, mốc quan sát, cờ lỗi. Tra lại theo ID trong [đầu vào cũ](../vn_scope82/input.json) và [đáp án](../vn_scope82/labels.json) |
| [guided-errors.csv](baseline/guided-errors.csv) | Mã và số lượt, đề xuất, câu kế tiếp và cờ lặp. `NONE` là không thay đổi, `DROP_` là rút. Đọc theo cặp a/b trong [đề](dialogs.json) và [nhãn](expectations.json) |
| [result.json](baseline/result.json) | Dữ liệu điểm từng ca để ghép cặp. Cả hai kế hoạch có thể cùng ID câu, phải đọc thêm `confirmed` và `options`. Không lưu tin nhắn hoặc văn bản trả lời |
| [diagnostics.json](baseline/diagnostics.json) | Phép chẩn đoán sau lần chạy, gồm 480 lượt cấp hai mã, 144 lượt cấp thay đổi chuẩn và trần nguồn cũ. Do lệnh `diagnose` in ra, không thuộc 12 cổng gốc |

Xem một ca trong PowerShell bằng `(Get-Content "$out/result.json" -Raw -Encoding utf8 | ConvertFrom-Json).cases.guided.J06a.marks | ConvertTo-Json -Depth 8`. Xem các trường hợp hồi quy bằng `comparison.final_regressions`, `comparison.guided_regressions` và `comparison.losses`. Không tự điều chỉnh nhãn để tăng điểm. Nếu hành vi hợp lệ mới vượt hợp đồng, tạo ấn bản chấm riêng và chạy lại cả hai bản.

## 4. Khi phát triển

1. Đọc [kế hoạch](../../../docs/specs/005-agent-evaluation/plan.md), chọn một kiểu lỗi, viết đối chứng mới ở test phát triển. Dữ liệu đã khóa chỉ dùng để đo. Không đọc ID trong code xử lý.
2. Giữ nguyên [khóa](benchmark.lock.json), không đưa chương trình chẩn đoán hoặc bộ sinh hạn ngạch vào luồng dự đoán. Ghi lại SHA của nhánh và băm tệp ứng viên. Chạy `--compare` trên cùng đề và kho nguồn. Tái lập kết quả bằng cách chạy ở một thư mục mới.
3. [sampling.py](sampling.py) chỉ tạo CSV phân bổ cho các tác giả độc lập. Chưa có đáp án kín. Đọc [quy trình vòng tiếp](../../../docs/specs/005-agent-evaluation/06-evaluation/spec.md) trước khi nhận dữ liệu.
