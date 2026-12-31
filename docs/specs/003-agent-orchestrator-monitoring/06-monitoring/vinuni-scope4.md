# Sau khi đọc các slide VinUni, hệ thống thay đổi gì?

[Bảng từng bài và trang](vinuni-infra.md) · [Đối chiếu triển khai ban đầu](p0-vinuni.md) · [Chỉ mục PDF và SHA-256](vinuni-pdf-index.json) · [Kết quả VN-SCOPE-4](../../../../eval/agents/vn_scope4/README.md)

**Phạm vi kiểm tra.** 13 bài Phase1 từ B2–B14 gồm 373 trang. 13 bài Phase2 từ B1–B13 gồm 253 trang. Đã đối chiếu lại 26/26 dấu băm tệp gốc trong `D:/VinUni/Phase1` và `D:/VinUni/Phase2` với chỉ mục của lần đọc trước. Không thấy Phase1 B1. Phần dưới là quyết định kỹ thuật của dự án sau khi đọc tài liệu. Các slide dùng để đối chiếu kiến trúc, không nhập nội dung khóa học vào KB chống lừa đảo.

## 1. Những thay đổi có thể chạy trên máy phát triển

| Bài và trang PDF | Thay đổi trong dự án | Cách biết có hoạt động và giới hạn |
|---|---|---|
| Phase1 B2 tr. 2,14 và B13 tr. 1,12 | Tách sai người, sai việc, hỏi lại thừa, bỏ sót và hành động sai. Đo riêng lời khuyên phải có khi người dùng đã mất tiền hoặc để lộ quyền truy cập | [Bộ chấm bổ sung](../../../../eval/agents/vn_scope4/obligations.md) đọc câu trả lời thật, 24 điều kiện cho 12 mã. Không thay kết quả người dùng thực sự chọn hành động nào |
| Phase1 B3 tr. 2–4, B4 tr. 2,14 | [Agent cục bộ](../../../../eval/agents/vn_scope4/agent.py) nhận văn bản, phân giải chủ thể và vật được nói tới rồi cập nhật từng thuộc tính. Không cần gửi transcript đến dịch vụ mô hình | Chạy riêng tiến trình không gọi LLM, reset từng phiên, có đối chứng bỏ lịch sử và giới hạn thời gian tiến trình. Lô 240 cặp không dùng EXPLAIN. Đã thử riêng API bên dưới, chưa kiểm tường lửa môi trường thật |
| Phase1 B5 tr. 3–4,14, B11 tr. 9,14 và Phase2 B13 tr. 5,9,13,20–22 | API đề xuất cho chủ phiên, xem trước, xác nhận, sửa, rút, xóa. Hạn đề xuất tối đa mười phút, không vượt hạn phiên. Lưu mã sự kiện thay vì nhét toàn hội thoại vào kho chung | [Kiểm thử nối Agent và PostgreSQL](../../../../eval/agents/vn_scope4/test_api_bridge.py) kiểm tra chưa xác nhận thì chưa đổi head, rút riêng một mã vẫn còn mã kia. Đăng nhập giả lập, chưa có giao diện xác nhận hoàn chỉnh hoặc đồng ý sử dụng dữ kiện qua phiên khác |
| Phase1 B6 tr. 1–2,16, B7 tr. 9,22 và Phase2 B6 tr. 1,6,8 | Ghim phiên bản tài liệu, URL, hash, vị trí đoạn và câu tư vấn. Phân biệt tài liệu đối chứng, tài liệu nền và hỗ trợ hành động. Bổ sung [tìm kiếm từ vựng](../../../../eval/agents/vn_scope3/search.md) trước khi quyết định có cần vector | [89 HTML đã kiểm tra](../../../../eval/agents/vn_scope3/rag.md) cùng snapshot bổ sung ngoài lô khóa, kiểm tra lại quyền trước hiển thị, 42/42 ca thu hồi muộn bị loại. Tất cả mã hiện từ chối xuất bản |
| Phase1 B8 tr. 6–9,14–16 và Phase2 B3 tr. 3,6,9 | Một giao dịch gồm sự kiện, trạng thái hiện hành, biên nhận, outbox và trace. Kiểm revision và khóa chống ghi lặp. Kiểm cả nguồn cũ sắp bị thay lẫn nguồn mới ngay trước khi commit | Nếu không đủ điều kiện thì rollback. Khi nhiều writer cùng ghi chỉ một thay đổi được chấp nhận ở thử nghiệm đã ghi trong [P0 PostgreSQL](p0-vinuni.md). Consumer nhiều worker chưa hoạt động |
| Phase1 B9 tr. 6,10–11,20,24–25 và Phase2 B4 tr. 3–4,9 | Khóa ứng viên trước, khóa riêng đề và nhãn, so phiên bản trên cùng hai nhánh có cùng câu hỏi cuối nhưng khác lời bổ sung. Tách điểm sau sửa khỏi điểm khóa | [Giao thức](../../../../eval/agents/vn_scope4/protocol.md), [khóa](../../../../eval/agents/vn_scope4/freeze.json) và [phiếu chấm mù](../../../../eval/agents/vn_scope4/blind.py). Mỗi chủ đề được cả ba tác giả mô phỏng viết. Chưa có bộ thực đủ quyền theo E2 |
| Phase2 B8 tr. 3,10–14 và B9 tr. 1,4,9 | Thử văn bản đòi bỏ quy tắc, tự xác nhận, yêu cầu quyền admin, mã nhạy cảm và ký tự ẩn. Giữ quyền ghi tại server. [Bộ kiểm tra](../../../../tests/unit/test_vn4_dialogue.py) xác nhận không đổi phiên khi chặn | Có 12 gốc nhân ba cách viết cho từng họ I01, I06, I07, I09, I10. Chưa đủ ca độc lập hoặc các kênh DOM, tệp, công cụ |
| Phase1 B12 tr. 1,13, B14 tr. 2–3,24,45 và Phase2 B10 tr. 3,6–11, B11 tr. 2,8,12–13,17–20 | Có mã trace HTTP, kiểm log theo danh sách cho phép, ghi bộ đếm ledger. Tách tỷ lệ API hoạt động khỏi chất lượng tư vấn bằng [báo cáo từng lượt](../../../../eval/agents/vn_scope4/inspect_cases.py) | Trace kỹ thuật cục bộ và báo cáo ngoại tuyến là hai đường khác nhau. Không suy ra người dùng xử lý đúng vì HTTP trả thành công |

