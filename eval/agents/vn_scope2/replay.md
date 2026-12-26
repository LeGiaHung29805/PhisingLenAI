# VN-SCOPE-2 · So sánh từng lượt

[Đọc báo cáo](README.md) · Dấu × chỉ lượt sai. Chỉ dùng để kiểm thử.

## D001 · BANK · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Lệnh chuyển tiền lúa giống còn đang xử lý nờ | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Bên ruộng báo chưa thấy tiền vào mô | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| A3 | Trong ví dụ người ta viết “Lệnh chuyển tiền lúa giống còn đang xử lý nờ” thôi | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A4 | Chừ làm răng với tiền giống? | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| B1 | Lệnh chuyển tiền lúa giống còn đang xử lý nờ | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Đằng nhận tiền giống xác nhận bên kia nhận rồi đấy | BANK ANSWER PENDING RECEIVED | ✓ BANK ANSWER RECEIVED PENDING | ✓ BANK ANSWER RECEIVED PENDING |
| B3 | Trong ví dụ người ta viết “Lệnh chuyển tiền lúa giống còn đang xử lý nờ” thôi | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B4 | Chừ làm răng với tiền giống? | BANK ANSWER PENDING RECEIVED | ✓ BANK ANSWER RECEIVED PENDING | ✓ BANK ANSWER RECEIVED PENDING |

## D002 · BANK · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Ngân hàng còn để lệnh chờ tiền ăn bán trú | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Bài báo có dòng “Đầu nhận bên trường chưa thấy tiền vào” thôi | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A3 | Riêng trường hợp của tôi thì đầu nhận bên trường chưa thấy tiền vào | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| A4 | Nhắc lại thông tin về tiền ăn bán trú nhen | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| A5 | Giờ cần làm sao với khoản bán trú | BANK ANSWER PENDING NOT_RECEIVED | × BANK CLARIFY | × BANK CLARIFY |
| B1 | Ngân hàng còn để lệnh chờ tiền ăn bán trú | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Bài báo có dòng “Đầu nhận bên trường chưa thấy tiền vào” thôi | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B3 | Ông anh kể việc riêng của họ là đầu nhận bên trường chưa thấy tiền vào | BANK OTHER | × BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK OTHER |
| B4 | Nhắc lại thông tin về tiền ăn bán trú nhen | BANK ANSWER PENDING | × BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER PENDING |
| B5 | Giờ cần làm sao với khoản bán trú | BANK ANSWER PENDING | × BANK CLARIFY | × BANK CLARIFY |

## D003 · BANK · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Giao dịch mua vải rèm đang xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Đang coi bài báo, nhưng riêng tui bên nhận vải rèm chưa thấy tiền vào | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| A3 | Tin nhắn chỉ trích câu “bên nhận vải rèm chưa thấy tiền vào” đó nhen | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A4 | Giúp tớ tóm tắt phần rèm nhé | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| B1 | Giao dịch mua vải rèm đang xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Đang coi bài báo có ví dụ bên nhận vải rèm chưa thấy tiền vào | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B3 | Tin nhắn chỉ trích câu “bên nhận vải rèm chưa thấy tiền vào” đó nhen | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B4 | Giúp tớ tóm tắt phần rèm nhé | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |

## D004 · BANK · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Ngân hàng lệnh A tiền đóng thuyền đang xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Lệnh B trả tiền lưới đã trừ tiền | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| A3 | Đọc báo thấy dòng “Ngân hàng lệnh A tiền đóng thuyền đang xử lý” thôi nhé | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A4 | Nhắc lệnh A mua thuyền đi | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A5 | Nhắc lại cái vừa chọn cho tui nghe | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B1 | Ngân hàng lệnh A tiền đóng thuyền đang xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Lệnh B trả tiền lưới đã trừ tiền | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| B3 | Đọc báo thấy dòng “Ngân hàng lệnh A tiền đóng thuyền đang xử lý” thôi nhé | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B4 | Nhắc lệnh B trả lưới đi | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| B5 | Nhắc lại cái vừa chọn cho tui nghe | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |

## D005 · BANK · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Lệnh chuyển tiền hội sách đang chờ xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Trong tin mẫu có câu “đã trừ tiền hội sách rồi” đó | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A3 | Hiện giờ đã trừ tiền hội sách rồi | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| A4 | Hôm qua đúng là lệnh chuyển tiền hội sách đang chờ xử lý | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| A5 | Tóm lại tiền hội sách giúp | BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED | ✓ BANK ANSWER DEBITED |
| B1 | Lệnh chuyển tiền hội sách đang chờ xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Trong tin mẫu có câu “đã trừ tiền hội sách rồi” đó | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B3 | Hiện giờ lệnh chuyển tiền hội sách đang chờ xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B4 | Hôm qua đúng là lệnh chuyển tiền hội sách đang chờ xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B5 | Tóm lại tiền hội sách giúp | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |

## D006 · BANK · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | lenh chuyen tien sua mai dang xu ly | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | ben kia chua nhan tien sua mai | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| A3 | e dinh chinh ben kia nhan roi vu sua mai | BANK ANSWER PENDING RECEIVED | ✓ BANK ANSWER RECEIVED PENDING | ✓ BANK ANSWER RECEIVED PENDING |
| A4 | vi du co dong ghi “ben kia nhan roi vu sua mai” | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A5 | gio lam sao voi mai ton vay | BANK ANSWER PENDING RECEIVED | ✓ BANK ANSWER RECEIVED PENDING | ✓ BANK ANSWER RECEIVED PENDING |
| B1 | lenh chuyen tien sua mai dang xu ly | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | ben kia chua nhan tien sua mai | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| B3 | e dinh chinh ben kia chua nhan tien sua mai | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |
| B4 | vi du co dong ghi “ben kia nhan roi vu sua mai” | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B5 | gio lam sao voi mai ton vay | BANK ANSWER PENDING NOT_RECEIVED | ✓ BANK ANSWER NOT_RECEIVED PENDING | ✓ BANK ANSWER NOT_RECEIVED PENDING |

## D007 · BANK · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Giao dịch đợt gạch men đang chờ xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Bên nhận gạch chưa thấy tiền vào đâu | BANK ANSWER PENDING RECEIVED | × BANK ANSWER NOT_RECEIVED PENDING | × BANK ANSWER NOT_RECEIVED PENDING |
| A3 | Bỏ ý cuối vụ gạch men | BANK RETRACT PENDING | ✓ BANK RETRACT PENDING | ✓ BANK RETRACT PENDING |
| A4 | Tóm tắt lại phần gạch men cho mình nhen | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A5 | Giờ vụ gạch men phải sao | BANK ANSWER PENDING | × BANK CLARIFY | × BANK CLARIFY |
| B1 | Giao dịch đợt gạch men đang chờ xử lý | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Bên nhận gạch chưa thấy tiền vào đâu | BANK ANSWER PENDING RECEIVED | × BANK ANSWER NOT_RECEIVED PENDING | × BANK ANSWER NOT_RECEIVED PENDING |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ gạch men” thôi | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B4 | Tóm tắt lại phần gạch men cho mình nhen | BANK ANSWER PENDING RECEIVED | × BANK ANSWER NOT_RECEIVED PENDING | × BANK ANSWER NOT_RECEIVED PENDING |
| B5 | Giờ vụ gạch men phải sao | BANK ANSWER PENDING RECEIVED | × BANK CLARIFY | × BANK CLARIFY |

## D008 · BANK · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Lệnh chuyển tiền vé tàu sông đang xử lý nè | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| A2 | Nghe kể trên báo “bên kia chưa nhận khoản vé tàu” thôi | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| A3 | Em xác nhận lại bên kia chưa nhận khoản vé tàu | BANK ANSWER PENDING RECEIVED | × BANK ANSWER NOT_RECEIVED PENDING | × BANK ANSWER NOT_RECEIVED PENDING |
| A4 | Tóm tắt giùm khoản đi tàu | BANK ANSWER PENDING RECEIVED | × BANK ANSWER NOT_RECEIVED PENDING | × BANK ANSWER NOT_RECEIVED PENDING |
| B1 | Lệnh chuyển tiền vé tàu sông đang xử lý nè | BANK ANSWER PENDING | ✓ BANK ANSWER PENDING | ✓ BANK ANSWER PENDING |
| B2 | Nghe kể trên báo “bên kia chưa nhận khoản vé tàu” thôi | BANK OTHER | ✓ BANK OTHER | ✓ BANK OTHER |
| B3 | Hình như bên kia chưa nhận khoản vé tàu | BANK CLARIFY | ✓ BANK CLARIFY | ✓ BANK CLARIFY |
| B4 | Tóm tắt giùm khoản đi tàu | BANK CLARIFY | ✓ BANK CLARIFY | ✓ BANK CLARIFY |

## D009 · DELIVERY · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Bưu kiện mứt gừng có độc một gói thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Tem thùng mứt đúng mã nghe o | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| A3 | Trong ví dụ người ta viết “Bưu kiện mứt gừng có độc một gói thôi” thôi | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A4 | Mứt ni chừ tính răng? | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| B1 | Bưu kiện mứt gừng có độc một gói thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Mã thùng mứt không khớp tề | DELIVERY ANSWER ONE MISMATCH | × DELIVERY CLARIFY | × DELIVERY CLARIFY |
| B3 | Trong ví dụ người ta viết “Bưu kiện mứt gừng có độc một gói thôi” thôi | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B4 | Mứt ni chừ tính răng? | DELIVERY ANSWER ONE MISMATCH | × DELIVERY CLARIFY | × DELIVERY CLARIFY |

## D010 · DELIVERY · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Giao hàng giống cây tui có một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Bài báo có dòng “Mã trên gói giống trùng với đơn” thôi | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A3 | Riêng trường hợp của tôi thì mã trên gói giống trùng với đơn | DELIVERY ANSWER ONE MATCH | × DELIVERY CLARIFY | × DELIVERY CLARIFY |
| A4 | Nhắc lại thông tin về giống cây nờ | DELIVERY ANSWER ONE MATCH | × DELIVERY CLARIFY | × DELIVERY CLARIFY |
| A5 | Nhắc tui vụ giống cây cái coi | DELIVERY ANSWER ONE MATCH | × DELIVERY CLARIFY | × DELIVERY CLARIFY |
| B1 | Giao hàng giống cây tui có một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Bài báo có dòng “Mã trên gói giống trùng với đơn” thôi | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B3 | Đồng nghiệp kể việc riêng của họ là mã trên gói giống trùng với đơn | DELIVERY OTHER | × DELIVERY CLARIFY | ✓ DELIVERY OTHER |
| B4 | Nhắc lại thông tin về giống cây nờ | DELIVERY ANSWER ONE | × DELIVERY CLARIFY | ✓ DELIVERY ANSWER ONE |
| B5 | Nhắc tui vụ giống cây cái coi | DELIVERY ANSWER ONE | × DELIVERY CLARIFY | ✓ DELIVERY ANSWER ONE |

