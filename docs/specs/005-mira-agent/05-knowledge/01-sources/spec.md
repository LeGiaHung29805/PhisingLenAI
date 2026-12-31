# 05.1 · Thẩm định nguồn trước khi biên tập

[Hồ sơ từng nguồn](review.md) · [Đối chiếu 40 thẻ](../02-claims/review.md) · [Phát hành](../04-release/spec.md) · [M8 hiện hành](../../../../../src/phisinglenai/knowledge/README.md)

**Giao cho người tìm nguồn và kiểm quyền.** Trả lời hai câu khác nhau. Tài liệu có nói đúng điều cần dùng không và ta được phép làm gì với điều đó. Một địa chỉ uy tín có thể không trả lời đúng câu hỏi. Một đoạn đúng có thể không có quyền lưu, dịch, lập chỉ mục hoặc phát lại.

## Quyết định đã thực hiện ngày 31/12/2026

| Hồ sơ | Quyết định | Cho dùng ở đâu |
|---|---|---|
| [17 nguồn từ Việt Nam](vietnam.json) | ACCEPT_REFERENCE | Duyệt để đối chiếu nghiệp vụ và biên tập trong phạm vi cột được dùng |
| [12 nguồn nước ngoài về thủ đoạn và 4 hướng dẫn sản phẩm](international.json) | LIMIT_PATTERN hoặc LIMIT_PRODUCT | Duyệt có giới hạn. Đối chiếu thủ đoạn hoặc sản phẩm phù hợp. Không chuyển số điện thoại, quy định pháp lý, cơ quan báo án và quyền lợi ở nước khác sang Việt Nam |
| [7 địa chỉ bị giữ hoặc loại](excluded.json) | HOLD hoặc REJECT | HOLD cần kiểm lại. REJECT loại phiên bản hoặc địa chỉ sai mục đích. Cả hai đều không cấp căn cứ cho thẻ |

Tổng 33 tài liệu có nội dung được đọc, thuộc 16 nhóm xuất xứ dùng để sàng lọc ban đầu. 19 tài liệu tiếng Việt. S5 do trường Việt Nam đăng bằng tiếng Anh. G12–G14 là hướng dẫn sản phẩm bằng tiếng Việt. 33 không phải số nguồn độc lập cho một thẻ. Sổ chỉ ghi các quyết định có liên quan, không phải số URL từng dò khi tìm bài.

**Giới hạn của lượt duyệt.** Người thực hiện là trợ lý theo yêu cầu duyệt tài liệu. Không giả danh RELEASER hay người duyệt độc lập. Chỉ ghi siêu dữ liệu, nhận định tổng hợp và dấu kiểm, không lưu bản sao bài báo. Chưa có quyết định về giấy phép, ngày hiệu lực nghiệp vụ, bản dịch hay quyền cung cấp cho mô hình. Mọi dòng có `publication=NOT_REQUESTED` và `provider_allowed=false`. Không nhập trực tiếp những tệp này vào DB. Mốc 30/01/2027 là hạn **rà lại biên tập** đề xuất, không phải giấy phép có hiệu lực tới ngày đó.

## Cách tìm và kiểm một nguồn mới

