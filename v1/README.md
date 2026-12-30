# V1 · Bản ghép thử cục bộ

[Đặc tả đường kết nối](spec.md) · [Kết quả](report.md) · [Cách lắp](assemble.py) · [Chạy kiểm thử](verify.py)

Nhánh `feature/integration-v1` tạo từ `develop@3427da227d87`. Đích dự kiến là `develop`. Bản ghép tồn tại dưới `artifacts/runs/app`, được Git bỏ qua. Các thành phần giữ nguyên lịch sử. Không có thao tác merge, push hay phát hành.

**Tiếng Việt trên giao diện** · [Bảng đối chiếu](trang-thai.md) · [Tệp CSV](trang-thai.csv) · [Kiểm thử](kiem-thu-tieng-viet.md)

**Bản đang kiểm tra** · [B1 qua HTTPS khi dùng chung tài khoản](p0-shared-report.md) · [Phép đối chứng](p0-shared-study.json) · [API, web và XAI](p0-shared-evidence.json) · [Số đo và diễn tập](p0-shared-live.json)

**Hàng đợi và trace** · [B1 và phục hồi trace](p0-queue-report.md) · [API, web và XAI](p0-queue-evidence.json) · [Tải và diễn tập sự cố](p0-queue-live.json) · [Cách chạy](runtime/README.md)

**Các lần trước** · [INVEST, RECOVERY và trace](p0-financial-report.md) · [Bộ tích hợp INVEST](p0-financial-evidence.json) · [Phép đo INVEST](p0-financial-live.json) · [Mở dịch vụ HTTPS, đăng nhập và chạy lại](runtime/README.md) · [Ngữ nghĩa JOB và độ trễ B1](p0-job-report.md) · [Kết quả 16 và 18](p0-job-evidence.json) · [Bằng chứng hạ tầng](p0-job-live.json) · [Câu hỏi sau xác nhận, nguồn và tải Gemini lượt trước](p0-guided-report.md)

## Mã cần có trong Git cục bộ

| Phần | Nhánh nguồn | Bản ghim |
|---|---|---|
| M10, phiên và lịch sử | `feature/frontend-session-history` | `4b88588` |
| M11, giám sát và quản trị | `feature/observability-admin` | `7a73502` |
| M12, hợp đồng bàn giao | `test/integration-acceptance` | `797630a` |
| T032–T033, thẻ dữ kiện và lịch thu thập | `feature/rag-cards-collection` | `11f7ecc` |
| Tối ưu độ trễ | `fix/backend-assessment-latency` | `28f5741` |
| Agent đóng băng | `feature/agent-vn-scope8` | `1e0294e` |

M10–M12 có trong lịch sử T032–T033. Script kiểm tra quan hệ commit, áp phần thay đổi `src` và `tests` theo từng mốc, dừng khi trùng đường dẫn hoặc bản ghép có tệp quản lý bị sửa. Trình lắp kiểm điểm chèn ở giao diện xác minh, dữ liệu và bài kiểm thử, đường tư vấn RAG độc lập và hai hàm tính B1, TreeSHAP tùy chọn. Các tệp bổ sung nằm trong [overlay](overlay). Script không tải commit hoặc model. Khi chuyển sang máy khác cần chuyển cả các đối tượng Git được ghim và dữ liệu replay riêng.

## Chạy lại trên Windows

Dùng Python 3.12, uv, Node theo `frontend/package.json`, PostgreSQL 16 hoặc 18 có `initdb` và `pg_ctl`, Chromium và Firefox tương ứng với Playwright trong lockfile. Các biến `$pg` và `$models` là đường dẫn tuyệt đối tới thư mục chương trình PostgreSQL và thư mục replay nghiên cứu 016 có `reference.json`, `calibration.json`, `run016-B1`, `run016-B3`. Dùng dữ liệu tổng hợp của dự án. Không trỏ tới nghiệp vụ thật.

```powershell
uv run --no-project --python 3.12 python v1/assemble.py
Push-Location -LiteralPath artifacts/runs/app
uv sync --locked --group ml
npm --prefix frontend ci
npm --prefix frontend run typecheck
npm --prefix frontend run test:api
npm --prefix frontend run build
node frontend/tests/check-build.mjs
Pop-Location

$python = (Resolve-Path 'artifacts/runs/app/.venv/Scripts/python.exe').Path
& $python v1/test_assembly.py
& $python v1/verify.py focus --pg-bin $pg --replay $models
& $python v1/verify.py api --pg-bin $pg --replay $models
& $python v1/verify.py browser --pg-bin $pg
& $python v1/verify.py xai --pg-bin $pg --replay $models
```

`focus` kiểm bốn bài nối mới. `api` chạy toàn bộ pytest, đo tải, diễn tập thu hồi và kiểm đủ biên nhận. `browser` khởi động React, OIDC tổng hợp, HTTPS loopback và hai worker ở môi trường test. `xai` chạy trình duyệt với mô hình nghiên cứu ở môi trường replay riêng. `clock` kiểm riêng ranh giới AgentOps. Mỗi lần tạo cụm PostgreSQL tạm trên 127.0.0.1 có SCRAM, đóng sau khi chạy và lưu bằng chứng vào `artifacts/runs/checks`. Không cần khóa Gemini. Không đặt biến xác thực sản xuất.

## Kiểm tra bảng trạng thái

Từ gốc nhánh V1, chạy `node --experimental-strip-types v1/status_report.mjs --check`. Bỏ `--check` khi cần cập nhật hai bảng. Sau khi ghép, `npm --prefix artifacts/runs/app/frontend run test:api` chạy cả kiểm thử nhãn tiếng Việt.

## Đọc và sửa mã

- [Từ điển](overlay/frontend/src/services/statusVi.ts) và [bước áp dụng vào giao diện](status_vi.py) giữ mã gốc cho bộ lọc, chỉ đổi nhãn hiển thị.
- [React](overlay/frontend/src/features/verification/ContextPanel.tsx) bổ sung dữ kiện cho sự việc A trong phiên đang mở. [Bài kiểm trình duyệt](browser-flow.mjs) chạy ở màn hình lớn và nhỏ.
- [Bộ nối cục bộ](overlay/src/phisinglenai/agents/context_bridge.py) nhận câu tiếng Việt và một client đã xác thực, gửi đề xuất chỉ gồm mã. [Kiểm tra ba miền](overlay/tests/integration/test_v1_connected.py) và [thử với B1, B3](overlay/tests/integration/test_v1_model.py) xác nhận hợp đồng với API thật.
- Sửa tệp gốc trong `v1` hoặc đúng nhánh nguồn, sau đó ghim phiên bản mới và chạy lại. Bản sao trong `artifacts/runs/app` chỉ để chạy. Muốn quay lại, dừng ứng dụng thử và chọn lại cây nguồn trước đó. Không thay đổi database hay cờ dịch vụ thật.
- Kết quả Agent và phép đo Gemini nằm ở `feature/agent-vn-scope8@b8692be`, mục `docs/specs/vn-scope82`. Mã sau khóa chỉ thêm hồ sơ đo và công cụ kiểm lại.

Sau khi có đủ bốn thư mục bằng chứng, có thể đối soát bằng `& $python v1/receipts.py $api16 $api18 $browser $xai`. Bốn đối số là các thư mục mới in sau chữ `Evidence` tương ứng với hai lượt API, trình duyệt xác minh và trình duyệt replay. Lệnh kiểm manifest và cập nhật `v1/evidence.json`. Giữ kết quả của từng mốc để so sánh trước khi commit.
