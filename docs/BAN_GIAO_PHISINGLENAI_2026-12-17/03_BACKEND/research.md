> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Quyết định và nguồn đối chiếu

Ngày 17/12/2026. Repository hiện là scaffold + prototype offline; các mục tiêu v4.1 chưa phải số đo.

| Quyết định | Lý do | Phương án đã cân nhắc |
|---|---|---|
| HAX dùng 18 mục Microsoft, không tự chứng nhận | Đánh giá hành vi quan sát và trải nghiệm thực | Giữ checklist tự mô tả nhưng ghi rõ không đủ bằng chứng |
| PostgreSQL 18 làm baseline theo yêu cầu user | Unique/FK/check/row locks bảo vệ đồng thời; triển khai transaction rõ | Memory tab chỉ demo; document DB không có lợi thế cho bất biến này |
| SQLAlchemy + psycopg + Alembic lúc implementation | Khớp Python/FastAPI; migration tách quyền runtime | Raw SQL dùng cho baseline và các claim nguyên tử, không ép ORM cho mọi thao tác |
| PK reservation theo assessment, commit SENT trước I/O | Chặn gửi trùng xuyên worker/retry, chấp nhận có thể mất lượt | Exactly-once network không thể bảo đảm nếu provider không có giao thức tương ứng; tự retry bị loại |
| Object storage + PostgreSQL registry | Không chứa HTML lớn/model trong bảng giao dịch | Inline HTML chỉ cho 6 fixture nhỏ, không cho benchmark hàng trăm GB |
| OIDC subject và roles backend | Không lẫn đổi vai trong prototype với auth thật | Không tự xây password store cho scope nghiên cứu |
| PhreshPhish là nguồn chính, source registry trước import | Nhất quán tài liệu 06, kiểm nhãn/revision/quyền | Nguồn Việt Nam bổ sung slice sau ontology/dedupe; tin nhắn không trộn website |
| Train/calibration/validation/test nhóm riêng | Chặn rò rỉ miền/cụm liên thông | Random row split và dùng test chọn ngưỡng bị loại |
| Tổng hợp card mặc định >=5, opt-in | Tránh publish từ một phiên như prototype | Đây chỉ là hàng rào ban đầu; không coi k=5 là bằng chứng ẩn danh |
| Retention cấu hình 24h/7d/30d/90d | Làm thiết kế cụ thể để successor code | Không tuyên bố đáp ứng pháp lý; cần quyết định vận hành trước production |

Nguồn đã đọc trực tiếp:

- [Microsoft: 18 hướng dẫn](https://www.microsoft.com/en-us/research/articles/guidelines-for-human-ai-interaction-eighteen-best-practices-for-human-centered-ai-design/).
- [PostgreSQL constraints](https://www.postgresql.org/docs/18/ddl-constraints.html), [locking](https://www.postgresql.org/docs/18/explicit-locking.html). Dùng cú pháp phổ biến tương thích baseline 18.
- [PhreshPhish dataset card](https://huggingface.co/datasets/phreshphish/phreshphish): trường label/url/html/date/lang; target không phải nhãn nhị phân; card hiển thị CC BY 4.0. Chưa tải dữ liệu hoặc khóa revision nên không có checksum thật trong registry.
- PhishVN DOI được thử truy cập nhưng công cụ không mở được; thông tin ứng viên giữ dẫn nguồn từ `docs/DATASETS.md`, không xác nhận lại số lượng/quyền dùng trong đợt này.

Các tài liệu nội bộ được liệt kê trong [review-inventory.md](../06_KIEM_TRA/review-inventory.md). Không cần thêm framework Agent/RAG hoặc vector store cho P1; retrieval có cấu trúc, template-first, Question Bank đã duyệt là thiết kế mặc định.
