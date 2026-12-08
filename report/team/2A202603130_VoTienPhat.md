# Báo cáo cá nhân Day 22 OMS

- **Họ tên**: Võ Tiến Phát
- **MSSV**: 2A202603130
- **GitHub**: `@phattiendo`
- **Vai trò**: Thành viên gán nhãn OMS (`d22_wa01`–`d22_wa05`) và Pose 17 (`d22_wa01, wa03, wa04, wa05`)

## Phần việc phụ trách

- **Gán nhãn OMS (5 ảnh trống `prelabel=none`)**: `d22_wa01.jpg`, `d22_wa02.jpg`, `d22_wa03.jpg`, `d22_wa04.jpg`, `d22_wa05.jpg` (tổng 6 box: 3 người lớn, 1 trẻ em, 2 ghế trẻ em).
- **Gán nhãn Pose 17 (4 ảnh)**: `d22_wa01.jpg` (1 skeleton S3), `d22_wa03.jpg` (2 skeleton S3 & S5), `d22_wa04.jpg` (1 skeleton trẻ S3), `d22_wa05.jpg` (1 skeleton em bé S3 trong vùng tối).

## Đóng góp và kiểm chéo

- Thực hiện gán chặt theo đường bao nhìn thấy và xác định đúng `occluded=1` khi box chạm cạnh dưới khung ảnh (`wa01, wa02, wa03`, `child_seat` ở `wa04, wa05`), gán `belt=not_fastened` cho `wa01, wa02, wa03 S5` (thấy rõ dây treo dọc trụ C) và `belt=unknown` cho `wa03 S3` (cúi che ngực) và trẻ em.
- Kiểm chéo và đối chiếu lại nhóm ảnh của Phạm Đức Thọ (`d22_wa06`–`d22_wa10`) về ranh giới `S3/S5` và quy ước `belt=unknown` khi người cúi sâu như `wa09 S5`.
- **Ca điển hình đã giải quyết**: `d22_wa03.jpg` (S3, `9a8d59567e9aa209-p1`) — người ngồi ghế S3 cúi gập người sang trái khung hình khiến vùng mặt bị tóc che khuất (`1..5` đánh dấu `occluded`) và chân dưới khuất mép khung (`14..17` đặt `outside`); đã giữ đúng quy ước ID chẵn (bên phải ảnh) / lẻ (bên trái ảnh) cho toàn bộ 8 điểm thân-tay đang nhìn thấy (`IN_SCOPE`).

## Bằng chứng

- Ảnh & annotation UID:
  - `d22_wa01.jpg`: `4dd4babc76e23466-b1`, `4dd4babc76e23466-p1` (14 visible, 1 occluded, 2 outside).
  - `d22_wa02.jpg`: `3b9f1166138f40e0-b1`.
  - `d22_wa03.jpg`: `9a8d59567e9aa209-b1`, `b2`, `p1`, `p2`.
  - `d22_wa04.jpg`: `7fceb871ac636a18-b1` (`child_seat`), `b2` (`person` child, `can_review=true` sau review), `p1` (16 visible, 1 occluded).
  - `d22_wa05.jpg`: `ccd364e53932983f-b1` (`child_seat`), `b2` (`person` child), `p1` (4 visible, 13 occluded — `R_SCOPE` đã ghi nhận trong `qc/review_log.csv`).
