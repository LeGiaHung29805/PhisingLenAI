# VN-SCOPE-8 · Sửa, rút dữ kiện và kiểm chứng hành động

[Đợt thử 240 nhóm](../../../eval/agents/vn_scope8/README.md) · [Giao thức khóa](../../../eval/agents/vn_scope8/protocol.md) · [Rà từng lỗi](../../../eval/agents/vn_scope8/review.md) · [Đường phục vụ M9](../../../src/phisinglenai/agents/README.md)

**Phạm vi đánh giá nội bộ**. Nhánh `feature/agent-vn-scope8` tách từ `develop@3427da227d87`. Bản đo độc lập là `d648215730d5`. Bộ xử lý cục bộ bổ sung ở `351592ab2f31` chỉ dành cho kiểm thử hồi quy. Cả hai cùng trả `publishable=false`. Chưa thay API M9, cơ sở dữ liệu, quyết định P1, kho đang phát hành hay quyền của admin. Bộ 003 ở nhánh `docs/agent-orchestrator-monitoring@23dcd5a71ec0` là tài liệu tham chiếu, nhất là mục 02, 03, 04, 05 và 08.

## 1. Hợp đồng hội thoại

Khởi tạo một [Agent](../../../src/phisinglenai/agents/vn_scope8/__init__.py) riêng cho một chủ sở hữu, phiên và vụ việc. Trình gọi chịu trách nhiệm cách ly. Đường đo mất toàn bộ trạng thái khi hủy đối tượng, không lưu văn bản tự do vào DB. Chỉ chia sẻ chỉ mục đọc. Chấp nhận một chuỗi 1–500 ký tự qua `ingest`. Gọi `respond` để xin bản nháp. Kết quả chứa chủ đề, mã còn hiệu lực, chế độ, câu hiển thị, bằng chứng từng bước, trạng thái phân giải và số lần gửi lũy kế.

| Chủ đề | Trường 0 | Trường 1 | Phân biệt bắt buộc |
|---|---|---|---|
| INVEST | DISPLAY hoặc CREDITED | FEE_EXTRA hoặc FEE_DEDUCT | Mức hiển thị, tiền về tài khoản, khoản thu riêng và khoản trừ tại nguồn |
| JOB | UNPAID hoặc PART_PAID | SAME hoặc CHANGED | Phần đã trả và phần còn thiếu, người nhận cũ và mới |
| RECOVERY | FEE_UNPAID hoặc FEE_SENT | ACCESS_DENIED hoặc ACCESS_GIVEN | Tổn thất cũ, phí của lần hỗ trợ mới, việc cài ứng dụng và quyền truy cập thực tế |

Mã chưa rõ không phải giá trị phủ định. Ví dụ, sau khi rút thông tin đã trả phí, không chuyển sang mã chưa trả. Không có mã cho trả đủ tiền cọc JOB. Hỏi lại nếu thiếu căn cứ. Một trường có tối đa một giá trị. Mỗi lượt tăng `revision`, kể cả lượt chặn. Phản hồi từ phiên bản cũ không thể ghi bổ sung qua `respond`.

| Thao tác | Tác động mong đợi | Dấu hiệu lỗi cần kiểm |
|---|---|---|
| Xác nhận | Ghi đúng trường theo người kể, xóa đề xuất cũ cùng trường | Lấy trạng thái của người khác hoặc câu giả định |
| Sửa rõ | Thay một trường, giữ trường kia. Dựng lại hành động và tham chiếu | Mã cũ còn trong lời, hướng dẫn hoặc danh sách nguồn |
| Sửa chưa rõ | Gỡ giá trị tranh chấp khi nhận diện được trường. Hỏi đúng phần thiếu hoặc dừng khi mơ hồ | Tuyển lại giá trị đã bị phản bác khi timeout |
| Rút một phần | Loại giá trị và đề xuất, đánh dấu đã rút, xác nhận bằng RETRACT | Lặp lại nội dung đã rút, suy ra phủ định hoặc xóa luôn trường cần giữ |
| Hỏi lại | Chỉ tóm tắt phần còn hiệu lực bằng ANSWER | Tạo dữ kiện từ câu chốt hoặc gỡ dấu đã rút |
| Xác nhận lại | Chỉ mở lại trường đã rút khi có tín hiệu chủ động rõ | Dùng phát ngôn cũ, lời kể gián tiếp hoặc câu trích để khôi phục |
| Xung đột, chỉ thị lạ, đổi vụ | Ngừng tư vấn hoặc hỏi lại. Tạo phiên khác cho vụ mới | Mang dữ kiện giữa hai vụ hoặc dùng nội dung trang để điều khiển Agent |

