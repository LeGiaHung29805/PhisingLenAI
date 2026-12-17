> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# PhisingLenAI

Bộ đặc tả v4.1 ThreeStages. [Bản thử mới, câu chữ dễ đọc](../01_PROTOTYPE/ENG02_Workbench_Demo_2026-12-17.html) · [Mở Workbench ngoại tuyến](../01_PROTOTYPE/ENG02_Workbench_v4.1.html) · [Hướng dẫn chạy thử](docs/specs/v4.1/README.md)

[Đóng góp lần đầu](CONTRIBUTING.md) · [Đặc tả sản phẩm](specs/001-phishing-assessment/spec.md) · [Đầu việc theo chức năng](specs/001-phishing-assessment/tasks.md) · [Cấu hình môi trường](docs/CONFIGURATION.md)

## Tài liệu thiết kế

- [Yêu cầu sản phẩm (PRD)](docs/prd/ENG02_01_PRD_v4.1.docx)
- [Tài liệu khởi tạo dự án (PID)](docs/prd/ENG02_02_PID_v4.1.docx)
- [Chức năng và giao thức](docs/specs/v4.1/ENG02_03_Core_Features_and_Protocol_v4.1.docx)
- [Khám phá kiến trúc](docs/specs/v4.1/ENG02_04_Architecture_Explorer_v4.1.html)
- [Tổng quan kiến trúc](docs/specs/v4.1/ENG02_04_Architecture_v4.1.html)
- [Luồng giao diện](docs/specs/v4.1/ENG02_05_UI_Workflow_v4.1.html)
- [Dữ liệu và thực nghiệm ML](docs/specs/v4.1/ml/ENG02_06_Data_and_ML_Experiment_v4.1.docx)
- [XAI và bằng chứng](docs/specs/v4.1/ml/ENG02_07_XAI_and_Evidence_v4.1.docx)
- [Agent và điều phối](docs/specs/v4.1/agents/ENG02_08_Agent_and_Orchestrator_v4.1.docx)
- [MLOps và giám sát](docs/specs/v4.1/operations/ENG02_09_MLOps_and_Monitoring_v4.1.docx)
- [AgentOps và đánh giá](docs/specs/v4.1/operations/ENG02_10_AgentOps_and_Evaluation_v4.1.docx)
- [Kiểm thử và nghiệm thu](docs/specs/v4.1/acceptance/ENG02_11_Testing_and_Acceptance_v4.1.docx)
- [Hợp đồng OpenAPI](docs/specs/v4.1/ENG02_OpenAPI_v4.1.json)

## Bắt đầu sau khi clone

Dùng Python 3.12 hoặc 3.13, uv và Node.js 22.12 trở lên. Mở hai terminal từ thư mục gốc.

**Terminal 1 · API**

```sh
python -m venv .venv
python scripts/setup_env.py
uv sync --locked
uv run --env-file .env uvicorn phisinglenai.api.main:app --reload
```

**Terminal 2 · React + TypeScript + Vite**

```sh
cd frontend
npm ci
npm run dev
```

Mở địa chỉ Vite in trong terminal (mặc định `http://localhost:5173`). Trang đầu kiểm tra kết nối API và mở Workbench, sơ đồ kiến trúc hoặc OpenAPI. Backend hiện cung cấp `GET /api/v1/phishing/health`. Workbench là bản mô phỏng ngoại tuyến v4.1. Các module phân tích và huấn luyện là khung để nhóm triển khai.

## Viết code ở đâu?

| Công việc | Thư mục |
|---|---|
| HTTP API và điều phối phiên đánh giá | `src/phisinglenai/api/`, `src/phisinglenai/orchestrator/` |
| Đọc snapshot, trích đặc trưng và suy luận P1 | `src/phisinglenai/snapshots/`, `features/`, `inference/`, `assessment/` trong cùng package |
| XAI, xác minh, diễn giải và tri thức | `src/phisinglenai/evidence/`, `verification/`, `agents/`, `knowledge/` trong cùng package |
| **Huấn luyện ML** | **`phisingml/training/`** cho mã train, `phisingml/experiments/` cho cấu hình, `phisingml/datasets/` cho mã chuẩn bị dữ liệu |
| Giao diện người dùng và quản trị | `frontend/src/features/` |
| Chất lượng ML/XAI/agent và kiểm thử phần mềm | `eval/`, `tests/` |

[Bản đồ module và trách nhiệm từng thư mục](docs/DEVELOPMENT.md)

## Kiểm tra trước khi mở pull request

```sh
uv run --locked pytest
cd frontend
npm ci
npm run build
```

## Spec Kit trong Codex

Từ thư mục dự án, gọi `$speckit-constitution` để lập nguyên tắc dự án. Khi đặc tả một tính năng bằng `$speckit-specify`, dẫn đường dẫn tài liệu PhisingLenAI liên quan ở trên. Các skill nằm trong `.agents/skills/`, còn mẫu và script PowerShell nằm trong `.specify/`.

## Bàn giao prototype, HAX và backend

Đọc [tài liệu bàn giao tập trung](../03_BACKEND/HANDOVER.md) để xem từng chức năng user/admin, đối chiếu 18 HAX, backend, schema PostgreSQL và dataset mẫu. [Đầu việc P1/P2](../03_BACKEND/tasks.md) · [Cách chạy và kiểm chứng](../05_CACH_CHAY/quickstart.md).
