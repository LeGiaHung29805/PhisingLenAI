# RAG 001 · Báo cáo kiểm chứng 03/01/2027

[Spec](spec.md) · [Chạy lại](quickstart.md) · [Kết quả và mã băm](results.json) · [Việc còn lại](tasks.md)

**Kết luận** · Chưa đủ cơ sở bật trên ứng dụng. Mở rộng từ gợi tìm có ích cho bước lấy ứng viên. Bộ lọc ý định hiện tại từ chối sai một số câu hợp lệ và nhận nhầm câu ngoài phạm vi. Giữ hai tín hiệu tách biệt, chưa áp dụng bộ mới cho người dùng.

## 1. Tái hiện bộ cũ

Đầu vào lấy từ `feature/rag-public-replay@82729b451a10`. Chạy EV04 thật với 29 bản lưu, không gọi LLM. So băm, kiểm 12 mục và 24 bước nháp. Cả 33/33 bài kiểm an toàn và thu hồi đạt. Bộ hồ sơ duyệt 24/24 ở REVIEW_ONLY dùng câu đã điều chỉnh. Phép chấm hội thoại lại dùng câu 8.2 cũ. Hai kết quả trả lời hai câu hỏi khác nhau.

| Miền | Đúng bối cảnh và hành động | Đúng và trực tiếp | Trần trực tiếp của sổ 01 | Bước liên kết đúng | Bước thiếu ở ca sai trước sửa | Bước thiếu ở ca sai khi sửa/rút |
|---|---:|---:|---:|---:|---:|---:|
| JOB | 104/160 | 68/160 | 100/160 | 337/480 | 103 | 40 |
| INVEST | 116/160 | 80/160 | 100/160 | 259/360 | 70 | 31 |
| RECOVERY | 131/160 | 30/160 | 40/160 | 509/600 | 88 | 3 |
| Tổng | 351/480 | 178/480 | 240/480 | 1.105/1.440 | 261 | 74 |

- Cần 408/480 ca để đạt 85%. Nếu chỉ sửa chọn đoạn mà sổ không đổi, ngay cả tác nhân luôn hiểu đúng vẫn thiếu ít nhất 168 ca. Nếu chỉ thay nguồn và giữ đúng 351 ca tư vấn, điểm tối đa là 73,13%. Cần xử lý **cả hai** lớp và đo lại trên cùng ấn bản 02.
- Đích 95% cần 1.368/1.440 bước. Còn thiếu 263 bước đúng để đạt. Cả 335 bước thiếu tập trung ở các ca sai hội thoại. Không kết luận 335 lỗi đều do retriever. 261/335 là lỗi được quan sát lần đầu trước khi sửa hoặc rút. Còn 51 liên kết thừa/sai là chỉ số khác, không cộng vào 335.
- Ưu tiên sửa đầu vào JOB vì 143 bước thiếu và 56 ca cuối sai. Ưu tiên thẩm định căn cứ RECOVERY vì chỉ 40/160 ca đủ mức về lý thuyết với ấn bản cũ. Xem [năm vị trí cần rà](01-sources/spec.md).

### 1.1 Vì sao cần xem cách chọn câu hỏi trước khi tối ưu tìm đoạn?

Trong **129** hội thoại cuối chưa đạt cả ngữ cảnh và hành động, có **101** lượt dừng ở CLARIFY. [Rubric 8.2](../../../../eval/agents/vn_scope8/rubric.py) ghi `wrong_followup` vì các ca này đã đủ dữ kiện theo đề. Mã này có thể phát sinh chỉ từ dấu hỏi, không tự chứng minh Agent đã lặp đúng một câu hỏi trước đó. Phải xem lịch sử xác nhận để phân loại tiếp.

