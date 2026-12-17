> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Backlog PhisingLenAI

Chọn task theo story. Các đường dẫn file triển khai dưới đây là đích cho PR. [Tiêu chí nghiệm thu theo story](spec.md)

## Nền tảng

- [x] T001 Thiết lập package, môi trường chạy và lockfile trong `pyproject.toml` và `frontend/package.json`.
- [ ] T002 Thiết kế quyền đọc/ghi theo chủ thể, transaction và lưu trữ bền vững, ghi quyết định trong `docs/storage.md`.
- [ ] T003 Định nghĩa schema và lỗi API từ OpenAPI trong `src/phisinglenai/api/schemas.py`, ghim phiên bản đầu vào cho fixture tích hợp.

## US1 · Đánh giá ban đầu

- [ ] T004 [P] [US1] Chuẩn hóa URL và đọc HTML tĩnh theo [data-model.md](data-model.md) `Snapshot.coverage` trong `src/phisinglenai/snapshots/reader.py`.
- [ ] T005 [P] [US1] Lập schema đặc trưng dùng chung cho B1/B3 và mapping vị trí trong `src/phisinglenai/features/extractor.py`.
- [ ] T006 [US1] Chọn bundle hợp lệ, hiệu chuẩn và fallback ở `src/phisinglenai/inference/predict.py`; tổng hợp luật B0 và P1 tại `src/phisinglenai/assessment/decision.py`.
- [ ] T007 [US1] Liên kết E-ID theo [data-model.md](data-model.md) `Evidence.locator` trong `src/phisinglenai/evidence/attribution.py`.
- [ ] T008 [US1] Ghi assessment idempotent theo [data-model.md](data-model.md) `Assessment.p1` trong `src/phisinglenai/orchestrator/assess.py`, nối analyze vào `src/phisinglenai/api/main.py`.
- [ ] T009 [US1] Hiển thị coverage, P1, evidence và lỗi 503 trong `frontend/src/features/assessment/AssessmentPage.tsx`.

## US2 · Xác minh và tư vấn

- [ ] T010 [P] [US2] Tạo máy trạng thái Gate 2 theo [data-model.md](data-model.md) `VerificationSession.answers` trong `src/phisinglenai/verification/session.py`.
- [ ] T011 [P] [US2] Chọn mẫu đã duyệt và quản lý ngân sách EXPLAIN trong `src/phisinglenai/agents/advice.py`.
- [ ] T012 [US2] Kết nối verify/start, answer, sessions và context với UI xác nhận/sửa/dừng tại `src/phisinglenai/api/verify.py` và `frontend/src/features/verification/VerificationPage.tsx`.

## US3 · Dữ liệu, train và đánh giá

- [ ] T013 [US3] Tạo manifest, chống trùng và kiểm nhóm theo [data-model.md](data-model.md) `TrainingRun.split` trong `ml/datasets/split.py`.
- [ ] T014 [US3] Fit baseline E01–E03, lưu manifest, seed, calibration và bundle trong pipeline `ml/training/train.py`; ghi cấu hình ở `ml/experiments/baseline.toml`.
- [ ] T015 [US3] Đánh giá phân loại và XAI theo từng nhánh/độ phủ tại `eval/ml/benchmark.py` và `eval/xai/evidence.py`. Ghi kết quả cùng điều kiện xét các stage sau trong `reports/baseline.md`.

## US4 · Quản trị và vận hành

- [ ] T016 [P] [US4] Duyệt, phát hành và thu hồi theo [data-model.md](data-model.md) `KnowledgeVersion.state` trong `src/phisinglenai/knowledge/publication.py`.
- [ ] T017 [P] [US4] Che trace và theo dõi lượt LLM trong `src/phisinglenai/observability/events.py`; thu nhận phản hồi có kiểm quyền trong `src/phisinglenai/feedback/intake.py`.
- [ ] T018 [US4] Kết nối API quản trị model/knowledge, promote/rollback và màn hình tra trace trong `src/phisinglenai/api/admin.py` và `frontend/src/features/admin/AdminPage.tsx`.

## Nghiệm thu tích hợp

- [ ] T019 Đối chiếu kết quả các ca retry đồng thời, thiếu bundle, sửa câu trả lời và rollback với tài liệu 11. Ghi run_id, trace và kết quả vào `reports/acceptance.md`.

**Phụ thuộc.** T002–003 mở đường cho tích hợp. US1 và US3 có thể phát triển song song theo cùng schema đặc trưng; nghiệm thu US1 cần bundle đủ điều kiện từ US3. Trong US1 có thể tách bộ đọc và schema; trong US2 tách logic phiên và bộ chọn lời khuyên. US3 có thể chuẩn bị bộ đo khi nhóm dữ liệu lập manifest. US4 có thể làm phần xuất bản song song với trace. Bàn giao MVP khi URL-only có kết quả B1, nguồn bằng chứng và hành vi 503 đã được kiểm chứng. Dùng [quickstart](quickstart.md) để phân biệt kiểm tra prototype và nghiệm thu backend thực.
