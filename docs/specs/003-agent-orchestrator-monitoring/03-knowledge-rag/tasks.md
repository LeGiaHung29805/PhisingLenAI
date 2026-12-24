# 03 · Công việc thực hiện

[Mục tiêu](spec.md) · [Vị trí code](plan.md) · [Ví dụ](cases.json)

- [ ] **03.1** Phân tách bản nguồn, claim, locator và quyền. Đưa nội dung nghi vấn vào cách ly. Kiểm tại `src/phisinglenai/knowledge/intake.py`. Hash trùng không tạo bản thứ hai. Hết quyền chặn đọc.
- [ ] **03.2** Kiểm liên kết bản, duyệt tách vai, phát hành cả graph bằng đổi con trỏ. Kiểm tại `src/phisinglenai/knowledge/release.py`. Sai hash hoặc thiếu index giữ bản cũ.
- [ ] **03.3** Lọc quyền, nhóm, hạn, mã dương, mã loại. Xếp hạng và chọn tối đa năm. Kiểm tại `src/phisinglenai/knowledge/retrieval.py`. Thẻ bị rút không vào top-k. HINT không được dẫn.
- [ ] **03.4** Biên dịch mẫu theo hành động và giới hạn, kiểm slot sau điền. Kiểm tại `src/phisinglenai/knowledge/templates.py`. Thiếu slot chuyển mẫu độc lập cùng hành động.
- [ ] **03.5** Tách cache riêng và khung chung. Kiểm denylist trên mọi lần đọc. Kiểm tại `src/phisinglenai/knowledge/cache.py`. Hai chủ cùng URL không chia sẻ dữ liệu đã điền.
- [ ] **03.6** Gộp mẫu qua đồng ý, loại trùng chủ và chuyển hàng duyệt. Kiểm tại `src/phisinglenai/knowledge/contributions.py`. Năm lượt một chủ vẫn chỉ là một, không tự xuất bản.

## Ca nghiệm thu tại chỗ

| ID | Thao tác | Kết quả bắt buộc |
|---|---|---|
| R-01 | Bản nháp, tự duyệt, sửa sau duyệt, đổi bản đồng thời, phát hành thiếu index | Không truy xuất nháp, tự duyệt bị chặn, hash cũ bị từ chối, chỉ một bản thắng, lỗi không đổi pointer |
| R-02 | Thử bảng Jaccard R3, thêm thẻ sai ngôn ngữ, hết hạn và cùng điểm | Lọc trước xếp hạng, đúng thứ tự và đúng HINT/MATCH, không biến HINT thành fact |
| R-03 | Thu hồi khi đang chốt, khi cache nóng, sau rollback và khi mở lịch sử | Không trả nguồn bị rút ở cả bốn đường, vẫn thấy P1 và thông báo thay thế |
| R-04 | Tắt đóng góp, cùng người gửi 5 lần, 4 chủ, 5 chủ có tổ hợp hiếm, 5 chủ hợp lệ | Chỉ nhóm cuối được xét duyệt, vẫn cần nguồn và phát hành độc lập |
| R-05 | Cắt dịch vụ tra cứu, lỗi hash, Y rỗng, không có ứng viên hợp lệ | Hai lỗi đầu là ERROR, hai ca cuối MISS nếu tra thành công. Không dùng lỗi để mở LLM |

Lưu kết quả theo `case_id, commit, fixture, expected, actual, evidence_ref, reviewer`. Không đưa dữ liệu riêng vào bằng chứng. Trạng thái khởi tạo NOT_RUN.

## Bổ sung cho ngữ cảnh và hội thoại

- [ ] **CX3** Chặn nạp OFFLINE_ONLY. Kiểm quyền từng head, rollback khi hỏng outbox, xóa cache khi rút và không tăng support khi lặp.

## [Thẻ tri thức theo nhóm](site-catalog.md)

- [ ] **SITE-VI-3** Nhập thẻ nháp, ghim phiên bản, time_scope, dependency và dấu chờ sửa trong DB. Thu hồi một thẻ loại cả mẫu ghép và bản cache, không lẫn hai chủ.

- [ ] **3.1** [Nguồn đối chiếu](vn-reference.md) · Kiểm RV07 và RV08, từ chối tái sử dụng cả miền sau một lần duyệt.
