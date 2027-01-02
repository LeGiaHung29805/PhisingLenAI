<h1 align="center">PhisingLenAI</h1>

[Bổ sung T032 và T033 sau M12](reports/cards-collection.md) · [Tiến độ và kiểm thử](docs/specs/002-hax-postgresql-handover/tasks.md)

<p align="center">
  Nhận diện website giả mạo · Giải thích căn cứ · Hướng dẫn kiểm tra an toàn
</p>

<p align="center">
  <strong>Dự án nghiên cứu · Đặc tả v4.1 · Frontend redesign v14</strong>
</p>

<p align="center">
  <a href="PhisingLenAI-frontend-redesign-v14.zip">Tải frontend v14</a> ·
  <a href="docs/specs/v4.1/ENG02_Workbench_Demo_2026-12-17.html">Trang người dùng</a> ·
  <a href="docs/specs/v4.1/ENG02_Admin_Dashboard_2026-12-17.html">Trang quản trị</a> ·
  <a href="reports/handover-acceptance.md">Nghiệm thu M12</a> ·
  <a href="docs/specs/002-hax-postgresql-handover/quickstart.md">Chạy kiểm thử</a> ·
  <a href="docs/OPERATIONS.md">Vận hành và phục hồi</a> ·
  <a href="TREE.md">Bản đồ thư mục</a> ·
  <a href="docs/BAN_GIAO_PHISINGLENAI_2026-12-17/">Bộ bàn giao</a> ·
  <a href="docs/specs/001-phishing-assessment/spec.md">Yêu cầu sản phẩm</a> ·
  <a href="docs/DEVELOPMENT.md">Hướng dẫn phát triển</a> ·
  <a href="CONTRIBUTING.md">Đóng góp</a>
</p>

---

## Giám sát và quản trị M11

Trong ứng dụng React đã đăng nhập, mở **Hướng dẫn → Khu vực vận hành** hoặc `/#/admin`. Máy chủ xác minh vai và kiểm tra phiếu khi đọc dữ liệu riêng tư. Bản HTML v14 bên dưới dùng cho demo.

[Bàn giao và kết quả kiểm thử](reports/m11-monitoring.md) · [Màn hình theo vai](frontend/src/features/admin/README.md) · [Cấp phiếu, theo dõi và xử lý sự cố](src/phisinglenai/observability/README.md) · [Công việc theo đặc tả](docs/specs/002-hax-postgresql-handover/tasks.md)

## Xem giao diện frontend v14

Bản redesign v14 dành cho nhánh `PhuongThao/frontend-redesign`. Hai trang trong bản phát hành là đúng giao diện đã kiểm tra trên localhost.

1. Mở [PhisingLenAI-frontend-redesign-v14.zip](PhisingLenAI-frontend-redesign-v14.zip) và tải file xuống từ GitHub.
2. Giải nén toàn bộ ZIP. Mở `ENG02_Workbench_Demo_2026-12-17.html` để xem trang người dùng và `ENG02_Admin_Dashboard_2026-12-17.html` để xem trang quản trị. File `phishlens-theme.css` cần nằm cùng thư mục.
3. Để thử toàn bộ luồng đồng bộ giữa hai trang, mở terminal trong thư mục đã giải nén, chạy `python -m http.server 5173`, sau đó mở `http://127.0.0.1:5173/ENG02_Workbench_Demo_2026-12-17.html`.

Nếu sử dụng mã nguồn, chạy `npm ci` rồi `npm run dev:demo` trong thư mục `frontend`. Mở `http://127.0.0.1:5174/ENG02_Workbench_Demo_2026-12-17.html`. Mã nguồn hai trang và CSS nằm trong `docs/specs/v4.1/`.

Các chức năng và phạm vi đánh giá HAX của v14 được mô tả trong [báo cáo kiểm tra](docs/specs/v4.1/KET_QUA_KIEM_TRA_BAN_MOI.md).

## Dành cho người tiếp nhận dự án

Bắt đầu với ba tài liệu sau để xem sản phẩm và biết phải làm tiếp ở đâu:

| Mở tài liệu | Bạn sẽ biết gì? |
|---|---|
| **[Frontend v14](PhisingLenAI-frontend-redesign-v14.zip)** | Bản chạy sẵn gồm trang người dùng, trang quản trị và CSS dùng chung |
| **[TREE.md — bản đồ thư mục](TREE.md)** | Từng thư mục dùng để làm gì và nơi cần sửa khi phát triển |
| **[Thư mục bàn giao](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/)** | Toàn bộ bản thử, chức năng user/admin, hướng dẫn backend, PostgreSQL và kết quả kiểm tra |

