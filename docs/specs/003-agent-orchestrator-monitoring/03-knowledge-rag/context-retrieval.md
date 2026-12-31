# Từ năm kho sự kiện tới ngữ cảnh Agent và LLM

[Kho nghiệp vụ](stores.md) · [Ngữ cảnh trong DB](context-db.md) · [Mẫu và ngoại lệ](catalog.md) · [Đầu vào provider](../04-llm-guardrails/inputs.md)

## 1. Đối chiếu Vetra

VetraDeepfake Vee v4 tại `a6a22a4` mô tả bộ EE1 trong `specs/agent/002-agent-data-foundation/data-model.md`. EE1 là hồ sơ đề xuất. Năm kho dưới đây có mục đích khác với tám nhóm lưu trữ nghiệp vụ của ENG02. Ba kho đầu bổ sung cho kho luật và từ điển, hai kho sau chỉ dùng ngoại tuyến. Ngữ cảnh đã xác nhận lưu trong database riêng. Các hàng là ánh xạ chức năng, số liệu Vetra chỉ phản ánh bản tài liệu tham khảo.

| Dữ liệu | Mẫu Vetra | Bản nháp ENG02 | Ai đọc |
|---|---|---|---|
| Event Dictionary | 12 mã | [12 sự kiện](events.json) gắn câu, nghĩa, nguồn, điều kiện loại | Bộ ánh xạ cục bộ |
| Event Lexicon | 52 nhóm, 174 biến thể | [12 nhóm](lexicon.json), 24 cụm gợi ý và 12 cụm loại | Bộ nhận diện mệnh đề |
| Event Pattern Library | 22 mẫu | [12 mẫu](patterns.json), từng mẫu có ca khớp và ca loại | Bộ đề xuất mã |
| Event Classification Dataset | 110 câu | [48 câu](classification.json) theo bốn nhãn ngôn ngữ | Phát triển, không lập chỉ mục |
| Event Evaluation Dataset | 52 tình huống | [18 ca kiểm](event-evaluation.json) gồm nhiều ý, phủ định, sai kênh | Runner ngoại tuyến, ẩn expected khi chạy |
| Context | 14 bản ghi ví dụ tách khỏi năm kho | [Đường ghi, sửa và rút](context-db.md) và [lịch sử dựng sẵn](context-history.json) | Chỉ chủ và dịch vụ được ủy quyền |
| KB, Question Bank, Templates | Hồ sơ 005, 004 và 006 độc lập | Guide, thẻ, mã câu, ánh xạ lựa chọn và [mẫu phản hồi](../04-llm-guardrails/responses.md) | Bản đã phát hành, còn hiệu lực |

Mỗi gói trong năm kho có edition, scope, kind và items. DRAFT_ONLY không được nạp vào môi trường thật. OFFLINE_ONLY bị chặn cả ở export, prompt, cache và chỉ mục. Tên, câu ví dụ, nhãn chuẩn, expected, family và id có thể làm lộ đáp án. Khi phát hành chỉ biên dịch quy tắc cho phép, loại cả positive và counter của mẫu thử. Không tự huấn luyện từ dữ liệu này.

Phần mở rộng [SITE-VI-3](site-catalog.md) ghép thêm 24 ý, 96 cụm nhận diện và 24 điều kiện loại vào từ điển theo nhóm. [Kho thẻ](site-cards.json) chỉ được biên dịch sau rà soát. [156 ca và 12 lịch sử sửa](../05-evaluation/site-eval.md) vẫn nằm ở kho ngoại tuyến.

## 2. Dòng dữ liệu thực sự được sử dụng

```mermaid
flowchart TD
    U[Người dùng bổ sung] --> P[Lọc riêng tư và nhận diện cục bộ]
    D[Từ điển, cụm từ và mẫu] --> P
    P --> C[Người dùng xác nhận từng ý]
    C --> DB[(Ngữ cảnh riêng theo phiên)]
    DB --> A[Agent đọc bản hiệu lực]
    E[P1 và E-ID cùng bản chụp] --> A
    A --> Q[Luật và ngân hàng câu hỏi]
    A --> K[Tra hướng dẫn và thẻ đã duyệt]
    Q --> B[Biên soạn ngữ cảnh tại chỗ]
    K --> B
    B --> M[Ghép mẫu bảo vệ và lời giải thích]
    B --> G{Đủ mọi điều kiện gửi?}
    G -->|Có| L[LLM chỉ chọn thứ tự ý đã cấp]
    L --> V[Kiểm đầu ra và quyền nguồn]
    V --> M
    G -->|Không| M
    DB -->|Đồng ý và đủ điều kiện| R[Tổng hợp mã và duyệt]
    R -->|Đã phát hành| K
```

## 3. Từ lời tự do đến dữ kiện có thể dùng

