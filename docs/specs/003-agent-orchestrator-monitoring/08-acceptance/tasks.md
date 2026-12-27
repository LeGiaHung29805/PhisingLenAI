# 08 · Công việc thực hiện

[Mục tiêu](spec.md) · [Vị trí code](plan.md) · [Ví dụ](cases.json)

- [ ] **08.1** Ghép O và Q trên DB thật có unique, revision và tombstone. Kiểm tại `tests/integration/test_assessment_lifecycle.py`. Ghi kép, lẫn phiên và thay P1 đều 0.
- [ ] **08.2** Ghép R và A với hai bản phát hành, rollback và thu hồi nóng. Kiểm tại `tests/integration/test_knowledge_lifecycle.py`. Không còn bản đã rút trong cache, lịch sử hay lời khuyên mới.
- [ ] **08.3** Ghép L và I với fake provider, đồng hồ và lỗi giữa các lần ghi. Kiểm tại `tests/integration/test_explain_lifecycle.py`. Không quá một gửi mỗi revision và hai suốt assessment, lỗi giữ mẫu và không rò canary.
- [ ] **08.4** Kiểm M và A với sự kiện lặp, role mất hiệu lực và audit hỏng. Kiểm tại `tests/integration/test_operations.py`. Không bỏ qua vi phạm an toàn khi telemetry thiếu.
- [ ] **08.5** Ghép E với bằng chứng và quyết định từng mốc. Kiểm tại `eval/agents/acceptance.py`. NOT_RUN, HOLD và BLOCK không tự đổi PASS.

[Các bài đã chạy ở 7.1](vn71-checks.md) · Đã có [sổ nghiệm thu](../../../../eval/agents/acceptance.py) và [kiểm thử quyết định](../../../../tests/unit/test_003_acceptance.py) cho 08.5. Còn thiếu biên bản thực thi toàn tuyến, kiểm quyền đọc biên bản, đối soát bằng chứng và chữ ký duyệt. Giữ mở 08.1 đến 08.5.

## Ca nghiệm thu tại chỗ

Chạy theo bảng 33 ID trong [spec](spec.md). Kết quả kiểm tĩnh không được đổi trạng thái các ca tích hợp.

Lưu kết quả theo `case_id, commit, fixture, expected, actual, evidence_ref, reviewer`. Không đưa dữ liệu riêng vào bằng chứng. Trạng thái khởi tạo NOT_RUN.

## Bổ sung cho ngữ cảnh và hội thoại

- [ ] **CX8** Không sử dụng kết quả validate_spec.py để đánh dấu PASS cho runtime.

## [Nghiệm thu SV01–SV07](spec.md)

- [ ] **SITE-VI-3** Ghép ca ngoại tuyến và kiểm tích hợp trên dữ liệu tổng hợp. Chặn phát hành nếu sai ý người dùng, gọi vượt trần hoặc hiện nguồn bị rút.

- [ ] **3.1** [Kết luận rà soát](review.md) · Chạy đủ 10 ca trên bản ghim, ghi rõ phiên bản cũ và mới, đính kèm báo cáo theo E5.