### Bằng chứng mới trên VN-SCOPE-4

Đã chạy hai kiểm thử độc lập ngoài bộ pytest mặc định qua worktree `feature/agent-context-p0@89f426eedfdd`, PostgreSQL 15.14 tạm. Một kiểm thử dùng HTTP qua loopback trên 12 nhóm, thu 121 trace thành công, 24 xác nhận thêm hoặc rút, một lần xóa và không có reservation. Kiểm thử thứ hai dùng TestClient và DB thật với ba nhóm trọng tâm. Mỗi nhóm xác nhận thuộc tính đầu, xác nhận thuộc tính sau rồi rút riêng thuộc tính sau. Kiểm tra GET giữa mỗi bước, tổng chín thay đổi. Hai bài đạt, một cảnh báo Starlette về phiên bản httpx. Mapping nguồn và token đều giả lập. Lô hội thoại 240 nhóm chạy bằng tiến trình ngoại tuyến riêng.

Trên nhánh backend, `src/phisinglenai/api/context.md` ghi hợp đồng thử. Chạy từ gốc worktree đó bằng `python -m pytest -q -s "../PhisingLenAI/eval/agents/vn_scope4/test_api_bridge.py"` với `CONTEXT_TEST_DSN` chỉ đến cụm PostgreSQL thử được phép tạo database. Nếu thiếu DSN thì bài tích hợp bị bỏ qua.

## 2. Đo API Gemini trên dữ liệu mô phỏng riêng

[Phương pháp và kết quả](../../../../eval/agents/gemini_pilot/README.md) · [Từng lượt gọi và xếp hạng](../../../../eval/agents/gemini_pilot/evidence.json) · [Chạy lại Agent](../../../../eval/agents/gemini_pilot/context.json) · [Mẫu dự phòng](../../../../eval/agents/gemini_pilot/fallback.json)

