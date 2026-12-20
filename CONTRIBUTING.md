# Bắt đầu đóng góp

1. Chạy [hướng dẫn local](README.md#bắt-đầu-sau-khi-clone). Kiểm tra health và build trước khi sửa.
2. Tra [danh mục theo mảng](docs/specs/README.md), chọn task và đọc README của package trong [bản đồ chức năng](docs/DEVELOPMENT.md). Trong PR ghi cả mốc lẫn task, ví dụ `002-hax-postgresql-handover/T027`.
3. Tạo nhánh cho thay đổi. Dùng fixture giả hoặc dữ liệu đã được phép chia sẻ khi minh họa lỗi. Bổ sung ca kiểm tra cho hành vi vừa thay đổi.
4. Trong PR, ghi task, hành vi trước/sau và lệnh kiểm chứng. Với thay đổi ML, ghi dataset revision, split và run_id; với thay đổi UI, đính kèm ảnh màn hình khi thích hợp.

## Dùng Spec Kit

**Tiếp tục việc cũ.** Chọn thư mục chứa `spec.md` của mốc. Ví dụ sau kiểm đường dẫn bộ 002 trong PowerShell từ gốc repo.

```powershell
$env:SPECIFY_FEATURE_DIRECTORY = 'docs/specs/002-hax-postgresql-handover'
./.specify/scripts/powershell/check-prerequisites.ps1 -PathsOnly -Json
```

**Tạo mốc mới.** Chọn số kế tiếp trong mảng theo [quy ước](docs/specs/README.md). Biến môi trường có ưu tiên cao hơn con trỏ cục bộ `.specify/feature.json`. Khi chuyển việc, đặt lại biến trong phiên PowerShell hoặc xóa giá trị cũ bằng `Remove-Item Env:SPECIFY_FEATURE_DIRECTORY -ErrorAction SilentlyContinue`.

Ví dụ nếu Training chưa có mốc đánh số, truyền `SPECIFY_FEATURE_DIRECTORY=docs/specs/training/001-data-pipeline` ngay trong yêu cầu cho `$speckit-specify`. Nêu người dùng, đầu ra, cách kiểm và nguồn thiết kế liên quan.

Rà `spec.md`, dùng `$speckit-clarify` nếu cần, sau đó chạy `$speckit-plan`, `$speckit-tasks` và `$speckit-analyze` trên cùng mốc. Cập nhật mục lục mảng, kiểm tra liên kết và đối chiếu [nguyên tắc dự án](.specify/memory/constitution.md).
