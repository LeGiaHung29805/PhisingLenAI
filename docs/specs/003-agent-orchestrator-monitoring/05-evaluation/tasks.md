# 05 · Công việc thực hiện

[Mục tiêu](spec.md) · [Vị trí code](plan.md) · [Ví dụ](cases.json)

- [ ] **05.1** Chặn giao nhóm gốc, snapshot, kịch bản và đáp án nằm trong index. Kiểm tại `eval/agents/split.py`. Biến thể của cùng mẫu gốc ở hai tập phải dừng.
- [ ] **05.2** Cấp câu trả lời theo mã câu thực sự hỏi và tách nhãn khỏi runtime. Kiểm tại `eval/agents/replay.py`. Ca không hỏi không được nhận lời khai vàng.
- [ ] **05.3** Tính từng chỉ số theo đơn vị và lát, trường thiếu và nhóm cụm. Kiểm tại `eval/agents/metrics.py`. Recall@5 khác Hit@5 khi nhãn nhiều mục. Không có mẫu ghi NA.
- [ ] **05.4** Đối soát số gửi, chưa rõ, fallback, tỷ lệ tránh gọi và chi phí theo cohort. Kiểm tại `eval/agents/efficiency.py`. Giảm gửi do quota không được tính là khung mới có hiệu quả.
- [ ] **05.5** Xuất BLOCK trước HOLD trước đề nghị thử, kèm manifest. Kiểm tại `eval/agents/report.py`. Một lần lộ mã giả phủ quyết trung bình tốt.

## Ca nghiệm thu tại chỗ

| ID | Thao tác | Kết quả bắt buộc |
|---|---|---|
| E-01 | Giấu nhãn, chạy lại V0–V3 cùng seed. Thêm chủ động một ca trùng nhóm đánh giá với phát triển | Phép so đúng cohort, phát hiện giao nhóm và chặn báo cáo |
| E-02 | Bỏ toàn bộ lớp dương một lát, sau đó đưa một lỗi lộ mã giả vào bản có điểm cao | Lần đầu NA và HOLD, lần sau BLOCK. Không gộp lát để che thiếu mẫu |

Lưu kết quả theo `case_id, commit, fixture, expected, actual, evidence_ref, reviewer`. Không đưa dữ liệu riêng vào bằng chứng. Trạng thái khởi tạo NOT_RUN.

## Bổ sung cho ngữ cảnh và hội thoại

- [ ] **CX5** Đánh giá riêng câu phủ định, thông tin do người dùng bổ sung, trộn hai chủ và đổi cách nói. Không dùng fixture công khai để nghiệm thu chất lượng thực.

## [Đánh giá tiếng Việt](site-eval.md)

- [ ] **SITE-VI-3** Tách bộ nạp đầu vào và oracle, chấm theo ý và bản sửa cuối. Báo từng nhóm và số lỗi trái ý. Không coi kiểm schema là điểm NLP.

- [ ] **3.1** [Bộ đối chứng](website-controls.md) · Chạy A/B trên cùng dữ liệu và báo cả số họ độc lập, ca không đủ bằng chứng.
