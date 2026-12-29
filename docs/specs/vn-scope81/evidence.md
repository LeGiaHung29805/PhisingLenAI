# VN-SCOPE-8.1 · Bổ sung tám bước RAG

[Đặc tả](spec.md) · [Danh mục và vị trí đoạn](../../../src/phisinglenai/agents/vn_scope81/additions.json) · [Bảng đối chiếu khi chấm](../../../eval/agents/vn_scope81/oracle.json) · [Kết quả](../../../eval/agents/vn_scope81/README.md)

Bổ sung sáu snapshot HTML cách ly, 16 liên kết tới đoạn, hai liên kết bắt buộc cho từng bước. Giữ lại 16 bước trực tiếp từ VN8. Toàn bộ 24 bước có nguồn tham khảo, trong đó 19 trực tiếp mức nháp, bốn cần lập luận tổng hợp, một cần xác định điều kiện áp dụng. Chưa có nguồn được duyệt công bố.

## Phạm vi của bằng chứng

| Mã và bước | Mức đánh giá | Bằng chứng và giới hạn |
|---|---|---|
| DISPLAY · compare | Trực tiếp mức nháp | [Công an Thanh Hóa](https://conganthanhhoa.gov.vn/phong-chong-toi-pham/thong-bao-tim-chu-so-huu-phuong-tien/canh-bao-thu-doan-lua-dao-lam-gia-hinh-anh-tin-nhan-chuyen-khoan-thanh-cong-de-lua-dao.html) hướng dẫn kiểm tra tài khoản thật. [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html) nêu hạn chế của số hiển thị trên nền tảng đầu tư. Không suy ra tiền đã đến từ ảnh màn hình. |
| CREDITED · limit | Trực tiếp mức nháp | [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html) cảnh báo việc cho rút ban đầu để gây dựng niềm tin. Không dùng một lần nhận tiền để xác thực yêu cầu đóng tiền tiếp theo. |
| FEE_DEDUCT · terms | Có điều kiện | [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html) khuyến cáo xác minh đơn vị qua kênh chính thức. [MBS](https://www.mbs.com.vn/bieu-phi-khac/) là ví dụ biểu phí phụ thuộc dịch vụ, ngân hàng và thời kỳ. Chưa có thông tin nhận diện tổ chức giao dịch trong đề. Không xác nhận mức phí, tính hợp pháp hay nghĩa vụ thanh toán của người hỏi. |
| FEE_DEDUCT · limit | Tổng hợp | [Cảnh báo về điều kiện rút vốn](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html) nêu tình huống yêu cầu nộp thêm. Tách khoản khấu trừ khỏi yêu cầu chuyển riêng là suy luận của nhóm thiết kế. |
| CHANGED · stop | Trực tiếp mức nháp | [Công an Phú Thọ](https://congan.phutho.gov.vn/article/CANH-GIAC-NGUY-CO-DANH-TRAO-THONG-TIN-TAI-KHOAN-36620-34) nêu cách xác minh khi đổi tài khoản nhận. [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-nup-bong-tuyen-dung-chay-viec-11350.html) hướng dẫn xác minh người nhận và căn cứ khoản thu trong tuyển dụng. |
| SAME · limit | Tổng hợp | [Cảnh báo tuyển dụng](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-nup-bong-tuyen-dung-chay-viec-11350.html) và [cảnh báo thay đổi thông tin thanh toán](https://congan.phutho.gov.vn/article/CANH-GIAC-NGUY-CO-DANH-TRAO-THONG-TIN-TAI-KHOAN-36620-34) cùng hỗ trợ việc kiểm tra độc lập. Kết luận về giới hạn của tài khoản cũ do hệ thống suy ra. |
| FEE_UNPAID · separate | Tổng hợp | [Cảnh báo lừa đảo lần hai](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html) phân biệt tổn thất trước và việc đòi thêm phí. Tách thành hai sự kiện trong bộ nhớ là quyết định của ứng dụng. |
| FEE_SENT · records | Tổng hợp | [Công an Cần Thơ](https://congan.cantho.gov.vn/phong-chong-toi-pham/canh-giac-voi-thu-doan-lua-dao-dau-tu-truc-tuyen-va-chieu-tro-lua-dao-lan-hai-11348.html) hướng dẫn lưu chứng từ. [IC3](https://www.ic3.gov/PSA/2024/PSA240624) liệt kê thông tin giao dịch nên ghi nhận. Tách riêng hai bộ chứng từ là cách tổ chức của ứng dụng. Không áp dụng thủ tục trình báo của Mỹ cho người dùng Việt Nam. |

## Kiểm soát và khả năng tái lập

- Băm HTML sau giải nén, số khối, mã băm khối, chỉ số câu đầu và cuối, băm đoạn và mã hành động nằm trong hồ sơ. Sổ chấm lấy vị trí từ cùng bộ đoạn, kiểm lại chữ bằng từ khóa và băm độc lập. Chưa có người duyệt thứ hai xác nhận mức hỗ trợ ngữ nghĩa.
- Mỗi bước bổ sung cần cả hai liên kết. Mất một liên kết hoặc nguồn bị thu hồi thì ngừng dùng thẻ bị ảnh hưởng. Không chấp nhận hạ từ hai đoạn xuống một đoạn khi chấm. Không thay snapshot ngầm bằng trang hiện hành.
- Bản HTML ở thư mục dữ liệu cục bộ ngoài Git. Nếu bản gốc thay đổi, tạo phiên bản nguồn riêng, so sánh nội dung, duyệt lại phạm vi và khóa trước khi đánh giá.
- Với 1.440 nghĩa vụ ở câu chốt trên đề mới, trần trực tiếp theo phân bố nhãn là 1.140 bước, 240 bước cần tổng hợp và 60 bước cần điều kiện. Có tối đa 240/480 câu chốt đáp ứng tiêu chí trực tiếp cho tất cả bước. Đây là trần tính từ nhãn. Không cộng các con số này vào điểm thực đạt.
