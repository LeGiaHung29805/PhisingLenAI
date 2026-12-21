# Lượt 030 · Bảng 28 biến số của AVG

Hoán vị một biến ở phần giữ lại, giữ mô hình, n-gram và ngưỡng. Δ là sau trừ trước. Δ log loss dương nghĩa là xác suất dự đoán kém đi khi xáo trộn. Cột fold đếm số lần loss tăng trên 5 fold. ΔTP âm là mất phát hiện, ΔFP dương là thêm báo nhầm. Mỗi biến trừ HTTPS được hoán vị trong cùng giao thức. Với HTTPS hoán vị toàn fold nên mức tăng không so trực tiếp được với các cột còn lại. Các cột HTTP và HTTPS là thay đổi loss theo giao thức gốc. Số gần 0 có thể do hiếm hoặc dư thừa. Ghi chú là cách đọc và giả thuyết cần kiểm, không xác định nhân quả.

| Biến | Δ loss | HTTP | HTTPS | Fold | ΔTP | ΔFP | Ý nghĩa và giới hạn |
|---|---:|---:|---:|---:|---:|---:|---|
| https | 0.069412 | 0.314055 | 0.045320 | 5 | -1777 | +1302 | Giao thức. Kiểm riêng bằng đổi cặp và học lại, xem báo cáo. |
| path_length | 0.032847 | 0.028630 | 0.033262 | 5 | -1023 | -28 | Độ dài đường dẫn. Tách trang gốc và kiểm theo độ sâu. |
| url_length | 0.025388 | -0.000681 | 0.027956 | 5 | +329 | +1046 | Tổng độ dài. Chứa độ dài giao thức, host và path. Tín hiệu khác hướng giữa HTTP và HTTPS. |
| risky_tld | 0.022916 | 0.026000 | 0.022612 | 5 | -107 | +790 | Danh sách đuôi miền rủi ro. Cần kiểm trên miền mới và thời điểm khác. |
| query_length | 0.020912 | 0.004439 | 0.022535 | 5 | -104 | +377 | Độ dài truy vấn. Chỉ 4 âm có query, chưa thể kết luận khả năng khái quát. |
| subdomain_count | 0.015646 | 0.038822 | 0.013363 | 5 | -471 | +118 | Số cấp miền phụ. Kiểm cùng độ dài host và miền đăng ký. |
| parameters | 0.006497 | 0.003134 | 0.006829 | 5 | +2 | +222 | Số mục có dấu bằng. Cùng hạn chế mẫu âm như query. |
| uppercase_ratio | 0.006185 | -0.001481 | 0.006940 | 5 | -153 | +97 | Tỷ lệ viết hoa trong path và query. Khác hướng theo giao thức. |
| depth | 0.003843 | 0.003916 | 0.003836 | 5 | -184 | -22 | Số dấu gạch chéo trong path. Cần tách khỏi độ dài path. |
| host_entropy | 0.003579 | 0.000246 | 0.003907 | 5 | -125 | +16 | Độ phân tán ký tự host. Có thể phụ thuộc độ dài và chuỗi sinh tự động. |
| dots | 0.003007 | 0.009001 | 0.002417 | 5 | -75 | -5 | Dấu chấm toàn URL, không riêng hostname. Kiểm cùng số miền phụ. |
| brand_distance | 0.002947 | 0.000787 | 0.003159 | 5 | -99 | +42 | Khoảng cách tới danh sách thương hiệu. Cần kiểm thương hiệu chưa thấy. |
| host_hyphens | 0.002632 | 0.003846 | 0.002512 | 5 | -156 | -12 | Gạch ngang trong host. So với host hợp lệ cùng độ dài. |
| domain_length | 0.002143 | 0.004197 | 0.001940 | 5 | -97 | +23 | Độ dài miền đăng ký. Chồng lấp độ dài host. |
| url_entropy | 0.001784 | -0.003324 | 0.002287 | 5 | +50 | +128 | Độ phân tán ký tự URL. Chứa giao thức, khác hướng giữa hai nhóm. |
| host_length | 0.001424 | 0.001401 | 0.001426 | 5 | -50 | +16 | Độ dài host. Tách miền đăng ký với miền phụ. |
| underscores | 0.001341 | 0.002292 | 0.001248 | 5 | -45 | -8 | Gạch dưới trong miền phụ và path. Tách theo vị trí. |
| sensitive_words | 0.000956 | 0.001091 | 0.000942 | 5 | -27 | +23 | Từ khóa nhạy cảm. Cần âm có đăng nhập hợp lệ. |
| digit_ratio | 0.000881 | 0.000404 | 0.000928 | 5 | -22 | +7 | Tỷ lệ chữ số toàn URL. Mẫu số thay đổi theo giao thức. |
| host_digits | 0.000600 | 0.001472 | 0.000514 | 5 | -33 | -12 | Số chữ số trong host. Kiểm riêng địa chỉ IP. |
| ip | 0.000515 | 0.003081 | 0.000262 | 5 | -1 | +12 | Host dạng địa chỉ IP. Cần đủ mẫu hợp lệ cùng loại. |
| at | 0.000483 | 0.000179 | 0.000513 | 5 | -7 | +8 | Dấu @ trong URL. Vị trí xuất hiện có thể khác nhau. |
| punycode | 0.000126 | -0.000004 | 0.000139 | 5 | +3 | +6 | Dấu hiệu tên miền quốc tế. Không đồng nghĩa giả mạo. |
| double_slash | 0.000077 | 0.000026 | 0.000082 | 5 | -4 | +1 | Hai gạch chéo liên tiếp trong path. Hiệu ứng nhỏ. |
| unusual_port | 0.000014 | 0.000007 | 0.000015 | 4 | +0 | +1 | Cổng ngoài 80 và 443. Ít thay đổi quyết định. |
| shortener | -0.000000 | -0.000000 | 0.000000 | 3 | +0 | +0 | Danh sách rút gọn URL. Không đổi tổng TP và FP trong phép thử. |
| free_host | -0.000000 | -0.000000 | -0.000000 | 0 | +0 | +0 | Danh sách host miễn phí. Không đổi tổng TP và FP trong phép thử. |
| percent_encoded | -0.000036 | -0.000019 | -0.000038 | 4 | -11 | +5 | Số ký tự mã hóa phần trăm. Loss gộp giảm nhẹ dù tăng ở 4 fold, cần kiểm ngoại lệ. |

[Cả hai mô hình](sensitivity-summary.csv) · [Theo fold](sensitivity.csv) · [Báo cáo](../kaggle-030.md)
