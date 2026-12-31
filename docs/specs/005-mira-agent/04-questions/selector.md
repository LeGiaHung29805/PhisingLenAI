# Bộ chọn câu hỏi đọc được kho tri thức

[Danh mục hiển thị](spec.md) · [49 câu dạng dữ liệu](../questions.json) · [Luật trước khi hỏi](../03-rules/spec.md) · [Giao thức](../contracts.md) · [Truy hồi](../05-knowledge/03-retrieval/spec.md)

**Việc cần giao.** Thay việc duyệt danh sách theo thứ tự bằng chọn một ý có tác dụng ở phiên mới. Bộ chọn đọc câu đã phát hành trong bản ghim và được hỏi kho thẻ trước khi chốt. Không cho nhà cung cấp tự đặt đáp án, chọn mã hoặc đọc hồ sơ.

## Đầu vào và đầu ra

| Dữ liệu | Điều kiện sử dụng |
|---|---|
| `snapshot` | Chủ đã xác minh, ID giả danh của việc, giai đoạn, nhóm, giới hạn P1, E-ID quan sát hợp lệ, quyền, thời hạn, phiên bản, epoch. Không gửi cả cấu trúc này sang dịch vụ ngoài |
| `facts` | Tập mã hiện hành sau cách ly mâu thuẫn. Dùng chung cho chọn tay và nhập chữ đã xác nhận |
| `history` | Câu đang chờ, mã ý đã phát, đã bỏ, đã từ chối, còn được hỏi hay đã dừng, số đã tiêu |
| `bank` | Phiên bản 49 câu, điều kiện kiểu hóa đã được biên dịch, giới hạn, tập loại trừ, đáp án và nhãn đúng ngôn ngữ. Trường `when` tự nhiên chỉ để biên tập |
| `hint` | Mã thẻ có quyền và còn thiếu đúng một dữ kiện. Chỉ cung cấp mã ý có thể hỏi cùng tập hành động dự kiến, không đưa đoạn nguồn lên màn hình |
| `result` | ASK với một câu, lý do, đáp án, nút riêng và biên nhận, hoặc STOP với lý do. Khi đã có cảnh báo, hành động luôn đứng trước phần giải thích |

## Quy tắc có thể lập trình

1. Chặn ngay khi mất phiên, hết hạn, điều kiện khẩn, không có quyền, đã dừng hoặc bị chốt. Giữ quyền sửa khi hợp lệ. Nếu đang có một câu còn đúng việc và chưa được đáp, phát lại cùng biên nhận, kể cả chỗ đó là chỗ cuối. Không phát mới khi hết chỗ.
2. Sinh tập bằng hợp của câu cơ sở đủ điều kiện theo nhóm và câu do HINT gợi ra. Cả hai qua cùng bộ lọc. Chỉ nhận mã thuộc gói. Không tự hiểu “có trong index” là được hỏi. Loại từng ứng viên có xung đột, sai giai đoạn, sai người hoặc ý đã biết. Nếu gói mất hiệu lực theo M8 thì dừng, kể cả câu cơ sở.
3. Tính khóa ý từ `(assessment, session, actor, incident, object, phase, semantic_slot)`. Không dùng nguyên văn, số thứ tự câu hay revision làm khóa. Revision chỉ đặt vào khóa cache. Gửi sửa cùng việc không tạo thêm chỗ. Nhận diện ý tương đương theo bảng dưới.
4. Với từng đáp án thực hoặc tập thực hợp lệ, **mô phỏng trên bản sao** thêm dữ kiện, chạy luật và đọc điều kiện thẻ đã lọc trong bộ nhớ. Tính chữ ký `(mức ưu tiên, hành động bảo vệ, đối tượng kiểm, loại hướng dẫn đủ điều kiện)`. Không tính mã câu, văn phong, giá trị P2, tên nguồn hoặc bản dịch. Không phát lệnh, không gửi mạng, không ghi vào DB, không gọi model trong vòng mô phỏng. Nếu tất cả đáp án đều cho cùng chữ ký, loại câu.
5. Xếp theo thứ tự nghiệp vụ trong [mục chọn câu](spec.md), sau đó ưu tiên đúng nhóm, nhiều chữ ký khác nhau hơn, mã Q nhỏ hơn. Trường hợp nhiều thao tác chưa phân biệt, Q49 đứng trước câu chi tiết sau khi đã loại nguy cơ cấp thiết. HINT được phép đưa thêm ứng viên và chứng minh khác biệt ở loại hướng dẫn, không tự vượt ưu tiên hậu quả.
6. Phát nguyên bộ lựa chọn đã duyệt của câu, giữ thứ tự, không ẩn đáp án ít gặp hay đáp án phủ định. Ghi lý do hỏi và ID ý đã phát nguyên tử. Kiểm lại quyền và phiên bản trước commit. Trình duyệt cũ không hỗ trợ tập đáp án mới thì dùng phiên cũ tương thích ngay từ đầu hoặc yêu cầu tải bản hỗ trợ, không rút 49 câu thành ba nút.

