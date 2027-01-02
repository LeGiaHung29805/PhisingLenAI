# RAG 001 · Danh sách công việc

[Mục lục](../README.md) · [Spec](spec.md) · [Kế hoạch](plan.md) · [Chạy thử](quickstart.md) · [Báo cáo](report.md)

Nhánh công việc `feature/rag-public-replay`, đích dự kiến `develop`. Ô đã chọn cho biết có bằng chứng của hạng mục đó. Không dùng số ô để tính phần trăm phát hành.

## Đã có thể giao cho QA

- [x] **T01 · US1–US3** Tái hiện EV04 từ 29 bản gốc, phân tích bước thiếu và trần trực tiếp theo miền. [Số liệu](results.json)
- [x] **T02 · US4** Rà tám nguồn mới, ghi điều kiện dùng, phản chứng và năm vị trí cần thẩm định. [Sổ nguồn](01-sources/spec.md)
- [x] **T03 · US1–US5** Tạo [kho 24 đoạn](../../../../eval/agents/rag_quality/passages.tsv) cùng ba bộ đề, nhãn tách rời và khóa SHA-256, tổng cộng 156 truy vấn.
- [x] **T04 · US5** Cài sáu cấu hình [xếp hạng](../../../../eval/agents/rag_quality/search.py) và [kiểm ý định](../../../../eval/agents/rag_quality/intent.py). So sánh trên cùng đầu vào với 0 lần gọi LLM.
- [x] **T05 · US4** Chấm cả [bài nộp ngoài](../../../../eval/agents/rag_quality/__main__.py), kiểm mẫu số, ca âm, mã lạ, sai băm, sai sản phẩm và thu hồi giữa hai bước. [Test](../../../../tests/unit/test_rag_quality.py)

## P0 để đạt điều kiện sản phẩm

- [ ] **T06 · KB_EDITOR, KB_REVIEWER, RELEASER** Đối chiếu năm ý trong hồ sơ 02. Cấp quyền theo mục đích và hạn cho từng nhóm căn cứ. Tám nguồn mới cần kiểm từng URL, giấy phép, trùng họ và băm. Từ chối nếu không đủ căn cứ. SC01–03.
- [ ] **T07 · Agent** Tạo đối chứng trước/sau sửa, rút, đổi chủ thể và nhiều khoản. Rà [101 ca hỏi tiếp và 28 ca đã trả lời sai](report.md), ưu tiên JOB sai trước chỉnh. Kiểm bản xác nhận thủ công, không hỏi lại và không sửa P1. [Quy tắc](03-advice/spec.md) SC02, SC06.
- [ ] **T08 · RAG và frontend** Chạy thử tìm rộng, lọc từng mệnh đề, dựng lời đáp có biên nhận cuối câu. Chấm đủ ý kể cả trường hợp bỏ trống. So sánh trên cùng sổ 02. SC02–04.
- [ ] **T09 · Backend** Kiểm [S01–S09](05-release/spec.md) trên PostgreSQL với hai tài khoản và hai worker. Thu hồi giữa select và resolve phải chặn cả UI, lịch sử và cache. SC01, SC05.
- [ ] **T10 · QA độc lập** Tách người soạn, người duyệt và người điều chỉnh hệ thống. Khóa [240 cặp dương và 300 ca âm](04-evaluation/spec.md). Giao nhãn qua kênh riêng. Đo liên kết đúng, đúng hành động, đúng quyền và báo hồi quy. SC01–06.
- [ ] **T11 · Tìm kiếm** Đối chiếu exact, BM25, embedding và hybrid cùng quyền trên kho được duyệt. Thử mất provider, đổi chiều vector, câu ngoài miền gần nghĩa và chi phí. SC04, SC05, SC07.
- [ ] **T12 · AgentOps** Chạy tải, kiểm phân quyền log và diễn tập quay lui. Giao bảng SC theo từng miền, quyết định có chữ ký người duyệt. [Điều kiện vận hành](05-release/spec.md) SC01–07.
