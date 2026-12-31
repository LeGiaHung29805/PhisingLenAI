# VN-SCOPE-6 · Kho từ vựng sửa lời và cách đổi bộ mã hóa

[Đặc tả KB](../spec.md) · [Giao dịch sửa ngữ cảnh](../../02-agent-rules-risk/scope6.md) · [Kết quả độc lập](../../../../../eval/agents/vn_scope6/README.md)

## Dữ liệu dùng trong một lượt

| Kho | Truy vấn và đầu ra | Giới hạn |
|---|---|---|
| [Tên trường](edits.json) | 287 mục cho 24 trường thuộc 12 chủ đề. Ví dụ “chủ ví” chỉ nơi nhận cọc. | Nhận diện trường người hỏi muốn sửa hoặc bỏ. Tên trường tự nó chưa cho biết đã đóng tiền. |
| [Cụm dấu hiệu](edits.json) | 120 mục cho 12 trạng thái INVEST, JOB, RECOVERY. Khớp cụm rồi tra các hồ sơ mẫu đã duyệt. | Cần khớp chủ thể, sự kiện, chiều hành động, phủ định và bằng chứng trong chính lời người dùng. Một mục có thể xuất hiện ở nhiều trường. |
| [Hỏi bổ sung](clarification.json) | Ba câu hỏi cho mỗi trường ưu tiên, ba câu phân biệt ý cần rút theo chủ đề và ba câu dùng chung. Tổng cộng 24. | Xem trước bằng `preview_edit(authorized=True, current=True)` trong phiên mô phỏng. Chỉ hợp lệ ở đúng sự kiện, phiên bản và trạng thái nguồn hiện hành. Câu hỏi hết hiệu lực ở lượt sau. |
| [Xác nhận và câu hỏi 5.1](../scope5_1/question-bank.json) | 12 cách nhắc phần còn đúng và 12 câu hỏi về phần thiếu. | `preview` phải có thẻ phù hợp, trường đối ứng đã xác nhận, đúng quyền và nguồn còn hiệu lực. Không dùng ý đã rút trong lời dẫn. |
| [Bảng trạng thái](../dialogue-kb.json) | Mẫu xác nhận và hành động theo mã. Đưa nguy cơ khẩn cấp lên trước. | Dùng nguyên văn khi so phiên bản. Chỉ nội dung mô phỏng. Không đổi điểm rủi ro P1, không tự tuyên bố website an toàn. |
| [Ảnh chụp và định vị](../scope5/evidence.md) | So mệnh đề với nguồn sau đánh giá. | Tách biệt kho gợi ý và tri thức được phép trích dẫn. Thẻ gần nghĩa không cấp quyền xuất bản. |

## Gemini đang được dùng ở đâu?

