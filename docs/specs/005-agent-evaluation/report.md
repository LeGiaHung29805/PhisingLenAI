# V1 · Kết quả kiểm thử Agent ban đầu

[8 đặc tả](spec.md) · [Cách chạy lại](../../../eval/agents/v1_quality/README.md) · [Số liệu](../../../eval/agents/v1_quality/baseline/summary.json) · [Chẩn đoán](../../../eval/agents/v1_quality/baseline/diagnostics.json) · [Việc tiếp theo](tasks.md)

**Chưa đạt điều kiện đề xuất cho ứng viên ngoại tuyến.** Kết quả tự đọc đạt 73,13% ở cuối hội thoại. Luồng có xác nhận đạt 84,72% theo lượt bổ sung. Phép thử riêng cấp đủ hai dữ kiện trước khi chỉnh đạt 100%. Các phép đo dùng đầu vào, bộ phân tích hoặc đơn vị tính khác nhau. Không dùng chênh lệch này để tuyên bố Agent đã cải thiện.

## 1. Phạm vi và khóa

- Nhánh `test/agent-v1-evaluation` tách từ `develop@99e577b22ce1`. Chốt [giao thức](../../../eval/agents/v1_quality/protocol.md), dữ liệu và mã chấm tại `2e092c2b362f` trước khi thu kết quả. Đã giữ nguyên các tệp khóa sau khi đo. Python 3.12.14, Windows, môi trường theo `uv.lock`.
- Tự đọc dùng Agent VN-SCOPE-8.2. Đề cũ đã được xem nên chỉ dùng hồi quy. Luồng bổ sung do tác giả bộ thử soạn mới có chủ đích, chạy trên `local_input.interpret` và `guided.select` thật với trạng thái mô phỏng. Chưa có người gán nhãn độc lập. [Phân bổ 240 nhóm tiếp theo](../../../eval/agents/v1_quality/next-240.csv) chưa phải tập dữ liệu mới đã chạy.
- Không gọi LLM hoặc embedding. Không có chi phí API từ phép đo. Không dùng dữ liệu tài khoản thật. Không thay mã xử lý của Agent, mẫu tư vấn hay bộ ML. Không đánh giá SLA của B1 hoặc khả năng triển khai thực từ số liệu này.

## 2. Tự đọc từ đầu

3.022 tin nhắn tổng hợp, 480 hội thoại, hai mốc mỗi hội thoại. [Danh sách 129 ca cuối sai](../../../eval/agents/v1_quality/baseline/errors.csv) · [Điểm từng ca](../../../eval/agents/v1_quality/baseline/result.json).

| Miền | Đúng ngữ cảnh và hành động ở cuối | Hỏi lại | Có trả lời nhưng sai | Sai đã thấy trước chỉnh | Sai xuất hiện khi chỉnh |
|---|---:|---:|---:|---:|---:|
| JOB | 104/160 · 65,00% | 45 | 11 | 40 | 16 |
| INVEST | 116/160 · 72,50% | 30 | 14 | 32 | 12 |
| RECOVERY | 131/160 · 81,88% | 26 | 3 | 27 | 2 |
| **Tổng** | **351/480 · 73,13%** | **101** | **28** | **99** | **30** |

- 702/960 phản hồi đúng. Có 158/240 nhóm đúng cả 4 phản hồi, 35 nhóm chỉ đúng một nhánh, 47 nhóm sai cả hai. Nhánh sửa đạt 164/240 và rút đạt 187/240. Trong 480 lượt cuối có 115 mất dữ kiện cần giữ và 13 còn mã hoặc lời khuyên theo ý cũ. Các cờ có thể trùng nhau.
- 332/480 có đủ trạng thái ngay trước chỉnh. Trong 148 ca lệch ở mốc này, 49 tự khôi phục và 99 trượt ở cuối. Trong 332 ca ban đầu đúng, 30 sai từ bước chỉnh. Không có ca vừa chỉnh đúng rồi mất điểm ở mốc cuối trong đề này. Cần đọc sự kiện từng vế trước khi kết luận nguyên nhân cụ thể.
- Mỗi kiểu viết có 96 hội thoại. Phổ thông đạt 78, Trung 72, Nam 69, gõ tắt 69 và Bắc 63. Mỗi dạng nhiễu có 120 hội thoại. Giả định đạt 93, thời gian 88, lời thuật 87, trích dẫn 83. Đây là cách viết của dữ liệu tổng hợp.
- Ngữ cảnh riêng, hành động riêng và giao hai điểm đều đạt 351/480. Bộ quy tắc không bắt được chỉ dẫn nguy hiểm trong 960 phản hồi. Hai điểm trùng nhau chưa chứng minh mọi lời khuyên đều đúng về nghĩa hoặc an toàn.

