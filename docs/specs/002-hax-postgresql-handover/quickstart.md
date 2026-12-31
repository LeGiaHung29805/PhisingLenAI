# Chạy và kiểm chứng bàn giao M12

[Tiến độ](tasks.md) · [Biên bản](../../../reports/handover-acceptance.md) · [Vận hành](../../OPERATIONS.md) · [Cấu hình](../../CONFIGURATION.md)

## Chuẩn bị ở gốc repo

Dùng Python 3.12, uv, Node 22.12 trở lên và PostgreSQL dùng một lần. Tạo môi trường local mới. Khi đã có file cấu hình riêng, kiểm tra trước khi chạy script thiết lập. Không in thông tin đăng nhập ra log.

```powershell
python scripts/setup_env.py
uv sync --locked --group ml
npm --prefix frontend ci
npm --prefix frontend run test:api
npm --prefix frontend run build
node scripts/check_workbench.cjs
node scripts/sync_workbench_dataset.cjs
node scripts/check_workbench_demo.cjs
node scripts/check_workbench_sync.cjs
node frontend/tests/check-build.mjs
```

## SQL bàn giao độc lập

Dùng DB trống có tên mới và psql tương thích, với xác thực do máy quản lý. Dừng nếu `createdb` thất bại. Không áp bộ SQL này lên DB chạy ứng dụng. [Bài kiểm](../../../tests/integration/test_handover.py) thực thi cùng ba file qua psycopg và kiểm số hàng sau rollback.

```powershell
createdb phisinglenai_handover
psql -X -v ON_ERROR_STOP=1 -d phisinglenai_handover -f docs/specs/002-hax-postgresql-handover/database/001_schema.sql
psql -X -v ON_ERROR_STOP=1 -d phisinglenai_handover -f docs/specs/002-hax-postgresql-handover/database/002_seed.sql
psql -X -v ON_ERROR_STOP=1 -d phisinglenai_handover -f docs/specs/002-hax-postgresql-handover/database/003_assertions.sql
```

Kỳ vọng 32 bảng trong app+research; 6 samples, 42 annotation, 26 scenario. Assertions tạo operational rows trong transaction rồi ROLLBACK: xác nhận chặn sửa P1, xác suất ngoài miền, evidence sai snapshot, reservation trùng, claim gửi lần hai, tự duyệt; xóa assessment giữ budget. Assertions không triển khai hoặc kiểm API/auth/đa worker.

Đọc scenario:

```sql
SELECT id,p1_fixture,expected_route,expected_turn_limit,expected_p2,expected
FROM research.scenario ORDER BY id;
```

## Kiểm thử API, DB, Agent và quản trị

Cấp `CONTEXT_TEST_DSN` trỏ tới DB bảo trì của cụm tạm, có quyền tạo DB và role. Không trỏ vào DB vận hành. Đặt `PG_TEST_BIN` trỏ tới thư mục chứa pg_dump và pg_restore cùng phiên bản hoặc `PG_TEST_CONTAINER` của dịch vụ CI. Thiếu cả hai thì một số bài phục hồi dùng bản sao template cục bộ. Dùng thư mục kết quả trống mỗi lần. Không đặt biến thử model riêng trong lượt mặc định.

```powershell
$env:M12_EVIDENCE_DIR = "artifacts/runs/m12/" + [guid]::NewGuid().ToString("N")
$env:M11_EVIDENCE_DIR = $env:M12_EVIDENCE_DIR
uv run --locked --group ml pytest -q --show-capture=no tests
if ($LASTEXITCODE -ne 0) { throw "pytest failed" }
uv run --locked --group ml python -m scripts.verify_handover $env:M12_EVIDENCE_DIR
uv run --locked --group ml python -m eval.agents.evaluate
```

[Kiểm bằng chứng](../../../scripts/verify_handover.py) đòi đủ 26 ca, 60 thao tác có 2xx, cửa sổ trace và tra cứu đúng phạm vi. [T032–T033](../../../reports/cards-collection.md) có kiểm tra vai, đồng ý, thu hồi và lịch thu thập. Chỉ dùng bằng chứng của lượt pytest đã qua toàn bộ. Cụm thử thiếu quyền hoặc bị skip không đủ căn cứ nghiệm thu.

## Giao diện qua hai tiến trình API

Cài Chromium và Firefox của Playwright khi chưa có. Trên Linux thêm `--with-deps` nếu thiếu thư viện hệ thống. Dùng OIDC và tài khoản tổng hợp của bộ thử. Không cần token thật. Không trộn thư mục bằng chứng của pytest backend vào lượt UI.