| Bài và trang PDF | Đã kiểm bằng chương trình | Điều còn phải kiểm |
|---|---|---|
| Phase1 B3 tr. 2–4, B4 tr. 2,14 và B11 tr. 2,9,14 | Chỉ gửi gói mã đóng. Mỗi phiên giả có một lần sinh, không tự gọi lại. Loại đề xuất đổi action, thiếu ý, sai phiên bản hoặc quá hạn | Quyền thật, ledger bền vững, giới hạn hai lần, kênh gián tiếp và deadline liên dịch vụ |
| Phase1 B6 tr. 1–2,16, B7 tr. 9,22 và Phase2 B6 tr. 1,6,8 | So BM25 với Gemini Embedding 2 cùng 12 đoạn và 36 truy vấn. Vector đưa đáp án vào top 5 ở 23/24 câu nhưng đảo nghĩa phủ định và khớp cả 12 câu âm | Lọc nguồn hợp lệ trước xếp hạng, đo sự kiện sai, kiểm thu hồi trước trích dẫn, tải và bộ nhớ của chỉ mục thật |
| Phase1 B9 tr. 6,10–11,20,24–25 và B13 tr. 1,12 | Chấm lại VN4 cùng 36 câu. Yêu cầu trùng top 5 vẫn chỉ đúng mã và hành động 10/24. Khớp hạng đầu giảm còn 6/24 | Đề kín nhiều lượt và hai người chấm. Không dùng lô đã xem để duyệt ngưỡng |
| Phase1 B14 tr. 2–3,24,45 và Phase2 B10 tr. 3,6–11, B11 tr. 2,8,12–13,17–20, B12 tr. 3,5,11–12 | Tách HTTP thành công, quá hạn, sai model, token và quyết định fallback. Một phản hồi quá hạn, ba timeout và hai 503. Dựng lại 6/6 mẫu cục bộ trên dữ kiện giả | Phiên bản phục vụ thực tế, đối soát hóa đơn, dashboard phân quyền, cắt kết nối thật và chi phí trên mỗi vụ xử lý đúng |

Các ngưỡng và quyết định HOLD do dự án đặt. Slide định hướng cách đo. Không gửi slide hoặc dữ liệu người dùng tới Gemini.

## 3. Những phần mới dừng ở thiết kế

| Bài | Hạng mục chưa có bằng chứng triển khai | Bài kiểm tiếp theo |
|---|---|---|
| Phase2 B1, B2, B7 | Ingress, phân bổ CPU/GPU, pool riêng cho luật và mô hình, quota theo tài khoản | Làm đầy hàng đợi mô hình, xác nhận xử lý cục bộ và xóa vẫn dùng được. Đo tải theo số chủ đồng thời trước khi cấp replica |
| Phase2 B3–B5 | Consumer, cache chung, sao lưu và khôi phục | Phát trùng và đảo thứ tự event, dừng consumer trước ACK, giải quyết xung đột theo revision, không phục hồi dữ kiện sau PURGE |
| Phase2 B6, B8, B9, B13 | Registry quyền, đăng nhập thật, giới hạn egress, chính sách tenant, bản nguồn PUBLISHED và quy trình phê duyệt | Chủ khác đọc nhầm session, hết hạn giữa hai bước, đổi nguồn trước hiển thị, thu hồi nhiều worker. Không phát lại kết quả cache cũ |
| Phase2 B10–B12 | Collector lọc PII, dashboard admin, cảnh báo theo SLO, đối soát gateway và chi phí | Tính tỷ lệ theo mẫu số có quyền, tách rò dữ liệu, sai chủ, hành động thiếu, chi phí mỗi ca giải quyết đúng. Diễn tập phát hiện và phục hồi |
| Phase1 B9–B14 | Hai người chấm, phân xử, pilot có quyền, CI tích hợp, cơ chế dừng và quay lui | Chỉ mở pilot sau khi có E2, bằng chứng nguồn và thử quay lui. Kiểm tra giới hạn gửi LLM trên gateway trước khi mở tuyến khác |

[Thiết kế theo dõi](spec.md) · [Quyền Admin](../07-admin/spec.md) · [Điều kiện nghiệm thu](../08-acceptance/spec.md). Chưa có thay đổi hạ tầng triển khai thật, chưa merge, không dùng slide làm bằng chứng chất lượng.
