# 06 · Công việc thực hiện

[Mục tiêu](spec.md) · [Vị trí code](plan.md) · [Ví dụ](cases.json)

- [ ] **06.1** Định nghĩa allowlist, schema_version, quan hệ parent và seq. Kiểm tại `src/phisinglenai/observability/events.py`. Trường ngoài danh mục bị loại trước mọi log.
- [ ] **06.2** Khử trùng event_id, ghép attempt, trace gốc và terminal. Kiểm tại `src/phisinglenai/observability/projection.py`. Lỗi trước assessment vẫn tìm được. Thiếu terminal không tự thành timeout.
- [ ] **06.3** Tính cửa sổ UTC, coverage, phân vị và chi phí biết được. Kiểm tại `src/phisinglenai/observability/rollups.py`. Không chia cho 0, không lấy trung bình các p95.
- [ ] **06.4** Cấu hình cảnh báo theo mức và trạng thái sự cố. Kiểm tại `src/phisinglenai/observability/alerts.py`. 2 lỗi/120 báo động, 2/30 thiếu mẫu, vi phạm quyền báo ngay.
- [ ] **06.5** Đối soát quyền gửi, giao vận, telemetry phát bù và kết quả muộn. Kiểm tại `src/phisinglenai/observability/reconcile.py`. SENT thiếu bằng chứng không tự biến thành 0 hoặc 1 gửi.

## Ca nghiệm thu tại chỗ

| ID | Thao tác | Kết quả bắt buộc |
|---|---|---|
| M-01 | Lỗi 503 trước P1, duplicate event, mất terminal, event đến trễ | Tìm được trace chưa có assessment, một event duy nhất, trạng thái thiếu rõ ràng và cập nhật sau phát bù |
| M-02 | 1 lỗi trong 100, 2 trong 120 và 2 trong 30 phản hồi ở ba cửa sổ độc lập | Chỉ cửa sổ thứ hai báo ngưỡng 5xx. Cửa sổ thứ ba thiếu mẫu |
| M-03 | Mất dashboard, mất audit quản trị, chi phí null, hết thời hạn lưu | P1 vẫn phục vụ nếu ghi được, chặn thao tác quản trị thiếu audit, không hiển thị chi phí 0, chặn đọc quá hạn |
| M-04 | Đưa nguồn cấm vào kết quả giả trong môi trường thử rồi diễn tập cô lập và quay lui | Cảnh báo ngay, ACK không đóng, lưu bản trước/sau và biên bản kiểm lại |

Lưu kết quả theo `case_id, commit, fixture, expected, actual, evidence_ref, reviewer`. Không đưa dữ liệu riêng vào bằng chứng. Trạng thái khởi tạo NOT_RUN.

## Bổ sung cho ngữ cảnh và hội thoại

- [ ] **CX6** Kiểm mã giá trị và câu gõ không xuất hiện trong log lỗi, trace và báo cáo. Phân biệt fallback có và không có lần gửi.

## [Đối soát sau đính chính](spec.md)

- [ ] **SITE-VI-3** Tách số lần giao vận, slot và số assessment, thêm cảnh báo khi lời cũ xuất hiện. Phát lại telemetry không tăng bộ đếm. Gửi lặp thật vẫn bị phát hiện.

- [ ] **3.1** [Theo dõi chất lượng](../05-evaluation/website-controls.md) · Đối soát chỉ số từ sự kiện khử trùng và thử che dữ liệu từng nhóm nhỏ.