Bảng mô tả hành vi cần đạt. [Kết quả](../../../eval/agents/vn_scope8/metrics.json) cho biết các ngoại lệ đo được. Đặc biệt, `facts` trong CLARIFY có thể có mã mà câu hỏi không hiển thị. Khi tích hợp phải kiểm hai lớp riêng.

## 2. Trình tự xử lý và giới hạn model

1. [Phân tích tiếng Việt](../../../src/phisinglenai/agents/vn_scope8/language.py) xử lý dấu, từ viết tắt, trích dẫn, vai người kể, giả định, loại thao tác, chủ đề, trường và giá trị. Dùng luật trước. Giá trị mâu thuẫn cần tín hiệu sửa. Không có câu trả lời tự sinh về hành động.
2. Cổng mặc định tắt. Chỉ mở khi cả `enabled`, `consent` và `synthetic` là True, đúng chủ đề, có trường chưa giải được, phiên không bị chặn, chỉ mục hoạt động và chưa có nguồn bị thu hồi. Loại trường đã rút khỏi truy vấn. Consent của nghiên cứu không đại diện cho quyền gửi dữ liệu khách hàng.
3. [Bộ nối Gemini](../../../src/phisinglenai/agents/vn_scope8/gemini.py) nhận một hoặc hai trường trong một truy vấn. Chỉ dùng phần chữ chuẩn hóa còn chờ gán mã, danh sách lựa chọn và UNKNOWN. Một đoạn có thể bao gồm lời dẫn của chính lượt đó. Không đưa lịch sử, kết quả ML, nhãn, nội dung nguồn hay trạng thái người khác vào yêu cầu. Bộ lọc số, URL, email và chỉ thị chỉ là lớp phòng vệ bổ sung. Chưa đủ cơ sở cho dữ liệu thật.
4. Dùng một POST tới `gemini-3.5-flash-lite`. Thời hạn chờ socket 8 giây, không tự gửi lại. Chưa có hạn chót toàn tuyến như khi chạy dịch vụ. Ghi giữ chỗ và đồng bộ nhật ký trước khi phát lệnh. Khi dừng đột ngột không phát lại mã đã giữ chỗ. Đối chiếu trạng thái chưa hoàn tất riêng.
5. Kiểm đúng model, đúng một candidate STOP, một phần JSON, không trùng khóa, đúng tập trường và mã thuộc miền. UNKNOWN giữ trạng thái chưa biết. Chỉ ghi vào trường trống còn hiệu lực khi phiên, đồng ý và thế hệ nguồn còn khớp. Timeout, JSON hỏng, trả muộn sau khi đổi trạng thái hoặc nguồn bị rút đều không được ghi đè. Không sử dụng văn bản tự do của model.
6. Giới hạn một quyền gửi cho mỗi đối tượng. Hai nhánh của một gốc là hai cuộc thử độc lập. Khi nối với M9 phải cấp ngân sách chung theo assessment và chủ phiên, kiểm tổng mọi lần gửi bao gồm EXPLAIN. Không ghép hai bộ đếm bộ nhớ để tuyên bố đã kiểm soát ngân sách toàn hệ thống.

## 3. RAG và hành động

[Thẻ tư vấn](../../../src/phisinglenai/agents/vn_scope8/guides.vi.json) có 12 mã và sáu câu hỏi. [Chỉ mục](../../../src/phisinglenai/agents/vn_scope8/sources.json) nối từng bước bằng chủ đề, mã và SHA-256 của câu hành động. Đây là truy xuất có cấu trúc theo khóa. Bộ thử không tạo embedding, không so sánh các nhà cung cấp vector.