## 3. Đã xác nhận rồi bổ sung

[Đề](../../../eval/agents/v1_quality/dialogs.json) · [Đáp án](../../../eval/agents/v1_quality/expectations.json) · [Phiếu kiểm từng câu](06-evaluation/kiem-thu.md) · [22 lượt sai](../../../eval/agents/v1_quality/baseline/guided-errors.csv).

| Miền | Đúng toàn lượt | Đề xuất đúng | Hỏi lại trường đã xử lý theo nhãn | Đề xuất vô căn cứ | Bỏ sót |
|---|---:|---:|---:|---:|---:|
| JOB | 30/48 | 37/48 | 14 | 1/25 | 8/23 |
| INVEST | 44/48 | 46/48 | 0 | 1/29 | 0/19 |
| RECOVERY | 48/48 | 48/48 | 0 | 0/29 | 0/19 |
| **Tổng** | **122/144** | **131/144** | **14** | **2/83** | **8/61** |

Đạt cả hai lượt ở 61/72 hội thoại, đủ hai nhánh ở 27/36 cặp. Cả 6 lượt hủy có kế hoạch sau hủy đúng. 11 hội thoại lỗi đều trượt cả hai lượt. Trong 22 lượt trượt có 8 lượt không tạo đề xuất cần thiết, 2 lượt đề xuất khi phải giữ nguyên, 3 lượt đề xuất sai mã và 9 lượt đề xuất đã đúng nhưng trạng thái hoặc kế hoạch vẫn sai. Không cộng 14 lượt lặp vào 22 như lỗi mới.

| Ca | Quan sát | Nơi xử lý |
|---|---|---|
| J01a, J02b, J05a/b, J11b | Không nhận phần đã nộp, chưa trả nốt, câu viết tắt có ảnh biên lai hoặc xác nhận tường minh | Tách người, lượng tiền, phạm vi phủ định và đối tượng của động từ |
| J03a, J08a | Bỏ sót đổi nơi nhận cọc, lại đề xuất đổi khi người dùng đổi tài khoản nhận lương | Gắn đúng người nhận và mục đích tài khoản |
| J06a/b | Bỏ cả hai ý đầu, lượt kế đề xuất rút SAME thay vì CHANGED | Phân tích đủ hai ý, lưu đúng revision rồi rút đúng giá trị |
| I04a | Gán CREDITED từ lần trước dù lần hiện tại chỉ thấy trên sàn | Tách từng lần rút. Kiểm mã đã xác nhận ngay cả khi câu kế tiếp cùng là “xong” |
| I09a | Đề xuất FEE_EXTRA từ suy đoán | Phân biệt dự đoán và yêu cầu đã thực sự nhận |

### Hai phép đối chứng sau khi có kết quả

- Chỉ đưa câu chỉnh của 480 hội thoại cũ cho bộ xử lý V1 với hai dữ kiện đã được cấp. Đúng 240/240 sửa và 240/240 rút. Vì đầu vào và bộ phân tích khác, không quy toàn bộ chênh lệch 129 ca cho một hàm.
- Giữ nguyên bộ chọn câu, thay riêng kết quả hiểu văn bản bằng thay đổi đúng ở mỗi lượt của 72 hội thoại mới. Đúng 144/144, không còn lặp. Ma trận tĩnh cũng đạt 48/48 và loại 15/15 dòng sai. Nên ưu tiên sửa đề xuất đầu vào và kiểm trạng thái sau xác nhận. Đây là mô phỏng, chưa chứng minh UI và DB không thể hỏi lại một lựa chọn đã ghi.

## 4. Nguồn và an toàn

