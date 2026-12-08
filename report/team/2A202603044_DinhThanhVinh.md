# Báo cáo cá nhân Day 22 OMS

- **Họ tên**: Đinh Thành Vinh
- **MSSV**: 2A202603044
- **GitHub**: `@vdprogramm`
- **Vai trò**: Sửa prelabel OMS (`d22_wa11`–`d22_wa20`) & Gán độc lập lần 2 (OMS `wa08, wa11, wa13, wa15, wa17`; Pose `wa08, wa13, wa20`)

## Phần việc phụ trách

- **Sửa toàn bộ prelabel lỗi `work_noisy.xml` (10 ảnh `d22_wa11`–`d22_wa20`)**: xử lý dứt điểm toàn bộ lỗi schema (`E_SCHEMA`), lỗi sơ đồ ghế (`E_SEAT_LAYOUT`), box trùng (`R_DUP_SEAT`), box sai lớp, sai độ tuổi và bổ sung các đối tượng bị thiếu.
- **Gán độc lập lần 2**: thực hiện bản gán thứ 2 độc lập cho 5 ảnh OMS (`d22_wa08, wa11, wa13, wa15, wa17`) và 3 ảnh Pose (`d22_wa08, wa13, wa20`) để bàn giao cho Reviewer đối chiếu vào `exports/after/`.

## Đóng góp và kiểm chéo

- Phát hiện và khắc phục toàn bộ bẫy trong `work_noisy.xml` trên `d22_wa11`–`d22_wa20`:
  - Sửa `E_SEAT_LAYOUT` (`seat=S1` → `S3`, cập nhật `belt=not_fastened`) và thêm người lớn bị thiếu ở S5 trên `d22_wa11.jpg`.
  - Sửa 2 lỗi `E_SCHEMA` thiếu thuộc tính `belt` ở `d22_wa12.jpg` (`unknown`) và `d22_wa19.jpg` (`not_fastened`).
  - Đổi 3 đồ vật bị gán nhầm thành `person` về đúng `item` ở `d22_wa12.jpg` (hộp các-tông ở S5), `d22_wa16.jpg` (túi đen ở S3), `d22_wa19.jpg` (ba-lô đỏ ở S3).
  - Xóa box `person` trùng gây `R_DUP_SEAT` ở `d22_wa14.jpg`, giữ lại box ôm sát `(0, 81, 424, 639)` với `belt=not_fastened`.
  - Bổ sung 4 box trẻ em bị bỏ sót (`wa13, wa17, wa18, wa20`), sửa `wa15` từ `adult` → `child` kèm bổ sung `child_seat` S5 sau lưng trẻ và bật `can_review=true` cho cả 5 box trẻ.
- **Ca điển hình đã giải quyết**: `d22_wa15.jpg` (`74ee075b719f8332-b2`, `b3`) — ảnh vừa nằm trong tập `work_noisy.xml` vừa thuộc danh sách gán độc lập; prelabel gán trẻ ở S5 thành `age=adult`, `can_review=false` và bỏ quên ghế trẻ em phía sau. Bản gán độc lập đã phát hiện đủ cả hai lỗi này, đồng thời hiệu chỉnh người lớn S3 sang `belt=not_fastened`.

## Bằng chứng

- Nhật ký sửa lỗi chi tiết: `qc/review_log.csv` (các dòng `d22_wa11.jpg` đến `d22_wa20.jpg` và đối chiếu `d22_wa08.jpg`).
- Ảnh & UID tiêu biểu:
  - `d22_wa11.jpg`: `865da63d190cf090-b1`, `b2`.
  - `d22_wa13.jpg`: `a227a59d85cedf62-b2`, `p1` (khớp ID 17 `visible` tại `(152, 622)`).
  - `d22_wa15.jpg`: `74ee075b719f8332-b1..b3`.
  - `d22_wa17.jpg`: `1de5b86e08166adf-b2`; `d22_wa18.jpg`: `a9386ad6dd959ee4-b2`; `d22_wa20.jpg`: `693a2f20979fcd5f-b3`, `p1` (khớp ID 11 `visible` tại `(656, 412)`).

## Tự rà soát & Đối chiếu sau QC (`exports/after/`)

- **Đối chiếu dữ liệu OMS (`exports/after/oms.xml`)**: Đã kiểm tra trực tiếp từng thẻ `<box>` trên toàn bộ 10 ảnh sửa lỗi (`d22_wa11`–`d22_wa20`) và 5 ảnh gán độc lập (`wa08, wa11, wa13, wa15, wa17`). Xác nhận 100% các box trẻ em (`wa08, wa13, wa15, wa17, wa18, wa20`) đều đã bật `can_review="true"`, các đồ vật (`wa12, wa13, wa16, wa19`) đã chuyển đúng về `item`, và không còn lỗi `E_SCHEMA`, `E_SEAT_LAYOUT` hay `R_DUP_SEAT`.
- **Đối chiếu dữ liệu Pose (`exports/after/pose.xml`)**: Xác nhận các điểm khung xương trên 3 ảnh gán độc lập (`d22_wa08, d22_wa13, d22_wa20`) đã khớp chính xác tọa độ và trạng thái `outside`/`occluded` sau khi đối chiếu chéo với nhóm.
