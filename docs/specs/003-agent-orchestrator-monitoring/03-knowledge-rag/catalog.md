# Danh mục hướng dẫn và mẫu thử tiếng Việt

[Kho dữ liệu](stores.md) · [Spec](spec.md)

Toàn bộ ví dụ là DRAFT chỉ để kiểm nội bộ. Mã giả không đại diện nguồn đã phát hành. Muốn đưa vào sản phẩm phải có tài liệu nguồn độc lập, vị trí đoạn, điều kiện quyền, hạn dùng, người duyệt và bản phát hành.

## K5 · Khung câu

| Mã | Hành động | Slot bắt buộc và câu hiển thị | Không được điền |
|---|---|---|---|
| B01 | PROTECT | “Dừng nhập hoặc chia sẻ mã. {channel_step}” | Giá trị bí mật hay liên kết trang |
| B02 | STOP_INSTALL | “Dừng cài đặt từ liên kết này. {channel_step}” | Tên gói tự trích hay lệnh cài |
| B03 | VERIFY_CHANNEL | “Tạm dừng thao tác. {channel_step}” | Số điện thoại lấy từ trang nghi vấn |
| B04 | LIMITED | “{coverage_limit} Hãy kiểm tra qua kênh độc lập.” | Đoán trang đích |
| B05 | REVIEW | “Đối chiếu địa chỉ và mục đích. Kết quả này không bảo đảm trang an toàn.” | Khẳng định an toàn tuyệt đối |

`channel_step` chọn trong từ điển theo mục đích, ví dụ “Tự mở ứng dụng chính thức để kiểm tra yêu cầu.” hoặc nếu R05=YES thì “Nếu thông tin đã đối chiếu không khớp, hãy dừng và liên hệ lại.” `coverage_limit` chỉ nhận URL_ONLY, TEXT_MISSING, SOURCE_UNAVAILABLE hoặc CONFLICT đã ánh xạ thành câu. Khi thiếu slot, dùng bản độc lập cùng hành động trong policy. Không chèn chuỗi tự do.

## K6 · Hướng dẫn biên tập

| ID | Nguồn bắt buộc và điều kiện | Ý được phép bổ sung | Phản ví dụ phải loại |
|---|---|---|---|
| G01 | E-ID SECRET | Trang yêu cầu nhập thông tin bí mật | Câu phủ định |
| G02 | R03=YES độc lập | Bạn cho biết người gửi xin mã riêng | HINT R03 |
| G03 | E-ID PAY và nhóm giao hàng | Kiểm tra khoản phí trong ứng dụng giao hàng tự mở | Chỉ có chữ giao hàng |
| G04 | E-ID INSTALL | Đối chiếu nơi phát hành ứng dụng | Hình biểu tượng ứng dụng |
| G05 | R06=YES độc lập | Bạn cho biết có yêu cầu cài từ liên kết khác | R06 chưa rõ |
| G06 | E-ID PAY và R01=YES riêng | Tách yêu cầu thu phí trên trang và việc bị thúc ép riêng | Chỉ có hạn trên trang |
| G07 | R04=YES và R05 chưa xác nhận đã đối chiếu | Đối chiếu với tổ chức qua kênh tự tìm | Đã tự đối chiếu |
| G08 | R07=YES và nhóm ưu đãi | Kiểm tra điều kiện nhận thưởng qua kênh độc lập | Chỉ thấy quảng cáo trên trang |
| G09 | URL_ONLY | Chưa xem được nội dung trang đích | Gán đã đọc biểu mẫu |
| G10 | Có chữ yêu cầu quét QR, thiếu dữ liệu giải mã | Chưa xác định dữ liệu trong mã | Khẳng định QR chuyển tới đích cụ thể |

Chọn tối đa một hướng dẫn chính và một bổ trợ khác ý nếu cùng action và không mâu thuẫn. Cảnh báo bảo vệ bắt buộc và giới hạn độc lập không chịu giới hạn hai mục. Từng câu quan sát, lời khai và hướng dẫn chính sách có tham chiếu riêng. Không trích nội dung người A cho người B.

## K7 · Thẻ ngữ cảnh mẫu

| Thẻ | Scope | Cần YES chính xác | Guide | Phải kiểm khi mở lại |
|---|---|---|---|---|
| C01 | DELIVERY | R01, R02 | G06 | PAY còn truy được và không mất quyền nguồn |
| C02 | ACCOUNT | R03 | G02 | Hành động PROTECT, đúng kênh riêng |
| C03 | JOB | R06 | G05 | Không dùng khi hành động chính là PROTECT |
| C04 | REWARD | R07 | G08 | Đúng cam kết riêng, không chỉ quảng cáo |

Ví dụ hai người đều rơi vào nhóm DELIVERY. Người thứ nhất chỉ đọc URL nên nhận B04, G09 nếu hợp lệ. Người thứ hai có PAY, R01 và R02, nhận B03, G06 và nguồn thẻ C01 nếu đủ điều kiện MATCH. Dùng chung bản biên tập nhưng kiểm lại toàn bộ điều kiện và gắn E-ID mới theo từng chủ.
