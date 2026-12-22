# 063 · Phân tích thiếu liên kết

[Kaggle 154153159 v1](https://www.kaggle.com/code/thomastedison/phisinglenai-link-diagnosis-063/versions/1) COMPLETE · [Báo cáo](../../reports/kaggle-063.md) · [rut_kinh_nghiem](../rut_kinh_nghiem/2026-12-23-063-link-diagnosis.md) · [Lộ trình](../specs/training/003-b1-b3-lock/plan.md#lộ-trình-063070)

Phase 5. Tái hiện ba đối chứng 062. W25 phân khoảng và tỷ lệ tách thiếu 84,775% Recall và 1,535% FPR. 208 kiểm thử đạt. Giữ B1 022, B3 016 và ngưỡng 047. Pilot validation, confirmation và test đóng. Chưa xét G2.

**Thiếu liên kết vẫn liên quan đến nhãn phishing sau khi kiểm soát cấu trúc và các dấu hiệu HTML thiếu.** Trong 1.577 trang không có đích hữu dụng, 854 trang có ít nhất một dấu hiệu cần kiểm tra và 723 trang không có các dấu hiệu này. Không thể đếm chính xác lỗi thu thập từ bản tĩnh. Không loại 854 hàng hay tự gán nhãn cho 723 hàng.

Lượt 064 theo lộ trình, kiểm 327 hàng lỗi chung 051 thuộc 206 nhóm. Đối chiếu với phishing bắt đúng và trang hợp pháp có cấu trúc tương tự. Tách không có thẻ a, thiếu đích và có đích, kiểm hai cờ chuyển hướng đã có, form, thương hiệu và khoảng cách tới ngưỡng. Đếm giao với 723 hàng ít dấu hiệu trước khi suy rộng. Không chọn mẫu fit theo lỗi, không tự sửa nhãn. Để kiểm trùng giao diện cho 065.
