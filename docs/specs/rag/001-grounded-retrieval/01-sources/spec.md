# RAG 001.1 · Sổ nguồn, phạm vi sử dụng và thẩm định

[Spec](../spec.md) · [Kế hoạch](../plan.md) · [T01, T02, T06](../tasks.md) · [Hợp đồng M8](../../../../../src/phisinglenai/knowledge/README.md)

## Ba kho có trách nhiệm riêng

1. [29 bản lưu EV04](../../../../../data/raw/agent-vn/v1-sources/README.md) là đầu vào tái hiện. Gồm 16 bản VN5, 6 bổ sung VN81, 7 cho hồ sơ V1. Kiểm `SHA256SUMS`, kích thước, băm HTML, phiên bản parser, thứ tự khối. Chỉ đọc dạng dữ liệu ngoại tuyến. Không mở HTML như trang đang hoạt động, đưa vào prompt hay công bố lại thông tin cá nhân.
2. [24 đoạn cho phép thử xếp hạng](../../../../../eval/agents/rag_quality/passages.tsv) từ 15 tài liệu là một lát thực nghiệm. Mỗi đoạn có vị trí và băm độc lập. 24 đoạn này khác 24 bước của EV04. Cột `discovery_text` hỗ trợ tìm từ tiếng Việt, kể cả khi tài liệu bằng tiếng Anh. Chỉ đoạn nguồn mới được đối chiếu. [40 thẻ Mira](../../../005-mira-agent/05-knowledge/02-claims/review.md) vẫn là kho biên tập riêng.
3. Kho phục vụ M8 cần phê duyệt nội dung, quyền, thời hạn và bản ghim. Tài liệu tìm thêm bên dưới ở **PENDING**. Chưa nhập DB, chưa gửi provider, chưa cấp quyền công bố. Không cộng tám tài liệu này vào phép đo 29 bản gốc.

## Tám đầu mối đã đọc và đối chiếu phạm vi

Đợt rà 03/01/2027, lưu URL và nhận định ngắn. Với mỗi dòng, trường `provider_allowed`, `display_allowed` và `index_live` đều là `false`. Chưa đặt ngày hiệu lực và chưa có hash nội dung gốc ở kho M8.

