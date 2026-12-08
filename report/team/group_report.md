# Báo cáo nhóm Day 22 OMS

## Seat map và bộ dữ liệu

- **Nhóm & Ca**: Nhóm VPTT (4 thành viên), **K5 - L2 - Ca sáng (`class-a`)**, mã gói đề `class-a-student` (`qc/pack_manifest.jsonl`, 20 ảnh `d22_wa01.jpg`–`d22_wa20.jpg`, kích thước chuẩn `960×640`).
- **Seat map (`config/seat_maps/zoe_rear.json`, `zoe_rear_v1`)**: Camera nhìn hàng ghế sau xe Renault Zoe.
  - `S1`, `S2` (hàng ghế trước): `not_present` — không xuất hiện trong khung hình, không được phép gán.
  - `S3` (bên trái ảnh), `S4` (ghế giữa), `S5` (bên phải ảnh): `observable`. Trong toàn bộ 20 ảnh của gói `class-a`, ghế giữa `S4` đều trống nên không phát sinh box ở `S4`.
- **Giấy phép & Quy định dữ liệu**: Toàn bộ ảnh là dữ liệu tổng hợp (synthetic) từ bộ **SVIRO** (*Renault Zoe, train, CC BY-NC-SA 4.0*, ghi công DFKI / SVIRO). Tuân thủ `docs/DATA_USAGE.md` và `RULES.md`: không push các file JPEG bài làm (`data/images/d22_wa*.jpg`), prelabel `work_noisy.xml`, thư mục `work/`, `reports/` hay `.venv/` lên fork public.

## Before/after và ca khó

- **Tổng hợp so sánh `reports/compare` & công cụ `src.oms_qc_audit`**:
  - Bản `exports/before/` (lượt gán đầu + trạng thái prelabel trước khi reviewer chốt): **20 ảnh, 35 box, 10 skeleton**, `n_error = 3` (`E_SEAT_LAYOUT` tại `d22_wa11.jpg`, 2 lỗi `E_SCHEMA` thiếu `belt` tại `d22_wa12.jpg`, `d22_wa19.jpg`), `n_review = 5` (`R_CHILD_REVIEW_FLAG` tại `d22_wa04.jpg`, `d22_wa08.jpg`; `R_DUP_SEAT` tại `d22_wa14.jpg`; `R_PENDING` tại `d22_wa05.jpg`; `R_SCOPE` tại `d22_wa05.jpg`).
  - Bản `exports/after/` (sau đối chiếu 2 lượt & QC): **20 ảnh, 41 box** (`20 person`, `15 child_seat`, `6 item`), **10 skeleton** trên đúng 8 ảnh `pose_required=true`, **`n_error = 0`**, **`R_CHILD_REVIEW_FLAG = 0`**, `n_review = 9` (gồm đúng 8 `R_PENDING` của 8 box `age=child` đã bật `can_review=true` và 1 `R_SCOPE` đã xác minh).
  - Chỉ số biến động Before → After từ `src.oms_qc_audit`: 34 box khớp (`mean_matched_iou = 0.9987`), thêm mới 7 box bị bỏ sót (`wa09`, `wa11`, `wa13`, `wa15`, `wa17`, `wa18`, `wa20`), xóa 1 box trùng (`wa14`), sửa 3 box gán nhầm `person` → `item` (`wa12`, `wa16`, `wa19`), 1 box `S1` → `S3` (`wa11`), 1 box `adult` → `child` (`wa15`), và 6 cập nhật trạng thái điểm pose (độ dịch chuyển trung bình `0.19 px`).
- **Xử lý đối chiếu 2 lượt (Double-annotation)**:
  - **OMS (`wa08, wa11, wa13, wa15, wa17`)**: Bắt được và xử lý triệt để: `wa08` bật `can_review=true` cho trẻ S3 và siết lại cạnh trái box người lớn S5 (`510` → `525`); `wa11` sửa `S1→S3` và bổ sung người lớn S5; `wa13` bổ sung em bé S3 trong ghế; `wa15` sửa `adult→child` và bổ sung `child_seat` S5; `wa17` bổ sung trẻ S3 trong ghế.
  - **Pose (`wa08, wa13, wa20`)**: Chỉnh lại vị trí vai trái ảnh ID `7` của trẻ S3 trên `wa08` từ `(250, 315)` về `(236, 340)` (tránh lệch lên vùng tai/tóc); xác nhận lại trạng thái `visible` cho cổ chân trái ảnh ID `17` trên `wa13` và cổ tay trái ảnh ID `11` trên `wa20`.