Trong bộ bàn giao, đọc **[00_DOC_DAU_TIEN.md](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/00_DOC_DAU_TIEN.md)** trước, rồi làm theo **[thứ tự P1/P2](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/01_THU_TU_LAM_P1_P2.md)**. Chức năng được trình bày riêng cho [người dùng](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/02_CHUC_NANG/CHUC_NANG_NGUOI_DUNG.md) và [quản trị viên](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/02_CHUC_NANG/CHUC_NANG_QUAN_TRI.md).

## Giới thiệu

PhisingLenAI nghiên cứu cách phát hiện website giả mạo từ địa chỉ và nội dung trang, đồng thời giải thích những dấu hiệu dẫn đến cảnh báo. Mục tiêu là giúp người dùng hiểu **điều gì đáng chú ý, căn cứ nằm ở đâu và nên kiểm tra lại bằng cách nào**.

Dự án kết hợp đánh giá tự động, bằng chứng từ bản sao trang và các câu hỏi ngắn về tình huống người dùng gặp phải. Phần quản trị được thiết kế để kiểm tra nguồn hướng dẫn, tiếp nhận phản hồi và theo dõi chất lượng hệ thống.

> **Trạng thái hiện tại:** repository có tài liệu thiết kế, prototype tương tác và khung ứng dụng. Prototype sử dụng dữ liệu mô phỏng; chưa cung cấp kết luận an toàn cho website thật.

## Khám phá dự án

| Bạn muốn làm gì? | Bắt đầu ở đâu? |
|---|---|
| Xem luồng người dùng và quản trị | [Prototype mới, câu chữ dễ đọc](docs/specs/v4.1/ENG02_Workbench_Demo_2026-12-17.html) · [Hướng dẫn chạy thử](docs/specs/v4.1/README.md) |
| Tìm đặc tả và task theo mảng | [Danh mục đặc tả](docs/specs/README.md) |
| Hiểu mục tiêu và phạm vi sản phẩm | [Đặc tả chức năng](docs/specs/001-phishing-assessment/spec.md) |
| Tìm công việc cần triển khai | [Kế hoạch](docs/specs/001-phishing-assessment/plan.md) · [Danh sách công việc](docs/specs/001-phishing-assessment/tasks.md) |
| Tìm nơi viết mã | [Bản đồ thư mục TREE.md](TREE.md) · [Trách nhiệm các phần](docs/DEVELOPMENT.md) |
| Tìm hiểu nguồn dữ liệu nghiên cứu | [Danh mục dữ liệu](docs/DATASETS.md) |
| Xem cách các phần kết nối với nhau | [Khám phá kiến trúc](docs/specs/v4.1/ENG02_04_Architecture_Explorer_v4.1.html) · [Hợp đồng API](docs/specs/v4.1/ENG02_OpenAPI_v4.1.json) |

Các file HTML trong repository cần được mở bằng trình duyệt trên máy hoặc qua ứng dụng chạy cục bộ. Khi bấm link trên GitHub, bạn có thể chỉ thấy mã của file HTML.

## Phạm vi và tiến độ

