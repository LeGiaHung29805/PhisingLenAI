# Tốc độ phân tích và giải thích sau M12

Nhánh `fix/backend-assessment-latency` tách từ M12 `797630a4b096`. Cùng bundle 016 RESEARCH_ONLY, 12 mẫu tổng hợp, cùng policy và ngưỡng. Không huấn luyện, không thay trọng số hay mở tập test cuối. Mục tiêu là giảm thời gian chờ khi phân tích đồng thời và giữ nguyên điểm P1, bằng chứng và XAI.

## Thay đổi

- [B1](../src/phisinglenai/inference/b1.py) giữ duy nhất giá trị nền công khai bất biến trong từng bundle đã nạp. Chỉ tiếp tục duyệt cây chưa tới lá. Không lưu kết quả theo URL người dùng.
- [Giải thích](../src/phisinglenai/evidence/explain.py) tái sử dụng phép biến đổi vector cho biên và số hạng. Tính đóng góp trên các biến có giá trị khác nền.
- [P1](../src/phisinglenai/assessment/service.py) ghi nhãn và bằng chứng thành từng nhóm trong cùng giao dịch. [Trace](../src/phisinglenai/observability/service.py) gom các span đã lọc theo một lần xử lý. Vẫn tách mốc nhận, commit bắt buộc trong giao dịch và mốc cuối. Không đưa URL hay văn bản thô vào log.
- [Đọc lại](../src/phisinglenai/orchestrator/service.py) dùng một lần khóa và kiểm tra quyền trong `read_assessment` của cùng giao dịch. Không thay phạm vi chủ dữ liệu.

## Đo cục bộ

[Phép đo cặp](../scripts/benchmark_b1.py) dùng một vòng làm nóng, 20 vòng đo trên 12 đầu vào, đảo thứ tự cũ và mới sau mỗi vòng. Chỉ đo tính biên B1 và giải thích, không tính tải bundle, HTTP, DB, khởi tạo hay đọc tệp. So sánh chính xác hai biên, từng số hạng, nền, giá trị thô và điểm. Cả 240 cặp mỗi lượt đo đều bằng nhau. Đây là lặp lại trên 12 mẫu.

| Lượt | p50 cũ → mới (ms) | p95 cũ → mới (ms) | Trung bình cũ → mới (ms) |
|---|---:|---:|---:|
| Đầu | 9,300 → 7,320 | 19,214 → 18,162 | 10,393 → 8,478 |
| Kiểm lại bằng script bàn giao | 9,780 → 7,562 | 20,309 → 18,831 | 10,819 → 8,807 |

## HTTP trên loopback

[Bài tải M12](../tests/integration/test_replay_burst.py) chạy PostgreSQL 16 cục bộ, hai worker API, 10 tài khoản SUPPORT, 60 lượt mỗi ô phân tích và 30 lượt dashboard mỗi lần chạy. Đo sau làm nóng. Dùng cùng môi trường Python và chỉ đổi bản nguồn giữa các lần. Chạy nối tiếp theo thứ tự cũ, mới, mới, cũ. Tất cả 1.560 phản hồi đo trả 200. 1.440 lần phân tích khớp nhãn, tuyến, phiên bản và điểm trong sai số 1e-6 với kết quả khởi động của chính bản tương ứng. Kiểm tra chéo hai bản dùng phép đo cặp B1 phía trên.

| Tuyến | Đồng thời | p95 cũ 1 | p95 mới 1 | p95 mới 2 | p95 cũ 2 | Trung bình hai p95 cũ → mới (ms) | Thay đổi |
|---|---:|---:|---:|---:|---:|---:|---:|
| B1 | 1 | 54,96 | 46,20 | 52,81 | 61,66 | 58,31 → 49,51 | −15,10% |
| B1 | 10 | 262,99 | 232,31 | 277,02 | 298,13 | 280,56 → 254,67 | −9,23% |
| B1 | 30 | 812,53 | 726,32 | 637,48 | 884,60 | 848,57 → 681,90 | −19,64% |
| B3 | 1 | 43,40 | 42,22 | 46,58 | 43,22 | 43,31 → 44,40 | +2,52% |
| B3 | 10 | 125,14 | 109,32 | 113,59 | 139,65 | 132,40 → 111,46 | −15,82% |
| B3 | 30 | 403,15 | 346,16 | 370,42 | 445,80 | 424,48 → 358,29 | −15,59% |
| Dashboard | 10 | 823,49 | 817,30 | 782,80 | 768,78 | 796,14 → 800,05 | +0,49% |

Các hàng là **trung bình của hai p95**, không suy ra phân vị gộp từ các phân vị con. Xem [số liệu từng lượt](latency-http.json) với `ab1` đến `ab4` và bảy lượt thăm dò ban đầu. `before`, `baseA` và `baseB` dùng bản cũ. `after1` và `after2` là hai bước trung gian, `newA` và `newB` dùng bản tối ưu. Các lượt đầu biến động khi có công việc khác trên máy, ví dụ dashboard p95 ở hai lượt mới là 1.455,91 và 723,61 ms. Không chọn lượt nhanh nhất. Cần đo lại trên hạ tầng pilot, kích thước HTML thật và cửa sổ dài, nhất là dashboard và B3 chạy đơn lẻ. B3 ở đây chỉ dùng HTML 31–43 byte. Chưa có kết luận về SLO production hay thời gian gọi Gemini.

## Kiểm thử và cách lặp lại

Đặt `M5_REPLAY_ROOT` trỏ tới thư mục replay nội bộ và dùng bản M12 sạch, tin cậy. Cần DB thử riêng đã cấp quyền tạo cụm thử theo [quickstart](../docs/specs/002-hax-postgresql-handover/quickstart.md). Chỉ bật cờ burst trong môi trường thử. Để chạy bản cũ, đặt `PYTHONPATH` tới `src` của checkout M12 trong tiến trình pytest. Kiểm tra đường dẫn module trước khi ghi nhận.

```powershell
uv run --locked --group ml python -m scripts.benchmark_b1 ../PLA-M12
$env:M12_BURST="1"
$env:M12_EVIDENCE_DIR="artifacts/runs/http-comparison"
uv run --locked --group ml python -m pytest -q tests/integration/test_replay_burst.py
```

PostgreSQL 16 với replay, 601 test đạt. Lượt đầu có một lỗi mất tên tham chiếu XAI đã sửa và một lần bộ đếm xóa AgentOps trả 0 thay vì 1 trên ca thu hồi. Ca AgentOps đạt khi kiểm lại cùng 27 ca liên quan và khi chạy lại toàn bộ. Khi điều tra tiếp trên nhánh T032–T033, đã tái hiện việc đồng hồ Windows trả cùng thời điểm cho lúc nhận lệnh xóa và biên kết thúc truy vấn. Cửa sổ nửa mở loại đúng sự kiện tại biên cuối. Nhánh T032–T033 đã cộng một micro giây cho biên cuối trong ca test đó và 36 lượt lặp đạt, không đổi quy tắc production. Nhánh độc lập này giữ hợp đồng M12 cũ với 55/60 thao tác và 26 kịch bản. Năm thao tác bổ sung thuộc nhánh `feature/rag-cards-collection`.
