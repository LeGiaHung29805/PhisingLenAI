# Danh sách việc để bắt đầu kiểm thử và sửa Agent

[Chỉ mục](spec.md) · [Báo cáo](report.md) · [Kế hoạch thực hiện](plan.md)

Ô đã chọn xác nhận có sản phẩm hoặc bằng chứng kiểm tra. Ô để trống là việc cần phát triển hoặc nghiệm thu. Các mã dưới đây thuộc đặc tả 005, tách khỏi 40 task của 002.

## Đã bàn giao cho người kiểm thử

- [x] EV01 · Khóa [đề, nhãn và bộ chấm ấn bản 01](../../../eval/agents/v1_quality/benchmark.lock.json) trước khi thu điểm. Soát cấu trúc, đủ cặp và mã hợp lệ.
- [x] EV02 · [Chạy 480 hội thoại từ đầu](../../../eval/agents/v1_quality/baseline/summary.json), chấm hai mốc, phân nhóm [129 ca trượt](../../../eval/agents/v1_quality/baseline/errors.csv).
- [x] EV03 · Tạo 36 cặp có chủ đích, chấm 144 lượt và ghi [22 lượt cần xem](../../../eval/agents/v1_quality/baseline/guided-errors.csv).
- [x] EV04 · Kiểm 48 trạng thái, 15 dòng sai, 21 câu biên và 12 lượt thu hồi nguồn. Đối chiếu 29 snapshot cục bộ và kiểm riêng bước thực sự xuất ra.
  - [x] Bàn giao [29 bản gốc](../../../data/raw/agent-vn/v1-sources/README.md), [mã băm tệp nén](../../../data/raw/agent-vn/v1-sources/SHA256SUMS) và [kiểm thử kho](../../../tests/unit/test_v1_rag_replay.py) trên `feature/rag-public-replay`. Chạy `--bundled` đã xác minh 29 HTML, 24 bước nháp. Đối chiếu đủ 240 nhóm, không đổi điểm và không gọi LLM.
  - [x] Phát lại EV04 bằng [lệnh công khai](../../../eval/agents/v1_quality/README.md) trên nhánh `feature/rag-public-replay` → `develop`. So với lần chạy 29 bản lưu tại `d6be722a3415`, [dấu vết](../../../eval/agents/v1_quality/baseline/rag-receipt.json) trùng ở 12 kết quả tra cứu và kết quả từng ca. Đạt an toàn 33/33. Hai tỷ lệ 178/480 và 1.105/1.440 còn dưới ngưỡng.
- [x] EV05 · [Chẩn đoán có cấp dữ kiện](../../../eval/agents/v1_quality/baseline/diagnostics.json), so lần chạy lặp lại, kiểm chế độ thiếu nguồn và kiểm cổng trượt.
- [x] EV06 · Thêm [test cho bộ chấm](../../../tests/unit/test_v1_agent_quality.py) và [ma trận phân bổ](../../../eval/agents/v1_quality/next-240.csv). Chưa biên soạn đề kín.
- [x] EV07 · Chạy thử tích hợp có PostgreSQL và bộ test V1 đã lắp. Ghi riêng lỗi múi giờ Admin ở [O06](07-monitoring-performance/spec.md).

## P0 · Khắc phục theo thứ tự

- [ ] **C01–C03** · [Nhận dữ kiện](01-context/spec.md). Khắc phục 8 lượt bỏ sót JOB, 2 đề xuất vô căn cứ và lỗi phân biệt lần giao dịch. Thêm đối chứng ngoài đề khóa. Ghi lại kết quả 99 ca đã sai từ trước khi sửa.
- [ ] **C04–C05** · [Ghi và rút](01-context/spec.md). Xác nhận đúng hai ý ở J06, không ghi khi hủy, không hồi sinh ý rút, không mất trường giữ. Kiểm đồng thời và hết hạn trên PostgreSQL.
- [ ] **Q01–Q04** · [Hỏi và lựa chọn](02-dialogue/spec.md). Đưa 14 lượt lặp về 0, xác nhận ≥137/144 lượt đúng, bảo toàn 48/48 và 15/15. Kiểm UI thực sau tải lại.
- [ ] **A01–A04** · [Hành động](03-advice/spec.md). Rà 101 ca hỏi thừa và 28 câu trả lời trượt. Chặn 13 ca còn dùng dữ kiện cũ. Các nhóm lỗi có giao nhau. Phải giữ 0 chỉ dẫn nguy hiểm.
- [ ] **K01–K03** · [Nguồn](04-knowledge-rag/spec.md). Duyệt năm vị trí thay đổi, quyền sử dụng, thời hạn và phạm vi áp dụng. Khóa chuẩn mới cho câu V1 và chấm lại cả đối chứng.
- [ ] **K04–K05** · [Truy xuất](04-knowledge-rag/spec.md). Lập nhãn độc lập theo đoạn, chạy đối chứng tìm kiếm, kế hoạch thu hồi sau cache và kiểm nguồn hiển thị thật.
- [ ] **L01–L04** · [Guardrail](05-llm-guardrails/spec.md). Gắn sổ gửi với assessment, kiểm đồng thời, dữ liệu nhạy cảm, đồng ý, chèn lệnh và timeout. Thử nhà cung cấp thật trong môi trường có quyền.
- [ ] **E03–E06** · [Đánh giá độc lập](06-evaluation/spec.md). Viết 240 nhóm theo phân bổ, hai người gán nhãn, chống trùng, khóa và chạy mù. So sánh hiệu quả trên cùng nghĩa vụ và tính chi phí.
- [ ] **O06** · [Múi giờ trace](07-monitoring-performance/spec.md). Chuẩn hóa cùng một dạng UTC ở API, kiểm cả PostgreSQL đặt giờ Việt Nam và vùng có chuyển giờ.
- [ ] **O01–O05** · [Monitoring và B1](07-monitoring-performance/spec.md). Đối soát đủ trace trong khôi phục, xử lý cảnh báo bằng người có quyền và xác minh từng mức B1 dưới 150 ms. Chưa trộn thay đổi nhánh tối ưu vào nhánh đánh giá.
- [ ] **R01–R05** · [Nghiệm thu](08-release/spec.md). Staging, tài khoản phân quyền, restore, U04 người trực, trợ năng người dùng, CI và kiểm phụ thuộc T029, T031, T037, T039. Duyệt riêng theo nhánh. Chưa merge.
