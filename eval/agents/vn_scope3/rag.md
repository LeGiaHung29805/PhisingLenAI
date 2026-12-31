# RAG ngoại tuyến · Một khối tài liệu có thực sự hỗ trợ hành động không?

[Chương trình](rag.py) · [Danh mục 42 liên kết](sources.json) · [Ca kiểm riêng](../../../tests/unit/test_vn3_rag.py) · [Kho lời khuyên](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/dialogue-kb.json) · [Lô HTML gốc](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/snapshots.md)

**Không phát hành trích dẫn.** Cả 48 mã bị từ chối ở chế độ mặc định. Nguồn mang trạng thái QUARANTINE, kho lời khuyên là DRAFT_ONLY và quyền tái sử dụng đang chờ rà. Danh mục giả lập chỉ phục vụ kiểm tra liên kết và rà từng mệnh đề.

## Tái lập

```powershell
python -I -S eval/agents/vn_scope3/rag.py
uv run --locked --group ml python eval/agents/vn_scope3/rag.py --raw
uv run --locked --group ml pytest -q tests/unit/test_vn3_rag.py
```

- Lệnh đầu kiểm dấu SHA-256 của các tệp đã ghim, ánh xạ từ nhóm và mã sang đúng nguồn, URL, vị trí và dấu băm của câu hành động. Nó chỉ chạy trên metadata và luôn báo `raw_verified=false`.
- Lệnh hai đọc lô HTML `data/raw/agent-vn/20261226` ngoài Git. Đã thử thành công trên 89 payload từ 98 URL, đối chiếu host, mã phản hồi, kích thước, băm nội dung giải nén, số khối, locator của 24 thẻ VN-GUIDE-1 và toàn bộ locator mới. Trích xuất bằng quy tắc [check_guides.py](../../../docs/specs/003-agent-orchestrator-monitoring/05-evaluation/check_guides.py) với selectolax.lexbor. Thiếu tệp, lệch hash hoặc vị trí làm phép kiểm thất bại. Không tự tải lại hoặc âm thầm dùng metadata. `raw_verified=true` xác nhận khối đã lưu trùng khớp tại lúc kiểm, không đảm bảo nội dung online hiện tại.
- Lệnh ba kiểm ví dụ đối chiếu lưu tách khỏi index, câu hành động bị tráo, ánh xạ thiếu, quyền, thời hạn, thu hồi và lỗi dữ liệu.

## Độ phủ từng nhóm

Mỗi hàng có bốn mã. Tổng 42 liên kết trỏ đến 31 khối khác nhau thuộc 21 nguồn. Vị trí đánh từ 0. Ba cột đầu cộng lại là số mã định vị được. Đây là kiểm tra theo mã cố định, chưa đánh giá Recall@K truy vấn tự do.

| Nhóm | Mệnh đề ứng viên | Chỉ bối cảnh | Chỉ đối chứng | Thiếu locator |
|---|---:|---:|---:|---:|
| BANK | 0 | 0 | 0 | 4 |
| DELIVERY | 0 | 4 | 0 | 0 |
| PUBLIC | 0 | 4 | 0 | 0 |
| JOB | 0 | 4 | 0 | 0 |
| SHOP | 1 | 1 | 0 | 2 |
| SOCIAL | 0 | 2 | 2 | 0 |
| EDU | 2 | 2 | 0 | 0 |
| TRAVEL | 0 | 4 | 0 | 0 |
| INVEST | 0 | 3 | 1 | 0 |
| LOAN | 0 | 4 | 0 | 0 |
| REWARD | 0 | 4 | 0 | 0 |
| RECOVERY | 1 | 3 | 0 | 0 |
| Tổng | 4 | 35 | 3 | 6 |

