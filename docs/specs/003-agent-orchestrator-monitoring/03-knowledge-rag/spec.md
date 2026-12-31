# 03 · RAG và vòng đời tri thức

**VN-SCOPE-7.1 · HOLD** · Thêm 404 mục ở 18 vai trò. Kiểm thu hồi 16 nguồn riêng lẻ và cùng lúc. Trong 1.678 lượt tư vấn đúng chỉ có 353 lượt được hỗ trợ trực tiếp đủ bước dưới dạng nháp. [Kho và quyền nguồn](scope7_1/README.md) · [Báo cáo sửa và rút](../../../../eval/agents/vn_scope7_1/README.md) · [Đề xuất mã và lời trích](scope7_1/event-lab.md) · [Sửa một trường](../02-agent-rules-risk/vn71-owner.md) · [Đối chiếu 156, 48 và 36 câu theo trang](scope7_1/site-review.md)

**VN-SCOPE-7 · HOLD** · Bổ sung 177 dấu hiệu miền, 274 dấu hiệu ngôn ngữ và 30 câu hỏi xem trước. Còn một thẻ JOB lạc sang TRAVEL sau lọc. [Kho tiếng Việt và cách đổi bộ mã hóa](scope7/README.md) · [Báo cáo 240 cặp](../../../../eval/agents/vn_scope7/README.md)

