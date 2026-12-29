# Mẫu ngữ cảnh và lịch kiểm tra nguồn sau M12

Nhánh `feature/rag-cards-collection` từ `test/integration-acceptance@797630a4b096`. Thay đổi DB, API, quyền, giao diện và kiểm thử phải đi cùng nhau vì A09 và A10 cần schema 0012 và kiểu dữ liệu mới. Chưa merge, chưa triển khai production, chưa bật lịch trên máy người dùng.

[Danh sách task](../docs/specs/002-hax-postgresql-handover/tasks.md) · [Hợp đồng](../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Migration](../migrations/versions/0012_cards_collection.py) · [Giao diện](../frontend/src/features/admin/Editorial.tsx) · [Ca kiểm thử](../tests/integration/test_cards_collection.py)

## T032

1. Người dùng bật **Đóng góp dữ kiện** trong tùy chọn. Mặc định tắt. Mỗi lần bật lại có mốc đồng ý mới, kể cả các tài khoản đã bật trước migration. Chỉ nhận đánh giá tạo từ mốc đó, phiên COMPLETED chưa hết hạn, cùng chủ đang hoạt động có quyền USER, chưa chờ xóa và đúng bản tri thức đang phục vụ. Quyền này độc lập với gửi LLM và ghi nhớ cách trình bày.
2. Worker đọc các câu trả lời và sự kiện đã xác nhận theo revision. Sửa sang mã khác hoặc rút tạo dấu bỏ mã cũ. Chỉ lấy YES mới nhất của từng mã. Phạm vi là các nhãn YES có E-ID. Ghép mã tăng dần, không lặp. Đếm chủ khác nhau trong cùng tổ hợp, cùng phạm vi và cùng bản. Một người có nhiều phiên, nhiều lần gửi lại vẫn chỉ tính một lần trong tổ hợp.
3. Từ 5 người trở lên, chỉ tạo PENDING khi hướng dẫn còn hiệu lực trong gói đã phát hành và ánh xạ của cùng hướng dẫn bao phủ mọi mã dương. SHA-256 của JSON UTF-8 gọn `[scope,codes,release,item]` là duy nhất. Không tự khôi phục thẻ đã từ chối hoặc thu hồi. Dữ liệu mà người duyệt thấy gồm mã, phạm vi, mã thẻ, tham chiếu hướng dẫn, trạng thái, phiên bản và hạn. Không trả URL, HTML, danh tính người tham gia, ID phiên hay số người cụ thể. Ngưỡng là biện pháp kỹ thuật, chưa chứng minh ẩn danh.
4. Mở **Mẫu ngữ cảnh**, kiểm tra mã và đúng hướng dẫn trong **Kho tri thức**, đánh giá rủi ro nhận diện qua tổ hợp hiếm. KB_REVIEWER duyệt hoặc từ chối. RELEASER độc lập phát hành hoặc thu hồi. Tác giả gói không tự quyết. Người duyệt có thêm RELEASER vẫn không được tự phát hành. Hộp xác nhận bắt buộc mã lý do. Token phiên bản gắn chữ ký, trạng thái, hạn, hash gói và người duyệt. Khi có xung đột, tải lại danh sách để kiểm tra trạng thái.
5. Trước phát hành, mẫu mất đủ hỗ trợ bị ẩn và không trả lại biên nhận cũ. Bật lại đồng ý không khôi phục đóng góp đã rút. Khi đủ số người mới cho cùng mẫu, người có quyền có thể tiếp tục. Mẫu đã phát hành là dữ liệu tổng hợp và không lưu liên kết với người đóng góp. Tắt đồng ý về sau không tự xóa mẫu đã phát hành. RELEASER có thể thu hồi khi phát sinh rủi ro.
6. Phát hành hoặc thu hồi tăng epoch. [Đường đọc của Agent](../src/phisinglenai/agents/selection.py) đối chiếu phạm vi, mã, chữ ký, hạn, quyền và nguồn. Trùng đúng mới dùng hướng dẫn. Gợi ý một phần chỉ ảnh hưởng thứ tự câu hỏi. Ca tích hợp đã kiểm MATCH với trích dẫn ITEM và CARD, thu hồi và đọc lại mất trích dẫn cũ. Mẫu không thay điểm hay nhãn P1.

## T033