- **Các ca khó & giới hạn quan sát**:
  - **`d22_wa05.jpg` (S3, `ccd364e53932983f-p1`, `R_SCOPE`)**: Vùng ghế S3 có độ sáng rất thấp (`mean_luma = 13.4`). Khi tăng sáng (gamma boost), xác định có ghế trẻ quay ngược và em bé nằm ngửa đầu hướng xuống-trái, hai chân giơ lên thấy rõ 4 điểm gối/cổ chân (`14..17` `visible`), phần đầu và thân trên chìm trong bóng tối (`1..13` `occluded`). Theo guideline (`head_ok=True`, `visible=4 < 6` → `UNCERTAIN_SCOPE`), nhóm giữ nguyên box `person` (`age=child`, `can_review=true`), giữ skeleton 17 điểm ghi rõ 4 `visible` / 13 `occluded` và chuyển reviewer xác nhận thay vì suy đoán tọa độ điểm tối.
  - **`d22_wa09.jpg` (S3 & S5)**: Ghế trẻ trống S3 nằm trong vùng tối cực mạnh (`mean_luma = 3.2`) nên bị bỏ sót ở lượt đầu trước khi tăng sáng phát hiện lại (`bfbf...b1`). Người lớn ở S5 cúi sâu sát mép phải `x=960`: đặt `belt=unknown`, tai phải ảnh ID `4` và cổ chân `16, 17` ở trạng thái `outside`.
  - **`d22_wa03.jpg` (S3)**: Người lớn cúi gập về bên trái khung ảnh, tóc che mặt (`1..5` `occluded`), hai đầu gối/cổ chân khuất sau thân/mép khung (`14..17` `outside`), còn 8 điểm vai–khuỷu–cổ tay–hông `visible` (`IN_SCOPE`).

## QC và quyết định bàn giao

- Liên kết hồ sơ kiểm định:
  - Phiếu QC 4 (đầy đủ 8/8 câu trả lời `yes` kèm UID & bằng chứng): [qc/qc_form.csv](../../qc/qc_form.csv)
  - Nhật ký rà soát (14 dòng ghi nhận toàn bộ lỗi checker, lỗi lớp/tuổi/box thiếu và ca `R_SCOPE`): [qc/review_log.csv](../../qc/review_log.csv)
- **Đề xuất quyết định bàn giao: `Release`**
  - **Căn cứ theo `RUBRIC.md`**:
    1. `reports/after/summary.json` có **`n_error = 0`** và **`0` lỗi `R_CHILD_REVIEW_FLAG`**.
    2. Toàn bộ 20/20 ảnh OMS và 8/8 ảnh Pose (10 skeleton) khớp manifest SHA-256, qua toàn bộ kiểm tra của `oms_lab verify-submission` và kiểm định bổ sung của `src.oms_qc_audit` (0 lỗi đảo trái/phải ảnh, 0 thiếu liên kết pose–box, 0 điểm lọt ngoài box).
    3. Toàn bộ 8 box trẻ em đều được kiểm tra bằng mắt (kể cả ảnh tối tăng sáng) và bật `can_review=true`; không có ca nào bỏ sót trẻ hay gán nhầm trẻ thành người lớn.
    4. Toàn bộ 8 mục phiếu QC 4 và 14 mục `review_log.csv` đều có bằng chứng cụ thể.
  - **Lưu ý giới hạn bộ dữ liệu (`docs/DECISIONS.md`)**: Nhãn nguồn SVIRO chưa gắn nhãn `belt` (`belt_adjudicated=false`) và không có trẻ thật (`real_child_support=0`), do đó nhóm đã gán `belt` hoàn toàn dựa trên bằng chứng nhìn thấy trên từng ảnh (`not_fastened` khi thấy dây treo dọc trụ C và ngực trống, `unknown` khi bị che/khuất/ghế trẻ) để Coach duyệt trực tiếp trên phiếu QC.

## Phân công và lệnh chạy lại

- Danh sách phân công 4 thành viên xem chi tiết tại [TEAM.md](../../TEAM.md) và 4 báo cáo cá nhân trong `report/team/`.
- **Lệnh chuẩn hóa, kiểm tra, đối chiếu và kiểm bài nộp** (chạy từ gốc repo trong `.venv`, sau khi cài gói `class-a-student` ngoài thư mục fork):

```bash
python -m oms_lab preflight --config config/lab.yaml
python -m oms_lab install-pack --pack "../class-a-student"
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml --fail-on-confirmed-errors
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare
python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```

- **Lệnh chạy công cụ bonus (`src/oms_qc_audit.py`) và unit test**:

```bash
python -m pytest -q
python -m src.oms_qc_audit --before exports/before --after exports/after --manifest qc/pack_manifest.jsonl --seat-map config/seat_maps/zoe_rear.json --images-dir data/images --out reports/bonus_audit
```