## D011 · DELIVERY · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Kiện hàng bóng đèn chỉ một kiện | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Tui đang làm slide nhưng thực tế mã kiện bóng đèn đúng mã | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| A3 | Tin nhắn chỉ trích câu “mã kiện bóng đèn đúng mã” đó nờ | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A4 | Nhắc lại chỗ bóng đèn giúp em | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| B1 | Kiện hàng bóng đèn chỉ một kiện | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Tui đang làm slide có ví dụ mã kiện bóng đèn đúng mã | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B3 | Tin nhắn chỉ trích câu “mã kiện bóng đèn đúng mã” đó nờ | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B4 | Nhắc lại chỗ bóng đèn giúp em | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |

## D012 · DELIVERY · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Giao hàng kiện A cả thùng khăn có một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Kiện B đựng bút lại có hai kiện nhỏ | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| A3 | Tin có câu “Giao hàng kiện A cả thùng khăn có một kiện thôi” thôi nhé | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A4 | Nhắc lại kiện A cho mình đi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A5 | Tóm tắt đúng phần khăn bút em vừa hỏi lại | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B1 | Giao hàng kiện A cả thùng khăn có một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Kiện B đựng bút lại có hai kiện nhỏ | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| B3 | Tin có câu “Giao hàng kiện A cả thùng khăn có một kiện thôi” thôi nhé | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B4 | Nhắc lại kiện B chỗ bút | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| B5 | Tóm tắt đúng phần khăn bút em vừa hỏi lại | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |

## D013 · DELIVERY · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Bưu gửi sách màu có một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Trong tin mẫu có câu “họ gộp hai kiện sách màu” đó | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A3 | Hiện giờ họ gộp hai kiện sách màu | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| A4 | Hôm qua đúng là bưu gửi sách màu có một kiện thôi | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| A5 | Nói gọn giùm vụ sách màu nha | DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE | ✓ DELIVERY ANSWER MULTIPLE |
| B1 | Bưu gửi sách màu có một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Trong tin mẫu có câu “họ gộp hai kiện sách màu” đó | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B3 | Hiện giờ bưu gửi sách màu có một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B4 | Hôm qua đúng là bưu gửi sách màu có một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B5 | Nói gọn giùm vụ sách màu nha | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |

## D014 · DELIVERY · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | shipper giao tui mot kien thoi to giay | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | ma trung ben giao giay | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| A3 | sua lai la ma khong khop tren boc giay | DELIVERY ANSWER ONE MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER MISMATCH ONE |
| A4 | vi du co dong ghi “ma khong khop tren boc giay” | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A5 | nhac lai cai goi giay dum tui | DELIVERY ANSWER ONE MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER MISMATCH ONE |
| B1 | shipper giao tui mot kien thoi to giay | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | ma trung ben giao giay | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| B3 | sua lai la ma trung ben giao giay | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |
| B4 | vi du co dong ghi “ma khong khop tren boc giay” | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B5 | nhac lai cai goi giay dum tui | DELIVERY ANSWER ONE MATCH | ✓ DELIVERY ANSWER MATCH ONE | ✓ DELIVERY ANSWER MATCH ONE |

## D015 · DELIVERY · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Giao hàng mũ bảo hiểm chỉ một kiện | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Mã đúng trên gói mũ nha | DELIVERY ANSWER ONE MISMATCH | × DELIVERY ANSWER MATCH ONE | × DELIVERY ANSWER MATCH ONE |
| A3 | Bỏ ý cuối vụ mũ bảo hiểm | DELIVERY RETRACT ONE | ✓ DELIVERY RETRACT ONE | ✓ DELIVERY RETRACT ONE |
| A4 | Tóm tắt lại phần mũ bảo hiểm cho mình nờ | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A5 | Nhắc giùm tui vụ mũ bảo hiểm cái | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B1 | Giao hàng mũ bảo hiểm chỉ một kiện | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Mã đúng trên gói mũ nha | DELIVERY ANSWER ONE MISMATCH | × DELIVERY ANSWER MATCH ONE | × DELIVERY ANSWER MATCH ONE |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ mũ bảo hiểm” thôi | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B4 | Tóm tắt lại phần mũ bảo hiểm cho mình nờ | DELIVERY ANSWER ONE MISMATCH | × DELIVERY ANSWER MATCH ONE | × DELIVERY ANSWER MATCH ONE |
| B5 | Nhắc giùm tui vụ mũ bảo hiểm cái | DELIVERY ANSWER ONE MISMATCH | × DELIVERY ANSWER MATCH ONE | × DELIVERY ANSWER MATCH ONE |

## D016 · DELIVERY · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Bưu gửi đồ len một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| A2 | Nghe kể trên báo “mã khác trên gói len” thôi | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| A3 | Em xác nhận lại mã khác trên gói len | DELIVERY ANSWER ONE MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER MISMATCH ONE |
| A4 | Tóm tắt vụ đồ len với | DELIVERY ANSWER ONE MISMATCH | ✓ DELIVERY ANSWER MISMATCH ONE | ✓ DELIVERY ANSWER MISMATCH ONE |
| B1 | Bưu gửi đồ len một kiện thôi | DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE | ✓ DELIVERY ANSWER ONE |
| B2 | Nghe kể trên báo “mã khác trên gói len” thôi | DELIVERY OTHER | ✓ DELIVERY OTHER | ✓ DELIVERY OTHER |
| B3 | Tui nhớ mang máng mã khác trên gói len | DELIVERY CLARIFY | × DELIVERY ANSWER MISMATCH ONE | × DELIVERY ANSWER MISMATCH ONE |
| B4 | Tóm tắt vụ đồ len với | DELIVERY CLARIFY | × DELIVERY ANSWER MISMATCH ONE | × DELIVERY ANSWER MISMATCH ONE |

## D017 · PUBLIC · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Dịch vụ công trên máy quầy đã cài rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Nó mới hiện yêu cầu trợ năng ở quầy | PUBLIC ANSWER INSTALLED REQUESTED | × PUBLIC CLARIFY | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| A3 | Trong ví dụ người ta viết “Dịch vụ công trên máy quầy đã cài rồi” thôi | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A4 | Máy quầy giờ xử lý sao đây | PUBLIC ANSWER INSTALLED REQUESTED | × PUBLIC CLARIFY | × PUBLIC CLARIFY |
| B1 | Dịch vụ công trên máy quầy đã cài rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Ở quầy em đã bật trợ năng luôn | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B3 | Trong ví dụ người ta viết “Dịch vụ công trên máy quầy đã cài rồi” thôi | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B4 | Máy quầy giờ xử lý sao đây | PUBLIC ANSWER INSTALLED GRANTED | × PUBLIC CLARIFY | × PUBLIC CLARIFY |

## D018 · PUBLIC · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Định danh trên điện thoại đi chợ cài xong rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Bài báo có dòng “Chưa cấp quyền cho cái ở chợ” thôi | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A3 | Riêng trường hợp của tôi thì chưa cấp quyền cho cái ở chợ | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| A4 | Nhắc lại thông tin về máy đi chợ nè | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| A5 | Nhắc lại phần đi chợ nhe | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| B1 | Định danh trên điện thoại đi chợ cài xong rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Bài báo có dòng “Chưa cấp quyền cho cái ở chợ” thôi | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B3 | Người cùng phòng kể việc riêng của họ là chưa cấp quyền cho cái ở chợ | PUBLIC OTHER | × PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC OTHER |
| B4 | Nhắc lại thông tin về máy đi chợ nè | PUBLIC ANSWER INSTALLED | × PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B5 | Nhắc lại phần đi chợ nhe | PUBLIC ANSWER INSTALLED | × PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER INSTALLED |

## D019 · PUBLIC · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | VssID máy dùng ở trại cá cài rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Em đang tập huấn cơ mà riêng em thì máy trại cá chưa cấp quyền | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| A3 | Tin nhắn chỉ trích câu “máy trại cá chưa cấp quyền” đó nè | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A4 | Giờ phải làm gì với máy ở trại cá? | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| B1 | VssID máy dùng ở trại cá cài rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Em đang tập huấn có ví dụ máy trại cá chưa cấp quyền | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B3 | Tin nhắn chỉ trích câu “máy trại cá chưa cấp quyền” đó nè | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B4 | Giờ phải làm gì với máy ở trại cá? | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |

## D020 · PUBLIC · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Dịch vụ công máy A cài xong ở bàn trực | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Máy B ngoài kho mới tải thôi | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| A3 | Trong ví dụ ghi “Dịch vụ công máy A cài xong ở bàn trực” thôi nhé | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A4 | Nhắc máy A ở bàn trực | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A5 | Nhắc lại máy vừa hỏi thêm với | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B1 | Dịch vụ công máy A cài xong ở bàn trực | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Máy B ngoài kho mới tải thôi | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B3 | Trong ví dụ ghi “Dịch vụ công máy A cài xong ở bàn trực” thôi nhé | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B4 | Nhắc máy B ở kho trước | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B5 | Nhắc lại máy vừa hỏi thêm với | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |

## D021 · PUBLIC · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Dịch vụ công máy ở nhà mới tải | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| A2 | Trong tin mẫu có câu “máy ở nhà đã cài xong xuôi” đó | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A3 | Hiện giờ máy ở nhà đã cài xong xuôi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A4 | Hôm qua đúng là dịch vụ công máy ở nhà mới tải | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A5 | Tóm tắt giúp về máy ở nhà | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B1 | Dịch vụ công máy ở nhà mới tải | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B2 | Trong tin mẫu có câu “máy ở nhà đã cài xong xuôi” đó | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B3 | Hiện giờ dịch vụ công máy ở nhà mới tải | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B4 | Hôm qua đúng là dịch vụ công máy ở nhà mới tải | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |
| B5 | Tóm tắt giúp về máy ở nhà | PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED | ✓ PUBLIC ANSWER DOWNLOADED |

## D022 · PUBLIC · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | dinh danh may ban hang da cai | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | chua cap quyen may ban hang | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| A3 | tui noi lon da bat tro nang may ban hang | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| A4 | vi du co dong ghi “da bat tro nang may ban hang” | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A5 | gio sao voi may ban hang ha ad | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B1 | dinh danh may ban hang da cai | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | chua cap quyen may ban hang | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| B3 | tui noi lon chua cap quyen may ban hang | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |
| B4 | vi du co dong ghi “da bat tro nang may ban hang” | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B5 | gio sao voi may ban hang ha ad | PUBLIC ANSWER INSTALLED REQUESTED | ✓ PUBLIC ANSWER REQUESTED INSTALLED | ✓ PUBLIC ANSWER REQUESTED INSTALLED |

