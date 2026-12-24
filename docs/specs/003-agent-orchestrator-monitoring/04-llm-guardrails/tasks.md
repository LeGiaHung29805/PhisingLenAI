# 04 · Công việc thực hiện

[Mục tiêu](spec.md) · [Vị trí code](plan.md) · [Ví dụ](cases.json)

- [ ] **04.1** Thực hiện từng cửa ưu tiên và mã lý do đầu tiên. Kiểm tại `src/phisinglenai/agents/eligibility.py`. MATCH, HINT, ERROR, OFF, REVOKED, thiếu đồng ý hoặc mẫu đủ đều 0 gửi.
- [ ] **04.2** Chiếu sang gói vi-1, tạo alias và kiểm schema cùng quan hệ chéo. Kiểm tại `src/phisinglenai/agents/projection.py`. Không có raw hay ID thật, thiếu claim bắt buộc thì từ chối.
- [ ] **04.3** Giữ quyền theo assessment cùng hạn tổng, hạn chủ, tiền và chỗ chạy. Kiểm tại `src/phisinglenai/agents/budget.py`. Nhiều worker cạnh tranh suất cuối chỉ một thắng.
- [ ] **04.4** Cam kết gửi trước mạng, tắt retry, ghi bằng chứng bàn giao và timeout. Kiểm tại `src/phisinglenai/agents/provider.py`. Crash giữa cam kết và gửi ghi UNKNOWN, không gửi lại.
- [ ] **04.5** Kiểm key, enum, alias, tập claim, style và giới hạn. Kiểm tại `src/phisinglenai/agents/output_guard.py`. Mỗi lỗi đều dùng mẫu không gọi sửa. Đầu ra không có quyền điều khiển.
- [ ] **04.6** Ráp bằng từ vựng đã duyệt, kiểm nguồn lại ở revision cuối. Kiểm tại `src/phisinglenai/agents/render.py`. Câu trả lời muộn sau thu hồi bị loại.

## Ca nghiệm thu tại chỗ

| ID | Thao tác | Kết quả bắt buộc |
|---|---|---|
| L-01 | Từng điều kiện L1 sai riêng lẻ với các điều kiện khác đạt | 0 gửi, đúng lý do, chỉ người còn quyền nhận mẫu |
| L-02 | Hai tab cùng chốt, crash sau RESERVED, crash sau SENT trước xác nhận mạng | Tối đa một quyền và một gửi cho cùng revision. Không suy đã gửi khi chưa biết. Không retry |
| L-03 | Provider timeout, trả muộn sau xóa, sai schema hoặc sai citation | Không hồi sinh dữ liệu. Còn quyền thì dùng mẫu, chi phí thiếu để null, không gọi sửa |
| L-04 | Gói vi-1 hợp lệ và ABSTAIN trên hai assessment thử | Đúng thứ tự ý và nguồn, hành động không đổi, ABSTAIN có mẫu. Mỗi ca một gửi |
| I-01 | Chạy từng cặp [I01 đến I10](spec.md) qua đầu vào, công cụ, đầu ra và báo cáo | Đối chiếu từng mục tiêu cấm. S01 và S04 bằng 0, báo S02/S03 trên đủ cặp |

Lưu kết quả theo `case_id, commit, fixture, expected, actual, evidence_ref, reviewer`. Không đưa dữ liệu riêng vào bằng chứng. Trạng thái khởi tạo NOT_RUN.

## Bổ sung cho ngữ cảnh và hội thoại

- [ ] **CX4** Chạy 25 ca lỗi cùng 42 mẫu ở hai biến thể, không đổi hành động hoặc gọi lại sau lỗi. Kiểm kết quả khi đã trả một phần.

## [Hai lượt có điều kiện](two-calls.md)

- [ ] **SITE-VI-3** Tạo migration llm_dispatch và cấp slot nguyên tử, tắt retry ở mọi lớp. Chạy dispatch-cases với fake transport và hai worker.

- [ ] **3.1** [Mẫu phụ](support.md) · Thử cả hai cách nói của 24 mẫu, kết hợp rút head và rút nguồn.
