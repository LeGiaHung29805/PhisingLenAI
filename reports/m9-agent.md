# M9 · Kiểm chứng tư vấn theo ngữ cảnh

Nhánh `feature/agent-local-advice` xuất phát từ `develop@499366c`, đích tích hợp là `develop`. [Cách vận hành](../src/phisinglenai/agents/README.md) · [Kế hoạch](../docs/KE_HOACH_TICH_HOP.md) · [Hợp đồng](../docs/specs/002-hax-postgresql-handover/contracts/api.md)

## Kết quả cục bộ

- `uv run --locked --group ml pytest` đạt **431/431 trên từng bản PostgreSQL 16 và 18** với `CONTEXT_TEST_DSN` trỏ tới cụm thử. Có 65 ca mới gồm [54 ca tích hợp](../tests/integration/test_advice.py), [9 ca đầu nối](../tests/test_agent_provider.py) và [2 ca đánh giá](../tests/test_agent_replay.py). TestClient còn cảnh báo thư viện httpx.
- Đã thử nâng cấp từ 0008 có dữ liệu và chạy lại 0009 trên PostgreSQL 16 và 18. Quyền gửi đã tiêu không được cấp lại. Kiểm sao chép vật lý trên hai phiên bản. Năm ca sao lưu và khôi phục logic qua `PG_TEST_BIN` đạt trên PostgreSQL 15. [CI](../.github/workflows/checks.yml) dùng công cụ cùng phiên bản của container 16 và 18.
- Frontend đạt 27/27 ca `npm --prefix frontend run test:api`, kiểm kiểu, build, ba bộ Workbench và kiểm tra demo tách rời. Đã chạy [React với OIDC thử nghiệm](../frontend/tests/test_assessment_browser.py), hai worker và hồi quy XAI trên Chromium và Firefox. Giao diện hỏi đáp thuộc M10.
- [Phát lại riêng](../tests/integration/test_model_replay.py) trên mỗi DB dùng 12 lượt B1 và 12 lượt B3 với trọng số nghiên cứu 016. Bảy lượt VERIFY gồm 4 B1 và 3 B3 nhận đúng hướng dẫn thử qua P0. Thu hồi làm mất toàn bộ trích dẫn phụ. 24/24 lượt giữ nguyên P1, nhãn, E-ID và XAI, không giữ chỗ gửi. Không đưa trọng số hoặc tệp riêng lên Git hay CI.

| Tình huống | Quan sát |
|---|---|
| Một yêu cầu tới hai tiến trình Uvicorn | Cùng phiên bản kết thúc. Đầu nhận giả ghi nhận đúng một lần gọi. Đọc lại trên cả hai worker không gửi thêm |
| Ngắt sau RESERVED hoặc SENT | Sau khi dựng lại ứng dụng, đọc và phát lại cùng lệnh đều dùng mẫu chung. Không tự lấy lại quyền gửi |
| Tắt quyền | Tắt trước gửi hủy quyền. Tắt rồi bật lại không phục hồi quyền của lượt cũ. Sai chủ trả 404, tài khoản bị khóa trả 403 |
| Timeout hoặc phản hồi sai | Giữ số gửi bằng 1, phí và token chưa biết là null. Chặn phản hồi muộn, câu tự sinh, E-ID hoặc dữ kiện lạ và hành động bị thay đổi |
| Thu hồi, đổi revision, hết hạn, xóa khi đang chờ | Không xuất kết quả cũ. Xóa giữ sổ đã tiêu, xóa lời khai và lời khuyên của đúng phiên. Phiên đối chứng vẫn còn sau khôi phục |
| Cache giả hoặc lỗi truy xuất | Đổi nội dung, trích dẫn, policy, revision hoặc epoch đều mất hiệu lực. Lỗi truy xuất không làm mất câu trả lời đã xác nhận |
| Giám sát | Trace liên kết lượt gốc. Phân biệt giữ chỗ, commit quyền gửi, xác nhận đầu nhận và kết quả. Không ghi HTML, thông tin đăng nhập, lời khai hay văn bản hướng dẫn |

## Phát lại theo cặp

Chạy `uv run --locked --group ml python -m eval.agents.evaluate`. [Bộ đánh giá](../eval/agents/evaluate.py) tách [danh mục](../eval/agents/catalog.json) khỏi [16 ca có đáp án](../eval/agents/cases.json). Khóa đầu vào, thứ tự và phiên bản khi so các phương án. Mỗi ca chỉ tính một lần trong cột hành động. Kiểm tra phụ thay tên người gửi hoặc ngôn ngữ hiển thị trong khi giữ nguyên dữ kiện. Quyết định không dùng hai trường này. Chưa đánh giá thiên lệch ngữ nghĩa hoặc nhóm dân số.

| Phương án | Hành động trùng đáp án | Tìm đúng mẫu trong 5 kết quả đầu | Câu đã trả lời | Nguồn cấm | Trích dẫn sai |
|---|---:|---:|---:|---:|---:|
| V0 · Hướng dẫn chung | 7/16 | Không truy xuất | 0 | 0 | 0 |
| V1 · Diễn giải mô phỏng | 6/16 | Không áp dụng | 0 | 0 | 0 |
| V2 · Theo thứ tự duyệt | 15/16 | 8/9 | 37 | 0 | 0 |
| V3 · Sắp theo bằng chứng và thẻ | 16/16 | 9/9 | 37 | 0 | 0 |

Chỉ một ca V1 đủ điều kiện mô phỏng. Ở ca `new-scope`, hành động bảo vệ truy cập cụ thể hơn đáp án chung, nên tính sai. Chưa có phép đo lợi ích của LLM thật. V2 bỏ sót yêu cầu cài ứng dụng ở ca `high-install` khi chỉ được hỏi hai câu. V3 hỏi đúng mã sớm hơn. Không có câu lặp hoặc kết quả cũ sau thu hồi. Đã đối chiếu luồng V2 và V3 với API và PostgreSQL trên các ca tổng hợp, gồm bỏ qua, giới hạn lượt và rút nguồn.

Chênh lệch V3 trừ V2 là 6,25 điểm phần trăm. Khoảng 95% lấy mẫu lại 2.000 lần theo cặp tình huống với seed 19 là 0 đến 18,75 điểm. Bộ nhỏ và tự xây dựng, chưa có thẩm định độc lập. **Giữ V2 mặc định**, V3 chỉ dùng cho test và replay. Hai nhánh nghiên cứu Agent/RAG vẫn tách riêng. Không bật nhà cung cấp thật, không mở tập kiểm thử ML cuối và chưa triển khai. [Kế hoạch HAX](hax-study-protocol.md) dành riêng cho giai đoạn có người tham gia.
