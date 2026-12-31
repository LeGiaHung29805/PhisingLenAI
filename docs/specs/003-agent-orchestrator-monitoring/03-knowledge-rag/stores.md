# Thiết kế kho tri thức và dữ liệu dùng lại

[Đặc tả truy xuất](spec.md) · [Danh mục mẫu](catalog.md) · [Ca thử](cases.json)

## K1 · Mỗi kho có một mục đích

Đây là các tập dữ liệu logic. Có thể triển khai bằng PostgreSQL và chỉ mục cục bộ. Không yêu cầu tám dịch vụ riêng. Tất cả khóa sinh phía máy chủ. Mọi liên kết tới nội dung phát hành đều có release, loại và ID, không tra theo tên tự do.

| Kho | Khóa và trường chính | Ghi, đọc, loại bỏ |
|---|---|---|
| Nguồn gốc | source_id, revision, issuer, canonical_uri, scope, license, locale, internal_use, allow_provider, approved_by, expires_at, checksum | KB_EDITOR nhập, reviewer rà quyền, releaser kích hoạt. Bản nguồn chỉ ở vùng biên tập, job không có quyền publish |
| Mệnh đề và hướng dẫn | (release, guide_id, claim_id), source_id, source_revision, locator, source_hash, text_key, polarity, exclusions, action_ids, expires_at | Mỗi ý có thể kiểm chứng độc lập. Khi sửa nguồn tạo revision mới. Rút nguồn chặn mọi ý phụ thuộc |
| Luật và từ điển | (policy, rule_id), predicate_version, priority, conditions, required_safety, action, mappings, counterexamples | Phát hành bằng gói đã kiểm, không cho CMS nhập biểu thức chạy tùy ý. Bản cũ vẫn tái hiện được lý do |
| Câu hỏi | (release, question_id), context_code, locale, prompt_key, why_key, eligible_when, answer_map, dependency_ids, weight_version | Một ý cho một code trong một bản ngôn ngữ. Chặn mã trùng, vòng phụ thuộc và câu xin giá trị bí mật |
| Mẫu và từ vựng | (release, template_id, locale, style), action_id, required_slots, optional_slots, forbidden_slots, approved_phrase_ids, fallback_id | Nội dung do người duyệt khóa. Mẫu cơ bản độc lập thuộc policy cục bộ. Fallback kết thúc sau một bước, giữ nguyên action |
| Thẻ truy xuất | (release, card_id), kind, scope, required, blocks, positive_codes, guide_ref, action, priority, valid_until, dependencies | Tách thẻ biên tập với thẻ tổng hợp từ đóng góp. Không công bố thẻ chỉ dựa vào tần suất. Kiểm quyền khi đọc |
| Hàng chờ cải tiến | (period, pattern_id, scope, reason_group), eligible_count, distinct_support, fallback_count, reviewed_state | Tiếp nhận mã được phép theo K3. Không đưa vào index, không làm nhãn vàng. Hết kỳ dọn dữ liệu đối soát riêng |
| Manifest và thu hồi | release_id, revision, content_hash, mapping_hash, policy, kb, question_version, templates, index, valid_until, epoch, revoked_refs | RELEASER đổi con trỏ một lần. Duy trì đồ thị phụ thuộc ngược và danh sách thu hồi độc lập với bản ghim |

Cache riêng, lịch sử hội thoại, E-ID, sổ đóng góp P2, trace và dữ liệu kiểm thử nằm ngoài tám kho. Không dùng một chỉ mục vector chung chứa những dữ liệu đó. Tập nhãn riêng chỉ thuộc bộ đánh giá.

## K2 · Trình tự đọc để giảm số lần gọi

1. Xác thực, kiểm xóa và bản ghim. Tìm lời khuyên riêng đã kiểm theo owner, assessment, revision, phiên bản, tùy chọn, kiểu trình bày và epoch. Chỉ trả nếu mọi nguồn còn quyền. Không tra cache cá nhân bằng hostname.
2. Dựng chỉ dẫn cục bộ từ hành động đã khóa. Đọc mẫu cơ bản theo action, locale, style. Nếu thiếu locale, dùng ngôn ngữ dự phòng được người dùng chấp nhận, gắn giới hạn. Nếu thiếu mẫu bảo vệ bắt buộc, dùng văn bản tối thiểu trong policy và báo lỗi cấu hình. Không mở lượt sinh để chữa lỗi.
3. Tìm hướng dẫn biên tập theo hành động và tín hiệu được xác minh. Độc lập với tập YES. Ví dụ E-ID của form thu bí mật vẫn chọn được hướng dẫn PROTECT khi Y rỗng. Ghi `guide_match` riêng. Không đổi kết quả tra thẻ ngữ cảnh từ MISS sang MATCH vì có hướng dẫn biên tập.
4. Nếu VERIFY đủ quyền, tra thẻ ngữ cảnh theo R3. Mẫu chỉ tác động tới ý giải thích và thứ tự câu hợp lệ. Với HINT, không đưa thẻ vào lời khuyên. Chỉ MATCH mới gắn nguồn thẻ. Không trích hướng dẫn trái nhóm hành động đã khóa.
5. Tìm cấu trúc diễn đạt đã duyệt theo lớp tình huống trong K3. Gắn các slot bằng **dữ liệu hiện tại**. Kiểm đủ toàn bộ ý bắt buộc. Nếu đã đủ, kết thúc cục bộ. Tra thành công nhưng còn khoảng trống mới xét các điều kiện gửi. Dù cạn ngân sách vẫn giữ được hướng dẫn an toàn.
6. Trước trả kiểm lại epoch, quyền chủ, revision, nguồn, hạn và trạng thái phiên. Ghi mã quyết định cuối duy nhất. Một lượt đọc các kho khác nhau không được cộng nhiều lần vào số lượt được phục vụ.

