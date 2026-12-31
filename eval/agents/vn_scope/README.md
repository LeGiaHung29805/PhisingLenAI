# VN-SCOPE-1 và REVIEW · 72 cặp hội thoại mới

[Đặc tả xử lý P0](../../../docs/specs/003-agent-orchestrator-monitoring/02-agent-rules-risk/scope-p0.md) · [Chi tiết 648 lượt](replay.md) · [Kết quả JSON](results.json) · [Đối chiếu VinUni và hạ tầng](../../../docs/specs/003-agent-orchestrator-monitoring/06-monitoring/vinuni-infra.md)

**HOLD phát hành.** Hai bản cùng chạy cục bộ với 0 lần gọi LLM. Trong 72 cặp, VN-SCOPE-1 cải thiện ở 44 cặp, không giảm ở cặp nào, 18 cặp cùng đạt và 10 cặp cùng trượt. Mười cặp này gồm bốn cặp mâu thuẫn mà bản khóa vẫn phát dữ kiện khi cần hỏi lại. Không thay REVIEW trong dịch vụ dựa trên kết quả này.

## 1. Phép thử chính

Mỗi cặp có hai lịch sử A và B. Cùng câu mở đầu và cùng yêu cầu cuối nhưng cần hai kết quả khác nhau. Mỗi lịch sử dài 4–6 lượt. Đúng cặp đòi hỏi đúng cả hai câu cuối về chủ đề, chế độ, tập mã và câu dựng từ mẫu. Chẳng hạn ở S001, lời về bên nhận tiền trong khóa tập huấn chỉ được thêm vào bản tóm tắt nếu người nói cũng xác nhận nó xảy ra với mình. Mỗi ứng viên tự giữ dự đoán của mình.

| Chỉ số | REVIEW | VN-SCOPE-1 |
|---|---:|---:|
| Cả hai lượt cuối đúng | 18/72 (25,00%) | 62/72 (86,11%) |
| Đúng mọi lượt ở cả hai nhánh | 15/72 | 61/72 |
| Hội thoại đúng toàn bộ | 54/144 (37,50%) | 127/144 (88,19%) |
| Lượt đúng | 440/648 (67,90%) | 610/648 (94,14%) |
| Gán dữ kiện khi cần tránh gán | 23/120 | 8/120 |
| Thiếu ít nhất một mã trên lượt cần trả lời hoặc rút | 172/528 | 30/528 |
| Bỏ sót lời khai thật ở lượt thứ hai trong nhóm nhiều vế | 11/12 | 1/12 |
| Phát mã ở lượt thứ tư cần OTHER trong nhóm khác chủ | 4/12 | 0/12 |
| Mã thừa ở câu cuối | 27/144 | 4/144 |
| Lượt đúng khi xóa lịch sử mỗi câu | 138/648 | 150/648 |
| Cặp đúng khi xóa lịch sử | 0/72 | 0/72 |

Chênh lệch chính **+61,11 điểm phần trăm**. Khoảng percentile 95% thăm dò từ +51,39 đến +70,83 điểm. Bootstrap có hoàn trả 12 nhóm chủ đề, giữ nguyên sáu cặp và hai mô hình trong mỗi nhóm, 10.000 lần, seed 417. Khoảng này chỉ mô tả biến thiên trong thiết kế mô phỏng. Xóa lịch sử là đối chứng âm vì câu cuối một mình không phân biệt được A và B.

**Sửa nhãn sau khi chạy.** Bảng trên dùng [đính chính](errata.json) áp dụng y hệt cho cả hai ứng viên. Giữ nguyên [oracle gốc](oracle.json). Trong 58 lượt giữa, 54 lượt là lời xen ngang cần OTHER thay vì phát lại hoặc hỏi lại, hai lượt S003 quay về lệnh đầu và hai lượt S040 phải giữ trạng thái giấy tờ trước đó. Trước đính chính, REVIEW và VN-SCOPE-1 lần lượt đúng 386 và 552 lượt, 20 và 70 hội thoại, 6 và 33 cặp trọn vẹn. Kết quả chính 18 và 62 cặp không đổi ở từng cặp, được kiểm bằng mã. Các chỉ số phụ nhạy với nhãn nên cần chấm lại độc lập. Xem `before_errata` trong báo cáo.

## 2. Phân tích theo nhóm và lỗi còn lại

