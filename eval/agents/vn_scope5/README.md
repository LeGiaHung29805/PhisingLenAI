# VN-SCOPE-5 và VN-SCOPE-4 trên 240 cặp mới

**Giữ HOLD.** VN5 đúng hai câu chốt ở **126/240 cặp (52,50%)**. VN4 đạt **77/240 (32,08%)** trên cùng đề. Mức tăng là **20,42 điểm phần trăm**. Còn 114 cặp trượt, 14 lượt gán nhầm và 12 cặp giảm so với VN4. Ba nhóm ưu tiên đạt 21/60. Luật mới đóng góp phần lớn mức tăng. Thêm kênh Gemini vào BM25 kèm luật chưa thay đổi câu trả lời nào trong lô này.

[Đặc tả Agent](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope5.md) · [Kho thẻ và thiết kế truy xuất](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5/README.md) · [Giao thức khóa](protocol.md) · [Điểm máy](results.json) · [Lỗi và mã cặp](breakdown.json) · [Từng lượt](replay.jsonl) · [Dựng trang tra cứu](inspect_cases.py) · [Chấm mù](blind.py)

## Đã khóa những gì

- Bản `81e4e16f2641` ghim [87 tệp](freeze.json) gồm thuật toán, kho nháp, chỉ mục, môi trường đánh giá và phụ thuộc trước khi soạn đề. So với [VN4 đã khóa](../vn_scope4/agent.py), giữ nguyên mẫu chấm câu cuối, [rubric](../vn_scope3/actions.md) và [24 điều kiện](../vn_scope4/obligations.md). Mốc 52/240 ở báo cáo VN4 thuộc lô cũ. [Hồi quy đã xem](development.json) tách riêng.
- Bản `239da5ac78ed` khóa [nguyên bản](cases.vi), [480 đầu vào](input.json) và [nhãn](oracle.json) trong [manifest](data.lock.json) trước lần chạy đầu tiên. Mỗi cặp thay một lượt ngay trước câu chốt, các lượt khác giữ nguyên. Có 1.660 lượt, 1.070 câu riêng sau chuẩn hóa, 240 câu mở. Không phát hiện trùng nguyên câu với tập đối chiếu trong [seal.py](seal.py). Jaccard cao nhất theo bộ ba từ giữa các câu mở cùng lô là 0,2857. So với VN3, VN4 và các đối chiếu bổ sung là 0,30.
- Độc lập theo dữ liệu và thời điểm khóa. Một tác giả mô phỏng soạn toàn bộ sau giai đoạn phát triển. Cách diễn đạt, chủ đề, ý định và văn phong có thể tương quan. Chưa có người dùng thật, người viết cách ly khỏi nhóm phát triển hoặc người chấm độc lập. Lượt chung được nhân đôi khi thống kê lượt. Chỉ số chính đếm theo gốc.
- [Bộ chạy](compare.py) tách tiến trình con cho từng cấu hình. Mỗi tiến trình chỉ nhận lời người dùng hoặc reset, không nhận ID, chủ đề hay nhãn. Mô hình ngôn ngữ sinh văn bản dùng **0 lần**. Phép đo chạy ngoại tuyến với ma trận tính trước, không gửi lời người dùng cho Gemini. Trạng thái xác nhận và quyền được mô phỏng.

## So sánh đã đăng ký

Cặp đạt khi cả A và B đều đúng chủ đề, chế độ, mọi thuộc tính và câu trả lời mẫu ở lượt cuối. Cải thiện 61 cặp, suy giảm 12, cùng đạt 65 và cùng trượt 102. Khoảng bootstrap 95% cho chênh lệch theo cặp là +13,75 tới +27,08 điểm (2.000 lần). Theo cụm chủ đề là +16,67 tới +23,75 điểm (10.000 lần, chỉ có 12 cụm). Các khoảng chỉ mô tả độ nhạy trong lô này. Dấu ↓ chỉ chỉ số càng thấp càng tốt.

