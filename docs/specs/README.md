# Danh mục đặc tả PhisingLenAI

Chọn mảng theo **đầu ra cần nghiệm thu**. Mỗi mục lục dẫn tới các task hiện có và tài liệu kỹ thuật liên quan. Khi tiếp tục việc cũ, mở đúng bộ nguồn và cập nhật tại chỗ.

| Mảng | Tìm ở đây khi cần | Ví dụ đầu ra |
|---|---|---|
| [Workspace](workspace/README.md) | Môi trường, công cụ chung, dữ liệu trình diễn | Khởi động được từ một checkout mới |
| [Frontend](frontend/README.md) | Màn hình, trạng thái, thao tác, khả năng tiếp cận | Hiển thị kết quả và lý do thiếu dữ liệu |
| [Backend](backend/README.md) | API, PostgreSQL, quyền, phiên, tích hợp suy luận | Lưu P1 một lần và đọc lại đúng phiên |
| [Training](training/README.md) | Dataset, feature, mô hình, thực nghiệm, XAI | Chia tập tái lập được, báo cáo so sánh B1/B2/B3 |
| [Agent](agent/README.md) | Chọn câu hỏi, điều kiện dừng, lời khuyên và đánh giá hội thoại | Tư vấn có căn cứ khi thiếu thông tin |
| [RAG](rag/README.md) | Nguồn tri thức, lập chỉ mục, truy xuất, thu hồi | Nguồn bị thu hồi biến mất khỏi kết quả và cache |
| [Operations](operations/README.md) | Giám sát, kiểm thử tích hợp, phát hành và khôi phục | Biên bản nghiệm thu có bằng chứng |

## Các bộ dùng chung

| Bộ | Đặc tả | Kế hoạch | Công việc | Cách dùng |
|---|---|---|---|---|
| 001 · Đánh giá phishing | [Spec](001-phishing-assessment/spec.md) | [Plan](001-phishing-assessment/plan.md) | [Tasks](001-phishing-assessment/tasks.md) | Tra yêu cầu nền, các luồng chính và [mô hình dữ liệu](001-phishing-assessment/data-model.md) |
| 002 · HAX và PostgreSQL | [Spec](002-hax-postgresql-handover/spec.md) | [Plan](002-hax-postgresql-handover/plan.md) | [Tasks](002-hax-postgresql-handover/tasks.md) | Tiếp tục [bàn giao](002-hax-postgresql-handover/HANDOVER.md), [hợp đồng API](002-hax-postgresql-handover/contracts/api.md) và [kiểm tra](002-hax-postgresql-handover/quickstart.md) |
| v4.1 · Thiết kế gốc | [Mục lục](v4.1/README.md) | [Kiến trúc](v4.1/ENG02_04_Architecture_Explorer_v4.1.html) | [Workbench](v4.1/ENG02_Workbench_Demo_2026-12-17.html) | Tra thiết kế, prototype và tiêu chí gốc |

Khi nhận bàn giao, đọc [hướng dẫn đầu tiên](../BAN_GIAO_PHISINGLENAI_2026-12-17/00_DOC_DAU_TIEN.md) và [thứ tự P1/P2](../BAN_GIAO_PHISINGLENAI_2026-12-17/01_THU_TU_LAM_P1_P2.md). Bản chép trong gói bàn giao phục vụ mở độc lập. Khi hành vi thay đổi, cập nhật nguồn chính, kiểm lại prototype hoặc SQL liên quan rồi tạo lại gói bằng `python scripts/build_handover_package.py`.

## Các bộ tích hợp và kiểm chứng

| Thư mục | Nội dung | Nên đọc khi nào? |
|---|---|---|
| [004-frontend-backend-integration](004-frontend-backend-integration/spec.md) | Kết nối giao diện, đánh giá, xác minh, lịch sử và quản trị | Khi đối chiếu bản đã tích hợp với bản thử V1 và nghiệm thu liên thông |
| [005-mira-agent](005-mira-agent/spec.md) | 8 phần việc Mira, [pipeline](005-mira-agent/01-flow/pipeline.md), [6 phần kho tri thức](005-mira-agent/05-knowledge/spec.md), [sổ duyệt nguồn](005-mira-agent/05-knowledge/01-sources/review.md) | Khi thiết kế hoặc kiểm thử cách Mira hỏi, hướng dẫn, sửa dữ kiện và truy hồi tri thức |
| [005-agent-evaluation](005-agent-evaluation/spec.md) | 8 đặc tả cải thiện Agent V1, giao thức đánh giá và [báo cáo đã đo](005-agent-evaluation/report.md) | Khi sửa hiểu ngữ cảnh, tư vấn, RAG, câu hỏi lặp hoặc [chạy lại eval](../../eval/agents/v1_quality/README.md) |
| [VN-SCOPE-8](vn-scope8/spec.md) | Thử sửa và rút ngữ cảnh, phân luồng Gemini, hành động và bằng chứng | Khi xem kết quả 240 nhóm hoặc sửa lỗi P0 của Agent |
| [VN-SCOPE-8.1](vn-scope81/spec.md) | Xử lý 65 ca, tám bước RAG, đối chứng Gemini và rà lỗi theo nguyên nhân | Khi kiểm tra phiên bản mới hoặc đọc phân tích 240 nhóm |
| [003-agent-orchestrator-monitoring](003-agent-orchestrator-monitoring/spec.md) | Điều phối sau ML, Agent, RAG, LLM, guardrail, prompt injection và phân quyền quản trị | Khi thiết kế xác minh, [đánh giá chất lượng](003-agent-orchestrator-monitoring/05-evaluation/spec.md), [điều tra trace](003-agent-orchestrator-monitoring/06-monitoring/spec.md) hoặc [nghiệm thu](003-agent-orchestrator-monitoring/08-acceptance/spec.md) |
| [006-mira-kb-hax](006-mira-kb-hax/spec.md) | Bộ đối chứng 12 câu đã khóa, [18 HAX](006-mira-kb-hax/07-hax/spec.md) và vòng đánh giá tham khảo FIN19, Vetra | Khi bàn giao sửa Agent, tách trace khỏi giao diện hoặc [chạy eval](006-mira-kb-hax/09-eval/spec.md) |

