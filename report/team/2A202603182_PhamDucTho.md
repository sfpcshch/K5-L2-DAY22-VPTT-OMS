# Báo cáo cá nhân Day 22 OMS

- **Họ tên**: Phạm Đức Thọ
- **MSSV**: 2A202603182
- **GitHub**: `@thophamxt-bit`
- **Vai trò**: Thành viên gán nhãn OMS (`d22_wa06`–`d22_wa10`) và Pose 17 (`d22_wa08, wa09, wa13, wa20`)

## Phần việc phụ trách

- **Gán nhãn OMS (5 ảnh trống `prelabel=none`)**: `d22_wa06.jpg`, `d22_wa07.jpg`, `d22_wa08.jpg`, `d22_wa09.jpg`, `d22_wa10.jpg` — tổng **9 box** trong bản cuối (`exports/after/oms.xml`), gồm 2 `person` (`age=adult`), 1 `person` (`age=child`, `can_review=true`), 4 `child_seat` (gồm 3 ghế trống ở `wa06, wa07, wa09` và 1 ghế có trẻ ở `wa08`), và 2 `item` (`wa10`).
- **Gán nhãn Pose 17 (4 ảnh, tổng 5 skeleton)**: `d22_wa08.jpg` (S3 trẻ & S5 người lớn), `d22_wa09.jpg` (S5 người lớn cúi sát mép phải), `d22_wa13.jpg` (S3 em bé), `d22_wa20.jpg` (S5 trẻ em).

## Đóng góp và kiểm chéo

- **Tuân thủ guideline trên cụm ảnh OMS (`d22_wa06`–`d22_wa10`)**:
  - Gán đủ `child_seat` kể cả khi ghế trống (`d22_wa06.jpg`, `d22_wa07.jpg`, `d22_wa09.jpg`) và đánh dấu `occluded=1` cho mọi box chạm viền khung (`ybr=639` hoặc `xbr=960`).
  - Gán đúng `item` cho 2 vật dụng đủ cỡ đặt trên ghế tại `d22_wa10.jpg` (hộp các-tông ở S3 kích thước `248×184 px` và ba-lô ở S5 kích thước `182×168 px`, đều ≥ 20 px, `occluded=0`, không gán nhầm phần cố định của xe).
  - Gán `belt` theo bằng chứng nhìn thấy: `not_fastened` cho người lớn S5 ở `d22_wa08.jpg` (thấy rõ vùng ngực và dây treo dọc trụ C), `unknown` cho trẻ S3 ở `d22_wa08.jpg` và người lớn S5 cúi che ngực ở `d22_wa09.jpg`.
- **Kiểm chéo 2 lượt (`before → after`) cùng Đinh Thành Vinh & Reviewer Nguyễn Khánh Tùng**:
  - `d22_wa08.jpg`: xử lý `R_CHILD_REVIEW_FLAG` bằng cách bật `can_review=true` cho trẻ S3 (`2e0451039b057f52-b2`), siết biên box người lớn S5 (`b3`) từ `(510, 90)` về `(525, 96)`, và chỉnh tọa độ vai trái ảnh (ID `7`) của trẻ S3 (`p1`) từ `(250, 315)` về `(236, 340)` để không lệch lên vùng tóc/tai.
  - `d22_wa13.jpg` & `d22_wa20.jpg`: thống nhất chuyển trạng thái `occluded → visible` cho cổ chân trái ảnh ID `17` tại `(152, 622)` trên `d22_wa13.jpg` và cổ tay trái ảnh ID `11` tại `(656, 412)` trên `d22_wa20.jpg`; đồng bộ quy ước `occluded` cho tai bị che và `outside` cho cổ chân người lớn bị cắt bởi viền dưới khung hình.
- **Ca điển hình đã giải quyết**: `d22_wa09.jpg` (`bfbfd55b1e3ce714`) — gồm đồng thời hai tình huống khó:
  1. *Vùng tối S3 (`mean_luma = 3.2`)*: ghế trẻ trống ở S3 chìm trong bóng tối nên thiếu ở lượt đầu (`exports/before/oms.xml`); sau khi tăng sáng (gamma boost) đã xác nhận và bổ sung `bfbfd55b1e3ce714-b1` (`child_seat` S3, `(38, 342, 376, 639)`, `occluded=1`) vào bản cuối.
  2. *Pose sát mép phải S5 (`bfbfd55b1e3ce714-p1`)*: hành khách áo tím cúi sát mép phải `x=960` nên đặt `belt=unknown`, tai phải ảnh (ID `4`) và hai cổ chân (ID `16, 17`) là `outside`, mặt (`1, 2, 3`) cùng khuỷu/cổ tay phải ảnh (`8, 10`) là `occluded`, giữ chính xác 9 điểm `visible` (`5, 6, 7, 9, 11, 12, 13, 14, 15`) đúng quy tắc ID chẵn/lẻ theo hướng ảnh (`IN_SCOPE`).

## Bằng chứng

- Ảnh & annotation UID (`exports/after/oms.xml`, `exports/after/pose.xml`):
  - `d22_wa06.jpg`: `27536920911a2cff-b1` (`child_seat` S3, `occluded=1`).
  - `d22_wa07.jpg`: `22da5db6e05d25b9-b1` (`child_seat` S3, `occluded=1`).
  - `d22_wa08.jpg`: `2e0451039b057f52-b1..b3` (`child_seat` S3, `person` child S3 `can_review=true`, `person` adult S5), `p1` (trẻ S3: 15 visible, 2 occluded), `p2` (người lớn S5: 14 visible, 1 occluded, 2 outside).
  - `d22_wa09.jpg`: `bfbfd55b1e3ce714-b1` (`child_seat` S3 bổ sung sau tăng sáng), `b2` (`person` adult S5, `belt=unknown`), `p1` (9 visible, 5 occluded, 3 outside).
  - `d22_wa10.jpg`: `97140d707cb88cbb-b1` (`item` hộp S3), `b2` (`item` ba-lô S5).
  - `d22_wa13.jpg`: `a227a59d85cedf62-p1` (16 visible, 1 occluded; ID `17` `visible`).
  - `d22_wa20.jpg`: `693a2f20979fcd5f-p1` (16 visible, 1 occluded; ID `11` `visible`).
- Hồ sơ QC & nhật ký rà soát:
  - `qc/review_log.csv`: các dòng `d22_wa08.jpg`, `d22_wa09.jpg`, `d22_wa13.jpg`, `d22_wa20.jpg` (đều trạng thái `fixed`).
  - `qc/qc_form.csv`: các mục kiểm chứng số 2 (`child_seat` trống), 4 (`can_review` trẻ), 5 (`belt`), 6 (`item`), 7 (`occluded` & biên box) và 8 (export XML).
