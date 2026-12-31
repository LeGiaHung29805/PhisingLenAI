# PhisingLenAI

## Phạm vi làm việc

Chỉ làm việc trong thư mục gốc của dự án được yêu cầu và các thư mục con tương ứng. Trước khi sửa, kiểm tra đường dẫn tuyệt đối, gốc Git và nhánh đang dùng. Với PhisingLenAI, dùng đúng thư mục PhisingLenAI hiện có. Không tạo bản sao, worktree hoặc thư mục phụ ngang cấp. Đặt kết quả tạm trong thư mục được Git bỏ qua bên trong dự án. Nếu cần chuyển dự án, xác nhận đúng gốc dự án đích và đọc hướng dẫn ở đó trước khi làm. Giữ nguyên các thay đổi dở dang và dữ liệu riêng.

Không áp dụng skill huấn luyện ML hoặc quy trình của dự án P-031 trong repo này.

Khi thay đổi frontend, backend, train model, agent, RAG, tài liệu hoặc xử lý Git, đọc và áp dụng [skill phisinglenai-workflow](.agents/skills/phisinglenai-workflow/SKILL.md).

- Đặt tên nhánh công việc theo `<type>/<scope>-<description>` như `feature/backend-snapshot-api` hoặc `experiment/ml-model-benchmark`. Dùng loại thay đổi làm tiền tố duy nhất, bỏ mọi tiền tố mặc định của công cụ.
- Báo rõ tên nhánh nguồn và đích cho từng phần trước khi sửa và khi bàn giao.
- Với nhánh train ML, sau mỗi lượt kiểm thử và push lên chính nhánh đó. Người dùng đã duyệt trước việc merge vào `develop` khi mô hình mục tiêu đạt recall ≥ 80% và FPR < 2% theo spec, kiểm thử và CI bắt buộc đạt. Xem mục 3 của skill. Giữ test cuối đóng.
- Với các nhánh khác, chạy kiểm thử, báo kết quả rồi hỏi và chờ người dùng đồng ý trước khi merge từng nhánh vào `develop`.
- Chỉ đưa `develop` vào `main` sau khi kiểm thử lại bản tích hợp đạt và người dùng duyệt riêng. Không merge nhánh công việc thẳng vào `main`.

Trước khi viết hoặc sửa spec, tra [danh mục theo mảng](docs/specs/README.md) và README của mảng liên quan. Mốc mới dùng `docs/specs/<mảng>/<NNN>-<tên-ngắn>/`, đánh số riêng từng mảng. Truyền đúng `SPECIFY_FEATURE_DIRECTORY` cho Spec Kit và cập nhật mục lục khi thay đổi.

Khi làm ML, theo [kế hoạch sáu phase](phisingml/KE_HOACH_TRAIN.md), [thiết kế tập thực nghiệm](docs/DATASETS.md) và [hướng dẫn huấn luyện](phisingml/training/README.md).

Trước khi train tiếp, đọc [nhật ký lượt trước](docs/next_turn/README.md), [bài học](docs/rut_kinh_nghiem/README.md) và spec, plan, tasks của mốc trong [Training](docs/specs/training/README.md). Sau mỗi lượt, cập nhật hai nhật ký và bằng chứng trong task tương ứng.