**BM25** tính mức khớp từ giữa câu hỏi và từng tài liệu. Từ hiếm đóng góp nhiều hơn, tần suất lặp có điểm bão hòa và độ dài tài liệu được chuẩn hóa. Đây là thuật toán xếp hạng chạy cục bộ. Xem [tài liệu BM25 của Elastic](https://www.elastic.co/docs/reference/elasticsearch/index-settings/similarity). [Mã trong dự án](../../../../../src/phisinglenai/knowledge/hybrid.py) dùng từ đơn, cặp từ liền nhau, `k1 = 1,2` và `b = 0,75`. Không cần máy chủ Elasticsearch hoặc API key để chạy đoạn này.

**Gemini Embedding** biểu diễn nội dung bằng vector, dùng cho tìm kiếm ngữ nghĩa theo [tài liệu Google](https://ai.google.dev/gemini-api/docs/embeddings). Lô trước đã mã hóa 21 tài liệu và 36 truy vấn tổng hợp bằng `gemini-embedding-2`, 768 chiều, chuẩn hóa L2. [Bảng đã ghim](../scope5/index.json) chứa 756 điểm cosine. Mỗi lượt chỉ lấy cụm dài nhất ở mỗi vị trí, dùng bình phương độ dài lớn nhất cho mỗi hồ sơ làm trọng số. Lấy trung bình có trọng số các hàng cosine, loại điểm dưới 0,68. Không tạo vector cho nguyên văn tin nhắn mới. Không khớp hồ sơ thì nhánh vector ngừng ở đó.

**Hợp nhất** lấy tối đa 10 mã mỗi nhánh, cộng `1 / (8 + hạng)` với hạng bắt đầu từ 1. Chọn năm mã đầu, lọc theo chủ đề, quyền, phiên bản và bằng chứng. Luật mạnh có thể kết luận độc lập. Một thẻ xếp đầu không được đổi “họ yêu cầu chuyển” thành “bạn đã chuyển”. Trong [lô VN6](../../../../../eval/agents/vn_scope6/results.json), bật thêm điểm Gemini thay đổi thứ hạng kết hợp 738 lượt so với BM25 kèm luật, đổi câu trả lời 0/1.756 lượt. Không đủ bằng chứng để bỏ Gemini với mọi tập người dùng. Giá trị của việc mã hóa trực tiếp từng tin nhắn chưa được đo ở đây.

**LLM sinh câu** có hợp đồng và hạn mức riêng trong [đặc tả 04](../../04-llm-guardrails/spec.md). Các phép thử ở đây không khởi tạo model sinh câu. Đổi bộ cấp vector không đổi model chat hoặc giới hạn tối đa hai lần sinh. Không lưu khóa dịch vụ trong manifest hay log.

## Thử đổi provider ngay trên máy

Từ thư mục gốc repo, chạy cùng câu mẫu trên hai cấu hình. Hai lệnh dưới đây không dùng mạng.

```powershell
uv run --offline --locked python -I -S eval/agents/vn_scope6/provider_demo.py google
uv run --offline --locked python -I -S eval/agents/vn_scope6/provider_demo.py local
```

[Ví dụ](../../../../../eval/agents/vn_scope6/provider_demo.py) chọn chỉ mục trước khi tạo phiên. `google` đọc ma trận đã ghim. `local` dựng lại ma trận bằng tần suất cụm 3–5 ký tự, 2.048 chiều. Đây là đối chứng kỹ thuật. Không dùng nó để ước lượng độ chính xác của một nhà cung cấp thương mại khác. Ngưỡng 0,68 giữ nguyên trong thí nghiệm nên nhánh cục bộ có thể không trả thẻ nào. Phần khởi động vẫn dùng bộ nạp danh mục đóng băng của VN5 có kiểm tra tệp Gemini gốc. Việc thay chỉ mục trong mô phỏng chưa loại bỏ phụ thuộc tệp này khỏi quá trình khởi động.

### Tích hợp provider tiếp theo

1. Chuẩn bị adapter build tách ngoài luồng chat. Chọn `Space(provider, model, revision, template, dimensions)`. Ghim lại phiên bản khi thay tokenizer, tiền tố truy vấn/tài liệu, model, chiều hoặc cấu hình chuẩn hóa. Tệp [provider.json](provider.json) lưu danh tính và hash, không chứa endpoint hoặc thông tin bí mật.
2. [Hợp đồng Python](../../../../../src/phisinglenai/knowledge/embedding_provider.py) chuyển hai batch `documents` và `queries` theo ID cố định. Adapter bọc SDK trả đúng danh tính, hash của danh sách đầu vào chuẩn, ánh xạ ID sang vector. Kiểm tra phản hồi thực của nhà cung cấp ở adapter trước khi ghi biên nhận. Không coi biên nhận tự khai là xác thực từ bên thứ ba.
3. Dựng lại **cả hai phía** từ cùng một model. Sai danh mục, thiếu ID, lẫn model, vector không hữu hạn, sai chiều hoặc bằng không phải dừng tạo. Xác nhận hash của snapshot từ bản phát hành đã được duyệt độc lập. Không tự lấy hash từ chính tệp vừa tải để cho phép nó chạy.
4. Trên bộ phát triển riêng, kiểm độ phủ hồ sơ, hit@5, MRR, gợi ý lạc chủ đề, độ chính xác câu chốt và tư vấn, độ trễ và chi phí. Hiệu chỉnh ngưỡng riêng, khóa cấu hình, chấm một lô chưa dùng. Muốn thay mặc định cần duyệt lại nguồn, nhận diện phiên bản và kiểm thử quyền thu hồi.
5. Khi triển khai, cấp chỉ mục mới cho phiên mới. Tách cache theo model, revision, template, hash danh mục và hash snapshot. Không dùng lại hạng cũ giữa hai không gian vector. Nếu lỗi, giữ phiên bản đã duyệt trước hoặc chạy luật cùng BM25. Không gọi nhà cung cấp khác bằng nội dung người dùng khi chưa có chính sách cho phép.

```python
# Ví dụ cho bộ dựng nội bộ, không phải endpoint cho người dùng.
from pathlib import Path
import runpy

agent = runpy.run_path(str(Path("eval/agents/vn_scope6/agent.py")))
compile_snapshot = agent["P"]["compile_snapshot"]
make_index, Agent = agent["make_index"], agent["Agent"]

def build(space, encode):
    return compile_snapshot(space, agent["catalog"], encode)

def start(space, approved_snapshot, independently_approved_digest):
    index = make_index(space, approved_snapshot, independently_approved_digest)
    return Agent("hybrid", index=index)
```

[Kiểm thử](../../../../../tests/unit/test_vn6_agent.py) có adapter giả để kiểm hợp đồng và một phép đổi thật giữa hai chỉ mục ngoại tuyến. Không dùng hạ tầng người dùng hoặc ghi lại hội thoại. Lịch sử trong bộ thử chỉ nằm ở bộ nhớ của phiên. Lưu bền, xóa theo yêu cầu và gắn quyền người dùng thuộc tích hợp ứng dụng tiếp theo.
