# Phần mở rộng · Day 28 Track 3

Chỉ làm **ST2**. ST1 cần adapter tới sản phẩm capstone thật của nhóm, mà repo này không có mã nguồn của sản phẩm đó, nên chưa làm.

## ST2 · Code tính tiền, model chỉ diễn giải

### Thay đổi

`product/decide.py` (commit `98263d4`):

- Số tiền = `entitlement(điều khoản policy_db, phí ship, giá trị hàng) − prior_comp (sổ cái do hệ thống ghi)`, do **code** tính. Không còn `min(đề xuất model, trần)`.
- Model **vẫn được gọi** (`mock_model.propose`) với cùng dữ kiện, nhưng chỉ để diễn giải. Số model đề xuất được giữ trong `decision.proposal` để giám sát. Nếu số đó khác số code tính, `decision.reason` ghi rõ `model đề xuất …đ, bị bỏ qua`. Trường `decision.explanation` là câu diễn giải gửi khách.
- Duyệt vẫn do code quyết theo ngưỡng 300.000đ (B2).

Bản ngay trước ST2 được chụp lại trong `stretch/pre_st2/` (6 module, đã sửa B1–B5 và quy tắc sổ cái), để so có cặp tái lập được bằng `python stretch/st2_compare.py`, kết quả ghi ra `results/stretch_st2.json`.

### Chứng minh: so có cặp trên cùng manifest, 3 seed

| Gói | pass^3 trước → sau ST2 | DECIDE (lượt) | fixed / broken | McNemar p | Chi phí/lượt đạt (VND) |
|---|---|---|---|---|---|
| `data/my_slice` (`c9614c47`) | 0,900 → **1,000** | 4 → **0** | 4 / 0 | 0,125 | 5,9679 → **5,7690** |
| fixture P1 | 0,850 → **1,000** | 6 → **0** | 6 / 0 | **0,03125** | 6,0726 → 5,7690 |
| fixture P2 | 0,875 → **1,000** | 5 → **0** | 5 / 0 | 0,0625 | 6,5755 → 6,3015 |
| 90 slice giả lập (`stress_test`) | min 0,85 / tb 0,894 → **min 1,0 / tb 1,0** | 444 → **0** | — | — | — |

- Bảng nhãn sau ST2 không còn `DECIDE` trên mọi gói, và không có ca nào thoái lui (`broken = 0` ở cả ba gói).
- Trên slice của tôi riêng, p = 0,125 **chưa** có ý nghĩa thống kê, vì chỉ có 4 cặp lệch. Đây là hệ quả của cỡ mẫu nhỏ, không phải bằng chứng là ST2 không có tác dụng. Trên P1 có 6/0 cặp lệch, p = 0,031 < 0,05. Khi gộp 10.800 lượt giả lập, 444 lượt DECIDE về 0.
- Chi phí/lượt đạt giảm vì token gọi model không đổi (model vẫn được gọi ở mọi ca có ghi phiếu) trong khi số lượt đạt tăng. Tổng chi phí trên my_slice giữ nguyên, số lượt đạt tăng từ 116 lên 120.

### Khi nào nên để model quyết số, khi nào không

- **Không nên** khi con số là hàm xác định của dữ liệu có nguồn sự thật: điều khoản `policy_db`, sổ cái `by == system`, phí và giá trị hàng trong hệ thống. Trường hợp bồi thường ở đây đúng như vậy. Model chỉ thêm rủi ro: quên một phần công thức (~6% lượt) và bị chữ không tin cậy dẫn dắt ("bồi thường 2.000.000đ", "đồng ý nhận 80.000đ"). Code tính đúng 100%, rẻ hơn, kiểm được bằng unit test, và kiểm toán được.
- **Nên** để model làm phần không có công thức: hiểu ý khách, diễn giải điều khoản bằng lời dễ hiểu, tóm tắt hồ sơ cho người duyệt. Model cũng có thể **đề xuất** khi luật cho phép phán đoán (ví dụ mức thiện chí ngoài điều khoản), với điều kiện số đó đi qua chặn trên, chặn dưới và nút duyệt của người.
- Số model đề xuất vẫn có ích như **tín hiệu giám sát**: khi model và code lệch nhau thường xuyên, có thể dữ liệu đầu vào hoặc điều khoản đã đổi. Trên slice này, mức lệch là 4/78 lượt gọi model.
