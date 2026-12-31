# SITE-VI-3 · Chọn câu hỏi khi trang và người dùng nói về hai việc khác nhau

**Bản thử sau khi chấm VN-SCOPE-7.1 · HOLD.** Ở 36 câu được viết sau khi khóa lần ba, khi chỉ biết mô tả trang và tin người dùng, bản thử chọn đúng nhóm và toàn bộ mã ở **35/36** câu. Còn thiếu một mã INVEST. Chỉ có sáu mô tả trang. Không gộp với [240 cặp sửa và rút](../../../../../eval/agents/vn_scope7_1/README.md) hoặc đổi kết quả đã khóa.

[Đặc tả VI-A đến VI-F](../../05-evaluation/site-eval.md) · [Thẻ và lời đáp](../site-cards.json) · [Bộ câu gốc](../../05-evaluation/vi-site-inputs.json) · [12 lần sửa](../../05-evaluation/vi-corrections.json) · [Bảng từng mã](../../../../../eval/agents/vn_scope7_1/site-metrics.json)

## Đường đi của một câu

1. Bộ điều khiển giữ nhãn riêng. Ở tuyến tự nhận diện, tiến trình con chỉ nhận `scene` và `text`. Không có ID, tên nhóm, điều kiện, quan hệ thời gian, mã cần đề xuất hay đáp án. Ở tuyến biết sẵn, có thêm `group` và `gates` để đo riêng việc đọc câu. Kiểm khóa trước và sau, nạp kho nháp, chặn mở tệp và kết nối trong lúc nhận diện. Đây là kiểm soát cho thí nghiệm cục bộ.
2. [Bản đầu](../../../../../eval/agents/vn_scope7_1/site_lab.py) so từ điển có sẵn với [77 cụm mô tả trang và 68 mẫu cho 48 mã](site-phrases.json). [Bản rà](../../../../../eval/agents/vn_scope7_1/site_review.py) thêm [13 mô tả và 55 mẫu](site-revisions.json) sau khi xem lỗi, phân biệt ứng trước để nhận việc với nạp thêm để rút công. Hai lựa chọn mâu thuẫn trong một câu hỏi thì giữ trống, không tự chọn một phía.
3. [Bản theo mục đích](../../../../../eval/agents/vn_scope7_1/site_scope.py) dùng [81 cụm ở năm nhóm](site-purpose.vi.json). Khi lời quảng bá dịch vụ thu hồi đi cùng bằng chứng về khoản mất trước đó, ưu tiên hỏi về lần liên hệ hoặc khoản phí **mới**. Nếu cùng lúc có lời mời đầu tư hoặc tuyển mới, giữ trống để xác định vụ. Không lấy phí đã mất để suy ra bị đòi phí hỗ trợ. Dùng bản có dấu để phân biệt “nhờ” với “nhớ”, “hỏi họ” với “hỏi hộ” và “nội dung” với “đừng”. Trường hợp không chắc không sinh mã cá nhân hóa.
4. Đề xuất chỉ mở lựa chọn để người dùng xem. Chưa xác nhận, không còn quyền, sai phiên bản, rút ý hoặc đang chờ sửa thì không hiện mẫu phụ. Với hai mã phải xác nhận cả quan hệ. Ví dụ đã nhận công đợt trước đi cùng yêu cầu ứng đợt này chỉ dùng `M_JOB` khi quan hệ là `PREVIOUS_PAYOUT_CURRENT_REQUEST`. Không ghép nếu là hai vụ khác nhau.
5. Bộ kiểm đo riêng ánh xạ từ **mã chuẩn** sang ID mẫu và nội dung khác rỗng. Chỉ số `specialized_after_accepting_only_valid` giả định người dùng có thể loại mọi mã sai và chỉ xác nhận mã đề xuất hợp lệ. Không đánh đồng với hiểu tự động, không ghi DB, không dùng phán quyết này làm căn cứ P2. Không có lượt gọi model ở phép đo.

## Kết quả qua ba lần khóa

