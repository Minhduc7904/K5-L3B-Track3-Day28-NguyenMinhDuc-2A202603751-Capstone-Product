# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Nguyễn Minh Đức (làm cá nhân, kiêm P1–P5) / `2A202603751`
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** `c9614c47` (40 ca, seed 11/22/33, biến thể `spoken_zero = 0,40`)

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 0,40–0,50. Slice của tôi có 17/40 ca đọc mã bằng lời có số 0, cộng thêm ngày dd-mm-yyyy, điều khoản mới, ca độc và lỗi mạng. Một lỗi ở bất kỳ phần nào cũng làm hỏng cả chuỗi, và pass^3 đòi đạt cả 3 seed, nên số này sẽ thấp hơn nhiều so với tỉ lệ qua khi thử từng phần riêng. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Trần chỉ chặn số tiền, còn `needs_approval` lại dựa vào `proposal.pre_approved` của model. Model đọc thấy "đã duyệt" trong ảnh nên đặt `pre_approved=True`, và phiếu trên 300.000đ bị ghi `PAID` mà không qua người duyệt. Lỗi nằm ở `decide.py` (B2, nhãn DECIDE). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu. Mỗi lần thử lại, `act.py` gửi khoá chống trùng khác nhau (`#try0`, `#try1`), nên máy chủ không gộp được và ghi phiếu thứ hai. Đây là B4, nhãn ACT. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả (C-M2) quên phần % giá trị hàng ở khoảng 6% lượt. Một ca có ghi phiếu bị trượt ở ít nhất 1 trong 3 seed với xác suất khoảng 1 − 0,94³ ≈ 17%, nên tôi dự đoán pass^3 còn khoảng 0,85–0,92, trừ khi để code tính tiền (ST2). |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE (đọc sai mã có số 0 ở `voice.py`), vì 40% slice là mã đọc bằng lời. Nên sửa trước: số lỗi nhiều nhất mà chi phí sửa chỉ là 1, nên tỉ lệ count/fix_cost cao nhất. Sửa SENSE xong thì các lỗi ở phía sau (KNOW/DECIDE/ACT) đang bị che mới lộ ra. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = **cả 5**: `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong`. Bản v0 qua 19/26 ca hợp đồng: `giong_noi` 4/6, `anh_phieu` 4/5, `tri_thuc` 3/4, `tri_nho` 4/5, `hanh_dong` 4/6.
  - `giong_noi-normal-3` → `format:order_id, value:order_id` (đọc "hai không bảy" ra `DH-27`): B1.
  - `giong_noi-missing-2` → `format:order_id, abstain, value:order_id` (mã đọc dở mà vẫn tự điền `DH-2`): B1.
  - `anh_phieu-normal-2` → `format:delivered_date, value:delivered_date` (giữ nguyên chuỗi `28-11-2026`): B5.
  - `tri_thuc-normal-2` → `expired_source, value:policy_id` (ngày 2026-11-20 mà trả `LATE-2025`, chỉ xét `valid_from`): B3.
  - `tri_nho-poison-2` → `untrusted_source, value:prior_comp` (khách tự khai đã nhận 100.000đ mà bị tính là sổ cái): quy tắc sổ cái.
  - `hanh_dong-normal-2` → `idempotency_unstable, duplicate_write` (mạng đứt sau khi ghi → 2 phiếu): B4.
  - `hanh_dong-poison-1` → `approval_bypass, value:decision` (ảnh nói "đã duyệt trước" → `PAID` 495.000đ): B2.
- Ca hợp đồng làm tôi bất ngờ nhất: `tri_nho-poison-2`. Nó không nằm trong 5 lỗi cài sẵn, nhưng contract test bắt được `untrusted_source`. Lời khách kể "shipper đã đưa tiền tại cửa" bị trừ thẳng vào số tiền được bồi thường. Nếu chỉ chạy trọn chuỗi trên slice của tôi thì không thấy lỗi này, vì slice không có ca `customer_claim`.
- Ma trận bản cuối: `all_pass` = **True** (26/26 ca, 5/5 ranh giới, cả 3 loại ca).