**VN-SCOPE-5.1 · HOLD** · Thêm 96 cụm gợi ý, 12 câu hỏi và 12 câu xác nhận khi xem trước. Bổ sung 5 bản chụp, 19 đoạn cùng 12 câu hỏi dành riêng cho người duyệt sau khóa. Chưa cấp quyền phát hành. [Báo cáo 240 cặp mới](../../../../eval/agents/vn_scope5_1/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [KB 5.1 và nguồn](../03-knowledge-rag/scope5_1/README.md)

[Bằng chứng bổ sung sau khóa · 16 bài, 35 vị trí, 24 bước](scope5/evidence.md)

**VN-SCOPE-5 · HOLD** · Hybrid tìm được mã trong top 5 ở 57/60 câu mở. Sau điều kiện nghiệp vụ và vị ngữ còn 51/60, không còn thẻ trên 180 câu ngoài miền. [Báo cáo 240 cặp](../../../../eval/agents/vn_scope5/README.md) · [Agent và luật](../02-agent-rules-risk/scope5.md) · [Kho tri thức và truy xuất](../03-knowledge-rag/scope5/README.md)

**Thử API Gemini · HOLD** · Ở ngưỡng 0,55 có 23/24 câu đúng trong top 5 và 12/12 câu ngoài kho vẫn nhận ứng viên. Không dùng điểm vector làm bằng chứng đã chuyển tiền hay đã cấp quyền. [Phương pháp và kết quả](../../../../eval/agents/gemini_pilot/README.md) · [Bằng chứng đã lọc](../../../../eval/agents/gemini_pilot/evidence.json)

**VN-SCOPE-4 · HOLD** · [KB phiên bản mới](scope4.json) bổ sung ngữ cảnh và cách gọi thuộc tính. Chưa mở xuất bản. [Kết quả khóa](../../../../eval/agents/vn_scope4/README.md) · [Ngữ cảnh và tư vấn](../02-agent-rules-risk/scope4.md) · [Đối chiếu slide VinUni](../06-monitoring/vinuni-scope4.md)

**VN-SCOPE-3 · HOLD** · [Kho 659 mục](scope3.json) · [Cụm vị ngữ thử nghiệm](slot-phrases-dev.json). Chưa có mã được phát hành. [Độ phủ nguồn](../../../../eval/agents/vn_scope3/rag.md) · [Kiểm tra truy vấn](../../../../eval/agents/vn_scope3/search.md) · [Việc P0 còn mở](../05-evaluation/scope3-p0.md)

[Kho VN-SCOPE-2](scope2.json) có 96 cụm nhận diện bổ sung cho 48 mã. [Đánh giá 96 cặp](../../../../eval/agents/vn_scope2/README.md) · [P0 và hạ tầng sau đối chiếu VinUni](../06-monitoring/p0-vinuni.md)

[VN-SCOPE-1 · hợp đồng P0 và cách mở rộng](../02-agent-rules-risk/scope-p0.md) · [Từ vựng và chuyển trạng thái](scope-policy.json) · [Kết quả](../../../../eval/agents/vn_scope/README.md)

**SITE-VI-3** · [Thẻ tri thức theo nhóm](site-catalog.md)

[Kế hoạch và vị trí code](plan.md) · [Công việc và kiểm thử](tasks.md) · [Ca vào và kết quả mong đợi](cases.json)

[Phạm vi 003](../spec.md) · [Ngân hàng câu hỏi](../02-agent-rules-risk/spec.md) · [Đánh giá truy xuất](../05-evaluation/spec.md)

[Thiết kế các kho và cache](stores.md) · [Danh mục hướng dẫn, thẻ và mẫu](catalog.md)

[Năm kho sự kiện và truy xuất theo Vetra](context-retrieval.md) · [Ghi ngữ cảnh vào PostgreSQL](context-db.md) · [Ví dụ hai phiên](context-history.json)

## R1 · Ba miền dữ liệu

| Miền | Nội dung | Được đi tiếp khi nào |
|---|---|---|
| Phiên riêng | Câu đã xác nhận, mã tự khai, revision và tham chiếu bằng chứng | Chỉ chủ phiên. Không đưa vào chỉ mục dùng chung |
| Hàng chờ | Nguồn được phép, thẻ soạn tay, nhóm mã góp tự nguyện, phản hồi đã rà | Người duyệt xem bản đã lọc. Không truy xuất online |
| Bản phát hành | Hướng dẫn, thẻ, câu hỏi, điều kiện loại trừ, nguồn, chỉ mục, mẫu và dấu vân tay | Chỉ PUBLISHED, đúng phạm vi, còn quyền và còn hạn tại thời điểm sử dụng |

Truy xuất chính dùng mã có cấu trúc. Đơn vị nhỏ nhất là một hướng dẫn có thể kiểm chứng độc lập. Giữ điều kiện áp dụng, ngoại lệ và câu hướng dẫn trong cùng mục. Không cắt rời phủ định. Với tài liệu dài, chia theo mục có tiêu đề, giữ vị trí đoạn và hash bản nguồn. Trùng nội dung cùng quyền thì dùng một mục chuẩn kèm danh sách nguồn. Nguồn mâu thuẫn phải chuyển duyệt, không tự chọn bản mới hơn.

## R2 · Nhập, duyệt và phát hành

1. KB_EDITOR đăng ký nguồn với đơn vị chủ quản, mục đích, phạm vi sử dụng, ngôn ngữ, quyền gửi ra ngoài, hạn và lịch rà. Nguồn chưa rõ quyền bị cách ly. Chỉ nhận bản sao tĩnh từ danh sách cho phép. Không tự lấy URL mà người dùng vừa kiểm tra làm nguồn KB.
2. Job ngoài luồng người dùng kiểm loại, dung lượng, chuyển hướng, mã hóa, nội dung ẩn, chỉ dẫn lẫn trong dữ liệu và thông tin nhận diện. Tệp nghi vấn dừng ở hàng cách ly. Lưu mã lý do và dấu vân tay, không in nội dung vào log. Job trùng hash không nhân bản. Lỗi tạm thời thử lại tối đa hai lần, cách 1 và 5 phút, sau đó chuyển trực vận hành.
3. Mỗi mục có `guide_id, release_id, source_id, source_hash, locator, language, scope, required_codes, excluded_codes, approved_claims, action_ids, expires_at`. Thêm ít nhất một ca phải khớp và một phản ví dụ. Kiểm điều kiện mâu thuẫn, mã lạ, biến mẫu thiếu, nhiều nghĩa cho một mã, câu không tới được và nguồn hết hạn.
4. KB_REVIEWER khác tác giả đối chiếu nguồn, quyền, khử nhận diện, ví dụ đúng/sai và khác biệt với bản trước. DRAFT → APPROVED đúng hash. Trả lại bản hướng dẫn về DRAFT kèm lý do, thẻ bị từ chối là REJECTED. Sửa nội dung sau duyệt tạo bản nháp phải duyệt lại.
5. RELEASER kiểm lần cuối hash và phiên bản hiện hành. Dựng chỉ mục tách biệt, chạy ca đối chứng, kiểm đầy đủ liên kết rồi mới đổi đồng thời con trỏ KB, Question Bank, thẻ, mẫu và chỉ mục. Lỗi giữ nguyên bản cũ. Hai lần đổi đồng thời chỉ một lần thắng. Lưu manifest và kết quả đánh giá.
6. Phiên mới dùng bản mới, phiên cũ giữ bản ghim trừ khi mất hiệu lực. Quyết định thu hồi có ưu tiên cao hơn ghim, cache và rollback.

### Mẫu từ người dùng

Chỉ nhận khi `contribute_context=true` tại lúc hoàn tất và lúc tổng hợp, có nhóm rõ, ít nhất một YES đã xác nhận và hướng dẫn độc lập tương ứng. Tách khỏi quyền ghi nhớ trình bày. Chuẩn hóa mã YES duy nhất, sắp xếp, gộp theo `scope + codes + guide_release + guide_id`. Đề xuất đếm tối đa một lần mỗi chủ trong một kỳ 30 ngày cho cùng chữ ký. Dùng sổ chống lặp riêng hạn ngắn, không đặt mã người hay phiên vào thẻ. Chặn phát hành nếu chưa xác minh được ít nhất năm chủ khác nhau hoặc tổ hợp vẫn hiếm/dễ nhận diện. Mốc 5 trong SQL chỉ là sàn kỹ thuật.

Rút đồng ý chặn đóng góp tương lai và loại phần đang chờ còn liên kết được. Với mẫu đã tổng hợp không thể truy ngược, giải thích giới hạn và cho yêu cầu rà soát. Không tự phát hành, không sao chép chat, địa chỉ, nội dung trang, tên tổ chức cụ thể hoặc lựa chọn của một người sang phiên khác.

## R3 · Truy xuất và xếp hạng

**Đầu vào** gồm nhóm đã duyệt, ngôn ngữ, bản ghim, thời điểm máy chủ, tập mã YES mới còn hiệu lực Y, tập NO, tập UNKNOWN, trạng thái chốt và hành động đã chọn. Truy vấn không chứa chat, URL hay nhãn vàng. Lọc quyền theo phạm vi trước khi tính điểm. Chỉ xét mục cùng nhóm, đúng ngôn ngữ, bản và hash, không bị rút, chưa hết hạn, có nguồn và hướng dẫn hợp lệ. Loại thẻ cần mã đã bị phủ định hoặc có mã loại trừ trong Y. UNKNOWN không làm thỏa điều kiện dương.

Với tập mã dương C của thẻ, điểm Jaccard bằng `|Y ∩ C| / |Y ∪ C|`. Không xếp hạng thẻ ngữ cảnh khi Y rỗng. Hướng dẫn biên tập theo E-ID được xét riêng, nếu đủ ý thì không gọi LLM. Loại điểm 0, sắp giảm theo điểm, rồi theo thời điểm phát hành mới nhất và ID tăng dần. Gộp trùng chữ ký trước khi lấy tối đa 5. Không dùng điểm này làm xác suất phishing. Nếu nhiều kết quả khớp chính xác nhưng đề xuất hành động mâu thuẫn, chuyển `ERROR / CONFLICT` và yêu cầu rà soát.

| Kết quả nghiệp vụ | Điều kiện | Được dùng thế nào |
|---|---|---|
| OFF | Truy xuất tắt hoặc route không dùng | Mẫu cục bộ, 0 lần gửi |
| REVOKED | Nguồn phụ thuộc vừa rút hoặc hết quyền | Bỏ lời khuyên phụ thuộc, thông báo giới hạn, 0 lần gửi |
| ERROR | Mất dịch vụ, lỗi toàn vẹn, hết hạn xử lý hoặc không xác minh được trạng thái | Mẫu độc lập, 0 lần gửi |
| MATCH | Đã COMPLETED, Y=C khác rỗng, đủ điều kiện hướng dẫn và hành động tương thích | Mẫu kèm nguồn thật, 0 lần gửi |
| HINT | Có giao khác rỗng nhưng chưa đủ MATCH | Chỉ xếp lại câu đã đủ điều kiện. Khi chốt dùng mẫu độc lập, 0 lần gửi |
| MISS | Tra thành công nhưng không có ứng viên liên quan | Xét [điều kiện EXPLAIN](../04-llm-guardrails/spec.md) khi đã chốt, nếu thiếu thì dùng mẫu |

`HIT` ở Trace v4.1 chỉ biểu thị đọc được cache trong dữ liệu cũ. Ghi riêng `cache_hit` và kết quả nghiệp vụ ở bản mới. Không suy HIT thành MATCH. Dù MISS vẫn có thể có E-ID và quy tắc bảo vệ cục bộ đủ để giải thích. Không được bịa trích dẫn KB.

**Ví dụ** với nhóm giao hàng và Y={R01,R02}, thẻ K1={R01,R02} được 1, K2={R01,R07} được 1/3. K3 cùng mã với K1 nhưng hết hạn bị loại trước xếp hạng. Khi ACTIVE, K1 chỉ là HINT. Khi hoàn tất và đúng hành động, K1 là MATCH. Sửa R02 thành NO loại K1, K2 chỉ còn HINT. Không dùng R07 như thể người dùng đã nói có thưởng.

## R4 · Trích dẫn, cache và thu hồi

Mỗi mệnh đề có `claim_id, kind, ref_id, release, locator` nội bộ. OBSERVED kiểm E-ID thuộc snapshot và đoạn khớp. SELF_DECLARED kiểm revision và diễn đạt “Bạn cho biết…”. KNOWLEDGE kiểm guide, câu được duyệt, bản và quyền. Khi công bố, chuyển thành mã tham chiếu chuỗi theo OpenAPI, hiển thị tiêu đề nguồn, ngày rà và đoạn được phép. Không công khai URI nội bộ hoặc làm đường dẫn nghi vấn có thể bấm.

Khóa cache lời khuyên gồm chủ, assessment, revision, hash dữ kiện, trạng thái, hành động, ngôn ngữ, policy, release, prompt/model và epoch. Không chia sẻ cache kết quả cá nhân. Kiểm mọi phụ thuộc ở mỗi lần đọc, kể cả replay, lịch sử và trả kết quả muộn. Hạn cache không vượt hạn ngắn nhất của nguồn hoặc phiên.

Thu hồi ghi trạng thái, lý do, audit và tăng epoch trong một giao dịch. Ngay khi commit, chặn đọc theo danh sách thu hồi kể cả chỉ mục cũ. Xóa bản đệm, loại tài liệu, câu, bí danh và thẻ phụ thuộc khỏi chỉ mục, đo thời gian dọn. Nếu không đọc được epoch thì từ chối dùng nguồn. Không xóa P1 hay tự khai độc lập. Rollback phải chạy lại kiểm quyền và kiểm toàn vẹn, không phục hồi nguồn cấm. Admin thấy số lượt chịu tác động qua tham chiếu phiên bản đã che.

## R5 · Thử nghiệm nâng cấp

So mẫu cố định, đối sánh mã chính xác và Jaccard trên cùng corpus. Chỉ xét tìm kiếm từ vựng hoặc vector như biến thể riêng sau khi có nhãn. Ghim phiên bản bộ tách đoạn, bộ mã hóa, kích thước, cách chuẩn hóa, index và tham số xếp hạng. Cấm trộn hai phiên bản embedding. Tìm kiếm ngữ nghĩa chỉ đề cử, mọi điều kiện MATCH và quyền vẫn giữ nguyên. Đánh giá lại [R01–R05](../05-evaluation/spec.md) và ca thu hồi trước thay bản. Xem thêm [OWASP về bảo vệ kho truy xuất](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html) cho kiểm thử cách ly cache và cô lập nguồn lỗi.

## SITE-VI-3.1 · [Nguồn đối chiếu](vn-reference.md)

Tách registry tham khảo khỏi hướng dẫn PUBLISHED và kho riêng. Không nạp file tham khảo vào chỉ mục dịch vụ. Đối chiếu phạm vi từng claim theo mục 7 context-db.


## R6 · Kết hợp hướng dẫn theo ngữ cảnh VN-GUIDE-1

[Danh sách câu trả lời](grounded-guides.md) · [Hồ sơ nguồn](snapshots.md) · [Replay](../05-evaluation/guide-replay.md)

1. Chỉ mục 98 đích là kho tham khảo cách ly. Liên kết (batch, source) tới SHA-256 của HTML và locator. Chỉ context_note tham chiếu nguồn. ack đến từ hai head đã xác nhận, step là đề xuất biên tập cần duyệt cùng policy. CONTRAST_ONLY chỉ dùng khi rà. Không dùng bài báo để chứng minh chuyện cá nhân. Khi một nguồn mất quyền, không tái dùng thẻ phụ thuộc, kể cả khi còn cùng host.
2. Sau kiểm quyền và O7, tạo phạm vi theo chủ, session, revision, snapshot, event_ref, chủ thể và thời điểm. Cần cùng người đang hỏi và cùng việc hiện tại, phù hợp từng vai. Không nối tự động từ người kể hộ hoặc đơn cũ. Các mã Q19–42 vẫn không được vào CTX hay tăng điểm. Với Q13 phải biết đang nói khoản nào, ví dụ khoản cọc đầu và cọc lại là hai event_ref. Chưa rõ thì không chọn thẻ ghép.
3. Bộ từ điển 131 cụm theo nhóm và 60 dấu hiệu cần thận trọng chỉ tạo đề xuất. Ưu tiên câu có dấu và biên từ. Phủ định, lời trích, đổi chủ thể, nhiều thời điểm, đề nghị sửa, nội dung nghi injection hoặc không xác định được phạm vi đều phải tách trước. Không suy từ việc trùng một cụm. Khi không thể tách an toàn, dùng chip hoặc bỏ qua. Phiên thật không cất câu gõ thô. Bộ dò trong check_guides chỉ là đối chứng có nhóm trước, không phải bộ lọc đầu vào sản phẩm.
4. Nhánh này bổ sung mẫu cục bộ sau ACT. Không dùng Jaccard trên ID câu, không biến CONTEXT thành Y, không đổi MISS hoặc HINT của R3 thành MATCH. Tạo khóa trên group và cặp mã đã xác nhận của cùng event_ref. Chỉ dùng bản PUBLISHED đã được duyệt từng hành động, còn quyền và chưa hết hạn. Mô phỏng ở runner chỉ nhận đúng hai mã. Với sản phẩm, giữ riêng mọi nghĩa bổ sung ngoài cặp, loại thẻ nếu bất cứ chi tiết nào phủ định lời dẫn, làm sai giai đoạn hoặc thay đổi đối tượng. Ưu tiên lời mới nhất và mọi chỉ dẫn an toàn trước khi chèn thẻ. Nếu cùng lúc có hai phản hồi không tương thích thì bỏ cả hai, dùng mẫu cơ bản.
5. Thứ tự ghép là cảnh báo bắt buộc, ghi nhận điều mới nhất, hành động đúng giai đoạn, giới hạn và căn cứ có thể xem. Tránh lặp khi T_, M_, AUX và K cùng diễn đạt một ý. Bản K thay phần trùng khi bao quát đủ cả hai ý. Nếu thẻ thiếu một ý quan trọng thì không bỏ ý đó chỉ để dùng được thẻ. Áp dụng nguyên tắc bảo vệ cả khi hành động đã xảy ra. Không đọc chuỗi cũ từ cache khi đã có dấu chờ sửa.
6. Mỗi nhóm có một giới hạn riêng chỉ khi đúng gate của question và trạng thái UNRESOLVED_IN_SCOPE. Không phát từ group đơn lẻ. Nếu thiếu đúng mã khác thì dùng mẫu an toàn của mã đó hoặc F2. Optional chỉ dùng khi vế điều kiện liên quan và không mâu thuẫn. Khi chờ xác nhận, quyền rỗng, source hết hạn, sai hash hoặc chỉ có một mã, không hiển thị câu cá nhân hóa dựa trên cặp. Giữ phần độc lập còn quyền. Không dùng LLM để điền ý còn thiếu, dò website hoặc chữa câu sai.
7. Điểm cần bổ sung trước production gồm tách câu nhiều vế, phân biệt lời kể hộ, phiên âm tiếng Việt mơ hồ, chứng minh quyền nguồn và đọc lại sau sửa giữa hai tab. Trong 12 nhóm, hai thẻ mỗi nhóm mới bao phủ một cặp tình huống. Các khoảng trống của VN-GUIDE-1 gồm đã cấp quyền truy cập thiết bị, giao dịch chờ xử lý so với đã trừ tiền, nhiều kiện trùng tên, nền tảng đổi tài khoản thụ hưởng, hoàn tiền một phần và hồ sơ do người đại diện nộp. Không ép tình huống này vào mẫu gần nhất. Đưa mã thiếu theo nhóm đủ lớn cho người duyệt, không tự học từ lời khai cá nhân.


## VN-DIALOGUE-1 · Ngữ cảnh qua nhiều lượt

[Đọc từng nhóm](dialogue.md) · [48 trạng thái nháp](dialogue-kb.json) · [12 ví dụ bốn lượt](dialogue-dev.json). Chỉ dẫn cho những tình huống còn thiếu ở mục 7. Không nhập dữ liệu đánh giá từ thư mục 05 vào index. Nguồn có nhãn cách ly giữ nguyên trạng thái.


## VN-DIALOGUE-2 · Đối chiếu luật tiếng Việt

[Kho ngôn ngữ](dialogue-v2.md) mở rộng 48 mã cũ. Phân biệt luật đã khóa và nhánh thử sau khi xem lỗi. Tất cả là bản nháp ngoại tuyến.


## REVIEW-240 · Phân biệt lời kể và hành động

[VN-SCOPE-1](dialogue-scope.md) là kho nháp sau đo, có 12 thẻ, 58 cụm gợi ý và 12 câu hỏi phân giải. Không gộp bản này vào kết quả REVIEW.
