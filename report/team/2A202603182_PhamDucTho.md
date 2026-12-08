# Báo cáo cá nhân Day 22 OMS

- **Họ tên**: Phạm Đức Thọ
- **MSSV**: 2A202603182
- **GitHub**: `@thophamxt-bit`
- **Vai trò**: Thành viên gán nhãn OMS (`d22_wa06`–`d22_wa10`) và Pose 17 (`d22_wa08, wa09, wa13, wa20`)

## Phần việc phụ trách

- **Gán nhãn OMS (5 ảnh trống `prelabel=none`)**: `d22_wa06.jpg`, `d22_wa07.jpg`, `d22_wa08.jpg`, `d22_wa09.jpg`, `d22_wa10.jpg` (tổng 9 box gồm 2 người lớn, 1 trẻ em, 4 `child_seat`, 2 `item`).
- **Gán nhãn Pose 17 (4 ảnh)**: `d22_wa08.jpg` (S3 trẻ & S5 người lớn), `d22_wa09.jpg` (S5 người lớn nghiêng sát mép phải), `d22_wa13.jpg` (S3 em bé), `d22_wa20.jpg` (S5 trẻ em).

## Đóng góp và kiểm chéo

- Bảo đảm đầy đủ quy tắc gán `child_seat` ngay cả khi ghế trống (`d22_wa06.jpg`, `d22_wa07.jpg`, `d22_wa09.jpg`) và gán đúng `item` cho đồ vật đủ cỡ trên ghế (`d22_wa10.jpg` gồm hộp các-tông ở S3 và ba-lô ở S5, đều ≥ 20 px, không gán nhầm phần cố định của xe).
- Phối hợp kiểm chéo phần Pose với Đinh Thành Vinh ở các ảnh gán độc lập (`d22_wa08.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg`) để thống nhất cách đặt trạng thái `occluded` cho tai bị che và ranh giới `outside` ở chân người lớn bị cắt bởi viền dưới.
- **Ca điển hình đã giải quyết**: `d22_wa09.jpg` (S5, `bfbfd55b1e3ce714-p1`) — hành khách áo tím ngả hẳn sang mép phải khung hình (`x=960`), làm tai phải ảnh (ID `4`) và hai cổ chân (ID `16, 17`) nằm ngoài khung (`outside`), mặt khuất (`1, 2, 3` `occluded`), giữ chính xác 9 điểm `visible` đúng quy tắc ID chẵn/lẻ theo hướng ảnh (`IN_SCOPE`); đồng thời bổ sung `child_seat` trống trong vùng tối S3 (`bfbfd55b1e3ce714-b1`) sau khi đối chiếu với ảnh tăng sáng.

## Bằng chứng

- Ảnh & annotation UID:
  - `d22_wa06.jpg`: `27536920911a2cff-b1` (`child_seat` S3).
  - `d22_wa07.jpg`: `22da5db6e05d25b9-b1` (`child_seat` S3).
  - `d22_wa08.jpg`: `2e0451039b057f52-b1..b3`, `p1` (trẻ S3), `p2` (người lớn S5).
  - `d22_wa09.jpg`: `bfbfd55b1e3ce714-b1` (`child_seat` S3), `b2` (`person` S5), `p1` (9 visible, 5 occluded, 3 outside).
  - `d22_wa10.jpg`: `97140d707cb88cbb-b1`, `b2` (`item` S3, S5).
  - `d22_wa13.jpg`: `a227a59d85cedf62-p1`; `d22_wa20.jpg`: `693a2f20979fcd5f-p1`.
