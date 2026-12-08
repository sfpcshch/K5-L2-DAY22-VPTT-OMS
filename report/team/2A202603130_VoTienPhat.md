# Báo cáo cá nhân Day 22 OMS

- **Họ tên**: Võ Tiến Phát
- **MSSV**: 2A202603130
- **GitHub**: `@phattiendo`
- **Vai trò**: Thành viên gán nhãn OMS (`d22_wa01`–`d22_wa05`) và Pose 17 (`d22_wa01, wa03, wa04, wa05`)

## Phần việc phụ trách

- **Gán nhãn OMS (5 ảnh trống `prelabel=none`)**: `d22_wa01.jpg`, `d22_wa02.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg` — tổng **8 box** trong bản cuối (`exports/after/oms.xml`), gồm 4 `person` (`age=adult`), 2 `person` (`age=child`, `can_review=true`) và 2 `child_seat` (`wa04, wa05`).
- **Gán nhãn Pose 17 (4 ảnh, tổng 5 skeleton)**: `d22_wa01.jpg` (1 skeleton S3), `d22_wa03.jpg` (2 skeleton S3 & S5), `d22_wa04.jpg` (1 skeleton trẻ S3), `d22_wa05.jpg` (1 skeleton em bé S3 trong vùng tối).

## Đóng góp và kiểm chéo

- **Tuân thủ guideline trên cụm ảnh OMS (`d22_wa01`–`d22_wa05`)**:
  - Gán box ôm sát phần nhìn thấy theo sơ đồ ghế `zoe_rear_v1` (chỉ dùng `S3`, `S5`, không phát sinh lỗi `E_SEAT_LAYOUT`), đặt `occluded=1` cho các box chạm mép dưới khung hình (`wa01`, `wa02`, `wa03` S3/S5, `child_seat` ở `wa04`, `wa05`) và `occluded=0` cho 2 box trẻ nằm trọn trong khung (`wa04`, `wa05`).
  - Gán `belt` theo bằng chứng nhìn thấy: `not_fastened` cho `wa01 S3`, `wa02 S5`, `wa03 S5` (thấy rõ vùng ngực và dây đỏ treo dọc trụ C); `unknown` cho `wa03 S3` (cúi gập che ngực) và 2 trẻ em trong ghế trẻ (`wa04`, `wa05`).
  - Xử lý triệt để cảnh báo `R_CHILD_REVIEW_FLAG` từ bản đầu (`exports/before/oms.xml`): bật `can_review=true` cho box trẻ `7fceb871ac636a18-b2` (`d22_wa04.jpg`) cùng `ccd364e53932983f-b2` (`d22_wa05.jpg`) ở bản cuối.
- **Kiểm chéo cùng Phạm Đức Thọ & Reviewer Nguyễn Khánh Tùng**:
  - Đối chiếu cụm ảnh `d22_wa06`–`d22_wa10` của Phạm Đức Thọ về ranh giới ghế `S3/S5`, quy ước `belt=unknown` khi hành khách cúi sâu che ngực (tương đồng giữa `wa03 S3` và `wa09 S5`) và quy ước tăng sáng gamma cho các vùng ghế trẻ tối (`wa05 S3`, `wa09 S3`).
- **Các ca điển hình đã giải quyết**:
  1. `d22_wa03.jpg` (S3, `9a8d59567e9aa209-p1`): người ngồi ghế S3 cúi gập đầu sang trái khung hình khiến vùng mặt bị tóc che khuất (`1..5` đặt `occluded`) và hai gối/cổ chân khuất sau thân và mép khung (`14..17` đặt `outside`); giữ chính xác quy ước ID chẵn (bên phải ảnh) / lẻ (bên trái ảnh) cho toàn bộ 8 điểm thân–tay đang nhìn thấy (`6..13` `visible`, `IN_SCOPE`).
  2. `d22_wa05.jpg` (S3, `ccd364e53932983f-p1`, `R_SCOPE`): vùng ghế trẻ quay ngược quá tối (`mean_luma = 13.4`), chỉ thấy rõ 4 điểm chân/gối (`14..17` `visible`), phần đầu và thân trên chìm trong bóng tối (`1..13` `occluded` → `UNCERTAIN_SCOPE`); giữ nguyên box trẻ `ccd364e53932983f-b2` kèm `can_review=true` và ghi nhận xác minh trong `qc/review_log.csv` thay vì xóa box hay bịa tọa độ.

## Bằng chứng

- Ảnh & annotation UID (`exports/after/oms.xml`, `exports/after/pose.xml`):
  - `d22_wa01.jpg`: `4dd4babc76e23466-b1` (`person` S3 `adult`, `not_fastened`, `occluded=1`), `4dd4babc76e23466-p1` (14 visible, 1 occluded `5`, 2 outside `16, 17`).
  - `d22_wa02.jpg`: `3b9f1166138f40e0-b1` (`person` S5 `adult`, `not_fastened`, `occluded=1`).
  - `d22_wa03.jpg`: `9a8d59567e9aa209-b1` (`person` S3 `adult`, `unknown`), `b2` (`person` S5 `adult`, `not_fastened`), `p1` (S3: 8 visible `6..13`, 5 occluded `1..5`, 4 outside `14..17`), `p2` (S5: 14 visible, 1 occluded `4`, 2 outside `16, 17`).
  - `d22_wa04.jpg`: `7fceb871ac636a18-b1` (`child_seat` S3, `occluded=1`), `b2` (`person` S3 `child`, `can_review=true` sau review), `p1` (16 visible, 1 occluded `4`, 0 outside).
  - `d22_wa05.jpg`: `ccd364e53932983f-b1` (`child_seat` S3, `occluded=1`), `b2` (`person` S3 `child`, `can_review=true`), `p1` (4 visible `14..17`, 13 occluded `1..13` — `R_SCOPE`).
- Hồ sơ QC & nhật ký rà soát:
  - `qc/review_log.csv`: các dòng `d22_wa04.jpg` (`fixed`) và `d22_wa05.jpg` (`confirmed`).
  - `qc/qc_form.csv`: các mục kiểm chứng số 1 (`person`), 2 (`child_seat`), 3 (`seat`), 4 (`age` & `can_review`), 5 (`belt`), 7 (`occluded`) và 8 (export XML).

## Tự rà soát & Đối chiếu sau QC (`exports/after/`)

- **Đối chiếu dữ liệu OMS (`exports/after/oms.xml`)**: Đã rà soát toàn bộ 8 box trên 5 ảnh `d22_wa01.jpg`–`d22_wa05.jpg` (đính chính tổng số box từ 6 thành 8 cho khớp thực tế XML), xác nhận 2/2 box trẻ (`wa04`, `wa05`) đều đã bật `can_review="true"`, 0 lỗi `E_SCHEMA` / `E_SEAT_LAYOUT` / `R_CHILD_REVIEW_FLAG`.
- **Đối chiếu dữ liệu Pose (`exports/after/pose.xml`) & kiểm thử**: Xác nhận đủ 5 skeleton (đủ 17 ID/skeleton) khớp liên kết `seat` với OMS, 0 lỗi đảo trái/phải ảnh và 0 lỗi containment qua `src.oms_qc_audit`; toàn bộ `pytest` (37/37) và `oms_lab verify-submission` đều đạt.