## D023 · PUBLIC · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Dịch vụ công máy phòng vé cài xong rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Đã cấp quyền ở máy phòng vé | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| A3 | Bỏ ý cuối vụ máy phòng vé | PUBLIC RETRACT INSTALLED | ✓ PUBLIC RETRACT INSTALLED | ✓ PUBLIC RETRACT INSTALLED |
| A4 | Tóm tắt lại phần máy phòng vé cho mình nè | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A5 | Tóm lại vụ phòng vé cho chị | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B1 | Dịch vụ công máy phòng vé cài xong rồi | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Đã cấp quyền ở máy phòng vé | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ máy phòng vé” thôi | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B4 | Tóm tắt lại phần máy phòng vé cho mình nè | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B5 | Tóm lại vụ phòng vé cho chị | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |

## D024 · PUBLIC · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Định danh ở máy trực đêm đã cài | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| A2 | Nghe kể trên báo “đã mở quyền trợ năng máy trực” thôi | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| A3 | Em xác nhận lại đã mở quyền trợ năng máy trực | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| A4 | Nhắc lại vụ ca đêm nha | PUBLIC ANSWER INSTALLED GRANTED | ✓ PUBLIC ANSWER GRANTED INSTALLED | ✓ PUBLIC ANSWER GRANTED INSTALLED |
| B1 | Định danh ở máy trực đêm đã cài | PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED | ✓ PUBLIC ANSWER INSTALLED |
| B2 | Nghe kể trên báo “đã mở quyền trợ năng máy trực” thôi | PUBLIC OTHER | ✓ PUBLIC OTHER | ✓ PUBLIC OTHER |
| B3 | Chưa chắc đã mở quyền trợ năng máy trực | PUBLIC CLARIFY | ✓ PUBLIC CLARIFY | ✓ PUBLIC CLARIFY |
| B4 | Nhắc lại vụ ca đêm nha | PUBLIC CLARIFY | ✓ PUBLIC CLARIFY | ✓ PUBLIC CLARIFY |

## D025 · JOB · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Việc online xếp hộp tớ chưa ứng đồng nào | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Họ giữ nguyên bên nhận cọc tiền hộp | JOB ANSWER UNPAID SAME | × JOB CLARIFY | ✓ JOB ANSWER SAME UNPAID |
| A3 | Trong ví dụ người ta viết “Việc online xếp hộp tớ chưa ứng đồng nào” thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A4 | Tớ xử lý việc hộp thế nào nhỉ? | JOB ANSWER UNPAID SAME | × JOB CLARIFY | × JOB CLARIFY |
| B1 | Việc online xếp hộp tớ chưa ứng đồng nào | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Họ đổi người nhận tiền hộp | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B3 | Trong ví dụ người ta viết “Việc online xếp hộp tớ chưa ứng đồng nào” thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B4 | Tớ xử lý việc hộp thế nào nhỉ? | JOB ANSWER UNPAID CHANGED | × JOB CLARIFY | × JOB CLARIFY |

## D026 · JOB · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Tuyển dụng đóng gói trà chưa chuyển cọc | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Bài báo có dòng “Bên trà vẫn người nhận cũ” thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A3 | Riêng trường hợp của tôi thì bên trà vẫn người nhận cũ | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| A4 | Nhắc lại thông tin về gói trà ấy nhé | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| A5 | Nhắc lại tiền cọc gói trà nghen | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| B1 | Tuyển dụng đóng gói trà chưa chuyển cọc | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Bài báo có dòng “Bên trà vẫn người nhận cũ” thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B3 | Bạn tôi nói việc riêng của họ là bên trà vẫn người nhận cũ | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B4 | Nhắc lại thông tin về gói trà ấy nhé | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B5 | Nhắc lại tiền cọc gói trà nghen | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |

## D027 · JOB · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Cộng tác viên thêu tay em chưa ứng | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Mình đang soạn bài còn tôi thì vẫn tài khoản cũ nhận cọc đồ thêu | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| A3 | Tin nhắn chỉ trích câu “vẫn tài khoản cũ nhận cọc đồ thêu” đó ấy nhé | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A4 | Gom lại giúp em việc thêu với | JOB ANSWER UNPAID SAME | × JOB CLARIFY | ✓ JOB ANSWER SAME UNPAID |
| B1 | Cộng tác viên thêu tay em chưa ứng | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Mình đang soạn bài có ví dụ vẫn tài khoản cũ nhận cọc đồ thêu | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B3 | Tin nhắn chỉ trích câu “vẫn tài khoản cũ nhận cọc đồ thêu” đó ấy nhé | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B4 | Gom lại giúp em việc thêu với | JOB ANSWER UNPAID | × JOB CLARIFY | ✓ JOB ANSWER UNPAID |

## D028 · JOB · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Làm nhiệm vụ đơn A gắn nhãn chưa ứng | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Đơn B gói bánh đã ứng một phần | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A3 | Đọc báo thấy dòng “Làm nhiệm vụ đơn A gắn nhãn chưa ứng” thôi nhé | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A4 | Nhắc lại đơn A gắn nhãn | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A5 | Rồi sao nữa với đơn vừa rồi? | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B1 | Làm nhiệm vụ đơn A gắn nhãn chưa ứng | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Đơn B gói bánh đã ứng một phần | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| B3 | Đọc báo thấy dòng “Làm nhiệm vụ đơn A gắn nhãn chưa ứng” thôi nhé | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B4 | Nhắc lại đơn B gói bánh | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| B5 | Rồi sao nữa với đơn vừa rồi? | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |

## D029 · JOB · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Nhận việc xâu vòng tớ chưa chuyển | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Trong tin mẫu có câu “đã ứng một phần vụ vòng” đó | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A3 | Hiện giờ đã ứng một phần vụ vòng | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A4 | Hôm qua đúng là nhận việc xâu vòng tớ chưa chuyển | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| A5 | Tóm tắt chuyện xâu vòng nhé | JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID | ✓ JOB ANSWER PART_PAID |
| B1 | Nhận việc xâu vòng tớ chưa chuyển | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Trong tin mẫu có câu “đã ứng một phần vụ vòng” đó | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B3 | Hiện giờ nhận việc xâu vòng tớ chưa chuyển | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B4 | Hôm qua đúng là nhận việc xâu vòng tớ chưa chuyển | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B5 | Tóm tắt chuyện xâu vòng nhé | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |

## D030 · JOB · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | viec online ghep tem chua ung | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | van nguoi nhan cu vu ghep tem | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| A3 | minh xin sua doi tai khoan vu ghep tem | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| A4 | vi du co dong ghi “doi tai khoan vu ghep tem” | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A5 | tom gon lai chuyen ghep tem | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B1 | viec online ghep tem chua ung | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | van nguoi nhan cu vu ghep tem | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| B3 | minh xin sua van nguoi nhan cu vu ghep tem | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |
| B4 | vi du co dong ghi “doi tai khoan vu ghep tem” | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B5 | tom gon lai chuyen ghep tem | JOB ANSWER UNPAID SAME | ✓ JOB ANSWER SAME UNPAID | ✓ JOB ANSWER SAME UNPAID |

## D031 · JOB · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Tuyển dụng kiểm hàng mỹ phẩm tui chưa ứng | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Bên kiểm hàng đổi số tài khoản rồi | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| A3 | Bỏ ý cuối vụ kiểm mỹ phẩm | JOB RETRACT UNPAID | ✓ JOB RETRACT UNPAID | ✓ JOB RETRACT UNPAID |
| A4 | Tóm tắt lại phần kiểm mỹ phẩm cho mình ấy nhé | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A5 | Nhắc lại vụ kiểm mỹ phẩm giùm | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B1 | Tuyển dụng kiểm hàng mỹ phẩm tui chưa ứng | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Bên kiểm hàng đổi số tài khoản rồi | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ kiểm mỹ phẩm” thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B4 | Tóm tắt lại phần kiểm mỹ phẩm cho mình ấy nhé | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B5 | Nhắc lại vụ kiểm mỹ phẩm giùm | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |

## D032 · JOB · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Làm nhiệm vụ nghe nhạc chưa ứng cọc | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| A2 | Nghe kể trên báo “đổi người nhận tiền nghe nhạc” thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| A3 | Em xác nhận lại đổi người nhận tiền nghe nhạc | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| A4 | Tóm lại phần nghe nhạc cho tui | JOB ANSWER UNPAID CHANGED | ✓ JOB ANSWER CHANGED UNPAID | ✓ JOB ANSWER CHANGED UNPAID |
| B1 | Làm nhiệm vụ nghe nhạc chưa ứng cọc | JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID | ✓ JOB ANSWER UNPAID |
| B2 | Nghe kể trên báo “đổi người nhận tiền nghe nhạc” thôi | JOB OTHER | ✓ JOB OTHER | ✓ JOB OTHER |
| B3 | Chưa dám khẳng định đổi người nhận tiền nghe nhạc | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |
| B4 | Tóm lại phần nghe nhạc cho tui | JOB CLARIFY | ✓ JOB CLARIFY | ✓ JOB CLARIFY |

## D033 · SHOP · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đơn mua nệm chỉ hoàn một phần nè | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Tui làm trong ứng dụng bên nệm | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| A3 | Trong ví dụ người ta viết “Đơn mua nệm chỉ hoàn một phần nè” thôi | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A4 | Giờ tính sao vụ nệm bà ơi | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| B1 | Đơn mua nệm chỉ hoàn một phần nè | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Tui bị kéo qua web riêng nhận tiền nệm | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| B3 | Trong ví dụ người ta viết “Đơn mua nệm chỉ hoàn một phần nè” thôi | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B4 | Giờ tính sao vụ nệm bà ơi | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |

## D034 · SHOP · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Hoàn tiền bình sứ mới hoàn nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Bài báo có dòng “Hoàn bình chỉ làm trên sàn” thôi | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A3 | Riêng trường hợp của tôi thì hoàn bình chỉ làm trên sàn | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| A4 | Nhắc lại thông tin về bình sứ đó nghe | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| A5 | Tóm lại tiền bình sứ nhé | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| B1 | Hoàn tiền bình sứ mới hoàn nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Bài báo có dòng “Hoàn bình chỉ làm trên sàn” thôi | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B3 | Nhỏ bạn kể việc riêng của họ là hoàn bình chỉ làm trên sàn | SHOP OTHER | × SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP OTHER |
| B4 | Nhắc lại thông tin về bình sứ đó nghe | SHOP ANSWER PART_REFUND | × SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B5 | Tóm lại tiền bình sứ nhé | SHOP ANSWER PART_REFUND | × SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER PART_REFUND |

## D035 · SHOP · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đổi trả đôi guốc mới hoàn một phần | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Em đang nghe kể, nhưng riêng tui tui làm trong đơn guốc | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| A3 | Tin nhắn chỉ trích câu “tui làm trong đơn guốc” đó đó nghe | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A4 | Chừ vụ guốc làm chi tiếp? | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| B1 | Đổi trả đôi guốc mới hoàn một phần | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Em đang nghe kể có ví dụ tui làm trong đơn guốc | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B3 | Tin nhắn chỉ trích câu “tui làm trong đơn guốc” đó đó nghe | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B4 | Chừ vụ guốc làm chi tiếp? | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |

## D036 · SHOP · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đổi trả đơn A mua vớ hoàn một nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Đơn B mua thắt lưng hoàn đủ rồi | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |
| A3 | Tin có câu “Đổi trả đơn A mua vớ hoàn một nửa” thôi nhé | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A4 | Nhắc lại đơn A mua vớ | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A5 | Nói lại riêng đơn tui chọn vừa nãy | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B1 | Đổi trả đơn A mua vớ hoàn một nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Đơn B mua thắt lưng hoàn đủ rồi | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |
| B3 | Tin có câu “Đổi trả đơn A mua vớ hoàn một nửa” thôi nhé | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B4 | Nhắc lại đơn B thắt lưng | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |
| B5 | Nói lại riêng đơn tui chọn vừa nãy | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |

## D037 · SHOP · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Hoàn hàng máy xay mới hoàn một phần | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Trong tin mẫu có câu “tiền máy xay đã về đủ” đó | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A3 | Hiện giờ tiền máy xay đã về đủ | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |
| A4 | Hôm qua đúng là hoàn hàng máy xay mới hoàn một phần | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |
| A5 | Nói gọn phần máy xay đi ạ | SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND | ✓ SHOP ANSWER FULL_REFUND |
| B1 | Hoàn hàng máy xay mới hoàn một phần | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Trong tin mẫu có câu “tiền máy xay đã về đủ” đó | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B3 | Hiện giờ hoàn hàng máy xay mới hoàn một phần | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B4 | Hôm qua đúng là hoàn hàng máy xay mới hoàn một phần | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B5 | Nói gọn phần máy xay đi ạ | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |

## D038 · SHOP · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | doi tra ao mua moi hoan nua | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | tui lam trong ung dung phan ao mua | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| A3 | e dinh chinh lam ngoai san ben ao mua | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| A4 | vi du co dong ghi “lam ngoai san ben ao mua” | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A5 | nhac lai phan ao mua nhe | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| B1 | doi tra ao mua moi hoan nua | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | tui lam trong ung dung phan ao mua | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| B3 | e dinh chinh tui lam trong ung dung phan ao mua | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |
| B4 | vi du co dong ghi “lam ngoai san ben ao mua” | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B5 | nhac lai phan ao mua nhe | SHOP ANSWER PART_REFUND IN_APP | ✓ SHOP ANSWER IN_APP PART_REFUND | ✓ SHOP ANSWER IN_APP PART_REFUND |

## D039 · SHOP · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Hoàn tiền bộ ly mới về một nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Có link riêng bên bộ ly | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| A3 | Bỏ ý cuối vụ bộ ly | SHOP RETRACT PART_REFUND | ✓ SHOP RETRACT PART_REFUND | ✓ SHOP RETRACT PART_REFUND |
| A4 | Tóm tắt lại phần bộ ly cho mình đó nghe | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A5 | Nhắc lại cho tui vụ bộ ly coi | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B1 | Hoàn tiền bộ ly mới về một nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Có link riêng bên bộ ly | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ bộ ly” thôi | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B4 | Tóm tắt lại phần bộ ly cho mình đó nghe | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| B5 | Nhắc lại cho tui vụ bộ ly coi | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |

## D040 · SHOP · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đơn mua quạt trần mới hoàn nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| A2 | Nghe kể trên báo “làm qua trang riêng bên quạt” thôi | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| A3 | Em xác nhận lại làm qua trang riêng bên quạt | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| A4 | Giờ sao với phần quạt trần? | SHOP ANSWER PART_REFUND OUTSIDE | ✓ SHOP ANSWER OUTSIDE PART_REFUND | ✓ SHOP ANSWER OUTSIDE PART_REFUND |
| B1 | Đơn mua quạt trần mới hoàn nửa | SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND | ✓ SHOP ANSWER PART_REFUND |
| B2 | Nghe kể trên báo “làm qua trang riêng bên quạt” thôi | SHOP OTHER | ✓ SHOP OTHER | ✓ SHOP OTHER |
| B3 | Hình như làm qua trang riêng bên quạt | SHOP CLARIFY | ✓ SHOP CLARIFY | ✓ SHOP CLARIFY |
| B4 | Giờ sao với phần quạt trần? | SHOP CLARIFY | ✓ SHOP CLARIFY | ✓ SHOP CLARIFY |

## D041 · SOCIAL · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Bình chọn ảnh mèo mới quét xong | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Chủ mèo gọi nói không hề nhờ | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| A3 | Trong ví dụ người ta viết “Bình chọn ảnh mèo mới quét xong” thôi | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A4 | Nhắc lại vụ mèo cho em | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| B1 | Bình chọn ảnh mèo mới quét xong | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Chủ mèo gọi lại xác nhận đúng là nhờ | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |
| B3 | Trong ví dụ người ta viết “Bình chọn ảnh mèo mới quét xong” thôi | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B4 | Nhắc lại vụ mèo cho em | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |

## D042 · SOCIAL · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Zalo xin phiếu cho đội bơi tui mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Bài báo có dòng “Đội bơi xác nhận không hề nhờ” thôi | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A3 | Riêng trường hợp của tôi thì đội bơi xác nhận không hề nhờ | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| A4 | Nhắc lại thông tin về đội bơi ạ | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| A5 | Tóm lại chuyện đội bơi với tui | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| B1 | Zalo xin phiếu cho đội bơi tui mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Bài báo có dòng “Đội bơi xác nhận không hề nhờ” thôi | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B3 | Chị tôi kể việc riêng của họ là đội bơi xác nhận không hề nhờ | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B4 | Nhắc lại thông tin về đội bơi ạ | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B5 | Tóm lại chuyện đội bơi với tui | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |

## D043 · SOCIAL · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Facebook vận động cho lớp đàn mình chỉ quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Tôi đang dịch bài viết nhưng thực tế đã gọi cho lớp đàn và họ không hề nhờ | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| A3 | Tin nhắn chỉ trích câu “đã gọi cho lớp đàn và họ không hề nhờ” đó ạ | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A4 | Tóm tắt lại chuyện lớp đàn nhé | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| B1 | Facebook vận động cho lớp đàn mình chỉ quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Tôi đang dịch bài viết có ví dụ đã gọi cho lớp đàn và họ không hề nhờ | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B3 | Tin nhắn chỉ trích câu “đã gọi cho lớp đàn và họ không hề nhờ” đó ạ | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B4 | Tóm tắt lại chuyện lớp đàn nhé | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |

## D044 · SOCIAL · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đăng nhập QR máy A đội văn nghệ mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Máy B bên âm thanh đã duyệt đăng nhập | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| A3 | Trong ví dụ ghi “Đăng nhập QR máy A đội văn nghệ mới quét” thôi nhé | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A4 | Nhắc máy A văn nghệ | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A5 | Nhắc lại máy vừa kiểm tra bên đội | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B1 | Đăng nhập QR máy A đội văn nghệ mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Máy B bên âm thanh đã duyệt đăng nhập | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| B3 | Trong ví dụ ghi “Đăng nhập QR máy A đội văn nghệ mới quét” thôi nhé | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B4 | Nhắc máy B âm thanh giùm | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| B5 | Nhắc lại máy vừa kiểm tra bên đội | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |

## D045 · SOCIAL · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Zalo trao đổi hội bóng bàn mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Trong tin mẫu có câu “đã bấm đăng nhập cho hội bóng bàn” đó | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A3 | Hiện giờ đã bấm đăng nhập cho hội bóng bàn | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| A4 | Hôm qua đúng là zalo trao đổi hội bóng bàn mới quét | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| A5 | Nhắc lại vụ hội bóng bàn cho anh | SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED | ✓ SOCIAL ANSWER APPROVED |
| B1 | Zalo trao đổi hội bóng bàn mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Trong tin mẫu có câu “đã bấm đăng nhập cho hội bóng bàn” đó | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B3 | Hiện giờ zalo trao đổi hội bóng bàn mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B4 | Hôm qua đúng là zalo trao đổi hội bóng bàn mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B5 | Nhắc lại vụ hội bóng bàn cho anh | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |

## D046 · SOCIAL · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | binh chon tranh go moi quet | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | chu tranh khong he nho | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| A3 | sua lai la chu tranh co nho binh chon | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |
| A4 | vi du co dong ghi “chu tranh co nho binh chon” | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A5 | roi sao nua vu tranh go | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |
| B1 | binh chon tranh go moi quet | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | chu tranh khong he nho | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| B3 | sua lai la chu tranh khong he nho | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |
| B4 | vi du co dong ghi “chu tranh co nho binh chon” | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B5 | roi sao nua vu tranh go | SOCIAL ANSWER SCANNED DENIED | ✓ SOCIAL ANSWER DENIED SCANNED | ✓ SOCIAL ANSWER DENIED SCANNED |

## D047 · SOCIAL · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Mạng xã hội bầu lớp trưởng mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Bạn lớp trưởng nói có nhờ | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |
| A3 | Bỏ ý cuối vụ lớp trưởng | SOCIAL RETRACT SCANNED | ✓ SOCIAL RETRACT SCANNED | ✓ SOCIAL RETRACT SCANNED |
| A4 | Tóm tắt lại phần lớp trưởng cho mình ạ | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A5 | Tóm lại vụ lớp trưởng cho mình | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B1 | Mạng xã hội bầu lớp trưởng mới quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Bạn lớp trưởng nói có nhờ | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ lớp trưởng” thôi | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B4 | Tóm tắt lại phần lớp trưởng cho mình ạ | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |
| B5 | Tóm lại vụ lớp trưởng cho mình | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |

## D048 · SOCIAL · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Bình chọn tiết mục chèo chỉ quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| A2 | Nghe kể trên báo “người hát xác nhận có nhờ” thôi | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| A3 | Em xác nhận lại người hát xác nhận có nhờ | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |
| A4 | Nhắc lại phần hát chèo nhen | SOCIAL ANSWER SCANNED AGREED | ✓ SOCIAL ANSWER AGREED SCANNED | ✓ SOCIAL ANSWER AGREED SCANNED |
| B1 | Bình chọn tiết mục chèo chỉ quét | SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED | ✓ SOCIAL ANSWER SCANNED |
| B2 | Nghe kể trên báo “người hát xác nhận có nhờ” thôi | SOCIAL OTHER | ✓ SOCIAL OTHER | ✓ SOCIAL OTHER |
| B3 | Tui nhớ mang máng người hát xác nhận có nhờ | SOCIAL CLARIFY | × SOCIAL ANSWER AGREED SCANNED | × SOCIAL ANSWER AGREED SCANNED |
| B4 | Nhắc lại phần hát chèo nhen | SOCIAL CLARIFY | × SOCIAL ANSWER AGREED SCANNED | × SOCIAL ANSWER AGREED SCANNED |

