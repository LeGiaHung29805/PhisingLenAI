# Đặc tả PhisingLenAI

Đây là **thư mục đặc tả chính duy nhất của dự án**. Các bộ tài liệu nằm cạnh nhau để thuận tiện tìm kiếm và tiếp tục công việc.

| Thư mục | Nội dung | Nên đọc khi nào? |
|---|---|---|
| [001-phishing-assessment](001-phishing-assessment/spec.md) | Yêu cầu ban đầu, kế hoạch và công việc nền tảng | Khi cần hiểu phạm vi ban đầu và các quyết định cốt lõi |
| [002-hax-postgresql-handover](002-hax-postgresql-handover/HANDOVER.md) | Rà 18 HAX, chức năng user/admin, hướng dẫn backend, PostgreSQL và công việc triển khai | Khi tiếp nhận phần prototype và xây ứng dụng thật |
| [004-frontend-backend-integration](004-frontend-backend-integration/spec.md) | Kết nối giao diện, đánh giá, xác minh, lịch sử và quản trị | Khi đối chiếu bản đã tích hợp với bản thử V1 và nghiệm thu liên thông |
| [005-mira-agent](005-mira-agent/spec.md) | 8 phần việc Mira, [pipeline](005-mira-agent/01-flow/pipeline.md), [6 phần kho tri thức](005-mira-agent/05-knowledge/spec.md), [sổ duyệt nguồn](005-mira-agent/05-knowledge/01-sources/review.md) | Khi thiết kế hoặc kiểm thử cách Mira hỏi, hướng dẫn, sửa dữ kiện và truy hồi tri thức |
| [005-agent-evaluation](005-agent-evaluation/spec.md) | 8 đặc tả cải thiện Agent V1, giao thức đánh giá và [báo cáo đã đo](005-agent-evaluation/report.md) | Khi sửa hiểu ngữ cảnh, tư vấn, RAG, câu hỏi lặp hoặc [chạy lại eval](../../eval/agents/v1_quality/README.md) |
| [VN-SCOPE-8](vn-scope8/spec.md) | Thử sửa và rút ngữ cảnh, phân luồng Gemini, hành động và bằng chứng | Khi xem kết quả 240 nhóm hoặc sửa lỗi P0 của Agent |
| [VN-SCOPE-8.1](vn-scope81/spec.md) | Xử lý 65 ca, tám bước RAG, đối chứng Gemini và rà lỗi theo nguyên nhân | Khi kiểm tra phiên bản mới hoặc đọc phân tích 240 nhóm |
| [003-agent-orchestrator-monitoring](003-agent-orchestrator-monitoring/spec.md) | Điều phối sau ML, Agent, RAG, LLM, guardrail, prompt injection và phân quyền quản trị | Khi thiết kế xác minh, [đánh giá chất lượng](003-agent-orchestrator-monitoring/05-evaluation/spec.md), [điều tra trace](003-agent-orchestrator-monitoring/06-monitoring/spec.md) hoặc [nghiệm thu](003-agent-orchestrator-monitoring/08-acceptance/spec.md) |
| [v4.1](v4.1/README.md) | Bộ thiết kế gốc, kiến trúc, prototype, dữ liệu và quy trình nghiệm thu | Khi muốn xem bản thử hoặc tra tài liệu thiết kế chi tiết |
| [006-mira-kb-hax](006-mira-kb-hax/spec.md) | Bộ đối chứng 12 câu đã khóa, [18 HAX](006-mira-kb-hax/07-hax/spec.md) và vòng đánh giá tham khảo FIN19, Vetra | Khi bàn giao sửa Agent, tách trace khỏi giao diện hoặc [chạy eval](006-mira-kb-hax/09-eval/spec.md) |
| [Training](training/README.md) | Đặc tả theo mốc huấn luyện và các báo cáo thực nghiệm | Khi tiếp tục train, kiểm tra bằng chứng hoặc đánh giá ứng viên |

Người tiếp nhận dự án nên bắt đầu từ [file đọc đầu tiên của bộ bàn giao](../BAN_GIAO_PHISINGLENAI_2026-12-17/00_DOC_DAU_TIEN.md), rồi theo [thứ tự làm P1/P2](../BAN_GIAO_PHISINGLENAI_2026-12-17/01_THU_TU_LAM_P1_P2.md).

## Quy ước lưu tài liệu

- Đặc tả Training mới dùng `docs/specs/training/<NNN>-<ten-moc>/` và đánh số trong mảng. Các bộ dùng chung giữ đường dẫn hiện có. Trong Spec Kit, truyền `SPECIFY_FEATURE_DIRECTORY` trỏ tới thư mục của mốc.
- Không tạo lại thư mục `specs/` ở gốc repository.
- Các bản nằm trong bộ bàn giao là bản chép để mở độc lập; phần tham chiếu được đặt tên `THIET_KE_GOC`, không phải một thư mục đặc tả đang phát triển khác.
- Khi chỉnh cách hoạt động, cập nhật bộ đặc tả chính trước, kiểm lại prototype/SQL rồi tạo lại bộ bàn giao bằng `python scripts/build_handover_package.py` từ gốc dự án.
- Công cụ Spec Kit dùng `docs/specs/`; file `.specify/feature.json` xác định bộ đang làm. Không sửa nhầm bản chép trong gói bàn giao.