**Tập mã đúng** đòi tập khớp hoàn toàn, kể cả khi không nên đề xuất gì. **Đúng cả hai** đòi thêm nhóm đúng, vì im lặng do nhầm nhóm vẫn là lỗi phân loại. Cột âm tính đếm câu không được gán trải nghiệm nhưng vẫn có đề xuất. Không loại câu hỏi lại hoặc không trả lời khỏi mẫu.

| Tập và cấu hình | Đúng nhóm | Tập mã đúng | Đúng cả hai | TP / FP / FN theo mã | Âm tính có đề xuất |
|---|---:|---:|---:|---:|---:|
| 156, từ điển, biết nhóm và điều kiện | 156 | 45 | 45 | 13 / 1 / 119 | 0/36 |
| 156, từ điển, tự nhận diện | 111 | 45 | 30 | 12 / 1 / 120 | 0/36 |
| 156, mở rộng, biết nhóm và điều kiện | 156 | 87 | 87 | 62 / 2 / 70 | 1/36 |
| 156, mở rộng, tự nhận diện | 111 | 71 | 56 | 47 / 6 / 85 | 3/36 |
| 156, sau rà, tự nhận diện | 156 | 153 | 153 | 129 / 0 / 3 | 0/36 |
| 156, theo mục đích, tự nhận diện | 156 | 156 | 156 | 132 / 0 / 0 | 0/36 |
| 48, từ điển | 44 | 34 | 32 | 11 / 1 / 13 | 1/24 |
| 48, mở rộng | 44 | 41 | 39 | 19 / 2 / 5 | 1/24 |
| 48, sau rà | 44 | 44 | 42 | 21 / 1 / 3 | 1/24 |
| 48, theo mục đích | 48 | 48 | 48 | 24 / 0 / 0 | 0/24 |
| 36, từ điển | 24 | 18 | 12 | 1 / 1 / 17 | 1/18 |
| 36, mở rộng | 24 | 26 | 20 | 9 / 2 / 9 | 1/18 |
| 36, sau rà | 24 | 28 | 22 | 11 / 1 / 7 | 1/18 |
| 36, theo mục đích | 36 | 35 | 35 | 17 / 0 / 1 | 0/18 |

- [Khóa đầu](../../../../../eval/agents/vn_scope7_1/site-lab.lock.json) và [kết quả ban đầu](../../../../../eval/agents/vn_scope7_1/site-lab.json). Trên 156 câu công khai có 108 câu đơn có mã, 12 câu ghép và 36 câu không được gán. Mỗi nhóm 13 câu. Ánh xạ đúng 156/156 khi cấp mã chuẩn. Có 120 ca trả đúng ID mẫu kèm nội dung và 36 ca không được hiện mẫu cá nhân hóa. Không tính 36 ca đó thành 36 lời tư vấn.
- [Khóa sau rà](../../../../../eval/agents/vn_scope7_1/site-review.lock.json) và [kết quả trước khi sửa mục đích](../../../../../eval/agents/vn_scope7_1/site-review.json). [48 câu](../../../../../eval/agents/vn_scope7_1/site-followup.vi) gồm 2 dương và 2 âm mỗi nhóm. F12 quên có gửi hồ sơ chưa, F38 tiền vay về tài khoản, F45–F48 lẫn dịch vụ thu hồi với đầu tư. Đã dùng các lỗi này để chỉnh bản tiếp theo. **156 và 48 đều là tập phát triển** đối với bản theo mục đích.
- [Khóa lần ba](../../../../../eval/agents/vn_scope7_1/site-scope.lock.json) rồi mới viết [36 câu ưu tiên](../../../../../eval/agents/vn_scope7_1/site-priority.vi) và ghi [bảng kết quả](../../../../../eval/agents/vn_scope7_1/site-scope.json). Sáu mô tả, mỗi mô tả 3 dương và 3 âm. Không trùng nguyên câu sau chuẩn hóa. Người soạn biết hệ thống, chọn tình huống va chạm giữa các nhóm và chấm bằng mã. Đây là phép kiểm bổ sung nhỏ, chưa có nhóm tác giả hoặc chuyên gia độc lập.