Trong **Nguồn dữ liệu**, RELEASER chọn nguồn HTTPS đã duyệt, chưa hết hạn, có giấy phép và hash. Đặt lịch một lần, mỗi giờ, ngày hoặc tuần. Mỗi nguồn tối đa một lịch đang bật. Trong **Thu thập định kỳ** xem ID tác vụ và nguồn, trạng thái, lần gần nhất, lần tiếp, lỗi, hash và số lượt trùng. Dừng bằng revision hiện tại. Không cho nhập URL tùy ý ở lệnh tạo lịch.

| Tình huống | Xử lý |
|---|---|
| Tới hạn | Worker dùng khóa dòng SKIP LOCKED, ghi lượt và nhận lease riêng trong 60 giây. Commit trước khi tải |
| Ngoài danh sách, điểm đến bị cấm hoặc chuyển hướng | Từ chối. Không đi theo Location, không dùng cookie hoặc proxy môi trường |
| Tải hợp lệ | Tính SHA-256 tối đa 2 MiB, loại bỏ nội dung. Ghi MATCH, CHANGED hoặc DUPLICATE. Cờ changed so với hash nguồn vẫn hiển thị kể cả khi đã trùng nơi khác |
| Trùng | Kho digest chung chỉ lưu một hash. Từng lịch có bộ đếm trùng riêng |
| Lỗi tạm thời | Đợi 1 phút rồi 5 phút. Lỗi liên tiếp thứ ba dừng lịch. Lease hết hạn cũng tính vào giới hạn. Lỗi chính sách hoặc nội dung dừng ngay |
| Đang chạy bị dừng, kết quả tới trễ | Hủy hiệu lực lease. Kết quả DISCARDED không ghi digest và không bật lại lịch |
| Nguồn đổi revision, bị thu hồi hoặc hết hạn | Kiểm lại khi nhận lượt và khi kết thúc. Dừng, không cập nhật nội dung nguồn hoặc KB |

[Tiến trình tải](../src/phisinglenai/knowledge/fetch_digest.py) chỉ nhận URI khớp chính xác allowlist của vận hành. Chỉ HTTPS cổng mặc định. Từ chối IP riêng, cục bộ, multicast và phân giải có kết quả không hợp lệ. Kết nối tới địa chỉ đã kiểm, giữ xác thực TLS theo tên gốc. Giới hạn 12 giây cho tiến trình con gồm DNS và tải. Chỉ đọc HTML, text, JSON hoặc PDF không nén. Dữ liệu tải không đi vào prompt, không lưu snapshot hay chỉ mục. Nếu thay đổi, biên tập viên phải kiểm tra bản mới và theo quy trình duyệt KB. Đây là lịch giám sát nguồn biên tập. Không chạy thu thập hàng loạt URL do người dùng nộp.

### Triển khai và giám sát

Theo [quy trình DB](../docs/OPERATIONS.md), sao lưu, dừng worker, nâng đến 0012, cấp lại grant riêng kể cả sau restore không ACL. Các tác vụ lịch cũ thiếu revision được dừng. Login `pla_collection` chỉ được thực thi ba hàm tạo mẫu, nhận lượt và kết thúc lượt, không trực tiếp đọc nguồn hoặc bảng câu trả lời. Chạy worker ngoài web với `COLLECTION_DATABASE_URL` và `COLLECTION_ALLOWLIST_JSON`. Giá trị mặc định `[]` từ chối mọi lần tải, không chạy worker jobs khi chưa xác nhận danh sách được phép. Phải giới hạn egress ở hạ tầng.

```powershell
uv run --locked --group ml python -m phisinglenai.knowledge.collection cards --env staging
uv run --locked --group ml python -m phisinglenai.knowledge.collection jobs --env staging --batch 10
```

Mỗi lệnh chạy một lượt rồi thoát. Có thể cấu hình bộ lập lịch ngoài gọi jobs mỗi phút và cards mỗi giờ, cùng môi trường với DB. Chọn lịch phù hợp với TTL phiên. Lịch lặp tính lần kế từ lúc hoàn tất. Không tạo thêm cron hoặc dịch vụ nền trên máy trong lượt phát triển này. Kiểm tra audit CARD_GENERATE, CARD_LIST, CARD_APPROVE, CARD_REJECT, CARD_PUBLISH, CARD_REVOKE, JOB_LIST, JOB_CREATE, JOB_STOP, COLLECTION_CLAIM và COLLECTION_RESULT. Khi cần dừng khẩn cấp, ngừng kích hoạt worker, dừng lịch, kiểm lệnh đang giữ và kiểm lại trạng thái nguồn. Thao tác dừng loại bỏ kết quả đang về, không đảm bảo thu hồi gói HTTP đã gửi.

## Kiểm chứng và giới hạn