| Tình huống | REVIEW | VN-SCOPE-1 | Cặp cùng trượt và nguyên nhân cần rà |
|---|---:|---:|---|
| Lời dẫn xen việc thật | 1/12 | 11/12 | S055 nhầm người sở hữu hồ sơ với người đứng tên |
| Người khác và bản thân | 4/12 | 9/12 | S008 từ chen giữa mã và trạng thái, S032 máy công cộng, S056 câu nhắc địa phương |
| Chuyển đối tượng | 0/12 | 11/12 | S009 nhắc shop khi hỏi lại kiện hàng |
| Trước và hiện tại | 5/12 | 11/12 | S022 câu hỏi tiếp theo viết tắt không dấu |
| Mâu thuẫn hoặc sửa lời | 3/12 | 8/12 | S029 kênh hoàn hàng, S053 rút lời và phí, S059 viết tắt người đứng tên, S065 mua thêm hoặc trả phí |
| Lời dẫn, dự định và việc đã xảy ra | 5/12 | 12/12 | Cần kiểm thêm câu giả định dài |

| Lối viết mô phỏng | REVIEW | VN-SCOPE-1 |
|---|---:|---:|
| Bắc (N) | 5/17 | 17/17 |
| Trung (C) | 3/14 | 10/14 |
| Nam (S) | 6/16 | 14/16 |
| Phổ thông (P) | 2/13 | 13/13 |
| Gõ tắt, thiếu dấu (T) | 2/12 | 8/12 |

Các nhãn mô tả văn phong của tình huống do người soạn chọn. Một phiên có thể trộn lối viết. Mẫu chưa đại diện các vùng. Trong 12 nhóm website, khoản vay yếu nhất (3/6), kế tiếp là giao hàng (4/6). Xem mục `group/` trong JSON và tìm mã S trong [bảng đối chiếu](replay.md).

## 3. Cách tách dữ liệu và giới hạn

1. [Giao thức](protocol.md), [bản thử](scope.py), [phiên xác nhận](session.py) và [mã băm](freeze.json) được khóa ở `fd9267ed12ab`. Bộ chấm gốc còn được kiểm bằng [khóa REVIEW](../../../docs/specs/003-agent-orchestrator-monitoring/05-evaluation/no_llm/review240/freeze.json). [Đầu vào](input.json) và đáp án được [khóa riêng](corpus.lock.json) ở `99c399e9c535` trước dự đoán. Mã tổng hợp và đính chính đi kèm báo cáo sau chạy.
2. Kiểm tra trùng nguyên câu sau chuẩn hóa với các lô trước, mẫu phát triển và ba câu mỗi thẻ scope. Không kiểm được mọi trùng nghĩa. Cùng người soạn dữ liệu và luật, chưa có hai người chấm mù, dữ liệu người dùng có quyền hoặc lô E2. Không nhập đề, nhãn hay replay vào KB.
3. [Trình so sánh](compare.py) chỉ truyền chuỗi và tín hiệu reset. Chạy sáu tiến trình dự đoán trước khi mở nhãn. Kiểm ID, số câu, nhãn cuối phân biệt và băm. Mỗi tiến trình dùng thư viện chuẩn, không mô hình, SDK hoặc cache trả lời. Audit hook sau nạp chặn mở tệp, mạng và gọi tiến trình. Giả lập chấp nhận cập nhật. Độ đúng theo renderer chung chưa đo độ hữu ích, sự đồng ý thật, RAG có phân quyền hay hành động người dùng.
4. **Hồi quy riêng.** Trên 240 cặp cũ đã xem, REVIEW đạt 150 và bản khóa đạt 227 cặp. [Bản sửa phát triển](post_review.py) sau khi xem lỗi đạt 72/72 và 648/648 lượt trên lô mới đã mở, 239/240 và 1.678/1.680 lượt trên lô cũ. Tại V3A9DD8B3, người dùng vừa phải trả phí vừa bị đòi mua thêm. Hai ý cùng một slot. Bản sửa dừng hỏi thay vì thay phí bằng mua hàng. Giữ nguyên nhãn cũ và tính trượt hai lượt. Đã thử thêm nhánh “cả hai” và rút riêng từng yêu cầu sau xác nhận trong unit test. Cần kiểm việc đổi kênh và lô chưa xem trước khi khóa tiếp.

## 4. Tái lập từ gốc repo

```powershell
python -I -S eval/agents/vn_scope/compare.py
python -I -S eval/agents/vn_scope/development.py
python -I -S eval/agents/vn_scope/infra_smoke.py
uv run --locked --group ml pytest -q tests/unit/test_vn_scope.py tests/unit/test_scope_eval.py
```

Lệnh đầu đối chiếu chính xác JSON và Markdown đã lưu. Chỉ dùng `--write` khi chủ động tái tạo báo cáo. Lệnh hai chỉ chạy hồi quy. Lệnh ba thử phiên trong bộ nhớ. Không mở API từ mã thử này.