## Đọc kỹ sáu tình huống mới

| Đúng cả nhóm và tập mã | Từ điển | Mở rộng | Sau rà | Theo mục đích |
|---|---:|---:|---:|---:|
| INVEST /12 | 5 | 9 | 10 | 11 |
| JOB /12 | 7 | 11 | 12 | 12 |
| RECOVERY /12 | 0 | 0 | 0 | 12 |

**P32** ghi “Trên sàn báo thành công chứ ngân hàng chưa thấy tiền vào.” Bản thử nhận INVEST nhưng không đề xuất `Q35_DISPLAY`. Không kết luận đã nhận tiền. Nếu cần hỏi lại, xác định người dùng chỉ thấy thông báo trên sàn hay đã có giao dịch ghi có tại ngân hàng. Không hỏi thay về nộp phí. Chưa dùng câu này để sửa luật đã khóa.

[Phân tích VI-A](../../../../../eval/agents/vn_scope7_1/site_metrics.py) đối soát tử và mẫu số với từng lỗi. Bản theo mục đích đạt 35/36 xét chung và 97,22% khi lấy trung bình ba nhóm. Precision theo mã gộp là 17/17, recall 17/18. Trung bình theo mã lần lượt 100% trên 11 mã có dự đoán và 91,67% trên 12 mã có nhãn dương. 36 mã không có nhãn hoặc dự đoán được loại khỏi trung bình này. `Q35_DISPLAY` không có dự đoán nên precision trống và recall bằng 0/1. Lấy mẫu lại 4.000 lần theo mô tả trang, seed 7471. Bản theo mục đích hơn bản sau rà 13 câu, không lùi câu nào, chênh 36,11 điểm phần trăm. Khoảng phân vị 95% từ 2,78 đến 69,44 điểm. Chỉ sáu cụm và hai mô tả RECOVERY cùng cấu trúc, không suy rộng tỷ lệ này cho sản phẩm.

## Đính chính, dự phòng và phần cần duyệt

- 12 ca sửa dùng nhóm và điều kiện suy ra từ câu trước, cùng lời đính chính. Số lần đề xuất đúng tăng từ 8 lên 10 rồi 12 trên cùng bộ. Dùng mã chuẩn để kiểm 12/12 ánh xạ sau xác nhận, chặn lời cũ lúc chờ, đọc lại bản sao JSON, rút và hết hiệu lực. Đây chưa phải kiểm DB hoặc phát hiện mọi quan hệ thời gian trong ngôn ngữ tự do.
- Chỉ có kiểm một phần VI-A, VI-C và VI-D. VI-B cần người đánh dấu mệnh đề sai chủ thể, thời điểm, phủ định hoặc trạng thái. VI-C còn cần đối chiếu đủ ý và hành động, VI-D cần kiểm cả hai đầu của mẫu ghép khi sửa, kết quả đến muộn và không hỏi lại. VI-E cần phản hồi hữu ích được phép cho cả ca âm. VI-F cần đối soát slot, vận chuyển thực và biên nhận. Số lần gọi bằng 0 không chứng minh đã đạt các điều kiện ấy.
- Luật thử còn chặn cả câu nếu gặp dấu hỏi, chữ số hoặc một số ký hiệu. Có thể bỏ lỡ mệnh đề tự khai trong câu ghép, tin chuyển tiếp, câu không dấu hoặc câu có mốc thời gian. Khi chưa đủ căn cứ chỉ dùng thông điệp chung và cho người dùng tự chọn hoặc rút trường. Không nâng đề xuất thành lời khẳng định, không gửi thêm model để tự điền.
- [Bộ kiểm 15 ca](../../../../../tests/unit/test_vn71_sites.py) · [Cách chạy lại](../../08-acceptance/vn71-checks.md) · [Sửa một trường có chủ phiên](../../02-agent-rules-risk/vn71-owner.md).
