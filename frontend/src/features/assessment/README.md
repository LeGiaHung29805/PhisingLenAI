# React và API Assessment · M4–M10

[T014](../../../../docs/specs/002-hax-postgresql-handover/tasks.md) · [Mục 5 của kế hoạch](../../../../docs/KE_HOACH_TICH_HOP.md) · [Cấu hình OIDC](../../../../docs/CONFIGURATION.md) · [API đang mở](../../../../src/phisinglenai/api/README.md)

## Dùng ứng dụng

1. Chạy API với PostgreSQL đã nâng đến 0010, quyền runtime, JWKS và nhà cung cấp OIDC. Đặt biến công khai trong `frontend/.env`. Từ gốc dự án chạy `npm --prefix frontend ci` rồi `npm --prefix frontend run dev`. Trang `/` là React. Cấu hình phục vụ mặc định báo chưa sẵn sàng phân tích khi chưa cấu hình gói M5 hợp lệ. Vẫn có thể đọc kết quả có sẵn theo quyền.
2. Đăng nhập rồi chọn **Một URL** hoặc **Danh sách**. Từng URL phải bắt đầu bằng `http://` hoặc `https://`. Bỏ mật khẩu, mã xác thực và thông tin cá nhân trước khi gửi. Giao diện che truy vấn và phần sau dấu # khi rời ô nhập. Không mở trang đích. Có thể bổ sung HTML hoặc mã bản chụp của chính mình cho một URL. Nếu HTML vượt 2 MiB, mô hình chỉ dùng URL. Toàn bộ JSON giới hạn 4 MiB. Mỗi mục trong danh sách 1–100 URL tính một lượt.
3. Xem mức rủi ro, phạm vi tính điểm và hành động gợi ý. Nhãn thiếu mô hình hoặc căn cứ được ghi **Chưa đủ căn cứ**. Mở từng E-ID để đối chiếu trích đoạn, nguồn, vị trí và mã bản chụp. Tất cả nội dung được hiển thị dưới dạng chữ. Hướng dẫn tĩnh không gọi Agent hoặc LLM.
4. Lưu **Mã lượt kiểm tra** để tra trong mục **Xem lại** hoặc tải lại `/#/assessments/{id}`. Khi tải lại, ứng dụng xin lại quyền qua phiên SSO và đọc bằng GET. Nếu phiên SSO không còn, cần đăng nhập. Tài khoản khác nhận 404. Mã truy vết gốc thuộc lúc tạo kết quả. Mã của yêu cầu hiện tại thay đổi sau mỗi lần đọc.
5. Nếu không nhận được phản hồi, chọn **Thử lại** trong cùng tab để dùng lại khóa và nội dung. Không tự gửi lại. Khi còn `Retry-After`, nút chờ đủ thời gian. Thay đổi dữ liệu sẽ tạo khóa mới. Khóa, nội dung và access token chỉ ở bộ nhớ. Tải lại hoặc đăng xuất sẽ mất bản nháp chưa nhận kết quả.
6. Khi cần chẩn đoán, SUPPORT hoặc AUDITOR mở `/#/support`, nhập mã truy vết của yêu cầu lỗi. [API](../../../../src/phisinglenai/api/routes/traces.py) kiểm quyền trên máy chủ và ghi `TRACE_READ`. Mã đối chiếu trên màn hình khớp với `app.audit_event.trace_id`. Trace thiếu sự kiện được báo riêng, không coi là thành công.

[Đăng nhập](../../services/session.ts) dùng Authorization Code với PKCE. Chỉ trạng thái chuyển hướng ngắn hạn và mã lượt cần mở được phép đi qua `sessionStorage` trong bước đăng nhập. Đăng xuất xóa phiên ứng dụng, hủy yêu cầu đang chờ và thông báo các thẻ cùng origin. Phiên tại nhà cung cấp do hệ thống định danh quản lý. Đăng nhập thủ công yêu cầu xác thực lại.

Workbench chạy riêng bằng `npm --prefix frontend run dev:demo` tại `http://127.0.0.1:5174/ENG02_Workbench_Demo_2026-12-17.html`. Dữ liệu mô phỏng, HTML demo và tài liệu v4.1 không được sao vào `dist`.

## Xác minh và quản lý dữ liệu

[Xác minh](../verification/README.md) dùng phiên của đúng lượt. [Lịch sử](HistoryPage.tsx) tại `/#/history` phân trang theo thời điểm và UUID. Đọc lại bằng GET, không gọi phân tích lần nữa. Chỉ thấy các lượt mới hơn 30 ngày. Có thể hủy ở hộp thoại trước khi gửi lệnh xóa. Xóa tất cả trả mã tác vụ và theo dõi khi trang đang mở. Bấm **Cập nhật** để đọc lại. Xem [thời hạn và cơ chế khôi phục](../../../../src/phisinglenai/persistence/README.md).

[Tùy chọn](Preferences.tsx) tại `/#/preferences` lưu từng thay đổi theo revision. Chọn ngắn gọn thủ công độc lập với quyền ghi nhớ và đóng góp. Quyền diễn giải ngoài chỉ mở thêm lựa chọn riêng cho một URL. Mặc định vẫn dùng hướng dẫn cục bộ. Chưa tự điều chỉnh theo góp ý.

## Chạy lại nghiệm thu

