# 065 · Tách hiệu ứng query và nhóm lặp

[Kaggle 154162808 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-template-audit-065/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-065.md) · [next_turn](../next_turn/2026-12-23-065-template-audit.md) · [Lộ trình](../specs/training/003-b1-b3-lock/plan.md#lộ-trình-063070)

Phase 5. W25 gốc 84,222% Recall và 1,632% FPR, chia nhóm DOM 83,831% và 1,796%. 218 kiểm thử đạt. Giữ B1 022, B3 016 và ngưỡng 047. Pilot validation, confirmation và test đóng. Chưa xét G2.

Không sửa URL hay fit lại mô hình trong phép ghép query. Cả 327 lỗi đều không có query. Khi loại 279 đối chứng dương và 1 đối chứng âm có query trước khi ghép, còn 2.107 dương và 6.514 âm để tìm đối chứng. 324/327 hàng lỗi có đủ đối chứng, ba hàng mất vùng hỗ trợ. Chỉ diễn giải chênh trong từng phép ghép. Hai phép ghép khác cơ cấu, không phải can thiệp nhân quả.

Ở phép ghép chỉ URL không query, chênh lệch SHAP query_length so với phishing bắt đúng còn −0,014 thay vì −1,009 ở 064. Điểm khối URL trung bình là −0,940 trên lỗi, +2,112 trên phishing bắt đúng và −1,245 trên hợp pháp. Khối HTML lần lượt +0,051, +1,617 và −1,230. Biên LinearSVC tương ứng −0,395, +1,296 và −1,068. Điểm ExtraTrees là 0,326, 0,805 và 0,260. Hai tuyến vẫn cho điểm thấp khi không còn khác biệt về việc có query.

Các cột B3 có chênh lệch âm lớn nhất còn lại gồm external_link_ratio (−0,851), is_suspicious_tld (−0,684) và subdomain_count (−0,463). Cả ba vẫn đứng đầu khi loại mười nhóm lớn nhất. Từ ngữ khẩn cấp ở nhóm lỗi giảm từ 27,16% xuống 15,84% sau khi loại mười nhóm, gần mức 15,64% của phishing bắt đúng. Không xem đây là tín hiệu ổn định xuyên nhóm. SHAP nằm trên thang điểm thô, không phải điểm phần trăm Recall.

Lượt 066 theo lộ trình, kiểm khả năng chuyển nguồn trên dữ liệu phát triển đủ quyền. Báo B1 quốc tế, Việt Nam, B3 và tuyến kết hợp riêng. Kiểm URL gốc, query, miền, thời gian, nội dung và khung DOM giao nhau nếu có HTML. Ưu tiên đối chứng URL không query và kiểm độ ổn định của tỷ lệ liên kết ngoài, đuôi miền và subdomain. Không coi thiếu query do schema là bằng chứng URL thực sự không có query. Giữ riêng nguồn dự phòng cho 069. Không mở test hay confirmation, không suy FPR từ nguồn chỉ có phishing.