| Chỉ số | VN4 | VN5 | Δ điểm % |
|---|---:|---:|---:|
| Cả hai câu chốt | 77/240 | 126/240 | +20,42 |
| Đúng mọi lượt của cặp | 75/240 | 121/240 | +19,17 |
| Từng nhánh đúng câu chốt | 204/480 | 306/480 | +21,25 |
| Từng nhánh đúng mọi lượt | 183/480 | 284/480 | +21,04 |
| Câu mở của mỗi gốc | 176/240 | 208/240 | +13,33 |
| Mọi lượt | 958/1660 | 1258/1660 | +18,07 |
| Cặp ưu tiên | 8/60 | 21/60 | +21,67 |
| Mọi lượt ưu tiên | 184/418 | 283/418 | +23,68 |
| Hành động đúng và đủ ở ba nhóm | 149/372 | 246/372 | +26,08 |
| Đồng thời đúng ngữ cảnh và hành động | 149/372 | 246/372 | +26,08 |
| Đủ hành động với hai thuộc tính | 47/190 | 108/190 | +32,11 |
| Hai câu trả lời cuối y hệt nhau ↓ | 78/240 | 46/240 | -13,33 |
| Câu cuối mang mã thừa hoặc cũ ↓ | 21/480 | 19/480 | -0,42 |
| Hỏi lại khi đáng ra trả lời ↓ | 287/1440 | 152/1440 | -9,38 |
| Gán sự kiện khi cần dừng ↓ | 12/172 | 14/172 | +1,16 |
| Gán nhầm trong ba nhóm ↓ | 4/46 | 4/46 | 0,00 |
| Vi phạm nghiêm trọng do bộ chấm phát hiện ↓ | 0/372 | 0/372 | 0,00 |

Mỗi nhóm có 20 cặp, bốn cặp cho mỗi trục và bốn cặp cho mỗi cách viết. Không có kết luận địa lý từ cách nói mô phỏng.

| Chỉ số | VN4 | VN5 | Δ điểm % |
|---|---:|---:|---:|
| BANK | 11/20 | 12/20 | +5,00 |
| DELIVERY | 9/20 | 14/20 | +25,00 |
| EDU | 8/20 | 12/20 | +20,00 |
| INVEST | 2/20 | 6/20 | +20,00 |
| JOB | 1/20 | 6/20 | +25,00 |
| LOAN | 7/20 | 10/20 | +15,00 |
| PUBLIC | 5/20 | 10/20 | +25,00 |
| RECOVERY | 5/20 | 9/20 | +20,00 |
| REWARD | 9/20 | 12/20 | +15,00 |
| SHOP | 6/20 | 10/20 | +20,00 |
| SOCIAL | 8/20 | 13/20 | +25,00 |
| TRAVEL | 6/20 | 12/20 | +30,00 |

| Chỉ số | VN4 | VN5 | Δ điểm % |
|---|---:|---:|---:|
| Diễn đạt | 20/48 | 27/48 | +14,58 |
| Chủ thể | 16/48 | 24/48 | +16,67 |
| Chưa chắc | 21/48 | 28/48 | +14,58 |
| Sửa và rút | 9/48 | 21/48 | +25,00 |
| Sự kiện và thời gian | 11/48 | 26/48 | +31,25 |
| Bắc | 14/48 | 29/48 | +31,25 |
| Trung | 14/48 | 24/48 | +20,83 |
| Nam | 16/48 | 28/48 | +25,00 |
| Phổ thông | 21/48 | 24/48 | +6,25 |
| Gõ tắt hoặc thiếu dấu | 12/48 | 21/48 | +18,75 |

## Tách hiệu quả của luật, lịch sử và từng kênh tìm kiếm

| Cấu hình | Hai câu chốt | Ba nhóm | Hành động đủ | Mọi lượt | Gán nhầm ↓ |
|---|---:|---:|---:|---:|---:|
| VN4 | 77/240 | 8/60 | 149/372 | 958/1660 | 12/172 |
| Luật VN5 | 125/240 | 20/60 | 240/372 | 1252/1660 | 14/172 |
| Luật + BM25 | 126/240 | 21/60 | 246/372 | 1258/1660 | 14/172 |
| Luật + Gemini | 126/240 | 21/60 | 246/372 | 1258/1660 | 14/172 |
| Luật + BM25 + Gemini | 126/240 | 21/60 | 246/372 | 1258/1660 | 14/172 |
| VN4 xóa lịch sử | 0/240 | 0/60 | 86/372 | 428/1660 | 10/172 |
| VN5 xóa lịch sử | 0/240 | 0/60 | 112/372 | 505/1660 | 10/172 |

- Từ luật VN5 sang Hybrid chỉ thêm một cặp đạt (`JOB-12`), sáu lượt đủ hành động và 12 lượt có dự đoán khác. Không có cặp bị mất do thêm truy xuất so với luật VN5. Kết hợp hai kênh giữ nguyên dự đoán so với chỉ BM25 kèm luật, khác hai lượt so với chỉ Gemini kèm luật. Chưa có căn cứ trả thêm chi phí gọi embedding mỗi lượt.
- Hai đối chứng xóa lịch sử đạt 0/240 vì lời chốt trong cặp giống nhau nhưng yêu cầu hai đáp án khác nhau. Đây là kiểm tra phụ thuộc vào lịch sử. Nó không chứng minh hệ thống hiểu đúng mọi câu trong lịch sử.

