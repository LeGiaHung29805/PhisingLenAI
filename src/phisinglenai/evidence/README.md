# M6 · Giải thích điểm và đối chiếu bằng chứng

[Hợp đồng HTTP](../../../docs/specs/002-hax-postgresql-handover/contracts/api.md) · [Mô hình](../inference/README.md) · [Nghiệm thu](../../../reports/m6-xai.md) · [Giao diện](../../../frontend/src/features/assessment/README.md)

**XAI** là cách cho người đọc biết mô hình dựa vào đâu để tính điểm. Một trích đoạn như `password_input_count = 1` cho biết bản chụp có một ô mật khẩu. Hướng và độ lớn đóng góp của đặc trưng chỉ đến từ mô hình. Không suy ra rằng ô mật khẩu khiến trang trở thành trang giả. Các quy tắc B0 dùng chung quan sát khi phù hợp và không được gán điểm SHAP.

## Điểm và thang đo

[Điều phối](../orchestrator/service.py) ghim snapshot và bundle trước khi tính P1. [Bộ giải thích](explain.py) dùng chính thứ tự vector, đầu vào và gói đó. Không đổi tuyến, không gọi LLM và không có quyền ghi P1. Phiên bản `snapshot-xai-v1` giải thích lớp 1.

| Mô hình | Mốc, đơn vị và phép kiểm tra |
|---|---|
| B1 · `B1_REFERENCE` | URL mẫu cố định `https://example.org/`. So với cùng mốc, LinearSVC dùng chênh lệch từng giá trị đã biến đổi nhân hệ số. Khối ký tự đã băm được tính chung. ExtraTrees dùng Shapley chính xác với một mẫu tham chiếu trên 400 cây, không giả định tần suất nhánh. Kiểm đầu ra từng thành phần trước khi nhân trọng số và thêm hệ số chặn của bộ kết hợp. Tổng là `LOGISTIC_MARGIN`, sau sigmoid mới có P1. |
| B3 · `B3_TREE_SHAP` | TreeSHAP gốc của CatBoost. Dùng giá trị nền trong cột cuối và đối chiếu với `RawFormulaVal` tính riêng trên cùng Pool. Tổng thuộc thang `CATBOOST_RAW`. Lấy sigmoid, chặn trong [1e-7, 1−1e-7] và áp dụng Platt theo manifest để đối chiếu P1. |

B1 giải thích so với một địa chỉ mẫu công khai. Chọn mốc khác có thể đổi thứ tự và dấu đóng góp. Mốc của B3 do cây và phân bố trong mô hình xác định. Không so độ dài thanh giữa các lượt hoặc giữa hai mô hình. Thay đổi quy ước mốc, gộp nhóm hoặc đơn vị cần phiên bản mới.

[Kiểm tra](audit.py) sắp tối đa năm đóng góp khác 0 theo trị tuyệt đối giảm dần. Khi bằng nhau giữ thứ tự lược đồ. `remainder` là tổng tính trực tiếp từ các biến bị ẩn. Yêu cầu `abs(base_value + sum(top) + remainder − raw_output) < 0.001`. Sai số tái tạo P1 tối đa `1e-8`. Đối chiếu thêm các trọng số và từng phần đóng góp B1 bên trong PostgreSQL. API không trả hệ số riêng.

## Từ đặc trưng đến E-ID

- [Bộ đối chiếu](snapshot.py) đọc lại URL chuẩn hóa và HTML tĩnh đã dùng để trích xuất 28 + 24 + 10 đặc trưng. Không mở URL, chạy script hay sao chép nội dung trang. Trích đoạn chỉ chứa khóa đặc trưng và số, có thêm tử và mẫu nếu là tỷ lệ. Ví dụ `a[href][2]` trỏ đến liên kết thứ hai có href, `external_link_ratio = 0.333333333333 (1/3)` ghi số đếm trong cả nhóm. Chỉ số phần tử bắt đầu từ 1. Vị trí `snapshot.html[start:end]` dùng khoảng ký tự từ 0, loại cận phải.
- Tên nhóm không chỉ số biểu thị phép đếm, toàn nhóm hoặc không tìm thấy phần tử khớp. `snapshot.visible` bỏ script, style, noscript và template. `snapshot.dom` đo năm điều kiện cấu trúc. `snapshot.claims` gộp title, h1, mô tả ảnh logo và footer. `+url.hostname` cho biết có đối chiếu tên máy chủ. Phần metadata của ảnh chỉ đọc thuộc tính. Nhắc tên thương hiệu không xác minh được chủ sở hữu.
- [Dịch vụ](service.py) chỉ cấp E-ID khi số đo khớp vector. Tỷ lệ thiếu mẫu số có giá trị mặc định 0 theo extractor nhưng không cấp E-ID. Khối ký tự `host_path_ngrams` không thể truy ngược thành từ. Trả `NO_DENOMINATOR`, `HASHED_GROUP` hoặc `LOCATOR_UNAVAILABLE` cho đóng góp thiếu căn cứ. Không tạo câu suy diễn từ các giá trị này.
- `rule_evidence` liên kết mã B0 với E-ID, dùng lại vị trí đã có hoặc cấp thêm sau phần xếp hạng. Có tối đa năm đóng góp, sáu quy tắc và mười một E-ID. Không dùng E-ID của P1 để điền điểm cho T01–T07. Các nhãn thiếu bộ phân loại vẫn `ABSTAIN` với điểm null.
- [Lưu trữ](../assessment/service.py) kiểm nguồn, khóa commit, phiên bản và hash, ghi cùng giao dịch với P1. `app.assessment_manifest.xai` giữ phép tính hoặc mã lỗi. Không ghi vector, URL gốc, HTML hay ký tự vào bản ghi XAI. Chỉ chủ lượt được đọc. Kiểm lại hash nguồn đã lưu theo snapshot, liên kết, tổng và P1 khi đọc. Quá hạn HTML thì báo `snapshot_expired` và chỉ giữ số liệu đã che. Lượt cũ thiếu XAI giữ nguyên.

## Khi không thể giải thích

| Điều kiện | Hành vi |
|---|---|
| Các phần cộng sai | `DEGRADED`, `ADDITIVITY_FAILED`, ẩn biểu đồ, giữ quan sát hợp lệ |
| Hết ngân sách riêng cho XAI hoặc thư viện lỗi | `DEGRADED`, `XAI_TIMEOUT` hoặc `XAI_UNAVAILABLE`. Không gán E-ID chưa xác minh. Không chạy lại suy luận |
| Không có E-ID hợp lệ | `DEGRADED`, hiện lý do nếu có, kể cả trường hợp B1 trùng mốc và tất cả đóng góp bằng 0 |
| Sai snapshot, số đo, gói, điểm, hết hạn toàn lượt hoặc ghi thất bại | Từ chối kết quả, không lưu P1 mới. Lịch sử hỏng trả 503 |
| Phát lại hoặc đọc lịch sử | Đọc dữ liệu đã chốt theo chủ. Không dùng phiên bản hiện hành để dựng lời giải thích mới |

Trace `evidence_checked` ghi thời lượng và mã đã kiểm tra. Lỗi riêng của XAI có thể đi cùng HTTP 200 và P1 hợp lệ. Phân biệt điều này với 503 của toàn lượt. Dashboard tổng hợp thuộc M11.
