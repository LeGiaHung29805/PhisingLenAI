# M11 · Giám sát, quản trị và vận hành Agent

**Đã triển khai trên nhánh riêng. Chưa tích hợp, chưa nghiệm thu với người trực và chưa mở pilot.** M11 dựa trên `feature/frontend-session-history@4b885889ea10` để dùng phiên, bảng góp ý và hành vi xóa của M10. Nhánh làm việc là `feature/observability-admin`. Đích dự kiến là `develop` sau khi có M10. Tại lúc tách nhánh, `develop@3427da227d87` ở M9. Chưa push hay merge. Không dùng nhánh nghiên cứu làm nền thực thi.

[Phạm vi M11 và M12](../docs/KE_HOACH_TICH_HOP.md) · [T024, T025, T026, T036](../docs/specs/002-hax-postgresql-handover/tasks.md) · [Hợp đồng HTTP](../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [OpenAPI](../docs/specs/v4.1/ENG02_OpenAPI_v4.1.json)

Đối chiếu bản nghiên cứu `docs/agent-orchestrator-monitoring@23dcd5a71ec0` tại [chỉ số và U04](https://github.com/LeGiaHung29805/PhisingLenAI/blob/23dcd5a71ec0c7dac19531d7ca630dfa03164b1b/docs/specs/003-agent-orchestrator-monitoring/05-evaluation/spec.md), [06 Monitoring](https://github.com/LeGiaHung29805/PhisingLenAI/blob/23dcd5a71ec0c7dac19531d7ca630dfa03164b1b/docs/specs/003-agent-orchestrator-monitoring/06-monitoring/spec.md), [07 Admin](https://github.com/LeGiaHung29805/PhisingLenAI/blob/23dcd5a71ec0c7dac19531d7ca630dfa03164b1b/docs/specs/003-agent-orchestrator-monitoring/07-admin/spec.md) và [08 Acceptance](https://github.com/LeGiaHung29805/PhisingLenAI/blob/23dcd5a71ec0c7dac19531d7ca630dfa03164b1b/docs/specs/003-agent-orchestrator-monitoring/08-acceptance/spec.md). Các thử nghiệm VN-SCOPE trên nhánh đó vẫn độc lập. Không chuyển kết quả ngoại tuyến thành chỉ số vận hành.

## Đọc và chạy từ đâu

| Công việc | Điểm vào | Bằng chứng |
|---|---|---|
| T024 · Quyền, góp ý, tài khoản, phát hành | [Tài khoản](../src/phisinglenai/api/routes/accounts.py), [kiểm quyền và phiếu](../src/phisinglenai/api/permissions.py), [KB](../src/phisinglenai/api/routes/admin.py), [model](../src/phisinglenai/api/routes/models.py) | [Truy cập](../tests/integration/test_access.py), [quản trị](../tests/integration/test_operations.py), [nguồn và KB](../tests/integration/test_knowledge.py) |
| T025 · Giám sát và truy vết | [Đo sự kiện](../src/phisinglenai/observability/service.py), [phép tính](../src/phisinglenai/observability/queries.py), [truy vấn chi tiết](../src/phisinglenai/api/routes/traces.py) | [503 và đối chiếu](../tests/integration/test_trace_detail.py), [20 tình huống](../tests/integration/test_trace_triage.py), [sổ nhận](../tests/integration/test_monitoring_drills.py) |
| T025 · AgentOps, RAG và LLMOps | [Đối soát gửi](../src/phisinglenai/observability/reconcile.py), [quy tắc](../src/phisinglenai/observability/alerts.py), [bộ thu](../src/phisinglenai/observability/worker.py), [xử lý sự cố](../src/phisinglenai/api/routes/incidents.py) | [Gửi, hủy và quay lui](../tests/integration/test_agentops.py), [ngưỡng](../tests/unit/test_ops_policy.py) |
| T026 · Dashboard và thao tác theo vai | [Hướng dẫn giao diện](../frontend/src/features/admin/README.md), [điều hướng](../frontend/src/features/admin/AdminPage.tsx), [đối chiếu KB](../frontend/src/features/admin/KnowledgeReview.tsx) | [Chromium và Firefox](../frontend/tests/admin.browser.mjs), [kiểm DB sau thao tác](../frontend/tests/test_admin_browser.py), [kiểm thay đổi theo trường](../frontend/tests/admin.test.mjs) |
| T036 · Báo cáo chất lượng | [Nhập dữ liệu đã duyệt](../scripts/publish_ops_quality.py), [thống kê](../src/phisinglenai/observability/reports.py), [xuất](../src/phisinglenai/api/routes/exports.py), [giao diện](../frontend/src/features/admin/Reports.tsx) | [Nhãn trễ, ẩn nhóm nhỏ, tải đồng thời](../tests/integration/test_ops_reports.py) |

Để chạy cục bộ, dùng [hướng dẫn khởi tạo ứng dụng](../docs/DEVELOPMENT.md), [migration 0011](../migrations/versions/0011_operations.py) và [quy trình cấp vai, khởi động bộ thu, cấp phiếu, xử lý sự cố và phục hồi](../src/phisinglenai/observability/README.md). Mỗi môi trường cần DB riêng. Tách vai API, quan sát, dọn và chủ di trú. Sau đăng nhập, vào **Hướng dẫn → Khu vực vận hành** hoặc `/#/admin`. Dùng OIDC, không có nút tự chọn vai. Danh mục gồm tổng quan, tra cứu, AgentOps, sự cố, tài khoản, nguồn, kho tri thức, góp ý, mô hình, báo cáo và nhật ký.

## Từ lỗi 503 đến bản ghim

1. Chọn khoảng UTC nửa mở `[from,to)` tối đa bảy ngày, kiểm `as_of`, thời điểm chốt và tình trạng dữ liệu. Từ tổng quan chọn lỗi trước P1. SUPPORT dùng phiếu đúng gốc hoặc INCIDENT. AUDITOR dùng AUDIT hoặc QUALITY_REVIEW. Gửi phiếu trong header. Không đặt mã truy cập trong URL.
2. Đọc bước lỗi đầu tiên, mã nguyên nhân, thời lượng và timeline. Trước khi có bản ghim, giao diện ghi **Chưa có phiên bản ghim**. Khi đã có P1, tách phiên bản model, KB, câu hỏi, prompt và trạng thái tư vấn của đúng lần xử lý. Phân biệt lịch sử tại thời điểm trả lời với hạn mức tại lúc xem.
3. Đối chiếu hai trace đã che trong phạm vi được cấp. Bản chiếu chỉ dùng trường đã duyệt. Không hiện nội dung trao đổi, URL do người dùng gửi, cookie, token, prompt đầu vào hay phản hồi gốc của nhà cung cấp. Kiểm lại quyền trước khi tiết lộ. Ghi audit cho đọc, so sánh, từ chối và lỗi. Mã trace trong header phản hồi định danh **lần tra cứu**.
4. Khi có thay đổi, kiểm trước và sau, lý do, revision, khóa chống lặp và chứng cứ. Người cấp thêm RELEASER cần đề xuất đúng tập vai và một người khác phê duyệt trong 24 giờ. Tách biên nhận phát lại khỏi thay đổi mới. AUDITOR chỉ đọc lịch sử và siêu dữ liệu gói. Yêu cầu nội dung bản thảo cần KB_EDITOR, KB_REVIEWER hoặc RELEASER. Nếu một người có nhiều vai, nhật ký đọc nội dung ghi đúng vai KB được dùng. Không có nút tính lại P1 hay gọi nhà cung cấp từ dashboard.

### Kết quả A-04 kỹ thuật

Bài [test 20 lượt](../tests/integration/test_trace_triage.py) tạo yêu cầu thật vào API thử, xáo trộn thứ tự rồi đọc qua SUPPORT. Có 15 đánh giá tạo thành công. Năm lỗi đầu không tạo assessment.

| Nhóm | Bước mong đợi | Bản cần xác định | Đúng |
|---|---|---|---|
| 503 trước P1 | `bundle_selected` | Chưa ghim | 5/5 |
| Lỗi truy xuất | `kb_lookup` | KB | 5/5 |
| Phản hồi mô phỏng sai cấu trúc | `llm_finished` | Model diễn giải | 5/5 |
| Sửa phiên với revision cũ | `revision_checked` | Bộ câu hỏi | 5/5 |

Bài diễn tập cục bộ dùng lại bố cục [U04-VN71](https://github.com/LeGiaHung29805/PhisingLenAI/blob/23dcd5a71ec0c7dac19531d7ca630dfa03164b1b/docs/specs/003-agent-orchestrator-monitoring/07-admin/vn71-u04.md). Bản `M11-A04-LAB-1` nhận 20 chuỗi sự kiện từ API trên fixture của [kịch bản điều tra](../tests/integration/test_trace_triage.py). Mã thay thế dạng `M11-01`, bí danh phiên bản, thứ tự và thời gian tương đối. Cùng một kiểu lỗi được dựng năm lần. Bài dùng để tập xử lý, không phải 20 lỗi độc lập trong sản xuất. Trang làm bài, trang chấm và thư viện ảnh chỉ có trong thư mục kết quả cục bộ, tách khỏi bản build và Git.

Chạy trình duyệt tự động ở 360 và 1.440 px đã kiểm cả 20 phiếu, chọn từ dòng thời gian và danh sách, bỏ qua, xuất và nhập tệp. Tại 120.000 ms còn được tính, 120.001 ms bị loại. Thử thêm câu sai, mã phiếu lặp và thời gian âm. Trang không phát yêu cầu ra ngoài. Các lượt này không phải kết quả người dùng.

Có 20 lần đọc hợp lệ và 20 lần chủ động dùng phiếu sai gốc, tất cả đều được ghi audit. 20/20 lần ngoài phạm vi bị chặn. Bộ nhận mô phỏng thấy đúng 5 lần gửi khi dựng tình huống và vẫn là 5 sau điều tra. **U04 còn HOLD.** Cần giao ngẫu nhiên cho người trực độc lập, đo từ lúc nhận mã đến khi chọn đúng bước và phiên bản, đạt ít nhất 19/20 ca trong 120 giây mỗi ca, không có lượt đọc vượt quyền. Thời gian pytest không dùng để chấm U04.

## Cách hiểu số liệu

| Chỉ số | Đơn vị và mẫu số | Giới hạn |
|---|---|---|
| HTTP, 5xx, độ trễ | HTTP đã có terminal. Tách item của batch, đánh giá đã commit và lỗi chưa có P1. p50, p95 và p99 lấy thứ hạng gần trên trong tập gốc | Không lấy bình quân p95 của các worker. Mất terminal hiện thiếu sự kiện |
| Mức đầy đủ | Đếm số attempt đủ mốc khớp sổ nhận độc lập chia cho tổng đã tiếp nhận trong cùng khoảng | Xem khi bỏ lọc. Nếu mất cả DB nhận lẫn luồng trace phải đối soát với nguồn bên ngoài |
| Hạ cấp, XAI | Hạ cấp trên lượt đầu vào đầy đủ có đánh giá. Tách B1 chỉ URL. Đối chiếu E-ID, định vị, bản chụp và mã nguồn của các tín hiệu được xếp hạng | Diễn tập có 1/2 lượt đủ đầu vào bị hạ cấp, 1 URL đơn và 1 lỗi 503 nằm ngoài mẫu số. Thiếu căn cứ không đồng nghĩa chính xác |
| Mời và mở phiên | `invite_verify` cùng tuyến VERIFY là điều kiện mời. Đếm phiên mở theo `opened_at`, tách bỏ qua, quay lại, lượt đọc và phiên còn mở | Chưa đo việc người dùng thực sự nhìn thấy lời mời. Kết quả gần hiện tại còn có thể đổi |
| Ngữ cảnh | Đo vòng đời đề xuất, số lệnh ghi, 4xx tách 5xx, sửa, rút một phần và xóa cả phiên riêng. Khi tính UNKNOWN, lấy câu trả lời còn hiệu lực theo revision | Không cộng lại cùng câu khi phát lại, không dùng khai báo làm nhãn cho P1 |
| RAG | Tỷ lệ MATCH và ERROR chia cho lượt có bật tra cứu. Thống kê kiểm trích dẫn, nguồn cũ và mẫu dự phòng | Không suy ra Recall@5 khi chưa có bộ truy vấn chuẩn. Khoảng trống chỉ theo ngày UTC, bản KB và mã lý do đủ ít nhất 5 chủ, làm tròn xuống bội số 5 |
| Tư vấn | Tỷ lệ TEMPLATE chia cho số phản hồi tư vấn mới. Theo dõi riêng trường hợp dự phòng sau khi cam kết gửi | Fixture giao diện có 3/4 phản hồi theo mẫu. Đây là kiểm tra phép tính, không ước lượng độ chính xác hoặc tiết kiệm thực tế |
| LLMOps | Giữ chỗ → cam kết gửi → có bằng chứng giao vận → thành công. Tách chưa xác định, trễ, từ chối, hủy, timeout, token, độ phủ chi phí | M9 vẫn giới hạn 1 lần gửi trên mỗi đánh giá. Không gửi lại khi chưa rõ giao vận. Thiếu giá hiển thị chưa xác định. Không gộp nhiều model thành tiền khi chưa biết đơn vị |

Xem [quy ước quan sát](../docs/GIAM_SAT_VA_TRUY_VET.md). Dữ liệu danh sách mới chốt theo `as_of`, con trỏ gắn người, revision, bộ lọc, vai, môi trường và phiếu nếu có. Giới hạn 2.000 dòng, 20 dòng mặc định, tối đa 100 mỗi trang. Phép tổng hợp trace quét tối đa 10.000 lần thử hoặc 100.000 sự kiện. Khi bị cắt, thu hẹp thời gian. Danh sách nguồn, KB và model cũ vẫn phân trang theo ID. Trace và dữ liệu đối soát liên quan có hạn 30 ngày. Truy cập audit giới hạn cửa sổ lưu 90 ngày. Không tự động xóa audit gốc.

### Đối soát ngữ cảnh và lần trả lời đầu tiên

- Đề xuất theo thời điểm tạo, trạng thái tại `as_of`. Ca thử có năm bản xem trước, ba xác nhận, một bị thay và một hết hạn. Tỷ lệ nhận trên bản hợp lệ là 3/3. Tỷ lệ hết hạn là 1/5. Hai lần phát cùng khóa chỉ tạo một bản xem trước. Mất biên nhận thì báo thiếu, không tự kết luận là hết hạn.
- Lệnh ghi tính theo lúc nhận. Một lần lỗi 503 rồi thử lại thành công cho tỷ lệ lỗi 1/2 và đúng một thay đổi. Chọn sửa rồi rút có hai bộ đếm riêng. Chi tiết nằm trong [quy ước vòng đời](../src/phisinglenai/observability/README.md#đọc-vòng-đời-ngữ-cảnh) và [kiểm thử](../tests/integration/test_agentops.py).
- Chỉ phản hồi có nội dung tư vấn đầu tiên sau xác nhận mới làm tăng mẫu số. Hai tab cùng mở, nối lại, phát lại và đọc sang cửa sổ khác được kiểm riêng. Thu hồi trước lần đọc đầu chỉ trả lời chung. Sau khi xóa, không còn liên kết đến sự kiện ngữ cảnh, không mất số đếm lịch sử.

## Cảnh báo và ứng phó

[Chính sách ops-1](../src/phisinglenai/observability/alerts.py) · [Bảng ngưỡng và mỗi bước xử lý](../src/phisinglenai/observability/README.md) · [Lệnh dành cho đầu mối cấp phiếu](../scripts/ops_access.py)

- M-01. Thử mất terminal, phát bù sau khi cửa sổ đã đóng, gửi trùng một event và hết hạn. Tìm được 503 trước P1. Trả thiếu mốc khi chưa đủ dữ liệu. Sau phát bù chỉ có một kết quả. Kiểm riêng trường hợp chỉ còn sổ nhận và trường hợp hai lần cam kết gửi cùng gốc rơi vào hai chu kỳ khác nhau.
- M-02. Đã đưa sự kiện và sổ nhận vào PostgreSQL, chạy bộ thu trên ba cửa sổ độc lập. Kết quả lần lượt là `NORMAL` với 1/100, `FIRING` với 2/120 và `INSUFFICIENT` với 2/30. So với ngưỡng nghiêm ngặt trên 1% và ít nhất 100 phản hồi trong 5 phút.
- M-03. Kiểm STALE khi thiếu heartbeat hoặc trễ hơn 300 giây. Khi trục trặc ở kho audit, thao tác quản trị bị chặn và không tiêu thụ tệp tải. Việc trả P1 phụ thuộc giao dịch đánh giá và mốc commit bắt buộc. Kiểm giá chưa biết, TTL, xóa phiên và quyền tối thiểu của bộ thu, API và bộ dọn.
- M-04. Trong DB thử, đưa phát hiện `REVOKED_SOURCE_USED` đã xác nhận qua kênh nội bộ để mở P0. SUPPORT nhận việc, bị từ chối quay lui với 403. RELEASER dùng con trỏ cũ nhận 409, dùng đúng con trỏ quay lui thành công. Lượt mới dùng gói thứ nhất ở epoch 3, đánh giá trước đó vẫn ghi gói thứ hai. Xác minh tái diễn mở lại và lịch sử còn tham chiếu cũ. Ca riêng `PRIVACY_BREACH` kiểm người xử lý tự đóng bị chặn, chứng cứ sửa không thay thế biên bản kiểm tra lại, người khác đóng được khi đủ điều kiện. Kiểm thử mô phỏng đồng hồ hai cửa sổ, không chờ thời gian thật. Dữ liệu này kiểm đường tiếp nhận cảnh báo, quyền và tác dụng quay lui. Chưa có hệ thống giám sát bên ngoài tự phát hiện nguồn cấm trong nội dung thật.

Bộ thu chạy một chu kỳ cho mỗi lần gọi. Cửa sổ tỷ lệ lùi 30 giây để lượt đang xử lý kịp ghi terminal. Cảnh báo nguy cấp do đầu mối xác nhận mở ngay trong giao dịch. Tín hiệu không đủ mẫu hoặc thiếu sổ không chứng minh phục hồi. Nhóm theo môi trường, mã luật và phiên bản, tối đa một thông báo lặp trong 15 phút. Bộ thu lưu trạng thái để giao diện đọc. Chưa cấu hình tiến trình định kỳ, gọi điện, email hay thông báo tới kênh trực.

**Điều kiện đóng.** ACKNOWLEDGED xác nhận đã nhận việc. MITIGATED cần mã cô lập, thu hồi, quay lui hoặc biên bản sửa còn phù hợp với sự cố. Lệnh mở lại RAG hoặc EXPLAIN cần smoke đúng thành phần sau lần thay đổi gần nhất. Khi đóng, cần hai khoảng quan sát đủ mẫu không chồng lấn và bộ thu còn mới, đủ dữ liệu. P0 và P1 cần thêm `RESOLUTION_CHECK` của AUDITOR độc lập cho đúng sự cố sau lần giảm thiểu gần nhất. P0 còn cần người đóng khác người nhận và người khắc phục. Không chấp nhận chỉ một dòng audit chung, xác nhận sai vụ việc, xác nhận của chính người thao tác hoặc bằng chứng của tài khoản đã đổi quyền.

<a id="bao-cao"></a>

## Nhãn đến trễ, drift và xuất báo cáo

Bảng chất lượng và danh sách run chỉ dành cho ML_ENGINEER và AUDITOR. Tách đánh giá đã có nhãn khỏi tổng đã đánh giá, hiển thị độ phủ, tuổi nhãn và số nhóm độc lập. Phản hồi người dùng nằm ở hàng đợi xét duyệt riêng. Đầu mối tin cậy nhập lô đã thẩm định, không lấy test cuối hoặc nhãn tự khai.

| Phép tính | Quy ước |
|---|---|
| Confusion matrix, recall, FPR, macro-F1 | Dùng ngưỡng của bản tham chiếu đã đóng trước thời điểm tạo đánh giá. Chưa có ngưỡng hoặc mẫu số thì để trống chỉ số phụ thuộc |
| CI 95% | Lấy mẫu lại nguyên nhóm, 1.000 vòng, seed 11036. Cần ít nhất 10 nhóm và 950 vòng hợp lệ cho từng chỉ số. Tính cho recall, FPR, macro-F1 |
| PR-AUC, ECE, Brier | Average precision theo bước, xử lý điểm bằng nhau cùng lúc. ECE dùng 10 khoảng bằng nhau. Brier dùng sai số bình phương trung bình |
| Drift | PSI trên 10 khoảng xác suất, làm trơn 0,5 ở mỗi ô của cả hai mẫu. Tách chênh lệch tỷ lệ dữ liệu DOM. Không thay ngưỡng chạy thực |
| Bảo vệ nhóm nhỏ | Kiểm theo ngày UTC, ô kết quả và độ phủ DOM trong từng tuyến, bundle và tham chiếu. Nếu một ô quan sát có dưới 5 chủ khác nhau thì ẩn cả nhóm cùng tổng có thể suy ngược. Không lấy số lượt thay cho số chủ |

### Mẫu nhập dành cho người vận hành

Dưới đây là ví dụ cấu trúc, toàn bộ mã và số liệu là minh họa. Không dùng làm chứng cứ. Trong môi trường thật, cất tệp ngoài Git, đặt quyền đọc tối thiểu. Dùng nhóm đã được xác nhận độc lập. Lưu biên bản thẩm định và nguồn dữ liệu ở kho có kiểm soát. Không đưa URL, nội dung hội thoại, thông tin liên hệ hoặc lý do tự do vào JSON.

```json
{
  "env": "test",
  "reviewer_id": "00000000-0000-4000-8000-000000000001",
  "verifier_id": "00000000-0000-4000-8000-000000000002",
  "labels": [{
    "assessment_id": "00000000-0000-4000-8000-000000000003",
    "is_phishing": true,
    "adjudicated_at": "2026-12-27T09:20:00Z",
    "source": "INDEPENDENT_REVIEW",
    "group_digest": "7777777777777777777777777777777777777777777777777777777777777777"
  }],
  "references": [{
    "bundle_id": "B3",
    "reference_version": "ref-demo-01",
    "frozen_at": "2026-12-01T00:00:00Z",
    "threshold": 0.63,
    "bins": [40, 20, 5, 4, 3, 3, 4, 5, 16, 20],
    "dom_share": 0.8
  }],
  "runs": [{
    "bundle_id": "B3",
    "run_id": "run-demo-01",
    "data_card": "8888888888888888888888888888888888888888888888888888888888888888",
    "recall": null, "fpr": null, "coverage": null
  }]
}
```

Kiểm tra env, hai người khác nhau còn ACTIVE và có đúng vai AUDITOR, ML_ENGINEER. Không để họ tự duyệt dữ liệu của mình. Thời điểm thẩm định phải từ khi tạo đánh giá đến hiện tại và đánh giá còn trong 30 ngày. Nguồn nhãn dùng `INDEPENDENT_REVIEW` hoặc `VERIFIED_INCIDENT`. Giới hạn lô 1 MiB, tối đa 500 nhãn, 20 bản tham chiếu, 100 run. Lệnh kiểm tra rồi ghi cả lô và audit trong một giao dịch. Gửi lại cùng nội dung trả cùng mã băm, không hồi sinh nhãn đã bị xóa.

```powershell
uv run --locked python -m scripts.publish_ops_quality --env test --file $verifiedFile
```

Đây là công cụ của chủ di trú. Kiểm tra vai và mã băm không thay thế khâu xác minh người thực sự ký biên bản. Không cấp lệnh này cho người dùng HTTP.

### Quy trình xuất

1. AUDITOR dùng phiếu AUDIT của chính mình, chọn từ 1 đến 7 ngày UTC đã kết thúc trong 30 ngày gần nhất. UI cung cấp kỳ 1 hoặc 7 ngày. Màn hình và tệp xuất dùng cùng kỳ. API xem chất lượng cũng từ chối hai biên không tròn ngày để giảm nguy cơ suy ngược từ hai khoảng lệch nhau vài phút. API trả 202 cùng biên nhận READY khi đã tạo xong trong giao dịch, không có hàng đợi xuất nền.
2. Khi không có nhóm đủ điều kiện hoặc bị cắt dữ liệu, dừng xuất. Tệp chỉ gồm số liệu tổng hợp. Mã trace, ID tài khoản, assessment, phiên và nhóm gốc không có trong tệp.
3. Kiểm lại người tạo, môi trường, phiếu, quyền, hạn và SHA-256 trước khi tải. Hiệu lực tối đa 15 phút và không quá hạn phiếu. Ghi audit và xóa payload trong giao dịch. Hai yêu cầu đồng thời chỉ một lần trả 200, lần còn lại 410. Nếu mất kết nối sau commit, phải tạo bản xuất mới. Firefox đối chiếu SHA-256 của byte thực nhận với biên nhận.

## Đối chiếu quyền, trang và phiên bản

| Mã | Phạm vi đã có bằng chứng máy | Việc cần kiểm thêm |
|---|---|---|
| A-01 | API từ chối sai vai hoặc stale revision. Đường dẫn trực tiếp của USER bị chặn. AUDITOR chỉ đọc lịch sử KB. Tài khoản có thêm KB_REVIEWER xem và duyệt theo đúng vai. Kiểm từ chối, replay và đổi quyền | Duyệt đủ từng cặp màn hình và vai bằng SSO triển khai, cả thu hồi giữa ca trực. A09–A10 chưa có |
| A-02 | Kiểm quyền khi so trace và khi tạo, đọc trạng thái, tải tệp. SUPPORT bị chặn xuất. Mất vai, sai phiếu, hai lần tải, lỗi audit và nhóm ít chủ được thử độc lập | Cấu hình lưu trữ, giám sát và quy trình cấp phiếu thật |
| A-03 | Cố định `as_of`, từ chối đổi người, sửa bộ lọc hoặc con trỏ. Thử thêm và mất dòng giữa hai trang. Từ chối khoảng 8 ngày. Phân biệt tập trống, thiếu dữ liệu và lỗi | Chạy ở quy mô dự kiến và nhiều người trực đồng thời |
| A-04 | 20/20 cặp bước và phiên bản đúng qua API, 20/20 truy cập thử sai gốc bị chặn | Người trực độc lập và đo thời gian U04 |

### Đo cục bộ giới hạn 2.000 dòng

[Bài thử phân trang](../tests/integration/test_trace_window.py) tạo 2.001 trace và 6.003 sự kiện 503 tổng hợp. Hai lượt có thể có cùng timestamp. Mở 20 trang, mỗi trang 100 dòng. Chèn một lượt trễ sau trang đầu. Sau 20 trang thu đúng 2.000 mã riêng biệt theo thứ tự cũ và vẫn hiện PARTIAL. Tra thẳng mã ngoài giới hạn trả đúng 1 kết quả. Tổng quan làm mới có 2.002 yêu cầu. Dữ liệu tệp đo chỉ gồm số đếm và thời lượng, không ghi mã truy vết, payload hoặc con trỏ.

Trên PostgreSQL 16 mới khởi tạo, kế hoạch đầu tiên của phép đối soát sổ nhận đã lọc bỏ 12.008.001 cặp ở bước nối. Hai yêu cầu tổng quan trước tối ưu mất 2.837,43 và 2.935,52 ms. Sau khi tra theo chỉ mục `attempt_id` và dùng phép nối `LATERAL`, hai lần đo cùng kịch bản mất 186,88 và 239,35 ms. Đây là hai quan sát trên từng cụm tạm, chưa đủ để ước lượng độ trễ vận hành. Mỗi lần chạy mới có thể khác do trạng thái bộ nhớ đệm và thống kê. Thời gian bao gồm TestClient, xác thực, SQL, ghi audit và tuần tự hóa, không bao gồm Internet hay thời gian trình duyệt. Không dùng làm p95 P1.

## Tái hiện

Dùng Python 3.12, Node 22 và PostgreSQL thử tách biệt. Đặt `CONTEXT_TEST_DSN` bên ngoài repo cho tài khoản có quyền tạo và dọn DB, role thử. Khi có bộ công cụ tương ứng, đặt `PG_TEST_BIN` đến thư mục chứa pg_dump và pg_restore cùng major. Không trỏ vào dữ liệu phục vụ. Cài sẵn Chromium và Firefox của Playwright. Các lệnh dưới đây chạy từ gốc nhánh M11.

```powershell
uv sync --locked --group ml
npm --prefix frontend ci
uv run --locked alembic heads
$env:M11_EVIDENCE_DIR = "artifacts/runs/m11/db"
uv run --locked --group ml pytest -q --show-capture=no tests
npm --prefix frontend run test:api
npm --prefix frontend run typecheck
npm --prefix frontend run build
node scripts/check_workbench.cjs
node scripts/check_workbench_demo.cjs
node scripts/check_workbench_sync.cjs
node frontend/tests/check-build.mjs
$env:M4_EVIDENCE_DIR = "artifacts/runs/m11/browser"
uv run --locked --group ml pytest -q --show-capture=no frontend/tests/test_assessment_browser.py frontend/tests/test_admin_browser.py
$env:M6_TEST_MODELS = "1"
$env:M4_EVIDENCE_DIR = "artifacts/runs/m11/replay"
uv run --locked --group ml pytest -q --show-capture=no frontend/tests/test_assessment_browser.py
Remove-Item Env:M6_TEST_MODELS
```

Kịch bản UI chạy qua HTTPS, OIDC thử cục bộ, hai tiến trình API và PostgreSQL. Trình duyệt chụp sau khi tải font, kiểm chiều rộng, trường riêng tư, lưu trữ cục bộ và axe theo WCAG 2.0, 2.1 mức A và AA. Kết quả tự động không thay thế thử bằng trình đọc màn hình và người dùng thật. Xem [workflow kiểm tra](../.github/workflows/checks.yml) và [cách đọc kết quả replay M6](m6-xai.md).

<a id="replay-016"></a>

## Đối chiếu độc lập với kết quả replay 016

Phép đối chiếu dùng lại gói B1 và B3 `RESEARCH_ONLY` đã khóa của M5, trên 12 đầu vào tổng hợp phát hai lần theo hai chế độ. [Kịch bản](../tests/integration/test_model_replay.py) kiểm hash manifest, trọng số, hiệu chuẩn, giá trị tham chiếu, bằng chứng, quyết định và việc từ chối nạp ở production. Không huấn luyện, không mở test cuối, không sử dụng Gemini. Đề xuất ngữ cảnh và nguồn KB trong ca này là dữ liệu thử. Bộ 12 cặp không đại diện phân phối thực hoặc bộ 240 nhóm VN-SCOPE.

| Đối chiếu trên PostgreSQL 16 | Kết quả |
|---|---|
| Sổ nhận và trace | 170/170 yêu cầu nghiệp vụ có chuỗi hoàn tất. Không có lượt ngoài sổ. Đọc lại các trace gốc bằng vai SUPPORT với phiếu INCIDENT hợp lệ. Cả 24/24 khớp phiên bản model, bộ câu hỏi và KB sau thu hồi |
| Đánh giá | 12 chỉ URL, 12 có HTML. Cả 24 giữ nguyên P1, quyết định và bằng chứng qua đọc lại. Khi nguồn bị thu hồi, trạng thái kiểm tra sẵn sàng trả 503. Lịch sử còn truy được, dừng tư vấn theo nguồn cũ |
| Đóng góp XAI | B1 có 44/54 đóng góp gắn E-ID. B3 có 54/60. Tổng 98/114, tương đương 85,96%. 16 tín hiệu không gắn nguồn. Không có E-ID trỏ sai bản chụp, mã nguồn hay vị trí trong phép kiểm này |
| Ngữ cảnh | 7 bản xem trước, 7 xác nhận, 11 thay đổi dữ kiện đã ghi. Không có lỗi lưu, lệnh bị từ chối hoặc thiếu kết quả đối soát |
| Truy xuất và tư vấn | 7/7 lượt tra cứu đã bật khớp và dùng mẫu. 17 lượt tắt tra cứu, dùng hướng dẫn chung. Tỷ lệ dùng mẫu trên tất cả tư vấn mới là 7/24, tức 29,17%. 48 lượt đọc lại được tách riêng |
| Ngân sách | 24/24 đánh giá có 0 lần gửi, 0 giữ chỗ. Không dùng kết quả này để ước lượng chi phí tiết kiệm cho lưu lượng thật |

**Lỗi tìm được khi kiểm lại.** Lần đo đầu bỏ sót cả 7 trả lời theo mẫu. API xác nhận chỉ trả revision, tư vấn đầu tiên xuất hiện lúc ứng dụng đọc đánh giá. Trước sửa, AgentOps loại mọi GET. Sau sửa, theo dõi lần trả lời đầu của từng sự kiện đã xác nhận và kiểm lại 7/7 bằng dữ liệu từ API người dùng. Thay đổi sửa phép đếm. Nội dung tư vấn, P1 và số lượt gửi giữ nguyên.

Nếu máy có gói replay nội bộ đúng hash, đặt `M5_REPLAY_ROOT` qua môi trường riêng. Bỏ `M6_TEST_MODELS` trước khi chạy. Đường dẫn không chứa trong repo. Bản sao thông thường chỉ chạy fixture công khai.

```powershell
$env:M11_EVIDENCE_DIR = "artifacts/runs/m11/checked-replay"
$env:M4_EVIDENCE_DIR = "artifacts/runs/m11/checked-browser"
uv run --locked --group ml pytest -q --show-capture=no tests/integration/test_model_replay.py
uv run --locked --group ml pytest -q --show-capture=no frontend/tests/test_assessment_browser.py
uv run --locked --group ml python -m eval.agents.evaluate
```

[Đối chiếu M6](m6-xai.md) · [Kiểm thuật toán và giới hạn M9](m9-agent.md) · [Số liệu tổng hợp M11](m11-measurements.json)

### Hồi quy Agent trên 16 ca cũ

| Bộ chọn | Hành động đúng | Recall@5 trên 9 câu có đáp án | Gửi ra ngoài |
|---|---|---|---|
| V2 | 15/16 | 8/9 | 0 |
| V3 | 16/16 | 9/9 | 0 |

Chênh lệch ghép cặp về hành động là +6,25 điểm phần trăm, khoảng 95% từ 0 đến +18,75. Cả hai không có câu hỏi lặp, trích dẫn sai, hành động cấm hoặc tư vấn cũ trong bộ này. Giữ mặc định V2. Mẫu nhỏ, dùng lại và không có đánh giá của người dùng. M11 không thay luật chọn câu hay mô hình.

## Kết quả kiểm thử cục bộ

Windows, Python 3.12.14 và Node 22.19.0. Dùng PostgreSQL khởi tạo mới cho từng lượt, API trên quyền runtime và role riêng cho quy trình hậu kiểm. Cùng một bộ pytest được chạy trên ba phiên bản. Không cộng số lần chạy thành số ca độc lập.

| Nhóm kiểm | Kết quả |
|---|---|
| PostgreSQL 15.14 | 500 ca đạt trong 187,14 giây. Kiểm sao lưu và phục hồi bằng pg_dump và pg_restore |
| PostgreSQL 16.16 | 500 ca đạt trong 154,96 giây. Kiểm phục hồi trên cụm cục bộ qua bản sao DB mẫu |
| PostgreSQL 18.7 | 500 ca đạt trong 170,60 giây. Kiểm phục hồi trên cụm cục bộ qua bản sao DB mẫu |
| Hợp đồng, API và React | 34/34 test Node đạt. Kiểm kiểu, đối chiếu kiểu sinh theo OpenAPI, build, kiểm thư mục build và ba bộ kiểm Workbench đều đạt |
| Trình duyệt PostgreSQL 16 | Hai luồng người dùng và Admin đạt trong 86,56 giây. Replay mô hình thử đạt trong 47,25 giây. Replay 016 đạt trong 42,04 giây |
| Đối chiếu riêng replay 016 | 1/1 ca tích hợp đạt trong 14,29 giây. Không nằm trong 500 ca mặc định vì cần gói nghiên cứu cục bộ |
| Kiểm hiển thị | 53 lần chụp qua các bài tự động, gồm 25 người dùng, 16 quản trị, 6 phát lại với trọng số thử và 6 với gói 016. Không thấy vi phạm qua các luật axe đã bật. Hai lượt replay chụp lại cùng sáu trạng thái. Cỡ rộng 360, 390, 1.024 và 1.440 px |
| Kiểm tĩnh | Ruff kiểm định dạng và import cho 25 tệp Python mới. E9 và F đạt trên mã thay đổi, trừ F401 và F811 với fixture ở test. Alembic có một head `0011` |

Mỗi lượt pytest trên có cảnh báo Starlette TestClient về httpx. Chưa đổi dependency chỉ để tắt cảnh báo. Chưa chạy CI từ xa cho M11. Kết quả trình duyệt tự động không kết luận về khả năng sử dụng với trình đọc màn hình hay người trực thật.

[Số liệu từng lần chạy](m11-measurements.json) giữ số đếm, thống kê thời gian và kết quả đối soát dưới dạng tổng hợp. A-03 chạy tuần tự trong một kịch bản, 2.001 lần thử và 6.003 sự kiện, 20 trang lấy đúng 2.000 mã khác nhau. Một dòng đến muộn không làm thay đổi các trang đang đọc. Tra chính xác lấy thêm được dòng nằm ngoài mức cắt. Sau làm mới có 2.002 lượt. Trường `search_first` gộp hai mẫu khác nhau gồm mở danh sách và tìm chính xác. `summary` chỉ có hai mẫu, `search_next` có 19 và `detail` có 21. Các phân vị này mô tả lượt chạy cục bộ, chưa dùng làm cam kết hiệu năng.

## Còn thiếu và điều kiện bàn giao

Trên nhánh này có **31/40** mục được đánh dấu ở [002](../docs/specs/002-hax-postgresql-handover/tasks.md), gồm T024, T025, T026 và T036 của M11. Đây là số mục triển khai trên chuỗi M10 và M11. Nhánh `develop` vẫn ở M9. Không dùng tỷ lệ đầu việc để suy ra tỷ lệ đạt nghiệm thu.

| Việc còn mở | Điều kiện kiểm tiếp |
|---|---|
| U04 và luồng đặc quyền | Giao người trực độc lập 20 mã ngẫu nhiên có phạm vi, đo thời gian máy chủ, kiểm phiếu, thu hồi quyền giữa phiên, audit và đọc sau khi xóa. Cần ít nhất 19/20 đúng cả bước và phiên bản trong 120 giây mỗi ca, không truy cập ngoài quyền |
| Vận hành thật | Cấu hình IdP, OIDC, HTTPS, quyền DB, người phát hành phiếu, lịch gọi bộ thu, cảnh báo tới người trực và cảm biến vi phạm độc lập. Thử tải nhiều người trực, DB chậm, hết dung lượng và kịch bản phục hồi có áp lại sổ xóa. Mới đo trên máy cục bộ |
| Agent và giám sát mở rộng của 003 | Tách chất lượng tư vấn sau đổi chủ thể, sửa và rút, độ trung thực theo lượt, tình huống mất quyền và ngân sách. Cần tập chuẩn riêng cho Recall@5. Còn thiếu trọn bộ F01–F25, đo lại thời gian từ khi thu hồi đến lần chặn đầu, đo đổi cách diễn đạt và kiểm duyệt bộ câu hỏi theo nhóm với mọi phương án xem trước A6. Chưa có giám sát từ trình duyệt đến máy chủ trên hệ thống thật |
| Nhà cung cấp | Đường M9 hiện chặn ở một lần gửi cho mỗi đánh giá. Lượt kiểm bộ thu dùng gateway giả lập. Chưa đo Gemini thực, chi phí theo hóa đơn, thông lượng nhà cung cấp hay độ trễ mạng. Cần cấu hình đơn vị tiền, bảng giá, đồng ý gửi và so với sổ ngoài trước khi báo chi phí |
| T029 và T031 | Gán nhãn kép 100 mẫu, phân xử bất đồng, giữ UNKNOWN riêng. Đánh giá độc lập theo nhóm, lát cắt, độ phủ, CI95, P1 và XAI. Báo cáo thử không cấp quyền mở test cuối |
| T032–T034 | Hoàn thiện thẻ ngữ cảnh có đồng ý, lịch thu thập có danh sách nguồn được phép, chống trùng, dừng và audit. Thêm tùy chọn rút gọn khi UNCLEAR, thông báo đổi bản và dự phòng khi thu hồi |
| T037 | E04a/b/E05 chỉ chạy shadow khi qua điều kiện ML. Không thay P1 đang phục vụ |
| M12 · T038–T040 | Kiểm nghiệm thu liên mốc và đủ 26 tình huống, kiểm bàn phím và trình đọc màn hình với người dùng, chạy lại quickstart bằng môi trường mới, kiểm sổ xóa sau phục hồi và hoàn tất hướng dẫn vận hành |
| Tích hợp | M10 cần được duyệt riêng trước M11. Cần CI nhánh M11, rà diff với đích đã cập nhật, chạy lại kiểm thử trên bản tích hợp nếu được phép. Chưa push, chưa mở PR, chưa merge, chưa triển khai pilot |

### Các thao tác còn thiếu trong hợp đồng

Đối chiếu trực tiếp `app.openapi()` với [OpenAPI](../docs/specs/v4.1/ENG02_OpenAPI_v4.1.json) cho thấy 55/60 cặp method và path, thuộc 49/53 đường dẫn. Có 35 thao tác trong `/api/v1/admin` và không có thao tác nằm ngoài hợp đồng. Đây là độ phủ đường dẫn, không phải tỷ lệ ca nghiệm thu đã qua. Hai mục A09 và A10 sau chưa có màn hình nghiệp vụ hoàn chỉnh.

| Mục | Thao tác còn thiếu |
|---|---|
| T032 | `GET /api/v1/context/cards`, `POST /api/v1/context/decision` |
| T033 | `GET /api/v1/admin/collection/jobs`, `POST /api/v1/admin/collection/jobs`, `POST /api/v1/admin/collection/jobs/{id}/stop` |