1. Đầu vào tự nguyện ENTER_TEXT hoặc lựa chọn có mã. Chỉ xét USER_SUPPLEMENT của phiên hiện tại. Tách khỏi văn bản trên trang, tiêu đề, metadata và mô tả từ quản trị. Nếu phát hiện bí mật hoặc dữ liệu định danh thì không phản chiếu, yêu cầu chọn chip, không lưu chuỗi. Không gọi ngoài để hiểu văn bản.
2. Chuẩn hóa Unicode NFC và chữ thường trên bản xử lý tạm. Giữ dấu tiếng Việt, tách theo dấu câu và liên từ đổi nghĩa, nhận biết ai yêu cầu ai, chuyện đã xảy ra hay giả định. So cụm từ nguyên vẹn. Phủ định, câu trích, bài cảnh báo, giả định, sai đối tượng hoặc nguồn chưa rõ chặn tự đề xuất dương tại mệnh đề đó. Cụm loại trừ chỉ loại phần khớp sai, không nuốt mệnh đề khác. Không chắc thì đưa lựa chọn trung tính.
3. Bản thử chỉ nhận 12 ý trong events.json. Sáu ý còn lại Q08, Q09, Q10, Q11, Q12 và Q16 nhập bằng lựa chọn cấu trúc. Khi không có cụm phù hợp, ưu tiên chip, không bịa fact. Phát hiện “đã trả một phần” không tự xếp vào “đã trả đủ”. Không đoán YES từ thiếu phủ định. Chỉ nhận câu tự khai của chính người dùng cho các hành động đã làm. Chẳng hạn “họ đã chuyển tiền” không tạo đề xuất PAID=DONE cho người kể.
4. Một câu có thể sinh nhiều **đề xuất**. Ví dụ “Người nhắn đòi mật khẩu và giục làm gấp” tạo hai ý Q03 và Q01. Hiện tóm tắt đã chuẩn hóa, chủ chọn xác nhận từng ý. Sau Q03=YES phải dừng bảo vệ, không tự xác nhận Q01 đang chờ. Nếu phiên đóng, vô hiệu mọi đề xuất chưa chốt. Không gửi lại câu gõ để làm chứng cứ.
5. Nhãn ngôn ngữ ASSERTED, OTHER_OR_NEGATED, UNCERTAIN, QUOTED chỉ dùng để kiểm phát hiện đúng ý. Ngay cả ASSERTED cũng không tự tạo SELF_DECLARED. Mã sự kiện không có quyền sinh YES khi chưa có lệnh do người dùng xác nhận.

## 4. Cách lấy ngữ cảnh theo từng tầng

| Tầng | Đọc và lọc | Cung cấp cho bước sau |
|---|---|---|
| Chính chủ | Kiểm quyền và tình trạng session, đọc head tối đa 18 khóa QB-VI-2 hoặc 42 khóa [SITE-VI-3](site-catalog.md) đúng revision. Sau xóa hoặc sai chủ dừng hẳn | Tập giá trị có nguồn và mã nội bộ, thiếu và xung đột được đánh dấu |
| Kỹ thuật | P1 đã ghi, độ phủ, E-ID hợp lệ, B0 và nhãn có trạng thái. Không có P1 thì không mở Agent | Hành động và các ý bảo vệ bắt buộc |
| Tra cứu | Dùng mã nhóm, locale, action, mã YES/NO/UNKNOWN và giới hạn đã chuẩn hóa. Lọc quyền, phiên bản, thời gian và ngoại lệ trước khi xếp hạng | Tối đa năm ứng viên. Một hướng dẫn chính và tối đa một bổ trợ khác ý. HINT chỉ đề cử câu |
| Cục bộ | Kết hợp fact, context, quan sát, trạng thái sau sự cố, hướng dẫn còn quyền và kiểu trình bày | Mẫu hoàn chỉnh có nguồn, thứ tự và giới hạn. Q08–Q18 dùng ở đây |
| EXPLAIN vi-1 | Chỉ MISS thực, chưa có mẫu chuyên biệt đủ, mọi cửa L1 đạt và cấu hình cho phép. Tạo bí danh mới theo gói | Tối đa ba mã nghĩa được phép từ E-ID và CTX. Không có query tự do, transcript, nguồn thô, kết quả tìm kiếm, mã người hoặc nhãn vàng |

**Phân biệt hai nơi lấy ngữ cảnh.** Agent đọc DB riêng cùng tri thức đã duyệt. LLM chỉ thấy phần ý nghĩa được phép từ gói đã chiếu. Khi có MATCH, Agent dùng hướng dẫn tại chỗ và gửi 0 lần. Khi MISS, LLM có thể sắp ý trong phạm vi đã cấp. Không biến MISS thành quyền truy cập cơ sở dữ liệu. Các ý chưa có trong enum vi-1 được giữ cục bộ. Nếu đó là ý bắt buộc, chặn EXPLAIN. Không chuyển toàn bộ hồ sơ để lấp khoảng trống.

## 5. Ví dụ hai chủ cùng một URL

| Bước | Chủ A | Chủ B |
|---|---|---|
| Quan sát | P1 0,58, E02 thu phí giao lại | Cùng mức, E-ID của chính B |
| Ngữ cảnh | Xác nhận tự có đơn đang chờ, đã trả một phần | Chưa trả, không có đơn đang chờ |
| Kết quả truy vấn | ORDER=PENDING, PAID=PARTIAL | ORDER=NONE, PAID=NOT_DONE |
| Hướng dẫn | Đã trả một phần, kiểm tra giao dịch trước khi làm tiếp | Đối chiếu yêu cầu thu phí với đơn hàng, chưa thanh toán |
| Cách phục vụ | LOCAL_COMPOSE, không hỏi lại đã trả chưa | LOCAL_COMPOSE, không nhắc giao dịch đã thực hiện |
| Sau khi A rút PAID | Không còn câu “đã trả” trong trả lời mới hoặc cache | Không có thay đổi |

Hai người có thể dùng chung khung câu đã duyệt. Mỗi người được ghép lại bằng dữ kiện của chính mình. Hai chi tiết bổ sung trên đều là CONTEXT và không thay đổi P1, không tạo delta hoặc tự chuyển thành thẻ dùng chung.