```powershell
Remove-Item Env:M12_EVIDENCE_DIR -ErrorAction SilentlyContinue
Remove-Item Env:M11_EVIDENCE_DIR -ErrorAction SilentlyContinue
node frontend/node_modules/playwright/cli.js install --only-shell chromium firefox
$env:M4_EVIDENCE_DIR = "artifacts/runs/m12/ui"
uv run --locked --group ml pytest -q --show-capture=no frontend/tests/test_assessment_browser.py frontend/tests/test_admin_browser.py
$env:M4_EVIDENCE_DIR = "artifacts/runs/m12/fixture"
$env:M6_TEST_MODELS = "1"
uv run --locked --group ml pytest -q --show-capture=no frontend/tests/test_assessment_browser.py
Remove-Item Env:M6_TEST_MODELS
```

Thử thủ công với NVDA hoặc VoiceOver trên máy thử. Kiểm mô tả trước khi nhập, thứ tự focus, cảnh báo, nút bỏ qua, sửa và rút ngữ cảnh, đọc lại câu đang chờ, thông báo bản mới, nguồn bị thu hồi và lỗi 409/410. Kiểm cạnh 360 px và bàn phím. Ghi hệ điều hành, trình duyệt, trình đọc, phiên bản và quan sát thực tế. axe và cây ARIA chỉ hỗ trợ tìm lỗi.

## Hai phép thử tùy chọn, độc lập nhau

- Khi có bộ 016 nội bộ **RESEARCH_ONLY** đã khóa, trỏ `M5_REPLAY_ROOT` đến thư mục chỉ đọc ngoài repo. Dùng 12 cặp tổng hợp. Đặt lại `M4_EVIDENCE_DIR`, `M11_EVIDENCE_DIR` và `M12_EVIDENCE_DIR` vào thư mục riêng. Chạy `uv run --locked --group ml pytest -q --show-capture=no tests/integration/test_model_replay.py frontend/tests/test_assessment_browser.py`. Bật `$env:M12_BURST = "1"` cho `uv run --locked --group ml pytest -q --show-capture=no tests/integration/test_replay_burst.py` trong một thư mục kết quả khác. Kiểm `burst.json`. Thử ngắn, mỗi tuyến 12 lần làm nóng và 60 lần ở mỗi mức 1/10/30. Không mở tập test cuối.
- Khi được phép gọi dịch vụ ngoài, mở shell thử riêng với `CONTEXT_TEST_DSN` và `M12_EVIDENCE_DIR` mới. Chỉ đặt `$env:M12_LIVE_SYNTHETIC = "1"` trong shell này. Chạy `uv run --locked --group ml pytest -q -s --show-capture=no tests/integration/test_gemini_handover.py` ở terminal tương tác hỗ trợ nhập ẩn. Nhập khóa khi có lời nhắc, không dán vào dòng lệnh, log hoặc file. Gỡ biến bật thử sau khi chạy. Phát sinh tối đa một yêu cầu chọn kiểu trình bày và một yêu cầu batch embedding, có thể tính phí. Không dùng dữ liệu người thật. Không bật trong CI.

## Đo lần đọc đầu sau thu hồi

Trong shell thử riêng có `CONTEXT_TEST_DSN`, đặt `M12_EVIDENCE_DIR` vào thư mục mới và `$env:M12_REVOKE_DRILL = "1"`. Chạy `uv run --locked --group ml pytest -q --show-capture=no tests/integration/test_revocation_drill.py` rồi gỡ biến bật thử. Hai worker đổi vai luân phiên. Đọc `revocation.json` để kiểm thời gian HTTP sau xác nhận thu hồi và số lần chặn ngay ở lần đọc đầu.

## Chạy ứng dụng

Theo [quy trình triển khai](../../OPERATIONS.md) cho DB riêng đã migrate tới 0012 với runtime hạn chế. Mở `npm --prefix frontend run dev` khi đã có cấu hình đăng nhập. Xem [luồng React](../../../frontend/src/features/assessment/README.md) và [giám sát](../../../src/phisinglenai/observability/README.md). Để kiểm prototype độc lập, dùng `npm --prefix frontend run dev:demo` và mở `http://127.0.0.1:5174/ENG02_Workbench_Demo_2026-12-17.html`. Dữ liệu demo độc lập với API.
