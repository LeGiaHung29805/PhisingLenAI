# PhisingLenAI

Không áp dụng skill huấn luyện ML hoặc quy trình của dự án P-031 trong repo này.

Khi thay đổi frontend, backend, train model, agent, RAG, tài liệu hoặc xử lý Git, đọc và áp dụng [skill phisinglenai-workflow](.agents/skills/phisinglenai-workflow/SKILL.md).

- Đặt tên nhánh công việc theo `<type>/<scope>-<description>` như `feature/backend-snapshot-api` hoặc `experiment/ml-model-benchmark`. Dùng loại thay đổi làm tiền tố duy nhất, bỏ mọi tiền tố mặc định của công cụ.
- Báo rõ tên nhánh nguồn và đích cho từng phần trước khi sửa và khi bàn giao.
- Với nhánh train ML, sau mỗi lượt kiểm thử và push lên chính nhánh đó. Người dùng đã duyệt trước việc merge vào `develop` khi mô hình mục tiêu đạt recall ≥ 80% và FPR < 2% theo spec, kiểm thử và CI bắt buộc đạt. Xem mục 3 của skill. Giữ test cuối đóng.
- Với các nhánh khác, chạy kiểm thử, báo kết quả rồi hỏi và chờ người dùng đồng ý trước khi merge từng nhánh vào `develop`.
- Chỉ đưa `develop` vào `main` sau khi kiểm thử lại bản tích hợp đạt và người dùng duyệt riêng. Không merge nhánh công việc thẳng vào `main`.

Khi làm ML, theo [kế hoạch sáu phase](phisingml/KE_HOACH_TRAIN.md), [thiết kế tập thực nghiệm](docs/DATASETS.md) và [hướng dẫn huấn luyện](phisingml/training/README.md).

Trước mỗi lượt ML kể cả kiểm toán, đọc toàn bộ [nhật ký](docs/next_turn/README.md) và [bài học](docs/rut_kinh_nghiem/README.md), gồm các tệp từng lượt và [sổ rủi ro](docs/rut_kinh_nghiem/TONG_HOP.md). Đối chiếu với spec, plan, tasks trong [Training](docs/specs/training/README.md). Ghi vào plan bài học áp dụng, cảnh báo còn mở và cách kiểm chứng. Thiếu bản ghi thì tra Git và nêu phần chưa xác minh.

Chạy `python -m phisingml.training.history_082 --check` trước và sau lượt. Với mô hình, áp dụng [kiểm tra chống leakage](phisingml/training/README.md#kiểm-tra-chống-leakage) trước fit và trước chấm held. Dừng khi giao hàng, giao nhóm hoặc thiếu bằng chứng ngưỡng. Đổi nhóm phải chia lại và chọn lại ngưỡng trong fold. Không dùng số đo lịch sử bị giao để nghiệm thu hay tự merge. Giữ test đóng. Sau mỗi lượt cập nhật cả hai nhật ký, sổ rủi ro khi có thay đổi và bằng chứng trong tasks.