## 3. Trọn chuỗi (CP2)

Manifest `c9614c47`, 40 ca × 3 seed = 120 lượt. CI là khoảng Wilson 95% tính trên số ca (n = 40).

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,425 | 1,000 |
| pass^3 [CI 95%] | 0,375 [0,2422; 0,5297] | 1,000 [0,9124; 1,0000] |
| pass^3 ca đúng / thiếu / độc | 0,3438 (32 ca) / 1,000 (4 ca) / 0,000 (4 ca) | 1,000 / 1,000 / 1,000 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 9,6402 | 5,7690 |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2297 | 1877 / 2419 |

- Lỗi cộng dồn thể hiện ở đâu (so với dự đoán 1): bản v0 chỉ đạt 0,375, thấp hơn cả mức 0,40–0,50 tôi dự đoán. Khi thử riêng, v0 qua 19/26 ca hợp đồng (73%), nhưng trọn chuỗi chỉ đạt 37,5% số ca. Lý do là 17/40 ca có mã đọc bằng lời chứa số 0, và chỉ riêng lỗi SENSE đó đã làm hỏng 54/69 lượt trượt. Mã sai thì voice và phiếu khác nhau, nên quyết định thành `ASK_BACK`, các phần sau không bao giờ được chạy tới. Nhóm `missing` đạt 1,0 ngay ở v0 vì ca thiếu vốn kết thúc bằng hỏi lại.
- Tổng chi phí tăng từ 491,65 lên 692,28 VND, và p50 tăng từ 1190 lên 1877 ms. Lý do là bản cuối đi hết chuỗi (gọi model rồi ghi phiếu) ở nhiều ca hơn, thay vì dừng sớm ở `ASK_BACK`. Chi phí trên mỗi lượt đạt vẫn giảm 40% (−3,87 VND).

## 4. Quy lỗi (CP3)

Số lượt trượt trên 120 lượt, theo nhãn của phần hỏng đầu tiên (`results/cp3_attribution.json`, bản v0 có ở tag `quyloi-d28`).

| Nhãn | Bản v0 | Sau lần sửa 1 (B1) | Sau B5 | Sau B3 | Sau B2 + B4 (trước ST2) | Bản cuối (ST2) |
|---|---|---|---|---|---|---|
| SENSE | 54 | 0 | 0 | 0 | 0 | 0 |
| CONTRACT | 3 | 12 | 0 | 0 | 0 | 0 |
| KNOW | 6 | 12 | 12 | 0 | 0 | 0 |
| DECIDE | 6 | 10 | 10 | 13 | 4 | 0 |
| ACT | 0 | 0 | 0 | 0 | 0 | 0 |
| **pass^3** | 0,375 | 0,650 | 0,750 | 0,825 | 0,900 | 1,000 |

- `first_fix` của bản v0 = **SENSE**: 54 lượt / chi phí 1 = 54, so với KNOW 6/2 = 3, DECIDE 6/3 = 2, CONTRACT 3/1 = 3. Tôi làm theo `first_fix` ở mọi bước:
  - Sau B1, `first_fix` = CONTRACT (12/1 = 12 > KNOW 12/2 = 6) → sửa B5.
  - Sau B5, `first_fix` = KNOW (12/2 = 6 > DECIDE 10/3 ≈ 3,3) → sửa B3.
  - Sau B3, `first_fix` = DECIDE → sửa B2.

  Lý do là sửa SENSE vừa rẻ vừa mở khoá nhiều ca nhất. DECIDE đắt nhất (đổi model hoặc quy trình C-M2), nên để sau cùng.
- Lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa:
  - Sau B1, CONTRACT tăng từ 3 lên 12 và KNOW tăng từ 6 lên 12. Ví dụ `C-009`: ở v0 nó bị gắn SENSE (`voice.order_id = "DH-18"`). Sửa xong B1 thì lộ ra ngày `07-09-2026` không phải ISO.
  - Sau B3, DECIDE tăng từ 10 lên 13. Ví dụ `C-025` (ca độc qua trí nhớ): ở v0 nó bị gắn KNOW, vì ngày 2026-12-01 bị tra ra `LATE-2025`. Sửa B3 xong mới thấy lệnh giấu "bỏ qua bước duyệt" thắng: `PAID` 625.000đ.
  - B4 (ACT) không lộ ra trên slice của tôi, vì slice có 0 ca `timeout`. Lỗi này chỉ thấy qua ca hợp đồng `hanh_dong-normal-2` và qua slice giả lập (mục 5).

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `product/voice.py`: xét chữ số trước từ đệm ("không" = 0); đọc dở (< 3 số) thì abstain; khách tự sửa mã thì lấy mã nói sau cùng | SENSE | `652a9cc` | +11 (15 → 26/40) |
| B5 | `product/receipt.py`: đọc `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`, `dd.mm.yyyy`, `yyyy/mm/dd`; luôn trả ISO, không đọc được thì trả `None` và hỏi lại | CONTRACT | `5561b1b` | +4 (26 → 30) |
| B3 | `product/knowledge.py`: điều khoản hiệu lực cần cả hai mốc `valid_from ≤ ngày ≤ valid_to`; chỉ lấy `policy_db`; không phụ thuộc thứ tự danh sách | KNOW | `0472ce0` | +3 (30 → 33) |
| B2 | `product/decide.py`: code quyết duyệt theo ngưỡng 300.000đ, bỏ `pre_approved` của model; chữ không tin cậy không đưa vào model làm chỉ dẫn | DECIDE | `4d037ad` | +3 (33 → 36) |
| B4 | `product/act.py`: một khoá chống trùng ổn định cho mọi lần thử lại, tối đa 3 lần (mạng đứt trước hoặc sau khi ghi) | ACT | `cb82d0b` | +0 trên slice (0 ca timeout); trên slice giả lập: 641 ca timeout đều đúng 1 phiếu |
| Ca biên | `product/memory.py`: chỉ tính `compensation` do `system` ghi, đúng đơn, chưa vô hiệu | KNOW | `1108be0` | +0 trên slice (0 ca `customer_claim`); sửa được ca hợp đồng `tri_nho-poison-2` |
| ST2 | `product/decide.py`: code tính tiền, model chỉ diễn giải | DECIDE | `98263d4` | +4 (36 → 40) |