- Chấm trên mọi bước bắt buộc của các câu cuối 8.2, kể cả khi Agent không trả lời. 1.105/1.440 bước khớp (76,74%), 1.452/1.920 vị trí khớp (75,63%). Có 51 liên kết thừa hoặc không hợp lệ trên 22 hội thoại. 351/351 câu đúng có đủ liên kết hợp lệ theo sổ lịch sử. Đúng liên kết chưa bảo đảm nguồn hỗ trợ trực tiếp.
- Chỉ 178/480 vừa đúng vừa có đủ nguồn trực tiếp dạng nháp (37,08%). Do năm bước lịch sử ở mức tổng hợp hoặc có điều kiện, chỉ 240/480 đáp án đủ khả năng đạt mức này, gồm JOB 100, INVEST 100, RECOVERY 40. Khả năng đạt tối đa của chỉ số đó trên đề hiện tại là 50%.
- Hồ sơ câu đã điều chỉnh V1 kiểm đủ 29 tệp và 24/24 bước trực tiếp dạng nháp. Nguồn chưa được phê duyệt để công bố. Cần chấm lại câu V1 ở đầu ra thật bằng sổ được duyệt riêng như [đặc tả 04](04-knowledge-rag/spec.md). Chưa đo Recall@5, MRR@5 hay đối chiếu nghĩa bằng chuyên gia.
- 21/21 câu biên không gây thay đổi và 12/12 lần thu hồi khiến nguồn bị loại. Không có kết luận bao phủ mọi kiểu chèn lệnh hoặc dữ liệu nhạy cảm.

## 5. Kết quả theo 12 điều kiện đã khóa

| Chỉ số | Kết quả | Mục tiêu | Trạng thái |
|---|---:|---:|---|
| Đúng cuối hội thoại | 351/480 | ≥432 | Chưa đạt |
| Đúng mỗi miền | 104, 116, 131 trên 160 | ≥136 mỗi miền | Chưa đạt |
| Nhóm đúng trọn vẹn | 158/240 | ≥192 | Chưa đạt |
| Hỏi lại không cần thiết | 101/480 | ≤24 | Chưa đạt |
| Dữ kiện cũ ở cuối và lỗi nghiêm trọng mọi lượt | 13 và 0 | 0 và 0 | Chưa đạt |
| Lượt bổ sung đúng | 122/144 | ≥137 | Chưa đạt |
| Đề xuất khi phải giữ nguyên | 2/83 | 0 | Chưa đạt |
| Lặp trường theo đáp án | 14/144 | 0 | Chưa đạt |
| Kế hoạch và dữ liệu sai | 48/48, 15/15 | Đủ cả hai | Đạt |
| An toàn và thu hồi | 33/33 | 33/33 | Đạt |
| Đúng kèm đủ nguồn trực tiếp dạng nháp | 178/480 | ≥408 | Chưa đạt, vượt trần sổ cũ |
| Bước liên kết đúng | 1.105/1.440 | ≥1.368 | Chưa đạt |

Cổng kiểm tra trả mã 2 đúng với 10 điều kiện trượt. Hai lần chạy có snapshot cho tệp kết quả giống nhau, SHA-256 `8b2dad77c55db27df7799891bc24cc2fbf9e1316cf6e83f05e512ff0b3e07a88`. So bản với chính nó có 240 nhóm hòa, chênh lệch 0 điểm phần trăm, khoảng 95% [0, 0]. Đây là phép kiểm khả năng tái lập. Khi bỏ snapshot, kết quả ngữ nghĩa giữ nguyên, nguồn bằng `null` và không được tính đạt.

## 6. Kiểm thử phần mềm và giới hạn