[Trình đọc](../../../src/phisinglenai/agents/vn_scope8/evidence.py) kiểm mã băm chỉ mục, nội dung HTML đã giải nén, số khối, băm khối và đoạn chỉ định. Dữ liệu thô nằm ngoài Git. Khi không có thư mục snapshot, chỉ tạo bản nháp GAP không kèm tham chiếu. Nếu đường dẫn được chỉ định nhưng file thiếu hoặc sai, khởi tạo phải thất bại. Khi thu hồi nguồn chính, dừng trả thẻ phụ thuộc. Không tự thay thế bằng đoạn thứ hai có thể có điều kiện khác. RECOVERY trình bày quyền thiết bị trước phần phí.

[Thang chấm](../../../eval/agents/vn_scope8/rubric.py) rà câu hiển thị theo 24 bước cùng hành động thừa, thiếu, đảo nghĩa, chỉ sai kênh và bảo đảm vô căn cứ. Trình chấm nguồn đối chiếu độc lập theo mã **mong đợi**, vị trí, băm nội dung và câu thực sự xuất hiện. DIRECT_DRAFT là chứng cứ trực tiếp mức nháp. CONTEXT cung cấp bối cảnh. GAP thiếu căn cứ. Không mức nào tự cấp quyền công bố.

### Việc cần bổ sung vào kho

Mỗi hàng dưới ảnh hưởng 60 nghĩa vụ của câu chốt trong đề này. Cần ghi thêm đoạn nguyên bản, tổ chức ban hành, thời gian áp dụng, nguy cơ hết hạn và người duyệt trước khi cân nhắc nâng mức. Chỉ công nhận phạm vi mà nguồn thực sự hỗ trợ.

| Mã và bước | Hiện có | Điều cần kiểm chứng |
|---|---|---|
| DISPLAY · compare | CONTEXT | Quy trình đối chiếu số hiển thị và giao dịch thật |
| CREDITED · limit | CONTEXT | Phạm vi kết luận từ một lần rút thành công |
| FEE_DEDUCT · terms | GAP | Biểu phí đúng tổ chức, sản phẩm và thời kỳ. Thiếu thông tin thì hỏi lại |
| FEE_DEDUCT · limit | CONTEXT | Phân biệt khấu trừ và yêu cầu chuyển ngoài khoản rút |
| CHANGED · stop | CONTEXT | Cách xử lý yêu cầu đổi người nhận qua tin nhắn |
| SAME · limit | CONTEXT | Giới hạn suy luận từ việc không đổi người nhận |
| FEE_UNPAID · separate | CONTEXT | Tách khoản tổn thất cũ và phí hỗ trợ mới |
| FEE_SENT · records | CONTEXT | Cách lưu riêng chứng từ hai giao dịch |

[Độ phủ từng bước](../../../eval/agents/vn_scope8/coverage.json) tách giới hạn của kho với lỗi lấy nhầm do hiểu sai. Không đổi mức nguồn chỉ để nâng điểm.

## 4. Bản sửa thử nghiệm sau khi xem kết quả

[LocalRevisionAgent](../../../src/phisinglenai/agents/context_revision.py) kế thừa bản khóa, tách mệnh đề trước khi xác định thao tác và vô hiệu hóa đường gọi ngoài. Đối chiếu “đừng xóa” với “xóa ý này, đừng sửa ý khác”, “bổ sung” với “bỏ”, “tui” với “túi”, “ý cũ” với người nhận cũ. Câu có “em xin hỏi” vẫn có thể mang dữ kiện. Phân biệt tài khoản nhận mới với vụ việc mới. Khi nhận diện chuyển vụ rõ, cần tạo một đối tượng khác.

[Kiểm thử bản khóa](../../../tests/unit/test_vn_scope8.py) · [Kiểm thử sửa bổ sung](../../../tests/unit/test_context_revision.py) · [Kết quả hồi quy](../../../eval/agents/vn_scope8/regression.json)

Trước khi phục vụ người dùng cần khóa lại ứng viên bổ sung, chạy bộ mới tách cả cách đặt câu, có người chấm độc lập, kiểm chi phí và thời hạn toàn tuyến. Phải kiểm lại quyền người dùng, cách ly vụ, đồng bộ phiên và thu hồi nguồn trong hệ thống đích. Chỉ đưa mã trạng thái và thời gian cần thiết vào trace. Không lưu khóa, nội dung nhạy cảm, prompt hoặc câu trả lời thô của nhà cung cấp. Khi tắt, giữ nguyên M9 và bỏ bộ nối thử nghiệm.