- [Kiểm tra hợp đồng](../tests/api/test_handover_contract.py) và [bằng chứng bàn giao](../scripts/verify_handover.py) đòi 60/60 thao tác có 2xx, 26 kịch bản, tra cứu có phạm vi và cửa sổ trace. Trước T032–T033 chỉ có 55/60 thao tác hoạt động. Không còn danh sách ngoại lệ 404.
- [Kiểm tra worker](../tests/unit/test_collection.py) dùng phản hồi giả lập để kiểm giao thức, kích thước, loại, chuyển hướng, lỗi tạm thời và địa chỉ bị cấm. Không đưa URL hoặc dữ liệu thật ra ngoài. [Kiểm tra khôi phục](../scripts/verify_restore.py) đối chiếu 23 nhóm trường, chặn 8 nhóm điều kiện kể cả lease còn mở. Không phải diễn tập thảm họa trên hạ tầng thật.
- [Trình duyệt](../frontend/tests/admin.browser.mjs) kiểm lên lịch, từ chối trùng 409, dừng lịch, đọc và thu hồi mẫu, trạng thái rỗng, kiểm tra màn hình 360 px và quyền truy cập. Dùng OIDC thử nghiệm, hai worker, HTTPS cục bộ, Chromium và Firefox.
- Để tái hiện, dùng [quickstart](../docs/specs/002-hax-postgresql-handover/quickstart.md) với DB dùng một lần. Chạy toàn bộ tests trước khi gọi verify_handover. Kết quả tổng hợp không thay thế CI từ xa. Chưa nghiệm thu quyền riêng tư đối với tổ hợp hiếm, lưu lượng thật, máy chủ nguồn thật, vận hành dài ngày hoặc RPO/RTO.

## Kết quả tại máy phát triển

[Xem số liệu ghép hai phần backend](cards-collection-evidence.json). Nạp năm tệp runtime thay đổi của `fix/backend-assessment-latency@28f5741d9663` vào bản sao tạm của `src` trên nhánh T032–T033. Không sửa nhánh M12 hay tạo merge commit. Dùng schema, router, test và frontend của nhánh T032–T033. Phần eval Gemini ở nhánh riêng và không được nạp làm provider production.

| Phạm vi | Kết quả |
|---|---|
| PostgreSQL 16, T032–T033, lượt đầu | 605 test đạt |
| PostgreSQL 18, T032–T033, sau khi sửa biên thời gian trong test | 605 test đạt, verify_handover xác nhận 60/60 và 26/26 |
| PostgreSQL 16, hai phần backend cùng replay 016 | 606 test đạt, verify_handover xác nhận 60/60 và 26/26 |
| PostgreSQL 15, ca tập trung | 7 test đạt gồm pg_dump, pg_restore và kiểm sai khác digest |
| Vận hành và kiểm toán | 20 tra cứu đúng, 20 lượt từ chối, 40 sự kiện kiểm toán, 0 lượt gửi phát sinh |
| Truy vết | Cửa sổ 2.000 lượt phân biệt có đánh dấu chưa đầy đủ, vẫn tìm được ID ngoài giới hạn, làm mới có 2.002 lượt |
| XAI trên replay tổng hợp | 24 đánh giá, 24 trace được kiểm, 170/170 lượt vào đầy đủ, 98/114 tín hiệu có căn cứ và 0 liên kết sai |
| Frontend | Kiểm kiểu và OpenAPI, 34 test Node, build và kiểm tách demo đạt. Hai bài trình duyệt đạt, đã chạy lại bài quản trị mở rộng và bài XAI trên bản kết hợp |

Một lỗi đếm phiên xóa đã tái hiện khi Windows lấy cùng thời điểm cho lệnh xóa và biên kết thúc truy vấn. Kiểm lại trace thấy sự kiện đã ghi, lần đọc sau thấy đúng một phiên đã xóa. Bộ kiểm thử nay chọn biên cuối sau thời điểm lấy mẫu 1 micro giây để bao gồm cả nhịp đồng hồ đó. Giữ quy tắc báo cáo từ đầu khoảng đến trước cuối khoảng. Kiểm lặp cùng ba tình huống trên PostgreSQL 18 đạt 36/36.

Còn mở bốn task trong spec 002. T029 cần người gán nhãn độc lập, T031 cần xác nhận mô hình và XAI trên dữ liệu phù hợp, T037 chờ điều kiện ML cho shadow, T039 cần phiên dùng trình đọc màn hình và bằng chứng người dùng. 36/40 là số task đánh dấu hoàn tất, không phải tỷ lệ sẵn sàng production.