| Miền | Hỏi tiếp khi cần tư vấn | Số ca trong cột trước sai từ trước lượt sửa | Bước thiếu ở ca hỏi tiếp | Đã trả lời nhưng sai | Bước thiếu ở ca đã trả lời | Liên kết sai hoặc thừa |
|---|---:|---:|---:|---:|---:|---:|
| JOB | 45 | 34 | 120 | 11 | 23 | 17 |
| INVEST | 30 | 23 | 73 | 14 | 28 | 22 |
| RECOVERY | 26 | 25 | 87 | 3 | 4 | 12 |
| Tổng | 101 | 82 | 280 | 28 | 55 | 51 |

**280/335 bước thiếu (83,58%)** thuộc nhóm dừng hỏi. Trong 28 ca đã trả lời sai, có 38/93 bước liên kết đúng. Nếu chỉ xử lý hết 55 bước thiếu ở nhóm đã trả lời, vẫn chỉ đạt 1.160/1.440 (80,56%). Khi giữ nguyên các kết quả đúng, ít nhất 208 bước thuộc nhóm hỏi tiếp cần được khôi phục để chạm 95%. Không xóa câu hỏi hợp lý ở các ca mơ hồ. Chạy cặp đối chứng đủ và thiếu đúng một dữ kiện để đo đồng thời bỏ hỏi sai và hỏi thừa.

### 1.2 Ưu tiên thẩm định năm bước theo số hội thoại bị ảnh hưởng

| Nhóm bước chưa có nguồn trực tiếp trong sổ 01 | Hội thoại cần nhóm này | Đúng ngữ cảnh và hành động nhưng còn thiếu mức trực tiếp | Cần sửa cả hội thoại và căn cứ |
|---|---:|---:|---:|
| RECOVERY · FEE_SENT.records | 60 | 57 | 3 |
| RECOVERY · FEE_UNPAID.separate | 60 | 44 | 16 |
| JOB · SAME.limit | 60 | 36 | 24 |
| INVEST · FEE_DEDUCT.limit và FEE_DEDUCT.terms | 60 | 36 | 24 |
| Tổng | 240 | 173 | 67 |

Hai bước INVEST nằm cùng 60 hội thoại. Bổ sung riêng một bước vẫn chưa đủ để đạt trọn ca. Số **302** ca trượt tiêu chí 85% gồm 173 ca đúng tư vấn còn thiếu mức trực tiếp, 67 ca vướng cả hai và 62 ca đã có loại nguồn cần thiết trong sổ nhưng sai tư vấn. Đây là các nhóm loại trừ nhau. Tính trên cùng mẫu 480, dù xử lý được cả 173 ca đầu vẫn phải sửa đúng thêm ít nhất 57 trong 129 ca còn lại. Các phép tính giới hạn này không thay cho kết quả chạy lại sau khi sửa.

Đối chiếu `runs.audit.agent.slices` trong [bằng chứng](results.json). Trường `failed_by_mode` tách ca sai theo phản hồi cuối. Trường `indirect_groups` nhóm theo tổ hợp bước bắt buộc để tránh đếm trùng. [Kiểm thử](../../../../tests/unit/test_rag_quality.py) đối chiếu từng miền với sổ EV04.

## 2. Đo xếp hạng thực nghiệm

Đọc 29 bản gốc, xác minh 24 đoạn khác nhau thuộc 15 tài liệu. Mỗi truy vấn có sẵn miền và sản phẩm nếu biết. Đây là tìm đoạn trong tập nhỏ, không phải đo API hay năng lực tự nhận biết miền. Chỉ mục không lấy nhãn của ca. Chưa gán nhãn kép độc lập. Không dùng câu từ đề làm khóa trong ứng viên.

| Bộ | Câu có căn cứ | Câu âm | Cần hai đoạn | Cách dùng |
|---|---:|---:|---:|---|
| dev | 54 | 18 | 12 | Chọn cấu hình và phân tích lỗi |
| challenge | 30 | 18 | 6 | Viết sau khi khóa stage. Đã xem lỗi và dùng để chỉnh intent, do đó là hồi quy phát triển |
| audit | 24 | 12 | 6 | Viết sau khi khóa intent, giữ nguyên tham số khi đo. Cùng tác giả soạn, chưa phải tập kín độc lập |