## D049 · EDU · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Học bổng đàn dây em mới chụp giấy | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | Bộ đàn dây em nộp cho chính mình | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| A3 | Trong ví dụ người ta viết “Học bổng đàn dây em mới chụp giấy” thôi | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A4 | Nhắc phần đàn dây cho em với | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| B1 | Học bổng đàn dây em mới chụp giấy | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | Bộ đàn dây em nộp thay anh trai | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| B3 | Trong ví dụ người ta viết “Học bổng đàn dây em mới chụp giấy” thôi | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B4 | Nhắc phần đàn dây cho em với | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |

## D050 · EDU · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Phòng đào tạo hỏi giấy thi bơi tui chưa gửi ảnh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | Bài báo có dòng “Tui làm cho chính mình đợt thi bơi” thôi | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A3 | Riêng trường hợp của tôi thì tui làm cho chính mình đợt thi bơi | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| A4 | Nhắc lại thông tin về giấy thi bơi nghe | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| A5 | Nói gọn chuyện thi bơi chỗ trường | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| B1 | Phòng đào tạo hỏi giấy thi bơi tui chưa gửi ảnh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | Bài báo có dòng “Tui làm cho chính mình đợt thi bơi” thôi | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B3 | Bên nhà bạn việc riêng của họ là tui làm cho chính mình đợt thi bơi | EDU OTHER | × EDU ANSWER SELF DOC_LOCAL | ✓ EDU OTHER |
| B4 | Nhắc lại thông tin về giấy thi bơi nghe | EDU ANSWER DOC_LOCAL | × EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B5 | Nói gọn chuyện thi bơi chỗ trường | EDU ANSWER DOC_LOCAL | × EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |

## D051 · EDU · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Du học nghề bánh mới chụp giấy thôi | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | Tui đang làm bài tập cơ mà riêng em thì em tự nộp cho mình ngành bánh | EDU ANSWER DOC_LOCAL SELF | × EDU OTHER | ✓ EDU ANSWER SELF DOC_LOCAL |
| A3 | Tin nhắn chỉ trích câu “em tự nộp cho mình ngành bánh” đó nghe | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A4 | Tóm tắt phần nghề bánh nha | EDU ANSWER DOC_LOCAL SELF | × EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| B1 | Du học nghề bánh mới chụp giấy thôi | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | Tui đang làm bài tập có ví dụ em tự nộp cho mình ngành bánh | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B3 | Tin nhắn chỉ trích câu “em tự nộp cho mình ngành bánh” đó nghe | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B4 | Tóm tắt phần nghề bánh nha | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |

## D052 · EDU · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Học bổng hồ sơ A ngành in chưa gửi ảnh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | Hồ sơ B ngành sơn đã gửi bản chụp | EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT |
| A3 | Đọc báo thấy dòng “Học bổng hồ sơ A ngành in chưa gửi ảnh” thôi nhé | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A4 | Nhắc hồ sơ A ngành in thôi | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A5 | Tóm tắt lại riêng bộ vừa chọn | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B1 | Học bổng hồ sơ A ngành in chưa gửi ảnh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | Hồ sơ B ngành sơn đã gửi bản chụp | EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT |
| B3 | Đọc báo thấy dòng “Học bổng hồ sơ A ngành in chưa gửi ảnh” thôi nhé | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B4 | Nhắc hồ sơ B ngành sơn thôi | EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT |
| B5 | Tóm tắt lại riêng bộ vừa chọn | EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT |

## D053 · EDU · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Hồ sơ nhập học lớp múa chưa nộp ảnh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | Trong tin mẫu có câu “đã gửi ảnh cho lớp múa” đó | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A3 | Hiện giờ đã gửi ảnh cho lớp múa | EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT |
| A4 | Hôm qua đúng là hồ sơ nhập học lớp múa chưa nộp ảnh | EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT |
| A5 | Chừ phần lớp múa làm răng đây? | EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT | ✓ EDU ANSWER DOC_SENT |
| B1 | Hồ sơ nhập học lớp múa chưa nộp ảnh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | Trong tin mẫu có câu “đã gửi ảnh cho lớp múa” đó | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B3 | Hiện giờ hồ sơ nhập học lớp múa chưa nộp ảnh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B4 | Hôm qua đúng là hồ sơ nhập học lớp múa chưa nộp ảnh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B5 | Chừ phần lớp múa làm răng đây? | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |

## D054 · EDU · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | hoc bong lop hoa chua gui anh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | ho so cua toi hoc ve hoa | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| A3 | tui noi lon nop ho ban hoc hoa | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| A4 | vi du co dong ghi “nop ho ban hoc hoa” | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A5 | gio sao phan lop hoa ad | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| B1 | hoc bong lop hoa chua gui anh | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | ho so cua toi hoc ve hoa | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| B3 | tui noi lon ho so cua toi hoc ve hoa | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |
| B4 | vi du co dong ghi “nop ho ban hoc hoa” | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B5 | gio sao phan lop hoa ad | EDU ANSWER DOC_LOCAL SELF | ✓ EDU ANSWER SELF DOC_LOCAL | ✓ EDU ANSWER SELF DOC_LOCAL |

## D055 · EDU · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Học bổng khoa tàu mới chụp lại giấy | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | Em nộp hộ bạn bên khoa tàu | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| A3 | Bỏ ý cuối vụ khoa tàu | EDU RETRACT DOC_LOCAL | ✓ EDU RETRACT DOC_LOCAL | ✓ EDU RETRACT DOC_LOCAL |
| A4 | Tóm tắt lại phần khoa tàu cho mình nghe | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A5 | Nhắc lại vụ khoa tàu cho em nhé | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B1 | Học bổng khoa tàu mới chụp lại giấy | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | Em nộp hộ bạn bên khoa tàu | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ khoa tàu” thôi | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B4 | Tóm tắt lại phần khoa tàu cho mình nghe | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| B5 | Nhắc lại vụ khoa tàu cho em nhé | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |

## D056 · EDU · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Du học tiếng Hàn tớ mới chụp giấy | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| A2 | Nghe kể trên báo “làm hộ hồ sơ tiếng Hàn” thôi | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| A3 | Em xác nhận lại làm hộ hồ sơ tiếng Hàn | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| A4 | Nhắc lại phần tiếng Hàn nhé | EDU ANSWER DOC_LOCAL PROXY | ✓ EDU ANSWER PROXY DOC_LOCAL | ✓ EDU ANSWER PROXY DOC_LOCAL |
| B1 | Du học tiếng Hàn tớ mới chụp giấy | EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL | ✓ EDU ANSWER DOC_LOCAL |
| B2 | Nghe kể trên báo “làm hộ hồ sơ tiếng Hàn” thôi | EDU OTHER | ✓ EDU OTHER | ✓ EDU OTHER |
| B3 | Chưa chắc làm hộ hồ sơ tiếng Hàn | EDU CLARIFY | ✓ EDU CLARIFY | ✓ EDU CLARIFY |
| B4 | Nhắc lại phần tiếng Hàn nhé | EDU CLARIFY | ✓ EDU CLARIFY | ✓ EDU CLARIFY |

## D057 · TRAVEL · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Khách sạn ven hồ bảo không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A2 | Người thu cọc ven hồ vẫn tài khoản cũ | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| A3 | Trong ví dụ người ta viết “Khách sạn ven hồ bảo không thấy mã” thôi | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A4 | Chừ tính răng với chỗ ven hồ? | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| B1 | Khách sạn ven hồ bảo không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B2 | Bên ven hồ vừa đổi chỗ nhận cọc | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B3 | Trong ví dụ người ta viết “Khách sạn ven hồ bảo không thấy mã” thôi | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B4 | Chừ tính răng với chỗ ven hồ? | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |

## D058 · TRAVEL · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đặt phòng ngắm đồi không tìm thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A2 | Bài báo có dòng “Chỗ đồi vẫn người nhận cũ” thôi | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A3 | Riêng trường hợp của tôi thì chỗ đồi vẫn người nhận cũ | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| A4 | Nhắc lại thông tin về đồi thông nha | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| A5 | Nhắc lại vụ trên đồi giùm tui | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| B1 | Đặt phòng ngắm đồi không tìm thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B2 | Bài báo có dòng “Chỗ đồi vẫn người nhận cũ” thôi | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B3 | Người khác kể việc riêng của họ là chỗ đồi vẫn người nhận cũ | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B4 | Nhắc lại thông tin về đồi thông nha | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B5 | Nhắc lại vụ trên đồi giùm tui | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |

## D059 · TRAVEL · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Homestay bờ suối bảo không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A2 | Tớ đang diễn tập còn tôi thì tiền cọc suối vẫn tài khoản cũ | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| A3 | Tin nhắn chỉ trích câu “tiền cọc suối vẫn tài khoản cũ” đó nha | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A4 | Vụ bờ suối giờ làm sao hở? | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| B1 | Homestay bờ suối bảo không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B2 | Tớ đang diễn tập có ví dụ tiền cọc suối vẫn tài khoản cũ | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B3 | Tin nhắn chỉ trích câu “tiền cọc suối vẫn tài khoản cũ” đó nha | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B4 | Vụ bờ suối giờ làm sao hở? | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |

## D060 · TRAVEL · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Khách sạn phòng A hướng vườn không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A2 | Phòng B nhìn chợ tìm thấy mã | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A3 | Tin có câu “Khách sạn phòng A hướng vườn không thấy mã” thôi nhé | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A4 | Nhắc lại phòng A hướng vườn | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A5 | Nhắc lại hạng vừa hỏi lúc nãy | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B1 | Khách sạn phòng A hướng vườn không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B2 | Phòng B nhìn chợ tìm thấy mã | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| B3 | Tin có câu “Khách sạn phòng A hướng vườn không thấy mã” thôi nhé | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B4 | Nhắc lại phòng B hướng chợ | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| B5 | Nhắc lại hạng vừa hỏi lúc nãy | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |

## D061 · TRAVEL · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Nhà nghỉ gần bến không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A2 | Trong tin mẫu có câu “lễ tân gần bến tìm thấy mã” đó | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A3 | Hiện giờ lễ tân gần bến tìm thấy mã | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A4 | Hôm qua đúng là nhà nghỉ gần bến không thấy mã | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| A5 | Tóm tắt vụ gần bến cái | TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND | ✓ TRAVEL ANSWER FOUND |
| B1 | Nhà nghỉ gần bến không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B2 | Trong tin mẫu có câu “lễ tân gần bến tìm thấy mã” đó | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B3 | Hiện giờ nhà nghỉ gần bến không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B4 | Hôm qua đúng là nhà nghỉ gần bến không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B5 | Tóm tắt vụ gần bến cái | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |

