# 03 · Quy tắc hướng dẫn và điều kiện dừng

[Ca đối chứng và điều kiện dừng](cases.md) · Dùng [chính sách](../../../../src/phisinglenai/verification/policy.py) để đối chiếu phép tính trước khi sửa bộ luật.

[Đặc tả](../spec.md) · [Dữ kiện](../02-evidence/spec.md) · [Thẻ](../05-knowledge/02-claims/cards.md)

P1 quyết định phạm vi câu hỏi theo [01](../01-flow/spec.md). Hành động dưới đây là việc nên làm tiếp theo, tách biệt với mức rủi ro của mô hình. Áp dụng theo từng việc đã xác định. Với nhiều việc, ưu tiên **Bảo vệ → Tạm dừng → Đối chiếu → Chưa đủ → Hướng dẫn chung**. Hòa thì thứ tự trong bảng, vẫn giữ các bước bảo vệ khác có căn cứ. Mỗi kết luận phải lưu luật, việc và dữ kiện trực tiếp.

**Trước khi xét L01–L14**, xác định dữ kiện mới nhất của từng trường. Một câu đính chính đã xác nhận thay bản cũ, không tạo mâu thuẫn. Nếu hai trường còn hiệu lực khẳng định trái ngược về cùng sự việc và thời điểm, cách ly cả hai khỏi mọi điều kiện, kể cả luật khẩn và phép chiếu. Ghi dấu xung đột cho L11. Giữ lời nhắc phòng ngừa có điều kiện khi cần. Ví dụ Q13.NOT_DONE và Q43.FULL về cùng khoản cọc chưa đủ để áp L03. Q14.DONE độc lập vẫn áp L01.

| Luật | Khi đủ điều kiện | Hành động và giới hạn |
|---|---|---|
| L01 | Q14.DONE hoặc Q47.PAGE | Bảo vệ tài khoản ngay. Không khẳng định đã mất tài khoản |
| L02 | Q46.ACCESS_GIVEN | Bảo vệ thiết bị và tài khoản qua thiết bị tin cậy. Chỉ xem màn hình không đủ điều kiện |
| L03 | Đã chi tiền và có yêu cầu đóng tiếp, đổi người nhận hoặc phủ nhận độc lập cùng khoản | Bảo vệ giao dịch, liên hệ ngân hàng, giữ chứng từ. Không hứa thu hồi |
| L04 | Q03.READ hoặc SEND | Tạm dừng, không tiết lộ. Không kết luận đã chia sẻ |
| L05 | Q03.PAGE, Q19.UNSOLICITED hoặc ghép thiết bị không do mình khởi tạo | Tạm dừng đăng nhập hoặc phê duyệt, tự mở ứng dụng để kiểm tra |
| L06 | Có Q06.OTHER kèm thúc ép hoặc Q24.FILE, đồng thời chưa ghi nhận Q15.DONE | Tạm dừng cài đặt. Nếu đã cài chuyển sang kiểm quyền, không chỉ nhắc đừng cài |
| L07 | Q36.TRANSFER, Q26.LOCKED, Q40.PAY_FIRST hoặc Q42.ASKED | Tạm dừng khoản chuyển thêm. Không đồng nhất phí hiển thị với đòi nộp thêm |
| L08 | Q12.DENY, Q30.DENIED, Q31.DENIED hoặc Q33.ABSENT | Tạm dừng đúng yêu cầu bị phủ nhận, không kết luận toàn bộ tên miền giả |
| L09 | Q48.SEND cùng Q01.THREAT, RUSH hoặc Q18.CHANGED | Tạm dừng chuyển tới khi đối chiếu người nhận độc lập |
| L10 | Q46.VIEW, Q15.DOWNLOADED, Q15.DONE hoặc Q32.SENT, chưa đủ L01–03 | Đối chiếu quyền và kênh xử lý sự cố theo việc đã làm |
| L11 | Hai lời khai đang hiệu lực trái nhau | Giữ bước bảo vệ có căn cứ riêng, cách ly trường mâu thuẫn, đề nghị làm rõ nếu còn lượt |
| L12 | Có yêu cầu cá nhân, khoản phí bất ngờ, người lạ hoặc tự xưng chưa đối chiếu | Đối chiếu qua kênh độc lập. Chọn câu còn tác dụng |
| L13 | Thiếu độ phủ hoặc thiếu căn cứ cho chính câu hỏi | Chưa đủ. Nêu phần thiếu và cách bổ sung không cần mở thử |
| L14 | Các trường hợp còn lại | Hướng dẫn chung theo phạm vi. Không cấp nhãn “an toàn” |

**Cách áp dụng.** L01–L09 trả bước khẩn ngay và ngừng phát câu chủ động. Có thể tự bổ sung để nhận hướng dẫn sau sự cố khi còn quyền. Không tiêu ngân sách ngoài cho cảnh báo. Không chạy L04 trên câu trích dẫn nhắc phòng tránh. L03 cần trạng thái đã chi (Q13.DONE/PARTIAL, Q43.PART_PAID/FULL hoặc Q45.FEE_SENT) và điều kiện thứ hai cùng sự việc. Với L03, đổi nơi nhận gồm Q18.CHANGED hoặc Q44.CHANGED. Đóng tiếp gồm Q26.LOCKED, Q34.REPEAT hoặc Q36.TRANSFER gắn với phần đã trả. Không tính phí thu hồi như lần đóng tiếp của vụ mất tiền ban đầu. Với L09, điều kiện là SEND và ít nhất một trong THREAT, RUSH, CHANGED. L06 áp dụng trước cài đặt. Khi chưa biết đã cài chưa, diễn đạt có điều kiện. Nếu Q15.DONE, ưu tiên xử lý sau cài theo L10. Chỉ mệnh đề rõ, còn hiệu lực mới vào luật. Không ghép một nửa điều kiện từ hai vụ khác nhau.

**Điểm nghiên cứu.** Giữ [chính sách hiện hành](../../../../src/phisinglenai/verification/policy.py). Chỉ bảy trường CTX_R01–07 có phép chiếu được duyệt. Chỉ tính phần tăng cho YES của sự kiện độc lập mới, mỗi sự kiện một lần. R04 và R05 có trọng số 0. Chưa có dữ kiện chiếu thì P2 rỗng. Sửa và rút tính lại từ đầu, không cộng dồn. Không trả P2 ra giao diện, không cho thẻ, mô hình ngôn ngữ hay lựa chọn ngữ cảnh mới thay trọng số. Đối chứng P1 = 0,58, thêm R03 độc lập rồi R01 độc lập cho P2 thử nghiệm 0,76 rồi 0,88. Sửa R01 thành NO đưa P2 về 0,76, P1 vẫn 0,58.