| Thành phần | Hiện trạng |
|---|---|
| Bản thử Workbench | Có luồng nhập dữ liệu, cảnh báo, hỏi đáp, lời khuyên và quản trị bằng dữ liệu giả |
| Tài liệu thiết kế v4.1 | Có yêu cầu sản phẩm, kiến trúc, quy trình xử lý và tiêu chí nghiệm thu |
| Giao diện React | [M4](frontend/src/features/assessment/README.md) đăng nhập OIDC, gửi một URL hoặc danh sách, xem lại bằng mã và đối chiếu bằng chứng trên API |
| Giải thích dự đoán | [M6](reports/m6-xai.md) hiển thị đóng góp có dấu của B1/B3, đối chiếu E-ID với bản chụp và đọc lại cùng P1 |
| Xác minh theo phiên | [M7](reports/m7-verification.md) nối hỏi đáp và dữ kiện P0 với PostgreSQL, có sửa, rút, xóa và khôi phục lệnh dọn. [M10](reports/m10-session-history.md) nối giao diện xác minh, lịch sử 30 ngày, tùy chọn và góp ý theo căn cứ |
| Quản lý tri thức | [M8](reports/m8-knowledge.md) kiểm nguồn, tách người soạn và người duyệt, phát hành đồng thời hướng dẫn và câu hỏi. Có thu hồi, quay lui và tra cứu theo phiên |
| Tư vấn theo ngữ cảnh | [M9](reports/m9-agent.md) chọn câu theo luật và đưa hướng dẫn đã duyệt. Đầu nối diễn giải mặc định tắt. [Vận hành](src/phisinglenai/agents/README.md) |
| Kiểm thử RAG ngoại tuyến | [Kho 29 snapshot gốc](data/raw/agent-vn/v1-sources/README.md) · [Kiểm SHA-256 và chấm lại ba tiêu chí của Agent V1](eval/agents/v1_quality/README.md) bằng `--bundled`. Không cần khóa API |
| Phần xử lý FastAPI | Có [API assessment, probe, tra cứu trace và quản trị phiên bản](src/phisinglenai/api/README.md). [M5](src/phisinglenai/inference/README.md) đã kiểm chứng trọng số thật trên DB tạm. Mặc định chưa bật model |
| Huấn luyện và đánh giá mô hình | Có cấu trúc thư mục và kế hoạch nghiên cứu; chưa có kết quả huấn luyện trong repository |
| Lưu trữ, đăng nhập và kiểm tra quyền | Có [migration và pool PostgreSQL](src/phisinglenai/persistence/README.md), xác thực access token và kiểm quyền trên server. Cần cấu hình nhà cung cấp OIDC thật trước khi sử dụng |

Luồng sử dụng được thiết kế theo năm bước:

**Nhập đường dẫn → Xem dấu hiệu → Chọn xác minh → Trả lời thêm → Nhận hướng dẫn.**

Người dùng có thể bỏ qua phần hỏi đáp. Kết quả đánh giá ban đầu phải được giữ nguyên; thông tin bổ sung chỉ giúp chọn hướng dẫn phù hợp.

## Bắt đầu sau khi clone

### Xem nhanh prototype

Mở file sau bằng trình duyệt:

```text
docs/specs/v4.1/ENG02_Workbench_Demo_2026-12-17.html
```

Chọn một tình huống mẫu để xem thử. Cách này không cần cài thư viện, chạy API hoặc cung cấp khóa dịch vụ. Chỉ dùng dữ liệu giả. Khi chạy qua cùng máy chủ cục bộ, lịch sử, tùy chọn và phản hồi được đồng bộ trong phiên trình duyệt.

### Chạy ứng dụng React và API

**Cần có:** Python 3.12 hoặc 3.13, công cụ `uv`, Node.js từ 22.12 và npm.

Từ thư mục gốc dự án, mở hai terminal.

**Terminal 1 — phần xử lý**

```powershell
python scripts/setup_env.py
uv sync --locked
uv run --env-file .env uvicorn phisinglenai.api.main:app --no-access-log --reload
```

**Terminal 2 — giao diện**

```powershell
cd frontend
npm ci
npm run dev
```

Mở địa chỉ Vite in trong terminal, mặc định là `http://localhost:5173`. Trang đầu mở React. Cấu hình [OIDC và quyền theo tài khoản](docs/CONFIGURATION.md) để gọi API nghiệp vụ. Khi chưa cấu hình gói B1 và tri thức hợp lệ, `ready` trả 503. Có thể [chạy bộ kiểm tra M4](frontend/src/features/assessment/README.md) với PostgreSQL tạm và bộ dự đoán biệt lập. Workbench chỉ chạy ở lối demo riêng.

Kiểm tra phần xử lý tại `http://127.0.0.1:8000/api/v1/phishing/health`. Kết quả mong đợi:

```json
{"status":"ok"}
```

Script chuẩn bị môi trường giữ nguyên các file cấu hình đã có. Xem [hướng dẫn cấu hình](docs/CONFIGURATION.md) khi cần đổi cổng hoặc địa chỉ kết nối. Không đưa mật khẩu hay khóa dịch vụ vào mã nguồn.

## Cấu trúc repository

