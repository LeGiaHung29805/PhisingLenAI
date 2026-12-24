# 02 · Công việc thực hiện

[Mục tiêu](spec.md) · [Vị trí code](plan.md) · [Ví dụ](cases.json)

- [ ] **02.1** Ánh xạ kết quả tĩnh thành tám predicate B0 ba trạng thái theo RB2. Kiểm tại `src/phisinglenai/assessment/observations.py`. Phủ định không thành yêu cầu bí mật. Dấu hiệu thật ở khối khác vẫn giữ.
- [ ] **02.2** Kiểm SELF_DECLARED, revision hiệu lực, kênh và sự kiện độc lập. Kiểm tại `src/phisinglenai/verification/facts.py`. Lặp E-ID, UNKNOWN, skip, mâu thuẫn không nhận delta.
- [ ] **02.3** Nạp policy theo phiên bản, đánh giá FIRST và giữ cảnh báo độc lập. Kiểm tại `src/phisinglenai/verification/rules.py`. Khớp đầy đủ 256 tổ hợp. Mọi dòng thắng ít nhất một lần.
- [ ] **02.4** Cộng Decimal theo mã mới từ P1, chặn trên ở 1, giữ sổ lý do riêng. Kiểm tại `src/phisinglenai/verification/shadow.py`. Ca P1=0,81 bỏ R03 sau chạm trần trở về 0,96.
- [ ] **02.5** Lọc câu, mô phỏng hai câu trả lời, xếp thứ tự V2/V3, xét dừng. Kiểm tại `src/phisinglenai/verification/selector.py`. Không lặp ý, không hỏi để đẩy điểm. R03=YES dừng ngay.
- [ ] **02.6** Xuất danh sách ý bắt buộc và hướng dẫn khi KB tắt. Kiểm tại `src/phisinglenai/agents/advice.py`. Cùng lúc xin mã và cài ứng dụng phải giữ cả hai cảnh báo.

## Ca nghiệm thu tại chỗ

| ID | Thao tác | Kết quả bắt buộc |
|---|---|---|
| Q-01 | parcel có hạn trên trang, người dùng chỉ nhắc lại hạn, sau đó nói người gửi thúc ép | Chỉ lời khai về sự kiện độc lập đã xác nhận mới cộng R01. Không cộng hai lần |
| Q-02 | Nhập mơ hồ, phủ định, UNKNOWN, sửa trước chốt và bỏ qua câu sau | Không ghi từ đề xuất, UNKNOWN tính một câu, skip không tạo fact, P2 tính lại từ P1 |
| Q-03 | Câu cuối đang chờ khi remaining_turns=0. Tải lại, xác nhận, rồi thử sửa sau chốt | Cùng câu đã phát, nhận đúng một xác nhận, phiên đóng từ chối sửa bằng answer, chỉ SITE-VI-3 có lệnh bổ sung riêng |
| Q-04 | R03=YES, R06=YES trên lịch sử dựng sẵn. Chạy tương tác riêng R03=YES | PROTECT trước, giữ cảnh báo cài đặt nếu có cả hai. Phiên tương tác dừng ngay |
| Q-05 | guide có câu phủ định và short chỉ có URL. QR có chữ nhưng thiếu dữ liệu giải mã | Không gán hành vi xin OTP từ câu phủ định, không đoán DOM, không tuyên bố đã đọc mã QR |

Lưu kết quả theo `case_id, commit, fixture, expected, actual, evidence_ref, reviewer`. Không đưa dữ liệu riêng vào bằng chứng. Trạng thái khởi tạo NOT_RUN.

## Bổ sung cho ngữ cảnh và hội thoại

- [ ] **CX2** Chạy 84 mã với cả hai cách hỏi. Q13_PARTIAL chỉ đổi hướng dẫn, Q03_SKIP không ghi, đổi cách hỏi không tăng issued.

## [Chọn câu Q19–42](site-questions.md)

- [ ] **SITE-VI-3** Mở rộng bộ chọn theo gate và loại câu trùng nghĩa, liên kết ý bắt buộc với head. Kiểm cả hai cách hỏi, hai phương án, chưa rõ và bỏ qua cho từng câu.

- [ ] **3.1** [Câu hỏi và ACT](adaptive.md) · Thử mọi đáp án từng câu, bỏ lựa chọn không thay đổi hướng dẫn, kiểm kết quả với và không có HINT.