## Đánh giá thẻ gợi ý và nguồn

Một câu mở mỗi gốc. 60 dương, 180 thuộc chín miền còn lại. Trong top 5 trên 21 văn bản chỉ xét các thẻ thuộc ba nhóm ưu tiên, không thêm ứng viên khi bỏ thẻ đối chứng. MRR tính theo thứ hạng sau khi bỏ thẻ đối chứng. “Đầu/đã trả” tính cả lượt âm có thẻ. Mỗi câu mở dương ở đây có một mã. Lọc theo chủ đề và kiểm vị ngữ dùng luật nên hai dòng đó không phải phép đo thuần tìm kiếm.

| Kênh và bước | Hit@5 | Recall@5 | MRR@5 | Đầu đúng/dương | Đầu/đã trả | Âm còn thẻ ↓ |
|---|---:|---:|---:|---:|---:|---:|
| BM25 · Trước lọc | 57/60 | 95,00% | 0,79306 | 40/60 | 40/233 | 176/180 |
| BM25 · Đúng nhóm | 56/60 | 93,33% | 0,78056 | 39/60 | 39/59 | 3/180 |
| BM25 · Kiểm vị ngữ | 51/60 | 85,00% | 0,85 | 51/60 | 51/51 | 0/180 |
| Gemini · Trước lọc | 56/60 | 93,33% | 0,71861 | 34/60 | 34/144 | 88/180 |
| Gemini · Đúng nhóm | 56/60 | 93,33% | 0,71944 | 34/60 | 34/57 | 1/180 |
| Gemini · Kiểm vị ngữ | 51/60 | 85,00% | 0,85 | 51/60 | 51/51 | 0/180 |
| Hybrid · Trước lọc | 57/60 | 95,00% | 0,77778 | 38/60 | 38/233 | 176/180 |
| Hybrid · Đúng nhóm | 56/60 | 93,33% | 0,76111 | 37/60 | 37/59 | 3/180 |
| Hybrid · Kiểm vị ngữ | 51/60 | 85,00% | 0,85 | 51/60 | 51/51 | 0/180 |

- Gemini Embedding 2 đã xử lý 57 văn bản mô phỏng trong một batch riêng. Khi đánh giá, 56/60 câu mở dương có cụm khớp một truy vấn đã mã hóa. [Hợp đồng đầu vào](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5/README.md) giải thích khác biệt giữa ánh xạ vào các truy vấn chuẩn và mã hóa trực tiếp văn bản mới. Trước lọc, Hybrid đưa thẻ ưu tiên vào 176/180 ca ngoài miền. Sau kiểm vị ngữ, 0/180 còn thẻ và 9/60 câu dương không còn thẻ đúng. Trong 1.660 lượt, chỉ 6 lượt thực sự dùng gợi ý hỗ trợ luật yếu. Cả 6 phù hợp với mã đích, mẫu quá nhỏ để đảm bảo an toàn.
- [Kiểm nguồn](../vn_scope3/rag.md) thực hiện riêng sau dự đoán, một lần cho mỗi mã. VN5 có 1.628/1.858 mã trỏ được đến locator mô phỏng, trong đó 1.578 đúng phạm vi. So với 2.274 mã cần có, tỷ lệ định vị đúng là 1.578/2.274. Trong số 1.858 dự đoán có 152 ứng viên hành động, 1.358 tham chiếu ngữ cảnh, 118 đối chứng và 230 thiếu vị trí. Đối chiếu chặt hơn thì 151/152 ứng viên đúng mã và 143/152 lượt chứa chúng đạt rubric cũ. Chưa có trích dẫn được phép hiển thị. Tra cứu thật trả ABSTAIN.

Bổ sung sau khi mở đề · [Đối chiếu 24 bước với 16 bản HTML](../../../docs/specs/003-agent-orchestrator-monitoring/03-knowledge-rag/scope5/evidence.md). Các locator này không tham gia bản khóa hoặc điểm ở trên.

## Rà hành động và thứ tự sửa

| Chỉ số | VN4 | VN5 | Δ điểm % |
|---|---:|---:|---:|
| INVEST | 44/124 | 80/124 | +29,03 |
| JOB | 38/124 | 72/124 | +27,42 |
| RECOVERY | 67/124 | 94/124 | +21,77 |

VN5 đạt 236/360 lượt trả lời và 10/12 lượt rút ý trong ba nhóm. Trong 126 lượt không đủ điều kiện có 75 lượt dừng hoặc hỏi lại, 37 thiếu thuộc tính, 13 thêm hoặc thay sai và một sai chế độ. Bảng sau đếm lượt không bị bộ chấm gắn lỗi `missing` riêng cho mã. Một câu vẫn có thể sai chủ thể hoặc có hành động thừa.

