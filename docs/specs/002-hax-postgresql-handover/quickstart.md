# Chạy và kiểm chứng bàn giao

## Prototype và app hiện tại

Từ repository root:

```powershell
node scripts/check_workbench.cjs
node scripts/sync_workbench_dataset.cjs
uv run --locked pytest
```

Frontend (terminal tại `frontend/`):

```powershell
npm ci
npm run build
npm run dev
```

Trang mặc định là React. Xem [hướng dẫn M4](../../../frontend/src/features/assessment/README.md) để cấu hình đăng nhập và chạy kiểm thử liên thông.

Để thử prototype riêng, chạy `npm run dev:demo` và mở `http://127.0.0.1:5174/ENG02_Workbench_Demo_2026-12-17.html`. Kiểm user → Tùy chọn; tắt mời xác minh rồi mở mẫu mới; chọn giải thích ngắn; góp ý vào E-ID; vào admin xem loại/đối tượng; bật đóng góp mẫu (mặc định tắt) rồi tạo mẫu MATCH, thu hồi rồi mở lại kết quả. Dữ liệu prototype tách khỏi API. Ứng dụng React đọc lại từng kết quả theo mã. Danh sách lịch sử thuộc M10. Xem README gốc để chạy health API riêng.

## PostgreSQL thực: database mới dành riêng kiểm thử

Cần PostgreSQL 18, psql và quyền tạo database. Thiết lập credential qua cơ chế psql/service hoặc biến môi trường ở máy, không commit password. Các lệnh dưới không xóa database cũ. Nếu database đã tồn tại, dùng tên mới; không chạy lại CREATE SCHEMA trên schema đã có.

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

## Nghiệm thu sau khi code backend

1. Migrate bằng Alembic từ baseline, cấu hình OIDC/DB/private object storage và bundle đã duyệt. Chỉ health có sẵn hôm nay; các lệnh request nghiệp vụ bên dưới là ca tương lai.
2. US1: gọi analyze cùng owner/key/payload từ hai connection, nhận cùng assessment; đổi payload 409; ngắt bundle 503 không có assessment. Kiểm locator/hash bằng snapshot gốc.
3. US2: start→answer YES→edit NO→resume; p1 không đổi, latest facts/P2/advice đúng; câu stale 409; owner khác 404. Tắt explain/skip phải 0 lần gửi.
4. US2: hai worker claim LLM; chỉ một RETURNING winner. Giả timeout/kill sau SENT/resume đều không gửi lần hai. Xóa context vẫn giữ budget, replay 410 với chính chủ.
5. US3: tác giả tự duyệt bị chặn; reviewer khác duyệt đúng hash; publish cặp KB/Q một transaction; concurrent current_version chỉ một người thắng; revoke rồi đọc cache/kết quả cũ không còn nguồn bị chặn.
6. US4: import 100 mẫu gán đôi, tạo cặp domain/cluster bắc cầu cố ý giao tập; preflight phải fail; synthetic/post-P1/UNKNOWN đúng loại bị loại khỏi train; lưu báo cáo manifest/slices.
7. US5: card dưới ngưỡng/chưa publish/hết hạn không retrieval; compare V0–V3 cùng snapshot/evidence; tiến hành HAX user study khi có kế hoạch mẫu/đáp án/đồng thuận phù hợp.

Ghi mọi kết quả vào validation report với môi trường/phiên bản/số mẫu. Không dùng replay tổng hợp để xác nhận ML hoặc trải nghiệm người thật.
