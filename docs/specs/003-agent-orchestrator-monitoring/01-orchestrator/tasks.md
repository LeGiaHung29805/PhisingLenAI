# 01 · Công việc thực hiện

[Mục tiêu](spec.md) · [Vị trí code](plan.md) · [Ví dụ](cases.json)

- [ ] **01.1** Xác thực XOR, kích thước và batch. Tạo trace trước mọi lỗi. Kiểm tại `src/phisinglenai/api/routes/assessments.py`. 101 item trả 422, lỗi ở item thứ 2 không đổi vị trí item khác.
- [ ] **01.2** Claim khóa theo chủ, lease, generation và final commit. Chọn B3/B1 trong hạn. Kiểm tại `src/phisinglenai/orchestrator/service.py`. Hai worker cùng khóa chỉ commit một lần. Worker hết lease không ghi đè được.
- [ ] **01.3** Lưu issued, pending, confirmed, TTL, revision và tombstone. Kiểm tại `src/phisinglenai/verification/service.py`. Câu cuối có remaining bằng 0 vẫn được xác nhận. Sửa và replay không tăng issued.
- [ ] **01.4** Đưa start, answer, end, resume, delete qua kiểm quyền. Kiểm tại `src/phisinglenai/api/routes/verification.py`. Sai chủ 404, stale 409, chính chủ replay sau xóa 410.
- [ ] **01.5** Khóa phiên trước khi xét gửi, kiểm lại epoch trước trả. Kiểm tại `src/phisinglenai/orchestrator/finalize.py`. Phản hồi trễ sau xóa không tạo lại lời khuyên.

## Ca nghiệm thu tại chỗ

| ID | Thao tác | Kết quả bắt buộc |
|---|---|---|
| O-01 | Chạy sáu biên 0,3499 / 0,35 / 0,6499 / 0,65 / 0,8499 / 0,85 trên ca còn thiếu căn cứ | SKIP, VERIFY, VERIFY, VERIFY, VERIFY, EXPLAIN_ONLY. Trần tự động 0, 3, 3, 2, 2, 0 |
| O-02 | Điểm thấp, lần lượt không yêu cầu, bật deep_check, thiếu DOM kèm dấu nhạy cảm. Điểm 0,70 đã đủ căn cứ | Lần lượt 0 tự động, tối đa 1 chủ động, VERIFY 1, EXPLAIN_ONLY 0. Không đổi P1 |
| O-03 | Hai worker cùng chủ và khóa, sau đó thay nội dung. Dừng worker sau commit trước trả | Một P1, một assessment, lần gửi lại nhận biên nhận gốc, đổi nội dung 409 |
| O-04 | HTML trên 2 MiB, vượt giới hạn truyền, mất B3, hết mọi bundle, lỗi commit | Hạ B1 nếu đủ điều kiện, 413 ở lớp truyền, 503 có trace nếu không chốt. Không có LOW giả |
| O-05 | Batch 100 có một item lỗi, sau đó 101. Gửi include_explanation=false | Lỗi đúng vị trí, lô 101 bị từ chối toàn bộ, 0 lượt LLM |
| O-06 | B đọc, sửa, xóa và replay cùng mã tài nguyên A. A dùng hai assessment cùng URL | 404 cho B, không rò tồn tại, A có hai phiên cách ly |
| O-07 | Tab 1 xác nhận, tab 2 khác khóa cùng revision. Thử lại đúng khóa tab 1, sau đó xóa và replay | Một revision thắng, 409 cho bản cũ, replay không ghi thêm, chính chủ nhận 410 sau xóa |
| O-08 | Ghi đúng lúc hết hạn 24 giờ, mở lại phiên đóng, start sau xóa ngữ cảnh | EXPIRED ở biên, không phát thêm, không khôi phục nội dung hay lượt gửi |

Lưu kết quả theo `case_id, commit, fixture, expected, actual, evidence_ref, reviewer`. Không đưa dữ liệu riêng vào bằng chứng. Trạng thái khởi tạo NOT_RUN.

## Bổ sung cho ngữ cảnh và hội thoại

- [ ] **CX1** Hai tab khác khóa sửa cùng head chỉ một bên thắng. SKIP của QB-VI-2 không kết thúc phiên, skip v4.1 giữ hành vi cũ.

## [Đính chính sau chốt và TTL gốc](spec.md)

- [ ] **SITE-VI-3** Thêm AMEND_CONTEXT vào orchestrator, kiểm tranh chấp và TTL ở cả hai trạng thái. Hai tab cùng sửa chỉ có một biên nhận mới, P1 giữ nguyên.

- [ ] **3.1** [Điều phối](../02-agent-rules-risk/adaptive.md) · Kiểm O7 sau bổ sung nhiều ý và RV02, RV06, RV09.