Bốn mã BANK dẫn tới trang BIDV chung và hai mã hoàn một phần hoặc toàn phần của SHOP dẫn tới tài liệu MoMo nhưng chưa có khối đã băm. Trả NO_LOCATOR cho sáu mã đó. Cần thu đúng tài liệu và kiểm quyền. Không lấy trang khác cùng tên miền thay thế.

## Phạm vi hỗ trợ

`action_supported=true` chỉ có nghĩa là đã đối chiếu và chọn một mệnh đề ứng viên trong trường `claim` để chuyên gia duyệt. Đây là phân loại biên tập ban đầu. Chưa có thẩm định độc lập, kiểm chứng đúng sai thực tế hay quyền xuất bản. Không dùng kết quả 4/48 để công bố precision, độ an toàn, hoặc rằng 44 mã còn lại là sai. Khi đánh giá câu cụ thể, truyền nguyên câu hành động qua `action` để kiểm băm. Bỏ tham số này chỉ định vị tài liệu của mã.

| Mã | Khối | Ý đưa đi duyệt | Điều không được suy ra |
|---|---|---|---|
| SHOP IN_APP | VN006:107 | Xem điều khoản đổi trả | Đủ điều kiện được hoàn, thời hạn trả tiền |
| EDU SELF | VN041:172 | Xác minh trực tiếp với đơn vị đào tạo | Đã xác thực đúng trường hay người đang liên hệ |
| EDU DOC_LOCAL | VN041:171 | Xác minh kênh trước khi cung cấp thông tin cá nhân | Người dùng đã gửi giấy tờ |
| RECOVERY ACCESS_DENIED | EX011:47 | Không cấp quyền truy cập thiết bị cho người khác | Chắc chắn thiết bị an toàn hoặc đã bị chiếm quyền |

Ví dụ EX002:17 mô tả trường hợp bị đòi chuyển thêm phí. Dùng khối này làm đối chứng cho FEE_DEDUCT không chứng minh nền tảng thật sẽ tự khấu trừ. SCANNED và APPROVED dùng khối riêng của Zalo để đối chiếu, không suy rộng quy trình xác nhận sang ứng dụng khác. Lời khai người dùng không phải nội dung nguồn.

## Hợp đồng kiểm và giới hạn

- `Index()` từ chối vì không có bản phát hành. `Index(fixture=True)` dành cho kiểm thử offline. Truy xuất theo hai khóa `topic, code`. Chỉ cấp metadata thử sau xác nhận đúng sự kiện, phiên bản, nguồn công khai, còn hiệu lực tại đồng hồ mô phỏng. Mỗi lượt mặc định giả lập đã xác nhận, lúc 14 giờ UTC ngày 26/12/2026, hết hạn đầu ngày kế tiếp UTC. Đây là cửa sổ thử tự đặt. Không dùng thay thời hạn cấp phép. Chỉ đầu vào máy chủ mới được quyết định các tiền điều kiện.
- 42 mã có locator đều bị từ chối khi thử lần lượt sai chủ đề, hết hạn, riêng tư, sai bản, sai hành động, khác sự kiện hoặc chưa xác nhận. Tổng 294/294 ca kiểm đúng hành vi dự kiến. Đánh dấu thu hồi rồi kiểm lại `check_before_display` loại 42/42 kết quả đã lấy. Không có cache dịch vụ, kiểm bằng epoch trong bộ nhớ. Không thử Redis hoặc thu hồi giữa nhiều worker.
- Trước production, cần duyệt từng mệnh đề cùng phạm vi tổ chức, giấy phép, chủ duyệt khác tác giả, TTL và bản PUBLISHED. Đọc lại quyền và epoch từ registry dùng chung ngay trước hiển thị. Khi không đủ điều kiện thì bỏ phần phụ thuộc, chỉ giữ tư vấn độc lập đã được duyệt hoặc hỏi lại. Cần đánh giá truy vấn tiếng Việt trên nguồn được phép và ca không có đáp án. Không hiển thị URL hoặc trích dẫn tạo ra bởi bản thử cho người dùng cuối.
