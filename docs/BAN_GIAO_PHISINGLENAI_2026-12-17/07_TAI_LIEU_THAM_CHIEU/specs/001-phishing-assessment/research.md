> Bản chụp trong bộ bàn giao. Đường dẫn mã nguồn và lệnh chạy dự án trong nội dung tính từ gốc repository. Xem file 00_DOC_DAU_TIEN.md ở đầu bộ bàn giao để bắt đầu.

# Quyết định thiết kế cho luồng đánh giá phishing

Tài liệu này ghi các quyết định dùng để lập kế hoạch. Các chỉ tiêu nghiệm thu trong đặc tả là mục tiêu đo của nhóm.

| Quyết định | Lý do và phương án đã cân nhắc | Ca kiểm chứng đầu tiên |
|---|---|---|
| Phân tích URL và HTML được cung cấp dưới dạng snapshot bất biến. Ghi độ phủ riêng cho URL, DOM và chữ. | Đọc HTML cục bộ giúp chỉ ra vị trí bằng chứng và tái lập kết quả. Thu trang trực tiếp đòi hỏi một ngân sách, quyền truy cập và vòng đời riêng. | HTML vượt 2 MiB sau giải mã nhưng body đã được tiếp nhận thì hạ cấp về URL và ghi lý do. |
| Gate 1 ưu tiên B3 khi có DOM và bundle phù hợp, lùi về B1 khi chỉ có URL. B0 cung cấp kết quả luật. | Mô hình B4 late fusion cần hoàn thành đánh giá ML và kiểm XAI trước khi xem xét phát hành. Nhánh nhị phân và nhánh đa nhãn H1–H3 có mục tiêu riêng. | Mất bundle B3 thì thử B1 trong deadline. Hết gói hợp lệ thì trả 503 và cho phép tra trace dù chưa tạo assessment. |
| Ghi P1 đúng một lần trên mỗi assessment, đồng thời ghim phiên bản extractor, bundle, calibration và policy. | Cho phép chỉnh câu trả lời trong phiên nhưng vẫn tái dựng được P1. Snapshot mới cần mở assessment mới. | Hai yêu cầu cùng khóa và payload nhận lại cùng kết quả sau kiểm quyền. Dùng lại khóa với payload khác trả 409. |
| Gate 2 phân nhánh trên điểm gốc, dùng câu hỏi đã duyệt. | Các ngưỡng 0,35, 0,65 và 0,85 là chính sách hỏi đáp. Ngưỡng hiệu chuẩn ML và ngưỡng của từng nhãn H được quản lý độc lập. | Kiểm tại từng điểm biên. Điểm từ 0,85 đi vào EXPLAIN_ONLY với lý do EARLY_STOP và 0 câu. |
| Giữ E-ID cho quan sát từ snapshot và nhãn SELF_DECLARED cho tự khai. P2 chạy shadow. | Có thể dùng dữ kiện mới nhất để chọn lời khuyên trong khi vẫn giữ nguồn gốc của từng phát biểu. | Sửa một câu trả lời làm mất hiệu lực lời khuyên phụ thuộc vào giá trị cũ. P1 và E-ID vẫn khớp bản đã ghi. |
| Tra mẫu tri thức đã xuất bản, còn hiệu lực trước khi xét EXPLAIN. Giữ chỗ nguyên tử cho tối đa một lần gọi theo assessment. | Mẫu khớp đáp ứng yêu cầu với 0 lượt. LLM chỉ được xét khi VERIFY hoàn tất, đủ căn cứ, thiếu mẫu phù hợp và bật diễn giải. | Timeout dùng lời khuyên theo mẫu. Thử lại, tải lại hoặc hai yêu cầu đồng thời đều phải giữ ngân sách một lượt. |
| Tách tập theo nhóm miền và cụm nội dung trước khi fit. Lưu manifest và cấu hình từng lần chạy. | Chia ngẫu nhiên theo hàng có thể đưa nội dung cùng chiến dịch vào cả train và test. Dùng chung bộ trích đặc trưng cho train và inference giảm sai khác khi phục vụ. | Phát hiện giao nhóm, hash trùng giữa các tập hoặc đầu vào hình thành sau P1 phải dừng lần chạy. |
| Chia thực nghiệm thành ba giai đoạn. | E01–E03 lập đường cơ sở ML. E04a, E04b và E05 đánh giá DL sau khi đạt điều kiện ML. E06–E08 phụ thuộc đánh giá giai đoạn trước, quyền sử dụng mẫu, nhãn, thời gian và tài nguyên. | Báo cáo chỉ những lần chạy có dữ liệu, phiên bản, seed và kết quả được lưu. |

## Ranh giới của hợp đồng

OpenAPI xác định đường dẫn, trường và dạng lỗi HTTP. Tài liệu 03 và 08 bổ sung các điều kiện liên trường, thứ tự giao dịch, quyền theo phiên và cách xử lý khi hết deadline. Khi triển khai persistence, cần kiểm chứng các bất biến bằng truy cập đồng thời và replay. Lựa chọn hệ quản trị dữ liệu là quyết định triển khai riêng.

## Nguồn đối chiếu

- [Giao thức lõi](../../docs/specs/v4.1/ENG02_03_Core_Features_and_Protocol_v4.1.docx) và [OpenAPI](../../docs/specs/v4.1/ENG02_OpenAPI_v4.1.json)
- [Điều phối và agent](../../docs/specs/v4.1/agents/ENG02_08_Agent_and_Orchestrator_v4.1.docx)
- [Thực nghiệm dữ liệu và ML](../../docs/specs/v4.1/ml/ENG02_06_Data_and_ML_Experiment_v4.1.docx) và [XAI](../../docs/specs/v4.1/ml/ENG02_07_XAI_and_Evidence_v4.1.docx)
- [MLOps](../../docs/specs/v4.1/operations/ENG02_09_MLOps_and_Monitoring_v4.1.docx), [AgentOps](../../docs/specs/v4.1/operations/ENG02_10_AgentOps_and_Evaluation_v4.1.docx) và [ma trận nghiệm thu](../../docs/specs/v4.1/acceptance/ENG02_11_Testing_and_Acceptance_v4.1.docx)
