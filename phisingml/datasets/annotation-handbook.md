# Gán nhãn T01–T07 cho bản chụp tĩnh

[Thiết kế tập](../../docs/DATASETS.md) · [Kiểm tra một vòng](annotation.py) · [Kiểm thử](../../tests/unit/test_m5_data.py)

1. Người điều phối khóa danh sách 100 mã bản chụp đầu đủ quyền dùng và phiên bản taxonomy. Chỉ lấy từ phần phát triển đã loại nhóm trùng. Loại fixture, dữ liệu cá nhân chưa xử lý, test và AUTHOR_TEST. Giữ nguồn gốc và checksum trong kho nghiên cứu.
2. Hai người xem độc lập cùng phiên bản URL và HTML ngoại tuyến. Ẩn dự đoán, nhãn nhị phân, phản hồi, câu trả lời và nhận xét của người kia. Không mở liên kết hay chạy script. Ghi đủ bảy ô cho mỗi mã, người gán và vòng.
3. Chọn YES khi có dấu hiệu cụ thể dưới đây. Chọn NO khi quan sát đủ nội dung để loại trừ dấu hiệu. Chọn UNKNOWN khi thiếu căn cứ, trang lỗi hoặc cần tài nguyên chưa quan sát được. Với YES/NO lưu locator và đoạn trích ngắn đã che dữ liệu nhạy cảm. Kiểm lại vị trí trên đúng bản chụp. Không gán YES chỉ vì khớp một từ.

| Nhãn | Căn cứ cần kiểm |
|---|---|
| T01 | Trang yêu cầu thông tin tài khoản, OTP, thẻ hoặc dữ liệu nhạy cảm. Phân biệt hướng dẫn không chia sẻ mã |
| T02 | Trang tự nhận đại diện một tổ chức và có dấu hiệu mạo danh. Kiểm cả miền và ngữ cảnh thương hiệu |
| T03 | Yêu cầu thanh toán phí giả để nhận hàng, giải ngân hoặc mở khóa. Phân biệt bảng giá thông thường |
| T04 | Mời làm nhiệm vụ, tuyển dụng hoặc đầu tư với điều kiện đáng ngờ như phải nạp tiền |
| T05 | Dẫn dụ cài ứng dụng, tệp hoặc cấp quyền bất thường |
| T06 | Hứa thưởng để thúc đẩy thao tác, khai thông tin hoặc chuyển tiền |
| T07 | Dẫn dụ quét mã QR để liên kết hoặc xác thực. Không suy ra nội dung QR chưa giải mã |

4. Một người thứ ba phân xử độc lập, xác nhận lại cả bảy ô, ghi bằng chứng và lý do cho bất đồng trong kho riêng. Hàm `adjudicate` kiểm hai người gán và người phân xử khác nhau trên từng ô, cùng vòng. Callback `verify` phải đối chiếu locator và đoạn trích với snapshot gốc.
5. Báo theo nhãn tỷ lệ đồng thuận, số bất đồng, Cohen’s kappa trên YES/NO/UNKNOWN và số lượng từng giá trị sau phân xử. Nếu không tính được kappa, báo thiếu. Có nhãn dưới 85% thì sửa quy tắc và gán lại vòng mới. Giữ vòng cũ để đối soát. UNKNOWN thành `None`, loại ô đó khỏi loss. Kiểm thử bằng mẫu tổng hợp chỉ xác nhận logic. Chưa có bộ 100 trang được con người phân xử cho M5.