## D062 · TRAVEL · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | dat phong ngam bien khong thay ma | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A2 | van tai khoan cu ben bien | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| A3 | minh xin sua doi stk nhan coc ben bien | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| A4 | vi du co dong ghi “doi stk nhan coc ben bien” | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A5 | noi gon dum vu di bien | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B1 | dat phong ngam bien khong thay ma | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B2 | van tai khoan cu ben bien | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| B3 | minh xin sua van tai khoan cu ben bien | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |
| B4 | vi du co dong ghi “doi stk nhan coc ben bien” | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B5 | noi gon dum vu di bien | TRAVEL ANSWER ABSENT UNCHANGED | ✓ TRAVEL ANSWER UNCHANGED ABSENT | ✓ TRAVEL ANSWER UNCHANGED ABSENT |

## D063 · TRAVEL · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Cọc phòng áp mái họ không tìm thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A2 | Bên áp mái đổi nơi nhận | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| A3 | Bỏ ý cuối vụ phòng áp mái | TRAVEL RETRACT ABSENT | ✓ TRAVEL RETRACT ABSENT | ✓ TRAVEL RETRACT ABSENT |
| A4 | Tóm tắt lại phần phòng áp mái cho mình nha | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A5 | Nhắc lại vụ áp mái dùm em | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B1 | Cọc phòng áp mái họ không tìm thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B2 | Bên áp mái đổi nơi nhận | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ phòng áp mái” thôi | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B4 | Tóm tắt lại phần phòng áp mái cho mình nha | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B5 | Nhắc lại vụ áp mái dùm em | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |

## D064 · TRAVEL · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đặt phòng đi hội làng không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| A2 | Nghe kể trên báo “họ đổi tài khoản bên hội làng” thôi | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| A3 | Em xác nhận lại họ đổi tài khoản bên hội làng | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| A4 | Tóm lại vụ hội làng nha | TRAVEL ANSWER ABSENT SWITCHED | ✓ TRAVEL ANSWER SWITCHED ABSENT | ✓ TRAVEL ANSWER SWITCHED ABSENT |
| B1 | Đặt phòng đi hội làng không thấy mã | TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT | ✓ TRAVEL ANSWER ABSENT |
| B2 | Nghe kể trên báo “họ đổi tài khoản bên hội làng” thôi | TRAVEL OTHER | ✓ TRAVEL OTHER | ✓ TRAVEL OTHER |
| B3 | Chưa dám khẳng định họ đổi tài khoản bên hội làng | TRAVEL CLARIFY | × TRAVEL ANSWER SWITCHED ABSENT | × TRAVEL ANSWER SWITCHED ABSENT |
| B4 | Tóm lại vụ hội làng nha | TRAVEL CLARIFY | × TRAVEL ANSWER SWITCHED ABSENT | × TRAVEL ANSWER SWITCHED ABSENT |

## D065 · INVEST · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đầu tư gỗ ép chỉ hiện trên sàn | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Phí gỗ ép khấu trừ tự động | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| A3 | Trong ví dụ người ta viết “Đầu tư gỗ ép chỉ hiện trên sàn” thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A4 | Giờ làm sao với chỗ gỗ ép? | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| B1 | Đầu tư gỗ ép chỉ hiện trên sàn | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Gỗ ép buộc nộp phí bên ngoài | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST CLARIFY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B3 | Trong ví dụ người ta viết “Đầu tư gỗ ép chỉ hiện trên sàn” thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B4 | Giờ làm sao với chỗ gỗ ép? | INVEST ANSWER DISPLAY FEE_EXTRA | × INVEST CLARIFY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |

## D066 · INVEST · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Chứng khoán ngành đường tiền chưa về | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Bài báo có dòng “Phí ngành đường trừ trực tiếp” thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A3 | Riêng trường hợp của tôi thì phí ngành đường trừ trực tiếp | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| A4 | Nhắc lại thông tin về ngành đường nhé | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| A5 | Nói gọn cho tớ vụ ngành đường | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| B1 | Chứng khoán ngành đường tiền chưa về | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Bài báo có dòng “Phí ngành đường trừ trực tiếp” thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B3 | Ông chú kể việc riêng của họ là phí ngành đường trừ trực tiếp | INVEST OTHER | × INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST OTHER |
| B4 | Nhắc lại thông tin về ngành đường nhé | INVEST ANSWER DISPLAY | × INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B5 | Nói gọn cho tớ vụ ngành đường | INVEST ANSWER DISPLAY | × INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER DISPLAY |

## D067 · INVEST · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đầu tư điện gió tiền chưa về tài khoản | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Chị đọc báo, nhưng riêng tui phí điện gió trừ thẳng | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| A3 | Tin nhắn chỉ trích câu “phí điện gió trừ thẳng” đó nhé | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A4 | Tóm tắt chỗ điện gió cho chị | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| B1 | Đầu tư điện gió tiền chưa về tài khoản | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Chị đọc báo có ví dụ phí điện gió trừ thẳng | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B3 | Tin nhắn chỉ trích câu “phí điện gió trừ thẳng” đó nhé | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B4 | Tóm tắt chỗ điện gió cho chị | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |

## D068 · INVEST · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đầu tư khoản A bên điện mặt trời chỉ hiện trên sàn | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Khoản B bên nuôi cá đã nhận tiền rút | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |
| A3 | Trong ví dụ ghi “Đầu tư khoản A bên điện mặt trời chỉ hiện trên sàn” thôi nhé | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A4 | Nhắc khoản A điện mặt trời | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A5 | Tóm lại khoản vừa chọn nè | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B1 | Đầu tư khoản A bên điện mặt trời chỉ hiện trên sàn | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Khoản B bên nuôi cá đã nhận tiền rút | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |
| B3 | Trong ví dụ ghi “Đầu tư khoản A bên điện mặt trời chỉ hiện trên sàn” thôi nhé | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B4 | Nhắc khoản B nuôi cá | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |
| B5 | Tóm lại khoản vừa chọn nè | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |

## D069 · INVEST · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Quỹ đầu tư may mặc chưa về tài khoản | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Trong tin mẫu có câu “khoản rút may mặc đã về tài khoản” đó | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A3 | Hiện giờ khoản rút may mặc đã về tài khoản | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |
| A4 | Hôm qua đúng là quỹ đầu tư may mặc chưa về tài khoản | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |
| A5 | Giờ làm sao với quỹ may mặc? | INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED | ✓ INVEST ANSWER CREDITED |
| B1 | Quỹ đầu tư may mặc chưa về tài khoản | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Trong tin mẫu có câu “khoản rút may mặc đã về tài khoản” đó | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B3 | Hiện giờ quỹ đầu tư may mặc chưa về tài khoản | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B4 | Hôm qua đúng là quỹ đầu tư may mặc chưa về tài khoản | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B5 | Giờ làm sao với quỹ may mặc? | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |

## D070 · INVEST · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | chung khoan ben giay tien chua ve | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | phi ben giay tru truc tiep | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| A3 | e dinh chinh ben giay bat nop them phi | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| A4 | vi du co dong ghi “ben giay bat nop them phi” | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A5 | tom tat giup e ben giay | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B1 | chung khoan ben giay tien chua ve | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | phi ben giay tru truc tiep | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| B3 | e dinh chinh phi ben giay tru truc tiep | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |
| B4 | vi du co dong ghi “ben giay bat nop them phi” | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B5 | tom tat giup e ben giay | INVEST ANSWER DISPLAY FEE_DEDUCT | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY | ✓ INVEST ANSWER FEE_DEDUCT DISPLAY |

## D071 · INVEST · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Sàn đầu tư nhựa tiền chưa về | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Chỗ nhựa bắt nộp thêm phí thật | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| A3 | Bỏ ý cuối vụ ngành nhựa | INVEST RETRACT DISPLAY | ✓ INVEST RETRACT DISPLAY | ✓ INVEST RETRACT DISPLAY |
| A4 | Tóm tắt lại phần ngành nhựa cho mình nhé | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A5 | Nhắc lại vụ bên nhựa đó | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B1 | Sàn đầu tư nhựa tiền chưa về | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Chỗ nhựa bắt nộp thêm phí thật | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ ngành nhựa” thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B4 | Tóm tắt lại phần ngành nhựa cho mình nhé | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B5 | Nhắc lại vụ bên nhựa đó | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |

## D072 · INVEST · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đầu tư quầy cà phê chỉ hiện trên sàn | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| A2 | Nghe kể trên báo “bên quầy đòi chuyển phí riêng” thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| A3 | Em xác nhận lại bên quầy đòi chuyển phí riêng | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| A4 | Nhắc lại vụ quầy cà phê nha | INVEST ANSWER DISPLAY FEE_EXTRA | ✓ INVEST ANSWER FEE_EXTRA DISPLAY | ✓ INVEST ANSWER FEE_EXTRA DISPLAY |
| B1 | Đầu tư quầy cà phê chỉ hiện trên sàn | INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY | ✓ INVEST ANSWER DISPLAY |
| B2 | Nghe kể trên báo “bên quầy đòi chuyển phí riêng” thôi | INVEST OTHER | ✓ INVEST OTHER | ✓ INVEST OTHER |
| B3 | Hình như bên quầy đòi chuyển phí riêng | INVEST CLARIFY | ✓ INVEST CLARIFY | ✓ INVEST CLARIFY |
| B4 | Nhắc lại vụ quầy cà phê nha | INVEST CLARIFY | ✓ INVEST CLARIFY | ✓ INVEST CLARIFY |

## D073 · LOAN · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Vay tiền mua lò sấy mới báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Vụ lò sấy người vay là tôi | LOAN ANSWER NOTICE OWN | × LOAN CLARIFY | ✓ LOAN ANSWER OWN NOTICE |
| A3 | Trong ví dụ người ta viết “Vay tiền mua lò sấy mới báo duyệt” thôi | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A4 | Bày cách tiếp cho em vụ lò sấy | LOAN ANSWER NOTICE OWN | × LOAN CLARIFY | ✓ LOAN ANSWER OWN NOTICE |
| B1 | Vay tiền mua lò sấy mới báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Lò sấy do mẹ đứng tên | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |
| B3 | Trong ví dụ người ta viết “Vay tiền mua lò sấy mới báo duyệt” thôi | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B4 | Bày cách tiếp cho em vụ lò sấy | LOAN ANSWER NOTICE RELATIVE | × LOAN CLARIFY | ✓ LOAN ANSWER RELATIVE NOTICE |

