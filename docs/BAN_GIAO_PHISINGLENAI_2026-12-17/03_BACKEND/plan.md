> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Implementation Plan: HAX và PostgreSQL bàn giao

**Branch**: Giữ checkout hiện tại | **Date**: 2026-12-17 | **Spec**: [spec.md](spec.md)

## Summary

Chốt hành vi user/admin, dữ liệu vận hành/nghiên cứu, PostgreSQL và bất biến đồng thời trước khi triển khai backend. [HANDOVER.md](HANDOVER.md) là tài liệu tập trung; bộ SQL và fixture dùng làm baseline migration/acceptance. Đợt này chỉnh prototype, không triển khai các service đích.

## Technical Context

**Language/Version**: Python 3.12–3.13; TypeScript theo package hiện tại; Node theo `frontend/package.json`.

**Primary Dependencies**: FastAPI/React/Vite hiện có; đề xuất thêm SQLAlchemy 2, psycopg 3, Alembic trong pha implementation.

**Storage**: PostgreSQL 18 + object storage private cho HTML/model; schema `app` và `research` tách biệt.

**Testing**: pytest API/integration; Node VM regression cho prototype; SQL assertions; TypeScript/Vite build. Chạy PostgreSQL nhiều connection là gate bổ sung trước production.

**Target Platform**: Web app + API, PostgreSQL service; dev Windows/PowerShell, deploy có thể Linux.

**Project Type**: Web + nghiên cứu ML offline.

**Performance Goals**: Mục tiêu v4.1 p95 B1 150ms, B3 500ms (không gồm nhập liệu); chưa đo. Báo coverage/model readiness riêng.

**Constraints**: P1 bất biến; evidence đúng snapshot; tối đa một EXPLAIN; không train trên self-declared/synthetic; 2MiB HTML; 100 ca/batch theo hợp đồng.

**Scale/Scope**: Pilot nghiên cứu, không giả định số user production; seed 6 mẫu/42 annotation/26 scenario. Benchmark thật chưa nhập. Retention/cap/TTL mặc định ghi tại HANDOVER §5.5.

## Constitution Check

| Nguyên tắc | Trước thiết kế | Sau thiết kế |
|---|---|---|
| Kết quả truy vết/bất biến | Phải giữ spec 001 | PASS thiết kế: trigger, idempotency, pinned versions, budget tombstone |
| Giải thích có căn cứ | Không biến tự khai thành DOM | PASS thiết kế: composite FK, answer origin, revoke checks |
| Thực nghiệm tái lập | Manifest/groups/seed/extractor | PASS thiết kế: research registry và preflight chặn rò rỉ; chưa chạy train |
| Hợp đồng trước tích hợp | Phân biệt null và điểm thấp | PASS thiết kế: contracts bổ sung, errors, scenario fixtures; implementation còn chờ |

Không có vi phạm nguyên tắc cần miễn trừ. PASS thiết kế không phải PASS hệ thống chạy thật.

## Phase 0: Research

[research.md](research.md) chốt PostgreSQL/giao dịch, nguồn HAX và dataset. Không còn lựa chọn chặn việc viết thiết kế. Thiết kế được tổng hợp trực tiếp từ repository và nguồn chính thức; không dùng agent con vì các câu hỏi còn lại là ánh xạ vào tài liệu sẵn có, không cần phân công nghiên cứu riêng.

## Phase 1: Design & Contracts

- [data-model.md](../04_POSTGRESQL/data-model.md): ràng buộc trường và quan hệ, tham chiếu canonical DDL.
- [contracts/api.md](contracts/api.md): giữ OpenAPI gốc, endpoint bổ sung cần triển khai.
- [quickstart.md](../05_CACH_CHAY/quickstart.md): chạy schema/seed/assertions và acceptance guide.
- [HANDOVER.md](HANDOVER.md): ma trận chức năng/HAX, thuật toán/giao dịch, dataset và schema nhúng.

## Project Structure

```text
docs/specs/002-hax-postgresql-handover/
  HANDOVER.md, spec.md, plan.md, research.md, data-model.md
  tasks.md, quickstart.md, validation.md, review-inventory.md
  contracts/api.md
  checklists/requirements.md
  database/001_schema.sql, 002_seed.sql, 003_assertions.sql, fixture-manifest.json
src/phisinglenai/        # module hiện có; thêm persistence và routes theo HANDOVER
frontend/src/features/  # assessment, verification, admin
phisingml/              # datasets, training, experiments thực tế
scripts/check_workbench.cjs
```

**Structure Decision**: Giữ monorepo và module hiện tại; sửa tài liệu cũ gọi sai `ml/` thành `phisingml/`. Không tạo worktree hay đổi nhánh để tránh chia tách bộ prototype/tài liệu đang bàn giao.

## Implementation Strategy

US1 và US4 bắt đầu sau foundation/contract; US2 dựa trên assessment; US3 dựa trên foundation và release/model; US5 sau P1. Nhiệm vụ trong [tasks.md](tasks.md) có file đích và tiêu chí độc lập. Seed là fixture được tác giả soạn, không dùng để mở gate chất lượng mô hình.