## Đặt spec mới ở đâu?

1. **Tra trước khi tạo.** Nếu chỉ làm rõ yêu cầu hoặc bổ sung ca kiểm tra cho mốc đã có, sửa bộ đó. Nếu có đầu ra nghiệm thu độc lập, chọn mảng và tạo `docs/specs/<mảng>/<NNN>-<tên-ngắn>/`. Giữ `docs/specs/` là gốc duy nhất.
2. **Đánh số riêng cho từng mảng.** Lấy số lớn nhất trong các thư mục `NNN-*` ngay dưới mảng cộng một, bắt đầu từ `001`. Hai bộ dùng chung ở trên giữ nguyên đường dẫn. Mã mốc ổn định khi đổi ưu tiên hay tên nhánh. Ví dụ `training/001-ml-ablation-selection` và `frontend/001-assessment-result` có thể cùng tồn tại.
3. **Chọn một nơi chịu trách nhiệm.** Với tính năng liên mảng, ghi yêu cầu chung tại một nơi, dẫn sang hợp đồng và task liên quan. Ví dụ RAG kiểm nguồn còn hiệu lực, Agent quyết định cách trả lời khi không tìm thấy nguồn, Frontend hiển thị trạng thái đó. Chỉ tách spec khi từng phần có thể nghiệm thu riêng.
4. **Dẫn task đủ nghĩa.** Ghi `training/001-ml-ablation-selection/T001` với mốc mới. Với bộ cũ, ghi `001-phishing-assessment/T013` hoặc `002-hax-postgresql-handover/T013`. Hai mã này lần lượt chỉ chuẩn bị dữ liệu và API đánh giá.
5. **Cập nhật mục lục.** Thêm hàng vào README của mảng với mã, liên kết Spec/Plan/Tasks đã có, đầu ra, phụ thuộc và trạng thái. Ghi rõ dự thảo, đang làm hoặc đã kiểm kèm bằng chứng. Cập nhật trang này khi thêm mảng hoặc thay đổi luồng chung.

## Viết một mốc có thể kiểm chứng

| Tệp trong mốc | Nội dung |
|---|---|
| `spec.md` | Mục tiêu, người dùng, phạm vi, tình huống theo ưu tiên, cách kiểm độc lập, ca biên, yêu cầu FR và tiêu chí thành công SC đo được |
| `plan.md` | Phương án, phụ thuộc, thứ tự tích hợp, tệp dự kiến sửa, cách kiểm chứng và rủi ro |
| `tasks.md` | Nhóm theo giai đoạn và câu chuyện người dùng. Mỗi dòng có checkbox, mã T duy nhất trong mốc, hành động, đường dẫn và điều kiện hoàn thành |
| `research.md`, `data-model.md`, `contracts/` | Khi cần lưu quyết định, schema hoặc hợp đồng giữa các mảng |
| `quickstart.md`, `checklists/`, `samples/` | Khi có bước chạy lại, danh sách kiểm hoặc fixture được phép chia sẻ |

Ở đầu mỗi tài liệu, ghi mảng, mã, trạng thái và liên kết về mục lục mảng cùng các tệp liên quan. Phân biệt kết quả dự kiến với kết quả đã đo. Ví dụ minh họa cho một yêu cầu về chia tập:

- **US1** — Người huấn luyện cần kiểm được miền nào thuộc từng tập trước khi fit.
- **FR-001** — Dừng trước khi fit nếu một nhóm miền xuất hiện ở nhiều tập.
- **SC-001** — Fixture hợp lệ có 0 nhóm giao nhau. Fixture trùng bị chặn và chỉ ra nhóm vi phạm.
- **T001 [US1]** — Kiểm hai fixture trong `tests/unit/test_split.py` và đối chiếu kết quả với SC-001.

Xem [cách chọn thư mục trong Spec Kit](../../CONTRIBUTING.md) trước khi tạo hoặc tiếp tục một mốc.