Dùng Python 3.12, Node.js 22.12 trở lên và `CONTEXT_TEST_DSN` trỏ tới cụm PostgreSQL **tạm** có quyền tạo database và role. Không dùng DB dịch vụ. Nếu không có DSN, kiểm thử PostgreSQL có thể bị bỏ qua. Chạy từ gốc repo theo [CI](../../../../.github/workflows/checks.yml).

```powershell
python scripts/setup_env.py
uv sync --locked --group ml
uv run --locked --group ml pytest -q
npm --prefix frontend ci
npm --prefix frontend run test:api
npm --prefix frontend run typecheck
npm --prefix frontend run build
node frontend/tests/check-build.mjs
node scripts/check_workbench.cjs
node scripts/check_workbench_demo.cjs
node scripts/check_workbench_sync.cjs
node frontend/node_modules/playwright/cli.js install --only-shell chromium firefox
$env:M4_EVIDENCE_DIR = Join-Path ([IO.Path]::GetTempPath()) ("m4-" + [guid]::NewGuid())
uv run --locked --group ml pytest -q --show-capture=no frontend/tests/test_assessment_browser.py
```

[Máy chủ thử](../../../tests/test_assessment_browser.py) tạo chứng thư HTTPS, issuer, khóa, tài khoản và hai tiến trình Uvicorn có pool riêng, dùng chung DB cùng kho bản chụp tạm. Mỗi lần chạy build lại với cấu hình thử ở thư mục tạm. Chỉ ngữ cảnh Playwright ở loopback chấp nhận chứng thư này. [Kịch bản trình duyệt](../../../tests/browser.mjs) chặn kết nối ngoài máy. CI lưu ảnh và `browser.json` trong `m4-postgres-16` và `m4-postgres-18` trong 7 ngày. File JSON chỉ chọn trường cần đối chiếu, gồm mã lượt, P1, E-ID, số hàng, worker, mã truy vết và chuỗi sự kiện đã che.

| Phép thử | Bằng chứng được đối chiếu |
|---|---|
| A bấm gửi hai lần, mất phản hồi sau khi ghi, thử lại trên worker khác và đổi nội dung cùng khóa | Một lượt, một bản chụp, E01 và E02 đúng bản chụp, cùng P1, mã HTTP riêng. Đổi nội dung trả 409 |
| A tải lại, B mở mã A, B gửi cùng URL, đổi tài khoản giữa yêu cầu | Đọc lại bằng GET. B nhận 404, sau đó có mã và bản chụp riêng. Phản hồi cũ không hiện trong phiên mới |
| Tắt B3 rồi tắt cả B1 | B1 kèm lý do B3_UNAVAILABLE. Khi không còn gói phù hợp, 503 có mã truy vết và số hàng không đổi |
| Tra cứu 503, thử bằng USER và ngắt thu thập | SUPPORT thấy bước lỗi và mã audit. USER nhận 403. Mất dữ liệu hiện cảnh báo. [Kiểm thử riêng](../../../../tests/integration/test_trace_detail.py) bao gồm AUDITOR, thu hồi quyền, audit lỗi và trường lạ |
| Trải nghiệm | Chromium và Firefox, 360/390/1024/1440 px, bàn phím, kiểm tra tự động bằng axe, trộn kết quả và lỗi trong danh sách, bản chụp, thiếu bằng chứng, sáu biên P1, 401, 429, dữ liệu sai hợp đồng |

Phạm vi M4 chỉ gồm T014 và tra cứu một trace phục vụ nghiệm thu. Các bài thử dùng mô hình và issuer cách ly. Chưa xác nhận SSO thật, chất lượng ML, XAI đầy đủ, phiên xác minh M7, lịch sử M10 hoặc dashboard M11. Số lượt HTTP trong báo cáo không đại diện cho 26 kịch bản nghiệm thu M12. Khi cần quay lui, dùng lại bản build và API trước M4. Mốc này không thay đổi lược đồ DB.

## Đọc biểu đồ M6

[Biểu đồ](Explanation.tsx) sắp tối đa năm dấu hiệu theo mức ảnh hưởng tuyệt đối, có chữ Tăng/Giảm và cùng trục 0 trong một lượt. Đơn vị là thang nội bộ trước khi quy đổi sang P1. Mở **Cách tính và mốc tham chiếu** để xem số gốc, thang đo và các phần chưa hiển thị. Mã E-ID đưa tiêu điểm bàn phím tới quan sát tương ứng, kể cả trong danh sách. Dấu hiệu thiếu vị trí có lý do riêng. Các mã luật hiện tách khỏi đóng góp của mô hình.

[Kiểm tra dữ liệu](../../services/xai.ts) đối chiếu lược đồ, số đo, mã tham chiếu, tổng và thứ tự trước khi hiển thị. Lượt cũ không có XAI vẫn dùng được. Lượt bị lỗi XAI đã được máy chủ đánh dấu giữ P1. Phản hồi mâu thuẫn bị chặn. Không hiển thị HTML hay tạo liên kết đến trang đã kiểm tra.

[Báo cáo và cách tái lập](../../../../reports/m6-xai.md) dùng hai worker và PostgreSQL tạm. CI bổ sung `M6_TEST_MODELS=1` riêng cho bộ test trình duyệt dùng gói tối giản. Khi kiểm tra riêng với trọng số 016, dùng `M5_REPLAY_ROOT` và có thể bật `M6_TIMING=1` để đo từ lúc bấm tới khi thấy biểu đồ. Các biến này chỉ phục vụ kiểm thử.