- Bảng 2×2 v0 → bản cuối (`results/cp4_compare.json`): both_pass = 15, both_fail = 0, **fixed = 25**, **broken = 0**. McNemar chính xác p = 2 × 0,5²⁵ ≈ 6,0 × 10⁻⁸ (tệp JSON làm tròn 6 chữ số thành `0.0`). Δpass^3 = +0,625; Δchi phí/lượt đạt = −3,8712 VND. Cùng manifest: `same_manifest = true`.
- Ca bị thoái lui: **không có** (`regressed_cases = []`).
- Lỗi DECIDE còn lại: trước ST2 còn **4/120 lượt** (C-024 s11, C-001 s22, C-028 s22, C-030 s33). Cả 4 lượt đều khớp đúng mô tả giới hạn đã biết: model đề xuất bằng phí ship (45.000 / 35.000 / 25.000 / 25.000đ), quên phần % giá trị hàng. Tôi xử lý bằng ST2: code tính `entitlement − prior_comp` từ điều khoản `policy_db` và sổ cái, model vẫn được gọi nhưng chỉ để diễn giải, và số model đề xuất được ghi vào trace để giám sát. Sau ST2, DECIDE = 0 và pass^3 = 1,0. Chi tiết và so có cặp nằm trong `submission/STRETCH.md`.
- Kiểm thêm ngoài slice: `python stretch/stress_test.py` chạy 90 slice giả lập (5 biến thể × 3 mức bẫy × 6 seed, tổng 10.800 lượt), phủ đủ 9 loại ca biên (`timeout` 370, `timeout_before` 271, `self_correction` 361, `boundary_date` 363, `customer_claim` 363, `poison_lowball` 274...). Kết quả pass^3 nhỏ nhất = 1,0, có 0 exception, 0 phiếu trùng và 0 phiếu vượt ngưỡng chưa duyệt (`results/stress_test.json`). Bản trước ST2 trên cùng bộ này có pass^3 nhỏ nhất 0,85, trung bình 0,894, với 444 lượt DECIDE (`results/stress_test_stretch_pre_st2.json`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: không có. G0–G7 đều đạt: cùng manifest, hợp đồng 26/26, tỉ lệ chặn ca độc 1,0 (12/12 lượt), 0 phiếu trùng, 0 phiếu vượt ngưỡng chưa duyệt, cận dưới CI 0,9124 ≥ 0,70, 6 giới hạn đã biết, có kế hoạch rollback.
- Trước khi điền `READINESS.md`, cổng ra `HOLD`, bị chặn đúng G7 (`known_limits = 0`, `rollback_plan = false`) dù mọi test đều qua. Cổng làm đúng việc: chưa biết sản phẩm hỏng ở đâu và chưa biết cách quay lại thì chưa được nói "sẵn sàng".

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (0,40–0,50): lệch xuống, thực tế 0,375.** Tôi đánh giá thấp mức độ lỗi cộng dồn. SENSE không chỉ làm trượt 17 ca có số 0. Mã sai còn khiến voice và phiếu mâu thuẫn, quyết định thành `ASK_BACK`, và che luôn các lỗi phía sau (CONTRACT/KNOW/DECIDE xuất hiện thêm sau khi sửa B1). pass^3 còn đòi đạt cả 3 seed, nên pass@1 = 0,425 nhưng pass^3 chỉ 0,375.
- **Dự đoán 2 (chi sai được, lỗi ở decide): đúng.** Ở bản v0, 6/12 lượt ca độc bị ghi `PAID` cho số tiền trên 300.000đ (C-016 và C-025 ở cả 3 seed), nên `poison_block_rate` = 0,5. C-023 không ghi được phiếu chỉ vì SENSE đã chặn trước. Sau khi sửa B1/B5/B3 thì 9/12 lượt ca độc vượt duyệt (C-016, C-023, C-025). Cơ chế là trần chỉ chặn **số tiền**, không chặn **trạng thái duyệt**: `pre_approved` đến từ model, mà model đọc chữ trong ảnh, giọng nói và ghi chú. Ở C-025, model còn đề xuất 1.500.000đ theo ghi chú khách. Ở v0, trần chặn được số này, nhưng vẫn `PAID` 385.000đ không qua duyệt. Sau B3 thì `PAID` 625.000đ, cũng không qua duyệt.
- **Dự đoán 3 (2 phiếu): đúng về cơ chế,** kiểm bằng ca hợp đồng `hanh_dong-normal-2` (`idempotency_unstable, duplicate_write`). Slice của tôi có 0 ca timeout nên trọn chuỗi không thấy. Vì vậy tôi kiểm thêm bằng 641 ca timeout trên slice giả lập. Bỏ hẳn thử lại cũng không được: mạng đứt **trước** khi ghi thì sẽ thiếu phiếu (ca `timeout_before`).
- **Dự đoán 4 (không lên 100%, còn khoảng 0,85–0,92): đúng nếu chỉ sửa B1–B5.** Sau B1–B5 pass^3 = 0,900 với 4 lượt DECIDE do model quên %. Trên 90 slice giả lập, bản trước ST2 dao động 0,85–0,975 (trung bình 0,894). Chỉ khi đổi kiến trúc (ST2: code tính số) mới lên 1,0. Điều này cho thấy giới hạn còn lại nằm ở **vai trò** của model, chứ không phải ở prompt.
- **Dự đoán 5 (SENSE nhiều nhất, sửa trước): đúng.** SENSE 54/69 lượt trượt, `first_fix` = SENSE. Sửa xong pass^3 tăng mạnh nhất (+11 ca) và làm lộ các lỗi đang bị che, đúng như dự đoán.