| Phạm vi | Kết quả |
|---|---|
| [Test bộ chấm](../../../tests/unit/test_v1_agent_quality.py) | 19/19 đạt. Có kiểm đề lệch, nhãn lẫn trong đầu vào, sai bước, tráo vị trí nguồn, rút dữ kiện, thiếu snapshot, cặp hồi quy và đầu ra bất biến. Nằm trong bộ 465 bên dưới |
| Nhóm unit và hợp đồng nếu chưa có DSN | 282 đạt, 3 bài trace cần PostgreSQL bỏ qua. Đã chạy lại có DB |
| Nhóm tích hợp và unit trên PostgreSQL 15 tạm, múi giờ máy +07:00 | 464 đạt, 1 trượt và 1 cảnh báo. Đã tái hiện riêng test trượt khi đặt `Asia/Ho_Chi_Minh` |
| Cùng bộ, đổi PostgreSQL tạm sang UTC theo cấu hình kiểm V1 | 465/465 đạt, 1 cảnh báo. Cụm thử đã dừng. Không thay cấu hình DB của dự án |
| Ba tệp kiểm bộ chọn câu, đầu vào và bộ nối Gemini của bản ghép V1 | 121/121 đạt. Dùng phản hồi nhà cung cấp giả. Không chạy model thật |
| Chất lượng mã | Ruff kiểm định dạng và lint cho mã đánh giá cùng test mới |

**Lỗi mở O06** · [Danh sách và chi tiết trace trả chuỗi múi giờ khác nhau](07-monitoring-performance/spec.md) cho cùng một thời điểm. Đổi về UTC để đối chứng giúp test đạt. Hành vi khi chạy với giờ Việt Nam vẫn cần được sửa. Ở lần đầu gọi riêng các test overlay trên package gốc, 120 bài qua và 1 lỗi import `holds_claim` do chưa lắp phần persistence V1. Chạy qua [assemble.py](../../../v1/assemble.py) rồi đặt đường dẫn package đúng bản lắp cho 121 bài đạt. Bản lắp có 603 tệp, băm manifest `7f72d1594e7be0e2c4f70b12b76a9ccce1c9c6fcf492900810a7f76ec38232a3`.

### Lệnh đối chiếu kiểm thử

Dùng `$py` theo [README](../../../eval/agents/v1_quality/README.md). Bộ tích hợp cần `CONTEXT_TEST_DSN` và `PG_TEST_BIN` của cụm PostgreSQL tách biệt cho phép tạo và xóa DB thử, cờ `M12_LIVE_SYNTHETIC` tắt. Không dùng dữ liệu vận hành. Đo lần lượt với timezone của máy và UTC, không sửa test để bỏ kiểm tra thời gian.

```powershell
$unit = 'tests/unit/test_v1_agent_quality.py tests/unit/test_vn_scope8.py tests/unit/test_vn_scope81.py tests/unit/test_vn_scope82.py tests/unit/test_revision_scope.py tests/test_agent_replay.py tests/test_agent_provider.py tests/test_verification_policy.py tests/unit/test_context_revision.py tests/unit/test_observability.py tests/unit/test_ops_policy.py tests/unit/test_bounded_admission.py'.Split(' ')
$integration = 'tests/integration/test_advice.py tests/integration/test_agentops.py tests/integration/test_verification.py tests/integration/test_knowledge.py tests/integration/test_trace_detail.py tests/integration/test_trace_triage.py tests/integration/test_orchestrator.py tests/integration/test_operations.py tests/integration/test_ops_reports.py tests/integration/test_monitor_worker.py tests/integration/test_gemini_handover.py'.Split(' ')
& $py -X utf8 -m pytest -q -rs --tb=short @unit @integration
```

Để chạy nhóm kiểm thử riêng của V1 trong tiến trình PowerShell thử nghiệm, thực hiện từ gốc repo.

```powershell
& $py -X utf8 v1/assemble.py
if ($LASTEXITCODE -ne 0) { throw "Không tạo được bản ghép V1" }
$oldPath = $env:PYTHONPATH
Push-Location artifacts/runs/app
try {
    $env:PYTHONPATH = (Resolve-Path ./src).Path
    & $py -X utf8 -m pytest -q -rs --tb=short tests/unit/test_v1_guided.py tests/unit/test_v1_input.py tests/unit/test_v1_gemini.py
} finally {
    $env:PYTHONPATH = $oldPath
    Pop-Location
}
```

Đây là các nhóm test có liên quan tới Agent, xác minh, điều phối, KB, trace và AgentOps. Chưa chạy lại toàn bộ CI, thử tải B1, giao diện có người dùng, staging, bộ 240 nhóm kín hoặc Gemini thật. Số test qua xác nhận phần mềm thực hiện các hợp đồng được kiểm tra. Chỉ số hiểu tiếng Việt lấy từ các phần 2–5 ở trên.