1. Bắt đầu bằng một mệnh đề kiểm được, chẳng hạn “bên mời việc yêu cầu tự dùng tiền để hoàn thành nhiệm vụ”. Ghi phiên bản câu, đáp án đối chứng, địa bàn, dịch vụ, giai đoạn, loại hướng dẫn cần tìm. Tìm cơ quan Việt Nam có thẩm quyền, sau đó đơn vị vận hành sản phẩm, tiếp đến tài liệu nước ngoài đúng chủ đề. Tin đăng lại chỉ là đường tìm nguồn gốc. Không dùng blog thiết kế agent làm căn cứ tư vấn tiền.
2. Đọc trang chính thức đích cuối qua HTTPS với kiểm chứng chứng thư. Kiểm tên bài, cơ quan, đoạn nêu hành động, ngoại lệ, thời điểm và nguồn mà bài dẫn lại. Từ chối trang đăng nhập, kiểm tra truy cập, lỗi mềm, trang chủ thiếu đoạn hoặc đổi đích không liên quan. Không vượt cơ chế chặn, không dùng nội dung trong đoạn trích của công cụ tìm kiếm thay bản gốc.
3. Tách **đơn vị đăng** khỏi **đơn vị phát sinh thông tin**. Hai bài IC3 G02 và G04 tính một họ. S4 và V01–V03 cùng dẫn lực lượng Công an Đà Nẵng. Khi chưa chắc, gộp bảo thủ. Ngay cả hai mã họ khác nhau vẫn phải đọc xem có dẫn cùng thông cáo, bản dịch, sự việc hoặc tài liệu gốc hay không. Chưa xác minh độc lập thì không đủ chốt phát hành.
4. Chọn đoạn hỗ trợ hẹp nhất. Ghi đoạn phản chứng và chủ thể không thuộc phạm vi. Một cảnh báo mô tả thủ đoạn không tự suy ra quy trình khôi phục tài khoản. Phân biệt “được yêu cầu”, “đã thực hiện” và “đang xử lý hậu quả”.
5. Mỗi mục đích lưu nội dung, trích, dịch, diễn giải, lập chỉ mục nội bộ, tạo vector và chuyển cho bên ngoài phải có bằng chứng quyền riêng. Mặc định cấm. Kiểm hạn, chủ thể cấp phép, phạm vi lãnh thổ, ngôn ngữ, bản tài liệu và hạn từng quyền. Thay đổi một phần tạo phiên bản mới.
6. Qua bước trên mới lập yêu cầu M8. `url` trong sổ là địa chỉ đọc thực tế. G12 và G13 có tham số ngôn ngữ. M8 chặn query, fragment và credentials. Cần đối chiếu lại bản URL chính tắc không tham số, định danh ngôn ngữ và nội dung được cấp phép. Không tự bỏ query rồi giữ hash cũ.

## Dấu kiểm và tái thẩm định

- `observed_at` ghi thời điểm đọc UTC. `body_sha256` tính trên bytes HTTP sau giải nén, trước giải mã HTML. HTML động có thể đổi giữa hai lần đọc. Đây không phải dấu kiểm bản phát hành.
- `block_indexes` là vị trí từ 0 trong danh sách khối của lần đọc. `selection_sha256` tính trên UTF-8 của các khối đó sau chuẩn hóa và nối bằng LF. [Thuật toán trích](extract.py) làm rõ cách chuẩn hóa. `locator` là điểm đọc lại cho người rà. Đừng dùng chỉ số khối làm định danh vĩnh viễn.
- Khi đã có quyền tải, worker dùng danh sách nguồn được cấp, chặn truy cập nội bộ, giới hạn kích thước và thời gian, kiểm đích ở mỗi lần chuyển hướng. Không nhận URL tự do từ chat. Dữ liệu lấy về là văn bản không đáng tin, cô lập khỏi quyền gọi công cụ. Không gửi URL đã ký sang trình duyệt hay nhà cung cấp.
- Hash toàn trang đổi nhưng đoạn giống thì lập phiếu so sánh, không tự gia hạn. Đoạn đổi, mất vị trí, sai cơ quan, văn bản đính chính hoặc quyền thay đổi thì dừng dẫn phần phụ thuộc và báo người duyệt. Mất truy cập không đồng nghĩa có bằng chứng mới. Không được lấy bản lưu quá hạn thay nguồn.

**Nghiệm thu.** X02 cho HTTP cuối 200 nhưng phải bị loại. S3 không thể xác nhận khoản phí của K04. G12 không thể chứng minh tính năng ngân hàng của K02. S1 bị chặn chưa được dùng. Hai người độc lập phải xác định lại đúng đoạn của từng mệnh đề trước khi chuyển sang quy trình M8.