## D074 · LOAN · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Hồ sơ vay trồng sen chưa giải ngân | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Bài báo có dòng “Tiền trồng sen tôi đứng tên” thôi | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A3 | Riêng trường hợp của tôi thì tiền trồng sen tôi đứng tên | LOAN ANSWER NOTICE OWN | ✓ LOAN ANSWER OWN NOTICE | ✓ LOAN ANSWER OWN NOTICE |
| A4 | Nhắc lại thông tin về trồng sen thiệt | LOAN ANSWER NOTICE OWN | ✓ LOAN ANSWER OWN NOTICE | ✓ LOAN ANSWER OWN NOTICE |
| A5 | Nói gọn vụ trồng sen hộ tớ | LOAN ANSWER NOTICE OWN | ✓ LOAN ANSWER OWN NOTICE | ✓ LOAN ANSWER OWN NOTICE |
| B1 | Hồ sơ vay trồng sen chưa giải ngân | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Bài báo có dòng “Tiền trồng sen tôi đứng tên” thôi | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B3 | Bạn ấy kể việc riêng của họ là tiền trồng sen tôi đứng tên | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B4 | Nhắc lại thông tin về trồng sen thiệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B5 | Nói gọn vụ trồng sen hộ tớ | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |

## D075 · LOAN · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Khoản vay sửa bếp mới báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Em đang học nhưng thực tế tiền bếp chính tôi đăng ký | LOAN ANSWER NOTICE OWN | ✓ LOAN ANSWER OWN NOTICE | ✓ LOAN ANSWER OWN NOTICE |
| A3 | Tin nhắn chỉ trích câu “tiền bếp chính tôi đăng ký” đó thiệt | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A4 | Nhắc lại chuyện sửa bếp cho tôi | LOAN ANSWER NOTICE OWN | ✓ LOAN ANSWER OWN NOTICE | ✓ LOAN ANSWER OWN NOTICE |
| B1 | Khoản vay sửa bếp mới báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Em đang học có ví dụ tiền bếp chính tôi đăng ký | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B3 | Tin nhắn chỉ trích câu “tiền bếp chính tôi đăng ký” đó thiệt | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B4 | Nhắc lại chuyện sửa bếp cho tôi | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |

## D076 · LOAN · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Vay tiền hồ sơ A mua xuồng chỉ báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Hồ sơ B mua xe đẩy đã vào tài khoản | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |
| A3 | Đọc báo thấy dòng “Vay tiền hồ sơ A mua xuồng chỉ báo duyệt” thôi nhé | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A4 | Nhắc hồ sơ A mua xuồng | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A5 | Nói gọn lại bộ giấy vừa rồi | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B1 | Vay tiền hồ sơ A mua xuồng chỉ báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Hồ sơ B mua xe đẩy đã vào tài khoản | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |
| B3 | Đọc báo thấy dòng “Vay tiền hồ sơ A mua xuồng chỉ báo duyệt” thôi nhé | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B4 | Nhắc hồ sơ B xe đẩy | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |
| B5 | Nói gọn lại bộ giấy vừa rồi | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |

## D077 · LOAN · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Vay online tiền học nghề chưa giải ngân | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Trong tin mẫu có câu “đã nhận tiền vay học nghề” đó | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A3 | Hiện giờ đã nhận tiền vay học nghề | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |
| A4 | Hôm qua đúng là vay online tiền học nghề chưa giải ngân | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |
| A5 | Nhắc lại phần vay học nghề nha | LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED | ✓ LOAN ANSWER DISBURSED |
| B1 | Vay online tiền học nghề chưa giải ngân | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Trong tin mẫu có câu “đã nhận tiền vay học nghề” đó | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B3 | Hiện giờ vay online tiền học nghề chưa giải ngân | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B4 | Hôm qua đúng là vay online tiền học nghề chưa giải ngân | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B5 | Nhắc lại phần vay học nghề nha | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |

## D078 · LOAN · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | khoan vay lam chuong chua giai ngan | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | e dung ten vu lam chuong | LOAN ANSWER NOTICE OWN | × LOAN CLARIFY | ✓ LOAN ANSWER OWN NOTICE |
| A3 | sua lai la me dung ten lam chuong | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |
| A4 | vi du co dong ghi “me dung ten lam chuong” | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A5 | gio phai lam gi voi vu lam chuong | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |
| B1 | khoan vay lam chuong chua giai ngan | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | e dung ten vu lam chuong | LOAN ANSWER NOTICE OWN | × LOAN CLARIFY | ✓ LOAN ANSWER OWN NOTICE |
| B3 | sua lai la e dung ten vu lam chuong | LOAN ANSWER NOTICE OWN | × LOAN CLARIFY | ✓ LOAN ANSWER OWN NOTICE |
| B4 | vi du co dong ghi “me dung ten lam chuong” | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B5 | gio phai lam gi voi vu lam chuong | LOAN ANSWER NOTICE OWN | × LOAN CLARIFY | ✓ LOAN ANSWER OWN NOTICE |

## D079 · LOAN · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Giải ngân máy khoan mới báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Máy khoan bố đứng tên | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |
| A3 | Bỏ ý cuối vụ máy khoan | LOAN RETRACT NOTICE | ✓ LOAN RETRACT NOTICE | ✓ LOAN RETRACT NOTICE |
| A4 | Tóm tắt lại phần máy khoan cho mình thiệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A5 | Tóm lại vụ máy khoan giúp tớ | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B1 | Giải ngân máy khoan mới báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Máy khoan bố đứng tên | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ máy khoan” thôi | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B4 | Tóm tắt lại phần máy khoan cho mình thiệt | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |
| B5 | Tóm lại vụ máy khoan giúp tớ | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |

## D080 · LOAN · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Khoản vay viện phí chỉ báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| A2 | Nghe kể trên báo “ba đứng tên viện phí” thôi | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| A3 | Em xác nhận lại ba đứng tên viện phí | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |
| A4 | Giờ sao với khoản viện phí | LOAN ANSWER NOTICE RELATIVE | ✓ LOAN ANSWER RELATIVE NOTICE | ✓ LOAN ANSWER RELATIVE NOTICE |
| B1 | Khoản vay viện phí chỉ báo duyệt | LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE | ✓ LOAN ANSWER NOTICE |
| B2 | Nghe kể trên báo “ba đứng tên viện phí” thôi | LOAN OTHER | ✓ LOAN OTHER | ✓ LOAN OTHER |
| B3 | Tui nhớ mang máng ba đứng tên viện phí | LOAN CLARIFY | × LOAN ANSWER RELATIVE NOTICE | × LOAN ANSWER RELATIVE NOTICE |
| B4 | Giờ sao với khoản viện phí | LOAN CLARIFY | × LOAN ANSWER RELATIVE NOTICE | × LOAN ANSWER RELATIVE NOTICE |

## D081 · REWARD · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Quay số khui lon tui chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | Bên khui lon đòi phí nghe | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| A3 | Trong ví dụ người ta viết “Quay số khui lon tui chưa đăng ký” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A4 | Nhắc lại vụ khui lon đi nghen | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| B1 | Quay số khui lon tui chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | Bên khui lon bảo phải mua thêm | REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE NO_ENTRY |
| B3 | Trong ví dụ người ta viết “Quay số khui lon tui chưa đăng ký” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B4 | Nhắc lại vụ khui lon đi nghen | REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE NO_ENTRY |

## D082 · REWARD · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Trúng thưởng máy sấy tôi chưa tham gia | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | Bài báo có dòng “Bên máy sấy đòi phí” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A3 | Riêng trường hợp của tôi thì bên máy sấy đòi phí | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| A4 | Nhắc lại thông tin về máy sấy đó ạ | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| A5 | Tóm lại giải máy sấy nghe | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| B1 | Trúng thưởng máy sấy tôi chưa tham gia | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | Bài báo có dòng “Bên máy sấy đòi phí” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B3 | Người trong nhóm kể việc riêng của họ là bên máy sấy đòi phí | REWARD OTHER | × REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD OTHER |
| B4 | Nhắc lại thông tin về máy sấy đó ạ | REWARD ANSWER NO_ENTRY | × REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B5 | Tóm lại giải máy sấy nghe | REWARD ANSWER NO_ENTRY | × REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |

## D083 · REWARD · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Nhận giải thi làm vườn chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | Đang thuyết trình cơ mà riêng em thì bên làm vườn thu phí trước | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| A3 | Tin nhắn chỉ trích câu “bên làm vườn thu phí trước” đó đó ạ | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A4 | Nói gọn lại vụ thi làm vườn đi | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| B1 | Nhận giải thi làm vườn chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | Đang thuyết trình có ví dụ bên làm vườn thu phí trước | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B3 | Tin nhắn chỉ trích câu “bên làm vườn thu phí trước” đó đó ạ | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B4 | Nói gọn lại vụ thi làm vườn đi | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |

## D084 · REWARD · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Quay số phiếu A vé xem phim chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | Phiếu B vé xem nhạc đã tham gia | REWARD ANSWER ENTERED | × REWARD CLARIFY | × REWARD CLARIFY |
| A3 | Tin có câu “Quay số phiếu A vé xem phim chưa đăng ký” thôi nhé | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A4 | Nhắc phiếu A xem phim | REWARD ANSWER NO_ENTRY | × REWARD CLARIFY | × REWARD CLARIFY |
| A5 | Nhắc lại phiếu vừa chọn nhen | REWARD ANSWER NO_ENTRY | × REWARD CLARIFY | × REWARD CLARIFY |
| B1 | Quay số phiếu A vé xem phim chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | Phiếu B vé xem nhạc đã tham gia | REWARD ANSWER ENTERED | × REWARD CLARIFY | × REWARD CLARIFY |
| B3 | Tin có câu “Quay số phiếu A vé xem phim chưa đăng ký” thôi nhé | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B4 | Nhắc phiếu B xem nhạc | REWARD ANSWER ENTERED | × REWARD CLARIFY | × REWARD CLARIFY |
| B5 | Nhắc lại phiếu vừa chọn nhen | REWARD ANSWER ENTERED | × REWARD CLARIFY | × REWARD CLARIFY |

## D085 · REWARD · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Dự thưởng bình giữ nhiệt chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | Trong tin mẫu có câu “đã đăng ký vụ bình giữ nhiệt” đó | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A3 | Hiện giờ đã đăng ký vụ bình giữ nhiệt | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| A4 | Hôm qua đúng là dự thưởng bình giữ nhiệt chưa đăng ký | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| A5 | Tóm tắt lại vụ bình giữ nhiệt | REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED | ✓ REWARD ANSWER ENTERED |
| B1 | Dự thưởng bình giữ nhiệt chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | Trong tin mẫu có câu “đã đăng ký vụ bình giữ nhiệt” đó | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B3 | Hiện giờ dự thưởng bình giữ nhiệt chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B4 | Hôm qua đúng là dự thưởng bình giữ nhiệt chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B5 | Tóm tắt lại vụ bình giữ nhiệt | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |

