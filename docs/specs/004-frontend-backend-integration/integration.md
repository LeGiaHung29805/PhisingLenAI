# Bản đồ kết nối React và backend

[Đặc tả 004](spec.md) · [Hợp đồng HTTP](../002-hax-postgresql-handover/contracts/api.md) · [OpenAPI](../v4.1/ENG02_OpenAPI_v4.1.json) · [Cấu hình](../../CONFIGURATION.md)

## Mốc đối chiếu

Đã đối chiếu mã tại `develop@797630a` ngày 29/12/2026. M10 có trang lịch sử, xác minh và góp ý. M11 có quản trị. M12 bổ sung kiểm thử liên thông. Sự hiện diện của một đường dẫn trong OpenAPI chưa đủ chứng minh giao diện đã gọi được nó.

Bản [V1 tại d1e16ab](https://github.com/LeGiaHung29805/PhisingLenAI/blob/d1e16abf1540ecb7213ee381c7d9373b2c1b00c3/v1/spec.md) ghép mã từ nhiều commit vào thư mục chạy cục bộ. Chỉ đưa riêng thư mục v1 vào nhánh chính sẽ không đưa bảng dữ kiện vào ứng dụng React mặc định. T032–T033 ở `feature/rag-cards-collection@11f7ecc` bổ sung giao diện duyệt dữ kiện và lịch nguồn. Đây là hai phần phải kiểm tra riêng trước khi phát hành.

## Từ màn hình đến dịch vụ

Các đường dẫn dưới đây dùng tiền tố `/api/v1`. [Client](../../../frontend/src/services/api.ts) dùng cùng origin. Dùng kiểu sinh từ hợp đồng. Không đổi tên trường hoặc tạo đường dẫn song song.

| Luồng | Thao tác | Trạng thái cần kiểm chứng |
|---|---|---|
| Vào ứng dụng | GET `/phishing/health`, GET `/phishing/ready` | Phân biệt mất API, chưa sẵn sàng và thiếu OIDC. Kiểm tra lại chủ động. Hai probe không yêu cầu đăng nhập. |
| Đánh giá | POST `/phishing/analyze`, POST `/phishing/analyze/batch`, GET `/phishing/assessments/{id}` | USER. Đối chiếu mã lượt, P1, phạm vi URL hoặc HTML, E-ID và bản chụp. Mỗi mục có khóa riêng. Giữ thứ tự cả khi có lỗi. |
| Xác minh | POST `/phishing/verify/start`, POST `/phishing/verify/answer` | Chỉ bắt đầu theo lựa chọn hợp lệ. Đọc lại lượt để tiếp tục. Xác nhận trước khi ghi, không đổi P1. |
| Lịch sử | GET và DELETE `/phishing/assessments`, DELETE `/phishing/assessments/{id}`, DELETE `/phishing/verify/sessions/{id}`, GET `/phishing/deletions/{id}` | Phân trang theo chủ. Tách xóa phiên, xóa lượt và xóa đến mốc xác nhận. Theo dõi công việc xóa hàng loạt đến trạng thái cuối. |
| Tùy chọn và góp ý | GET và PATCH `/phishing/preferences`, POST `/phishing/feedback` | Thử thay đổi từ hai tab. Chỉ báo đã tiếp nhận khi nhận 202. Không chuyển góp ý thành nhãn tự động. |
| Vận hành | GET `/admin/access`, GET `/admin/monitoring/summary`, GET `/admin/monitoring/traces/{id}`, GET `/admin/feedback`, POST `/admin/feedback/{id}/review` | Kiểm lại quyền khi chuyển màn hình. API kiểm quyền mỗi yêu cầu. Trace chi tiết cần phiếu. Kiểm cả truy cập trực tiếp. |

## Phần nối còn lại

1. **Tách chế độ hiển thị.** Giữ demo v14 độc lập với proxy API. Gắn nhãn dữ liệu tổng hợp trên giao diện replay và mọi báo cáo. Không cho bản vận hành tự chuyển sang dữ liệu mẫu khi mất kết nối.
2. **Đưa phần bổ sung dữ kiện vào phiên đang mở.** Backend có GET và DELETE `/phishing/assessments/{assessment}/sessions/{session}/context`. Trong giao diện xác minh, đọc trạng thái hiện hành, hiển thị bản xem trước trên thiết bị. Sau khi người dùng đồng ý, gửi POST vào đường dẫn trên nối với `/proposals`, sau đó POST `/confirm` cho đúng đề xuất và phiên bản. Đọc lại dữ kiện và lời khuyên. Hủy xem trước không ghi. Câu gốc không vào request, nhật ký hoặc lịch sử. Không bật gửi ngoài theo mặc định.
3. **Bổ sung quản trị có điều kiện.** Chỉ nối duyệt thẻ và lịch nguồn khi dịch vụ tương ứng có quyền, hợp đồng và kiểm thử đạt. Tách đồng ý đóng góp khỏi lưu dữ kiện phiên. Thử thu hồi nguồn, tải lại trên worker thứ hai và kiểm tra không còn trích dẫn đã thu hồi.
4. **Bỏ phụ thuộc vào bản ghép thủ công khi bàn giao.** Tích hợp mã nguồn và kiểm thử đã duyệt vào cây ứng dụng chuẩn. Từ bản checkout sạch, cài theo lockfile, tạo cơ sở dữ liệu thử mới, áp migration, cấu hình OIDC và kho thử theo [hướng dẫn](../../../frontend/src/features/assessment/README.md). Chạy hai worker với kho dùng chung. Kiểm lại bản build và hợp đồng trước khi mở giao diện. Không đóng gói khóa, mô hình thử hoặc tài khoản mẫu vào ứng dụng phát hành.

## Lỗi và bằng chứng nghiệm thu

- Với 401, xóa trạng thái riêng và yêu cầu đăng nhập. Với 403 hoặc 404, ẩn dữ liệu không thuộc quyền. Với 409, tải lại trạng thái và xin xác nhận mới. Với 429, tôn trọng Retry-After. Với 503, báo chưa sẵn sàng và hiển thị mã truy vết nếu có.
- Khi mất phản hồi đánh giá, người dùng thử lại với cùng khóa và nội dung. Khi mất phản hồi xác nhận dữ kiện, đọc lại trước khi quyết định thao tác tiếp. Không tự phát lại yêu cầu gửi ra ngoài.
- Đối chiếu FR-01–03 bằng [kiểm tra trình duyệt](../../../frontend/tests/test_assessment_browser.py), FR-04–07 bằng [lịch sử](../../../tests/integration/test_history.py) và ca hai thẻ, FR-08 bằng [kiểm tra quản trị](../../../frontend/tests/test_admin_browser.py). Bổ sung ca xem trước, sửa, rút và mất phản hồi của V1 vào bộ chạy chính trước khi công nhận bàn giao V1.
- Lưu SHA, môi trường, trạng thái từng ca SC-01–05, mã truy vết đã che và số lượt trước/sau. Kiểm tra trên PostgreSQL 16 và 18, Chromium và Firefox. Ghi rõ ca bỏ qua. Chỉ nghiệm thu khi kiểm thử chạy từ checkout sạch của chính commit tích hợp.
- Nếu phiên bản mới không đáp ứng hợp đồng, dừng mở chức năng mới và quay lại cặp giao diện, API tương thích đã kiểm chứng. Xác nhận khả năng đọc dữ liệu hiện có trước khi chuyển. Không tự hạ lược đồ hoặc xóa dữ liệu.