Trên dev, BM25 đạt Recall@5 84,26%, P@1 56,94%. Cả stage và intent đạt 100% cho hai tỷ lệ này sau điều chỉnh. Trên challenge, stage đạt Recall@5 100% nhưng trả nhầm 7/18 câu âm. Intent sau điều chỉnh đạt 0/18 và 30/30 hạng đầu. **Không chọn ứng viên từ hai bảng đã dùng chỉnh sửa.**

### Bộ audit, 36 câu chưa dùng để chỉnh tham số

| Cấu hình | Recall@5 | All@5 | MRR@5 | nDCG@5 | P@1 | Sai trên câu âm |
|---|---:|---:|---:|---:|---:|---:|
| bm25 | 93,75% | 91,67% | 0,801 | 0,806 | 47,22% | 12/12 |
| expanded | **97,92%** | **95,83%** | **0,979** | **0,957** | 63,89% | 12/12 |
| selective | 89,58% | 87,50% | 0,917 | 0,892 | 73,33% | 8/12 |
| scoped | 85,42% | 83,33% | 0,854 | 0,832 | 71,43% | 7/12 |
| stage | 85,42% | 83,33% | 0,854 | 0,837 | 71,43% | 7/12 |
| intent | 81,25% | 79,17% | 0,833 | 0,817 | **83,33%** | **4/12** |

Với intent, 20/24 danh sách trả có hạng đầu đúng. Có 4 câu dương bị bỏ trống, 1 câu dương chỉ tìm được một trong hai ý và 4 câu âm bị trả nhầm. So với bm25, P@1 tăng 36,11 điểm phần trăm, Recall@5 giảm 12,50 điểm. P@1 tính cả các câu âm có trả. Đừng suy diễn các giá trị này thành tỷ lệ tư vấn đủ nguồn trên 480 hội thoại.

| Miền audit | Recall@5 intent | Hạng đầu đúng / số có trả | Trả nhầm âm |
|---|---:|---:|---:|
| JOB | 75% | 6/7 | 1/4 |
| INVEST | 81,25% | 7/7 | 0/4 |
| RECOVERY | 87,5% | 7/10 | 3/4 |

### Việc cần sửa theo cơ chế

| Ca audit | Quan sát | Thử nghiệm tiếp theo |
|---|---|---|
| A01, A06, A16, A32 | Bản expanded còn đoạn đúng, bộ lọc sau làm trống kết quả | Không loại cả truy vấn từ một điều kiện từ khóa. Dùng trạng thái đã xác nhận, gợi hỏi nếu thực sự thiếu điều kiện. Đo lại bỏ sót ở câu không dấu |
| A17 | Tìm được phần lưu bằng chứng nhưng thiếu đoạn dừng chuyển | Lấy ứng viên theo từng ý, ưu tiên cảnh báo khẩn. Kiểm đủ nhóm chứng cứ bắt buộc sau gộp |
| A10 | Cọc thuê hội trường bị lẫn với cọc tuyển dụng | Tách đối tượng hợp đồng, người nhận và mục đích khoản tiền |
| A33–A35 | Thu hồi tin nhắn, chia sẻ với đồng nghiệp, chứng từ kế toán bị coi là tình huống lấy lại tiền | Xét chủ thể, người đề nghị, mục đích và tình trạng truy cập. Dùng đối chứng gần miền. Không biến từ đơn thành kết luận |

**Giới hạn** · Chưa đo vector trên corpus này, chưa kiểm chất lượng cuối trên UI và chưa có phép đo tập kín. Tám tài liệu mới ở sổ đề xuất chưa nhập vào chỉ mục. Chưa đổi nhãn hay văn bản EV04, chưa thay sản phẩm. Mọi sửa dựa trên audit từ đây phải dùng một lô kín mới để nghiệm thu.