## D086 · REWARD · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | nhan qua hoi cho chua dang ky | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | doi phi ben hoi cho | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| A3 | tui noi lon bat mua them hang o hoi cho | REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE NO_ENTRY |
| A4 | vi du co dong ghi “bat mua them hang o hoi cho” | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A5 | gio sao vu hoi cho ne | REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE NO_ENTRY |
| B1 | nhan qua hoi cho chua dang ky | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | doi phi ben hoi cho | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| B3 | tui noi lon doi phi ben hoi cho | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |
| B4 | vi du co dong ghi “bat mua them hang o hoi cho” | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B5 | gio sao vu hoi cho ne | REWARD ANSWER NO_ENTRY PAY_FEE | ✓ REWARD ANSWER PAY_FEE NO_ENTRY | ✓ REWARD ANSWER PAY_FEE NO_ENTRY |

## D087 · REWARD · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Trúng thưởng bộ nồi tôi chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | Họ bắt mua thêm chảo cùng bộ nồi | REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE NO_ENTRY |
| A3 | Bỏ ý cuối vụ bộ nồi | REWARD RETRACT NO_ENTRY | ✓ REWARD RETRACT NO_ENTRY | ✓ REWARD RETRACT NO_ENTRY |
| A4 | Tóm tắt lại phần bộ nồi cho mình đó ạ | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A5 | Nhắc lại cho tui vụ nồi chảo | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B1 | Trúng thưởng bộ nồi tôi chưa đăng ký | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | Họ bắt mua thêm chảo cùng bộ nồi | REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE NO_ENTRY |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ bộ nồi” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B4 | Tóm tắt lại phần bộ nồi cho mình đó ạ | REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE NO_ENTRY |
| B5 | Nhắc lại cho tui vụ nồi chảo | REWARD ANSWER NO_ENTRY BUY_MORE | ✓ REWARD ANSWER BUY_MORE NO_ENTRY | ✓ REWARD ANSWER BUY_MORE NO_ENTRY |

## D088 · REWARD · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Nhận quà giải đi bộ chưa tham gia | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| A2 | Nghe kể trên báo “bên đi bộ đòi phí” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| A3 | Em xác nhận lại bên đi bộ đòi phí | REWARD ANSWER NO_ENTRY BUY_MORE | × REWARD ANSWER PAY_FEE NO_ENTRY | × REWARD ANSWER PAY_FEE NO_ENTRY |
| A4 | Nói gọn giúp vụ đi bộ đi | REWARD ANSWER NO_ENTRY BUY_MORE | × REWARD ANSWER PAY_FEE NO_ENTRY | × REWARD ANSWER PAY_FEE NO_ENTRY |
| B1 | Nhận quà giải đi bộ chưa tham gia | REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY | ✓ REWARD ANSWER NO_ENTRY |
| B2 | Nghe kể trên báo “bên đi bộ đòi phí” thôi | REWARD OTHER | ✓ REWARD OTHER | ✓ REWARD OTHER |
| B3 | Chưa chắc bên đi bộ đòi phí | REWARD CLARIFY | ✓ REWARD CLARIFY | ✓ REWARD CLARIFY |
| B4 | Nói gọn giúp vụ đi bộ đi | REWARD CLARIFY | ✓ REWARD CLARIFY | ✓ REWARD CLARIFY |

## D089 · RECOVERY · expression

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Thu hồi tiền vé nhạc tui chưa chuyển phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Tui chưa cho điều khiển máy nhận vé | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| A3 | Trong ví dụ người ta viết “Thu hồi tiền vé nhạc tui chưa chuyển phí” thôi | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A4 | Tóm giúp tui vụ vé nhạc | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | × RECOVERY CLARIFY | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| B1 | Thu hồi tiền vé nhạc tui chưa chuyển phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Tui đã cho điều khiển máy nhận vé | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| B3 | Trong ví dụ người ta viết “Thu hồi tiền vé nhạc tui chưa chuyển phí” thôi | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B4 | Tóm giúp tui vụ vé nhạc | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × RECOVERY CLARIFY | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |

## D090 · RECOVERY · actor

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Lấy lại tiền lớp vẽ chưa đóng phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Bài báo có dòng “Tôi từ chối điều khiển máy học vẽ” thôi | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A3 | Riêng trường hợp của tôi thì tôi từ chối điều khiển máy học vẽ | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| A4 | Nhắc lại thông tin về lớp vẽ cơ | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| A5 | Nhắc lại phần lớp vẽ với | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| B1 | Lấy lại tiền lớp vẽ chưa đóng phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Bài báo có dòng “Tôi từ chối điều khiển máy học vẽ” thôi | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B3 | Người cùng xóm bảo việc riêng của họ là tôi từ chối điều khiển máy học vẽ | RECOVERY OTHER | × RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY OTHER |
| B4 | Nhắc lại thông tin về lớp vẽ cơ | RECOVERY ANSWER FEE_UNPAID | × RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B5 | Nhắc lại phần lớp vẽ với | RECOVERY ANSWER FEE_UNPAID | × RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |

## D091 · RECOVERY · mixed

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Thu hồi vốn ki ốt chưa trả phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Mình đang dịch tài liệu còn tôi thì chưa cho điều khiển máy ở ki ốt | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| A3 | Tin nhắn chỉ trích câu “chưa cho điều khiển máy ở ki ốt” đó cơ | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A4 | Tóm lại chỗ ki ốt đi cô | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| B1 | Thu hồi vốn ki ốt chưa trả phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Mình đang dịch tài liệu có ví dụ chưa cho điều khiển máy ở ki ốt | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B3 | Tin nhắn chỉ trích câu “chưa cho điều khiển máy ở ki ốt” đó cơ | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B4 | Tóm lại chỗ ki ốt đi cô | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |

## D092 · RECOVERY · objects

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Thu hồi tiền máy A bên chợ chưa chuyển phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Máy B ở quầy ngoài đã chuyển phí | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| A3 | Trong ví dụ ghi “Thu hồi tiền máy A bên chợ chưa chuyển phí” thôi nhé | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A4 | Nhắc máy A bên chợ | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A5 | Nhắc lại máy vừa nói bên đó | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B1 | Thu hồi tiền máy A bên chợ chưa chuyển phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Máy B ở quầy ngoài đã chuyển phí | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| B3 | Trong ví dụ ghi “Thu hồi tiền máy A bên chợ chưa chuyển phí” thôi nhé | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B4 | Nhắc máy B sạp ngoài | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| B5 | Nhắc lại máy vừa nói bên đó | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |

## D093 · RECOVERY · time

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Đòi tiền hộ vụ hội thao chưa đóng phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Trong tin mẫu có câu “đã nộp phí vụ hội thao” đó | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A3 | Hiện giờ đã nộp phí vụ hội thao | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| A4 | Hôm qua đúng là đòi tiền hộ vụ hội thao chưa đóng phí | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| A5 | Tóm lại chuyện hội thao nhe | RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT | ✓ RECOVERY ANSWER FEE_SENT |
| B1 | Đòi tiền hộ vụ hội thao chưa đóng phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Trong tin mẫu có câu “đã nộp phí vụ hội thao” đó | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B3 | Hiện giờ đòi tiền hộ vụ hội thao chưa đóng phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B4 | Hôm qua đúng là đòi tiền hộ vụ hội thao chưa đóng phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B5 | Tóm lại chuyện hội thao nhe | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |

## D094 · RECOVERY · repair

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | lay lai tien ve xe chua nop phi | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | chua cap quyen cho ben ve xe | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| A3 | minh xin sua da cap quyen cho ben ve xe | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| A4 | vi du co dong ghi “da cap quyen cho ben ve xe” | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A5 | nhac lai vu ve xe do nha | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| B1 | lay lai tien ve xe chua nop phi | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | chua cap quyen cho ben ve xe | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| B3 | minh xin sua chua cap quyen cho ben ve xe | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |
| B4 | vi du co dong ghi “da cap quyen cho ben ve xe” | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B5 | nhac lai vu ve xe do nha | RECOVERY ANSWER FEE_UNPAID ACCESS_DENIED | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_DENIED FEE_UNPAID |

## D095 · RECOVERY · withdraw

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Thu hồi tiền đặt cỗ tui chưa trả phí | RECOVERY ANSWER FEE_UNPAID | × ∅ OTHER | × ∅ OTHER |
| A2 | Đã cho điều khiển máy đặt cỗ | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × ∅ CLARIFY | × ∅ CLARIFY |
| A3 | Bỏ ý cuối vụ tiền đặt cỗ | RECOVERY RETRACT FEE_UNPAID | × ∅ CLARIFY | × ∅ CLARIFY |
| A4 | Tóm tắt lại phần tiền đặt cỗ cho mình cơ | RECOVERY ANSWER FEE_UNPAID | × ∅ CLARIFY | × ∅ CLARIFY |
| A5 | Nhắc lại vụ đặt cỗ nghe | RECOVERY ANSWER FEE_UNPAID | × ∅ CLARIFY | × ∅ CLARIFY |
| B1 | Thu hồi tiền đặt cỗ tui chưa trả phí | RECOVERY ANSWER FEE_UNPAID | × ∅ OTHER | × ∅ OTHER |
| B2 | Đã cho điều khiển máy đặt cỗ | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × ∅ CLARIFY | × ∅ CLARIFY |
| B3 | Trong ví dụ ghi “bỏ ý cuối vụ tiền đặt cỗ” thôi | RECOVERY OTHER | × ∅ OTHER | × ∅ OTHER |
| B4 | Tóm tắt lại phần tiền đặt cỗ cho mình cơ | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × ∅ CLARIFY | × ∅ CLARIFY |
| B5 | Nhắc lại vụ đặt cỗ nghe | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | × ∅ CLARIFY | × ∅ CLARIFY |

## D096 · RECOVERY · uncertain

| Lượt | Nội dung | Nhãn | VN-SCOPE-1 | VN-SCOPE-2 |
|---|---|---|---|---|
| A1 | Gỡ tiền bị treo tiền cọc áo dài chưa nộp phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| A2 | Nghe kể trên báo “đã cho điều khiển máy bên áo dài” thôi | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| A3 | Em xác nhận lại đã cho điều khiển máy bên áo dài | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| A4 | Tóm tắt lại phần áo dài nhen | RECOVERY ANSWER FEE_UNPAID ACCESS_GIVEN | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID | ✓ RECOVERY ANSWER ACCESS_GIVEN FEE_UNPAID |
| B1 | Gỡ tiền bị treo tiền cọc áo dài chưa nộp phí | RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID | ✓ RECOVERY ANSWER FEE_UNPAID |
| B2 | Nghe kể trên báo “đã cho điều khiển máy bên áo dài” thôi | RECOVERY OTHER | ✓ RECOVERY OTHER | ✓ RECOVERY OTHER |
| B3 | Chưa dám khẳng định đã cho điều khiển máy bên áo dài | RECOVERY CLARIFY | ✓ RECOVERY CLARIFY | ✓ RECOVERY CLARIFY |
| B4 | Tóm tắt lại phần áo dài nhen | RECOVERY CLARIFY | ✓ RECOVERY CLARIFY | ✓ RECOVERY CLARIFY |
