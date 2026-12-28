# M8 · Kiểm chứng phát hành và thu hồi tri thức

Nhánh `feature/rag-release-lifecycle` xuất phát từ `develop@df19756`, đích tích hợp là `develop`. [Kế hoạch](../docs/KE_HOACH_TICH_HOP.md) · [Quy trình và ví dụ](../src/phisinglenai/knowledge/README.md) · [Hợp đồng](../docs/specs/002-hax-postgresql-handover/contracts/api.md)

## Kết quả theo tình huống

| Tình huống | Hành vi đã kiểm tra |
|---|---|
| Đăng ký và duyệt nguồn | Chỉ ghi thông tin tham chiếu. Chặn URI có thông tin đăng nhập, nguồn hết hạn, chưa duyệt, bị từ chối hoặc khác hash. Lệnh dùng phiên bản cũ bị từ chối |
| Duyệt bản nháp | Người soạn có đồng thời quyền duyệt vẫn nhận 403 khi tự duyệt. Người duyệt đọc được đúng nội dung đã băm. Không thể phát hành khi hash, bộ câu hỏi hoặc quyết định không khớp |
| Hai người phát hành cùng lúc | Hai tiến trình Uvicorn khác nhau nhận một 200 và một 409. Cả hai thấy cùng bản thắng. Lỗi audit hủy toàn bộ thay đổi. Gửi lại cùng khóa và nội dung không tạo bản thứ hai |
| Đổi bản và quay lui | Lượt mới dùng đúng cặp tri thức và câu hỏi. Phiên cũ giữ cặp đã ghim nếu còn hiệu lực. Quay lui tăng revision, chặn quay về bản chưa phát hành hoặc có mục bị thu hồi |
| Thu hồi giữa chừng | Chặn ghi P1 khi thu hồi trước lúc lưu. Với lượt đã có P1, chặn câu trả lời và xác nhận P0, vẫn đọc được kết quả gốc kèm lý do `SOURCE_UNAVAILABLE` và hướng dẫn chung |
| Truy xuất | Hai mã đã xác nhận trả đúng hai mục tương ứng, kèm phiên bản và hash nguồn. Không có mã thì trả MISS. Đáp án đối chiếu nằm ngoài chỉ mục. Sai chủ hoặc sai lượt trả 404 |
| Hai bộ nhớ đệm đã nạp | Kiểm lại sau bước chọn. Thu hồi nguồn, mục, bản hoặc thẻ làm kết quả đang chờ hết hiệu lực. Đổi dữ kiện hoặc xóa phiên cũng chặn kết quả cũ. Cache chỉ giữ ánh xạ mã công khai tới ID mục |
| Khôi phục | Giữ bản đang dùng, số lần thay đổi và biên nhận thu hồi. Không thể quay lui về bản đã bị chặn. Cấp lại quyền sau khi khôi phục bản sao thiếu ACL cũng chặn runtime gọi thẳng hàm phát hành |

## Kiểm thử cục bộ

- `uv run --locked --group ml pytest` đạt **366/366 trên từng phiên bản PostgreSQL 16 và 18**, gồm [22 ca M8](../tests/integration/test_knowledge.py). Dùng `CONTEXT_TEST_DSN` trên cụm thử tách biệt. Có cảnh báo thư viện TestClient về httpx.
- Đã thử bản sao vật lý trên PostgreSQL 16 và 18. Bốn ca dump và restore đạt trên PostgreSQL 15 với `PG_TEST_BIN`. [CI](../.github/workflows/checks.yml) chạy dump và restore bằng công cụ trong container tương ứng với từng phiên bản 16 và 18.
- `npm --prefix frontend run test:api` đạt 27/27. Kiểu sinh từ OpenAPI, typecheck, build, ba bộ Workbench và kiểm tra gói demo đều đạt. [Kiểm thử trình duyệt](../frontend/tests/test_assessment_browser.py) chạy luồng React, OIDC thử nghiệm, hai worker và PostgreSQL. Hồi quy XAI dùng Chromium và Firefox.
- [Phát lại mô hình](../tests/integration/test_model_replay.py) với trọng số nghiên cứu 016, mỗi phiên bản PostgreSQL có 12 lượt B1 và 12 lượt B3. Sau khi thu hồi bản tri thức, `ready` và thông tin phát hành hiện tại trả 503. Đọc lại 24/24 lượt trên mỗi bản DB giữ nguyên P1, XAI và mã bằng chứng. Trọng số và tệp phát lại riêng không nằm trong Git hoặc CI.

## Giới hạn và vận hành

Kiểm tra dùng nguồn và gói tri thức giả lập trên DB tạm. Chưa phê duyệt bộ nội dung thực tế. Hệ thống ngừng sử dụng cả cặp tri thức và câu hỏi của bản M8 nếu một mục hoặc nguồn mất hiệu lực. Trước khi nâng cấp cần sao lưu, chạy [migration 0008](../migrations/versions/0008_knowledge.py), [cấp lại quyền](../src/phisinglenai/persistence/README.md) và kiểm tra nguồn của các bản cũ. Cần nộp lại bản cũ thiếu hồ sơ duyệt để dùng với truy xuất và quay lui M8.

M8 hoàn thành T023 và phần nguồn của T024. [Truy xuất theo mã đã xác nhận](../src/phisinglenai/knowledge/retrieval.py) là thư viện cho M9. Chưa bật LLM, nhập các nhánh Agent/RAG nghiên cứu, mở tập kiểm thử ML cuối hoặc triển khai dịch vụ. Tư vấn cục bộ, giao diện phiên, quản trị tài khoản và duyệt phản hồi thuộc các mốc sau.