| Mã và nguồn | Vị trí cần lấy khi có quyền | Có thể hỗ trợ | Không được suy ra |
|---|---|---|---|
| JN1 · [Vietnam Post](https://vnpost.vn/vi/tin-vietnampost/canh-giac-voi-hinh-thuc-gia-mao-vietnam-post-de-lua-dao) | Trường hợp mạo danh tuyển dụng tại Tân Bình và đoạn liệt kê kênh công bố | Xác minh thông tin qua kênh chính chủ của Vietnam Post | Địa chỉ có thật hoặc logo đúng chứng minh thư mời là thật |
| JN2 · [Công an xã Đại Phước, Đồng Nai](https://daiphuoc.dongnai.gov.vn/vi/news/an-ninh-quoc-phong/cong-an-xa-dai-phuoc-canh-bao-thu-doan-lua-dao-tuyen-cong-tac-vien-long-tieng-doc-truyen-truc-tuyen-bang-ai-1924.html) | Khuyến cáo với CTV lồng tiếng và đoạn đã chuyển khoản | Phân biệt ứng tiền để nhận nhiệm vụ với tình huống đã trả cần giữ chứng từ | Mọi công việc sáng tạo trực tuyến đều gian lận |
| IN1 · [Chứng khoán SSI](https://www.ssi.com.vn/tin-tuc/tin-tuc-chung/canh-bao-cac-hinh-thuc-gia-mao-chung-khoan-ssi-de-lua-dao) | Phần yêu cầu trả thêm để rút và nơi đối chiếu giao dịch | So yêu cầu nộp riêng với xác nhận và sao kê trong bối cảnh SSI | Biểu phí của các sàn khác hoặc chứng thực danh tính người tự xưng |
| IN2 · [Bảo hiểm tiền gửi Việt Nam](https://www.div.gov.vn/canh-giac-bay-lua-dao-tai-chinh-dip-cuoi-nam) | Đoạn mô tả trả lãi sớm và gây khó khi muốn rút | Phản chứng cho suy luận đã nhận lãi một lần nên an toàn | Một lời mời cụ thể chắc chắn giả, có hay không có bảo hiểm |
| IN3 · [Công an Nghệ An](https://congan.nghean.gov.vn/tin-tuc-su-kien/202609/canh-bao-thu-oan-lua-ao-qua-Isan-tien-aoU-f1c000e/) | Mô tả số dư hiển thị, khoản nạp và điều kiện khi rút | Đặt câu hỏi tách tiền thực nhận với số trên ứng dụng | Chỉ dựa màn hình để suy ra ngân hàng đã ghi có |
| RN1 · [Công an Cà Mau](https://congan.camau.gov.vn/ch26/1465.html) | Khuyến cáo 3–5 và phần cảnh báo cuối về mạo danh công ty luật | Rủi ro lần hai, xác minh độc lập người hứa hỗ trợ | Mọi dịch vụ pháp lý là bất hợp pháp hoặc chắc chắn hoàn tiền |
| RN2 · [Công an Tây Ninh](https://congan.tayninh.gov.vn/vi/chi-tiet-tin-tuc?Id=279918) | Mục liên hệ ngân hàng và nội dung cần bảo toàn | Gọi qua kênh chính thức, giữ dữ liệu liên quan, không cam kết hủy giao dịch | Bảo đảm thu hồi nếu báo trong một thời hạn. URL có query, giữ ngoài bộ nhập hiện hành đến khi có permalink hợp lệ |
| RN3 · [Cổng dx.gov.vn](https://dx.gov.vn/phong-ve-so-va-bao-ve-du-lieu-ca-nhan-truoc-lua-dao-truc-tuyen-1798002623809.htm) | Mục hỗ trợ cộng đồng và ứng phó sự cố | Tránh hứa lấy lại tiền, tách phí trước khỏi thiệt hại gốc, giữ kín thông tin nạn nhân | Dùng dữ liệu vụ việc thật làm dữ liệu dùng chung |

Ưu tiên JN2 và RN1 cho diễn đạt Việt Nam, IN1 cho tình huống ghi rõ SSI. Trước khi mở rộng, kiểm tra các bài có dẫn cùng thông báo gốc. Đếm theo `origin_family` của thông báo ban đầu. Hai host, hai bản dịch hoặc hai đường dẫn cùng nội dung vẫn là một họ. Không tự bỏ query của RN2 vì có thể đổi tài liệu.

## Năm ý cần thẩm định cho ấn bản 02

Đối chiếu [lời khuyên V1](../../../../../v1/overlay/src/phisinglenai/agents/v1_decisions.json) với [thông tin từng nguồn](../../../../../v1/overlay/src/phisinglenai/agents/v1_review.json). Dùng chỉ số khối từ 0 và câu theo khoảng nửa mở. Dưới đây là vị trí chính để người duyệt bắt đầu. Các đoạn phụ bắt buộc vẫn phải duyệt đủ.

| Bước | Điểm tựa trong hồ sơ V1 | Phản chứng phải chạy |
|---|---|---|
| SAME.limit | VN81-S2 khối 0 [18,19) và vnaccount về kênh xác minh | Cùng người nhận nhưng vị trí đăng tuyển chưa được xác minh. Không chốt an toàn |
| FEE_DEDUCT.terms | secreview 81 [1,3), đối chiếu thêm tài liệu sản phẩm phù hợp | Khách hàng không nêu sản phẩm. Đừng gán MBS, VCBF hay SSI. Tách hướng dẫn đọc sao kê khỏi kết luận mức phí |
| FEE_DEDUCT.limit | VN81-C0 0 [16,17) | Người dùng chưa nói bị đòi thêm. Chỉ diễn đạt điều kiện “nếu”, không tự xác nhận |
| FEE_UNPAID.separate | VN81-C0 0 [12,15) | Đã mất tiền trước nhưng chưa trả người hứa hỗ trợ. Không đưa lời khuyên như đã chuyển khoản thứ hai |
| FEE_SENT.records | VN81-C0 0 [21,22), đối chiếu vndak và vncase | Không yêu cầu người dùng dán chứng từ vào chat. Không thêm cam kết hay thời hạn |

## Hợp đồng tối thiểu

| Bản ghi | Định danh và trường bắt buộc |
|---|---|
| Nguồn | `source_id, revision, canonical_uri, issuer, origin_family, jurisdiction, product, locale, retrieved_at, license_ref, allowed_uses, expires_at, payload_sha256, state` |
| Đoạn | `source_id, revision, parser_version, block, begin, end, block_sha256, span_sha256, role`. Vai trò gồm chính, bổ sung, phản chứng, ví dụ |
| Mệnh đề | `claim_id, revision, action_code, conditions, exclusions, template_hash, required_groups, scope_note`. Mỗi nhóm có nhiều căn cứ thay thế đã duyệt. Phải đủ mọi nhóm |
| Phiếu duyệt | Mã bản ghi, hash trước và sau, quyết định, lý do, người soạn, người duyệt, người phát hành, thời gian, hạn rà |
| Lần phát hành | `release_id, epoch, bank_version, index_version, embedding_model, dimensions, kb_hash`. Đổi bất kỳ thành phần nào cần bản mới |

**Quy trình.** KB_EDITOR tạo PENDING. RELEASER duyệt quyền nguồn. KB_EDITOR tạo nháp mệnh đề. KB_REVIEWER khác tác giả đối chiếu ý, phạm vi và phản chứng. RELEASER công bố đúng hash đã duyệt. Không lấy một trạng thái APPROVED của tài liệu để tự công bố mọi mệnh đề. Khi băm, quyền hoặc thời hạn thay đổi, chặn ngay bản phụ thuộc, rà lại theo [quy trình thu hồi](../05-release/spec.md).
