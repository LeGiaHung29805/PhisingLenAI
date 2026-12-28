# Phân công mã nguồn PhisingLenAI

Xem [kế hoạch tích hợp](KE_HOACH_TICH_HOP.md) để đối chiếu mã đã có với các mốc kết nối. [Giám sát và truy vết](GIAM_SAT_VA_TRUY_VET.md) mô tả cách điều tra một lượt, tiêu chí cảnh báo và diễn tập quay lui.

## Backend

Mỗi dòng là một package dưới `src/phisinglenai/`.

| Package | Phần việc |
|---|---|
| [api/](../src/phisinglenai/api/README.md) | HTTP routes và schema theo OpenAPI PhisingLenAI. |
| [orchestrator/](../src/phisinglenai/orchestrator/README.md) | Quản lý phiên, trace, idempotency, snapshot và deadline. |
| [snapshots/](../src/phisinglenai/snapshots/README.md) | Chuẩn hóa URL, đọc DOM và văn bản từ bản chụp. |
| [features/](../src/phisinglenai/features/README.md) | Trích xuất đặc trưng chung cho huấn luyện và suy luận. |
| [assessment/](../src/phisinglenai/assessment/README.md) | Áp dụng luật B0, điều phối suy luận và ghi P1 một lần. |
| [inference/](../src/phisinglenai/inference/README.md) | Nạp bundle được duyệt, hiệu chuẩn, suy luận nhị phân và đa nhãn. |
| [evidence/](../src/phisinglenai/evidence/README.md) | Ánh xạ XAI tới đoạn trích và vị trí trong snapshot. |
| [verification/](../src/phisinglenai/verification/README.md) | Máy trạng thái Gate 2, câu hỏi và dữ kiện tự khai. |
| [agents/](../src/phisinglenai/agents/README.md) | Tư vấn, diễn giải bằng chứng và lời khuyên theo ngân sách LLM. |
| [knowledge/](../src/phisinglenai/knowledge/README.md) | Duyệt, phát hành, truy xuất và thu hồi phiên bản tri thức. |
| [observability/](../src/phisinglenai/observability/README.md) | Trace đã che dữ liệu, chỉ số MLOps và AgentOps. |
| [feedback/](../src/phisinglenai/feedback/README.md) | Thu nhận phản hồi và chuyển sang luồng thẩm định. |

API chuyển yêu cầu nghiệp vụ cho orchestrator. Gate 1 phối hợp snapshots, features, inference và assessment để ghi P1. Gate 2 dùng verification, knowledge và agents để làm rõ dữ kiện và tạo lời khuyên. P2 chạy ở chế độ shadow. Phạm vi của ORC-01 liên engine nằm ngoài orchestrator nội bộ PhisingLenAI. Xem [đặc tả điều phối](specs/v4.1/agents/ENG02_08_Agent_and_Orchestrator_v4.1.docx).

## ML và đánh giá

| Đường dẫn | Nội dung |
|---|---|
| `phisingml/datasets/` | Mã chuẩn bị manifest, xử lý trùng và chia nhóm |
| `data/raw/`, `data/processed/`, `data/splits/` | Dữ liệu nguồn, mẫu đã xử lý và chỉ mục chia tập trên máy |
| `src/phisinglenai/features/` | Cùng một bộ trích xuất cho train và inference |
| **`phisingml/training/`** | **Mã train và calibration** cho các nhánh nhị phân và đa nhãn |
| `phisingml/experiments/` | Cấu hình chạy theo mã thí nghiệm trong tài liệu 06 |
| `artifacts/runs/`, `artifacts/models/` | Manifest từng lần chạy và bundle mô hình trên máy |
| `eval/ml/`, `eval/xai/`, `eval/agents/` | Đo chất lượng mô hình, bằng chứng và hành vi agent |
| `reports/` | Báo cáo đã rà soát để chia sẻ |

Xem [quy trình thực nghiệm](specs/v4.1/ml/ENG02_06_Data_and_ML_Experiment_v4.1.docx) để phân biệt train, calibration, validation và test. Khi bắt đầu một thí nghiệm, thêm cấu hình vào `phisingml/experiments/`, thêm mã fit vào `phisingml/training/` và dùng lại `phisinglenai.features`. Cài môi trường ở gốc dự án bằng `uv sync --locked` để import package này.

## Frontend, kiểm thử và công cụ

| Đường dẫn | Phần việc |
|---|---|
| `frontend/src/app/` | Trang khởi động và bố cục React |
| `frontend/src/features/assessment/` | Luồng nhập URL hoặc snapshot, hiển thị P1 và bằng chứng |
| `frontend/src/features/verification/` | Câu hỏi, xác nhận và lời khuyên |
| `frontend/src/features/admin/` | Quản lý tri thức, mô hình và giám sát |
| `frontend/src/services/` | Client HTTP dùng chung |
| `frontend/src/styles/` | Kiểu chữ, màu và bố cục |
| `tests/api/`, `tests/unit/`, `tests/integration/` | Kiểm thử hợp đồng HTTP, logic độc lập và luồng qua nhiều module |
| `scripts/` | Script phát triển và xử lý lặp lại |

[M4](../frontend/src/features/assessment/README.md) chạy React qua `npm --prefix frontend run dev`. Client gọi `/api` cùng origin. Dùng `npm --prefix frontend run dev:demo` để mở riêng tài liệu v4.1 và Workbench tại cổng 5174, không có proxy API. Bản build tắt `publicDir`. [Kiểm thử trình duyệt](../frontend/tests/test_assessment_browser.py) dùng môi trường cô lập. CI chạy kịch bản này riêng sau khi cài trình duyệt.