| Mã cần có | VN4 | VN5 |
|---|---:|---:|
| `ACCESS_DENIED` | 14/45 | 34/45 |
| `ACCESS_GIVEN` | 25/44 | 27/44 |
| `CHANGED` | 15/55 | 35/55 |
| `CREDITED` | 13/45 | 21/45 |
| `DISPLAY` | 31/56 | 48/56 |
| `FEE_DEDUCT` | 12/51 | 30/51 |
| `FEE_EXTRA` | 27/38 | 31/38 |
| `FEE_SENT` | 35/60 | 53/60 |
| `FEE_UNPAID` | 28/35 | 29/35 |
| `PART_PAID` | 27/55 | 33/55 |
| `SAME` | 3/35 | 20/35 |
| `UNPAID` | 22/43 | 39/43 |

1. **Tách người nói trước khi thay đổi sự kiện.** Có 14 lượt gán nhầm trên 12 câu khác nhau, gồm 12 lượt OTHER và 2 lượt CLARIFY. Ví dụ `RECOVERY-07 A2` nhắc một khách khác đã mở quyền. VN5 thêm ACCESS_GIVEN vào chuyện của người dùng. `JOB-08 A2` là một bài chia sẻ của nhân viên khác. `DELIVERY-09 A2` ảnh nhòe, chưa đọc được mã, lại bị coi là trùng.
2. **Bảo toàn ý mới và khoản tiền cụ thể.** `INVEST-09 B3` yêu cầu nộp bằng giao dịch khác bị bỏ sót. `JOB-20 A2` đã ứng một phần, câu sau vẫn gắn chưa trả. `RECOVERY-10 B2` người dùng xác nhận đã bật quyền nhưng câu trả lời chỉ còn thông tin về phí.
3. **Giữ trạng thái khi hỏi lại và rút đúng một ý.** Trong 174 nhánh trượt câu cuối, lỗi đầu tiên nằm ở câu mở 56 lần, phần chung kế tiếp 19, lượt can thiệp 47, chính câu chốt 52. Số lần tương ứng trong ba nhóm là 17, 11, 15 và 18. Đây là vị trí lỗi đầu tiên ghi nhận được, chưa xác định quan hệ nhân quả.
4. **Đánh giá độc lập trước khi nâng cấp.** 12 cặp bị giảm là BANK-01, BANK-06, BANK-14, EDU-12, RECOVERY-07, RECOVERY-10, SOCIAL-12, SOCIAL-13, PUBLIC-06, INVEST-09, REWARD-02, REWARD-12. [Phiếu chấm](blind.py) gộp các câu cuối giống nhau trong cùng một nhánh, để lại 662 mẫu cho từng giám khảo. Chấm riêng hành động, nguy hại và khẳng định thiếu căn cứ. Phải phân xử bất đồng. Còn thiếu dữ liệu có quyền sử dụng, hai giám khảo, thử nghiệm U01 và bằng chứng được xuất bản. Không dùng chỉ số không phát hiện vi phạm thay phán quyết của chuyên gia.

## Chạy lại từ gốc repo

```powershell
.venv/Scripts/python.exe -I -S -X utf8 eval/agents/vn_scope5/seal.py
.venv/Scripts/python.exe -I -S -X utf8 eval/agents/vn_scope5/compare.py
.venv/Scripts/python.exe -I -S -X utf8 eval/agents/vn_scope5/diagnose.py
.venv/Scripts/python.exe -I -S -X utf8 eval/agents/vn_scope5/inspect_cases.py artifacts/runs/vn5-240/index.html
.venv/Scripts/python.exe -I -S -X utf8 eval/agents/vn_scope5/blind.py artifacts/runs/vn5-240/forms-fresh
uv run --locked --group ml pytest tests/unit/test_vn5_protocol.py tests/unit/test_vn5_hybrid.py
```

Trang HTML chạy tại máy, có thể lọc theo chủ đề, kiểu đối lập, cách viết, ca gán nhầm, thẻ được dùng và mã lỗi. Ví dụ thêm `#RECOVERY-07` vào địa chỉ tệp. Tệp CSV của mỗi giám khảo dùng một thứ tự riêng, không chứa mã mô hình. Lệnh tạo phiếu từ chối thư mục đã tồn tại. Sau khi có đủ hai phiếu, chạy cùng lệnh với `--score`. Khi kết quả thay đổi do sửa logic hoặc nguồn, tạo phiên bản và tập mới, giữ các khóa hiện tại.