```text
PhisingLenAI/
├── frontend/          # Giao diện React, TypeScript và Vite
├── src/phisinglenai/  # API, xử lý trang, đánh giá, hỏi đáp và quản trị
├── phisingml/         # Chuẩn bị dữ liệu, huấn luyện và thực nghiệm
├── TREE.md            # Giải thích mục đích từng thư mục
├── docs/              # Tài liệu sản phẩm, kiến trúc và prototype
│   ├── specs/         # Các bộ đặc tả 001, 002 và v4.1
│   └── BAN_GIAO_PHISINGLENAI_2026-12-17/ # Gói dành cho người tiếp nhận
├── tests/             # Kiểm thử phần mềm
├── eval/              # Đánh giá mô hình, căn cứ và phần hỏi đáp
├── data/              # Dữ liệu nghiên cứu trên máy
├── artifacts/         # Kết quả chạy và các gói mô hình trên máy
└── scripts/           # Công cụ chuẩn bị môi trường và phát triển
```

Dữ liệu nghiên cứu và các gói mô hình được quản lý riêng, không mặc nhiên đi kèm repository. Tra [hướng dẫn phát triển](docs/DEVELOPMENT.md) để biết trách nhiệm của từng phần.

## Tài liệu thiết kế

| Nhóm | Tài liệu |
|---|---|
| Sản phẩm | [Yêu cầu sản phẩm](docs/prd/ENG02_01_PRD_v4.1.docx) · [Kế hoạch khởi tạo](docs/prd/ENG02_02_PID_v4.1.docx) |
| Chức năng và kiến trúc | [Chức năng, quy tắc xử lý](docs/specs/v4.1/ENG02_03_Core_Features_and_Protocol_v4.1.docx) · [Tổng quan kiến trúc](docs/specs/v4.1/ENG02_04_Architecture_v4.1.html) · [Luồng giao diện](docs/specs/v4.1/ENG02_05_UI_Workflow_v4.1.html) |
| Dữ liệu và giải thích | [Dữ liệu, thực nghiệm](docs/specs/v4.1/ml/ENG02_06_Data_and_ML_Experiment_v4.1.docx) · [Giải thích và bằng chứng](docs/specs/v4.1/ml/ENG02_07_XAI_and_Evidence_v4.1.docx) |
| Hỏi đáp và điều phối | [Thiết kế điều phối](docs/specs/v4.1/agents/ENG02_08_Agent_and_Orchestrator_v4.1.docx) |
| Theo dõi và nghiệm thu | [Theo dõi mô hình](docs/specs/v4.1/operations/ENG02_09_MLOps_and_Monitoring_v4.1.docx) · [Đánh giá phần hỏi đáp](docs/specs/v4.1/operations/ENG02_10_AgentOps_and_Evaluation_v4.1.docx) · [Kiểm thử và nghiệm thu](docs/specs/v4.1/acceptance/ENG02_11_Testing_and_Acceptance_v4.1.docx) |

Các chỉ tiêu chất lượng và tốc độ trong bộ thiết kế là mục tiêu cần kiểm chứng, không phải số đo đã đạt.

## Kiểm tra trước khi mở pull request

Chạy từ thư mục gốc:

```powershell
uv run --locked pytest
```

Sau đó kiểm tra giao diện:

```powershell
cd frontend
npm ci
npm run build
```

Quy trình tự động trong repository cũng chạy kiểm tra Python và build giao diện khi có thay đổi được đẩy lên hoặc có pull request.

## Đóng góp và tiếp nối

Bắt đầu với [CONTRIBUTING.md](CONTRIBUTING.md), chọn công việc trong [danh sách triển khai](docs/specs/001-phishing-assessment/tasks.md), rồi đối chiếu [nguyên tắc dự án](.specify/memory/constitution.md).

Mỗi thay đổi nên nêu rõ hành vi được bổ sung hoặc sửa, tài liệu liên quan và cách kiểm tra. Với dữ liệu nghiên cứu, ghi nguồn, phiên bản và quyền sử dụng; với kết quả đánh giá, ghi đủ điều kiện để người khác chạy lại.

Dự án có sẵn Spec Kit trong `.agents/skills/` và `.specify/` để tổ chức yêu cầu, thiết kế và công việc. Hướng dẫn sử dụng nằm trong [tài liệu đóng góp](CONTRIBUTING.md#dùng-spec-kit).

## Đặc tả và bàn giao

Toàn bộ đặc tả chính nằm trong [docs/specs](docs/specs/README.md), gồm bộ 001, bộ 002 và v4.1. Người tiếp nhận bắt đầu ở [bộ bàn giao](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/00_DOC_DAU_TIEN.md) và [thứ tự P1/P2](docs/BAN_GIAO_PHISINGLENAI_2026-12-17/01_THU_TU_LAM_P1_P2.md).