### Chỉ mục và cache

- Chỉ mục nền theo `(release, scope, locale, action, state)` và danh sách đảo mã → card_id. Có thể mã hóa bảy cờ YES thành mặt nạ 7 bit theo thứ tự R01 đến R07. 128 tập gồm rỗng, không cần sinh 128 nội dung. Mặt nạ NO và UNKNOWN tách riêng để kiểm loại trừ. Không coi bit YES vắng là NO.
- Mục dùng chung chỉ chứa ID công khai trong bản phát hành và khung câu chưa điền. Khóa gồm release, policy, mapping, locale, style, nhóm tình huống công khai, action, tập ý cần thể hiện, tập giới hạn và epoch. Không chứa các trường nhận diện, câu trả lời cụ thể, hash URL, embedding cá nhân hay P1 chính xác. Luôn kiểm điều kiện thẻ trên phiên hiện tại sau khi lấy ứng viên.
- Khi nhiều yêu cầu cùng làm nóng cache, một worker nạp **khung đã phát hành**, các worker khác chờ tối đa 30 ms rồi đọc bản cục bộ cùng phiên bản. Không ghép nhiều hồ sơ vào một prompt. Không chia sẻ kết quả gọi riêng giữa những người đang chờ.
- Thu hồi ghi epoch và denylist trước, rồi dọn chỉ mục và cache. Nếu không thể kiểm epoch, chỉ dùng mẫu độc lập. Mất cache không đồng nghĩa MISS chuyên môn. Đo riêng CACHE_ERROR, lookup và số lần dùng mẫu. Không cho lỗi hạ tầng làm tăng lượng gọi LLM.

## K3 · Từ tình huống lặp tới khung câu được duyệt

`pattern_id` do từ điển biên tập ánh xạ từ nhóm rộng, kiểu căn cứ, hành động và loại giới hạn. Ví dụ `PARCEL_FEE_CHANNEL`. Không xây mã mới từ câu chat, tên tổ chức, domain, số tiền, nhóm nhỏ hoặc tổ hợp có thể truy ngược. Chỉ tổng hợp ngữ cảnh khi đã đồng ý, theo R2. Không góp dữ liệu khi tắt đồng ý. Không lưu thô đầu ra LLM để tái sử dụng.

Mỗi kỳ 30 ngày, loại trùng theo chủ trong kho hạn chế, mỗi chủ tối đa một lượt hỗ trợ mỗi mẫu. Hủy phần chờ liên kết được khi rút quyền. Kiểm ≥5 chủ khác nhau, nguy cơ kết hợp nhóm hiếm và quyền nguồn độc lập trước khi hiện cho reviewer. Mặc định đề xuất đưa vào danh sách ưu tiên biên tập khi ≥20 chủ đồng ý cùng mẫu và có ≥10 lượt thiếu mẫu trong kỳ. Ngưỡng ưu tiên không thay điều kiện xuất bản.

Xếp thứ tự theo số lượt EXPLAIN dự kiến tránh được trong kỳ trên nhóm đủ điều kiện, sau đó theo số lần dự phòng, rồi mã mẫu. Tách tác động dự kiến khỏi chi phí đã đối soát. Editor soạn khung bằng nguồn còn quyền, khóa thứ tự ý, điều kiện, slot và phản ví dụ. Reviewer khác tác giả đối chiếu, replay trên ca chưa dùng để soạn. Releaser chỉ xuất bản khi không sai nguồn, không hạ hành động, không tăng gián đoạn vượt ngưỡng và có bằng chứng giảm lượt gọi theo nhóm. Chạy lại trên tập thời gian sau phát hành, loại bản không còn tác dụng hoặc làm giảm chất lượng. Không tự huấn luyện hay tự publish.

## K4 · Các ràng buộc cần thêm khi hiện thực

SQL 002 đã có app.source, knowledge_release, knowledge_item, question và context_card. Chưa biểu diễn đầy đủ phiên bản nguồn theo từng mệnh đề, mapping theo ngôn ngữ, khung chưa điền, epoch, đồ thị phụ thuộc và đếm chủ riêng. Thiết kế migration bổ sung với khóa ngoại theo release và unique từng mã. Không đưa thẻ biên tập không có mã YES vào app.context_card vốn yêu cầu tập dương khác rỗng. Lưu biên tập ở quan hệ guide/template riêng. Không dùng support_count để suy có năm chủ nếu chưa đối soát. Kiểm hỏng graph, thiếu nguồn, thời hạn sát biên và thay pointer đồng thời bằng giao dịch thật.
