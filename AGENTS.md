# PhisingLenAI

Không áp dụng skill huấn luyện ML hoặc quy trình của dự án P-031 trong repo này.

Khi thay đổi frontend, backend, train model, agent, RAG, tài liệu hoặc xử lý Git, đọc và áp dụng [skill phisinglenai-workflow](.agents/skills/phisinglenai-workflow/SKILL.md).

- Đặt tên nhánh công việc theo `<type>/<scope>-<description>` như `feature/backend-snapshot-api` hoặc `experiment/ml-model-benchmark`. Dùng loại thay đổi làm tiền tố duy nhất, bỏ mọi tiền tố mặc định của công cụ.
- Báo rõ tên nhánh nguồn và đích cho từng phần trước khi sửa và khi bàn giao.
- Chạy kiểm thử, báo kết quả rồi hỏi và chờ người dùng đồng ý trước khi merge từng nhánh vào `develop`.
- Chỉ đưa `develop` vào `main` sau khi kiểm thử lại bản tích hợp đạt và người dùng duyệt riêng. Không merge nhánh công việc thẳng vào `main`.

Trước khi viết hoặc sửa spec, tra [danh mục theo mảng](docs/specs/README.md) và README của mảng liên quan. Mốc mới dùng `docs/specs/<mảng>/<NNN>-<tên-ngắn>/`, đánh số riêng từng mảng. Truyền đúng `SPECIFY_FEATURE_DIRECTORY` cho Spec Kit và cập nhật mục lục khi thay đổi.

Khi làm ML, theo [mục lục Training](docs/specs/training/README.md), [kế hoạch sáu phase](phisingml/KE_HOACH_TRAIN.md), [thiết kế tập thực nghiệm](docs/DATASETS.md) và [hướng dẫn huấn luyện](phisingml/training/README.md).