## Các cặp tương đương có điều kiện

| Mã | Khi chặn hỏi lại | Vẫn được hỏi khi |
|---|---|---|
| Q43 và Q13 | Cùng khoản cọc đã biết mức nộp qua Q43 thì chặn Q13. Q13.PARTIAL của đúng cọc đủ nhận biết đã nộp một phần | Q13.DONE chưa phân biệt đủ hay một phần trong dữ liệu cũ, chỉ hỏi phần còn thiếu nếu đổi hướng dẫn. Không ghi tự động Q43.FULL |
| Q45 và Q13 | Phí B đã rõ qua Q45 thì không hỏi lại Q13 về B | Tiền vụ gốc A không trả lời được phí B |
| Q44 và Q18 | Đổi người nhận của đúng cọc đã rõ thì loại câu chung | Có tên người khác ở vụ khác không xác nhận việc đổi |
| Q05 và Q11, Q06 và Q24 | Đã đủ kênh cho cùng yêu cầu, hoặc đã đủ cách lấy đúng tệp thì bỏ câu trùng | Biết người gửi chưa đồng nghĩa biết cách cài |
| Q03, Q14, Q47 | Chỉ chặn ý tương ứng đã rõ | Bị yêu cầu gửi, đã gửi cho người và đã nhập trên trang khác nhau |
| Q49 và Q46 | Được yêu cầu chia sẻ không xác nhận đã cấp quyền | Khi từng cho hỗ trợ từ xa, phân biệt không cấp, chỉ xem và điều khiển |

`UNKNOWN`, `SKIP`, `NO_FIT`, `STOP` không tham gia đếm chữ ký. Q49 có 17 tập hợp hợp lệ gồm 15 tập thao tác, NONE và UNKNOWN riêng lẻ. Có tối đa 16 tập thực để mô phỏng. Nếu người dùng chọn “chưa rõ”, bỏ qua hoặc rút, không tự phát lại cùng ý. Cho người dùng chủ động sửa. Một gợi ý vô hiệu không được thay thế bằng câu “bạn có chắc không”.

## Kiểm giao diện và dữ liệu

- JOB xác nhận bằng nút “đã nộp một phần”, sau đó nhập “cọc em nộp có nửa rồi”. Kết quả là một dữ kiện, không thêm lần phát, không hỏi mức nộp. Chỉ hỏi Q44 nếu có nơi nhận ban đầu và có ích.
- INVEST “phí họ trừ luôn trong tiền rút” → Q36.DEDUCT sau xác nhận. Không hỏi lại rằng có phải chuyển phí riêng. “Họ đổi ý, giờ bảo mình chuyển khoản ngoài” → xem trước thay thế, áp luật trên bản mới.
- RECOVERY “em mất đợt trước, chừ bên ni đòi phí, em chưa đưa” → tách vụ. Xác nhận đòi phí thì dừng theo L07. Không hỏi lại Q45 sau khi đã xác nhận chưa đưa.
- HINT bị rút trong lúc dựng câu thì bỏ, rà lại gói. Nếu cùng câu vẫn hợp lệ từ một căn cứ độc lập và gói còn dùng được, đánh giá lại từ đầu, không dùng biên nhận cũ.
