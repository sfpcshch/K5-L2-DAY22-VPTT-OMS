# Công cụ Bonus — `src/oms_qc_audit.py`

Module kiểm định bổ sung (pure Python stdlib + `oms_lab` + Pillow trong `requirements.txt`) giúp reviewer phát hiện các lỗi mà kiểm tra schema cơ bản chưa bắt hết:

1. **Pose Image-Side Parity (`check_pose_image_side_parity`)**: Phát hiện lỗi đảo trái/phải theo quy ước ảnh (ID chẵn 2..16 bên phải ảnh có `x` lớn hơn ID lẻ 3..17 bên trái ảnh).
2. **Pose–Box Coverage & Containment (`check_pose_box_containment`)**: Kiểm tra mọi `person` trên 8 ảnh có `pose_required=true` đều có skeleton nối đúng `(image_uid, seat)` và >=75% điểm hoạt động nằm trong vùng box `person` tương ứng.
3. **Before/After & Double-Annotation Diff (`compute_before_after_diff`)**: Thống kê số box thêm/bớt/khớp, IoU trung bình giữa lượt 1 và lượt cuối, tỷ lệ đồng thuận `label`/`seat`/`age`, số điểm pose đổi trạng thái và độ dịch chuyển trung bình (px).
4. **Low-Light Seat Alert (`check_low_light_seats`)**: Khi truyền `--images-dir data/images`, cảnh báo các vùng ghế S3/S5 tối thực sự (luma trung bình < 15.0) để reviewer tăng gamma kiểm tra kỹ (ví dụ `d22_wa05.jpg`, `d22_wa09.jpg` S3, `d22_wa12.jpg` S3, `d22_wa16.jpg` S3, `d22_wa18.jpg` S3).

## Cách chạy lại

Từ gốc repo trong môi trường `.venv`:

```bash
python -m src.oms_qc_audit \
  --before exports/before \
  --after exports/after \
  --manifest qc/pack_manifest.jsonl \
  --seat-map config/seat_maps/zoe_rear.json \
  --images-dir data/images \
  --out reports/bonus_audit
```

Khi chạy trong môi trường không có JPEG cục bộ (ví dụ trên repo chấm của Coach), bỏ cờ `--images-dir`:

```bash
python -m src.oms_qc_audit \
  --before exports/before \
  --after exports/after \
  --manifest qc/pack_manifest.jsonl \
  --seat-map config/seat_maps/zoe_rear.json \
  --out reports/bonus_audit
```

## Chạy unit test

```bash
python -m pytest -q tests/test_bonus_oms_qc_audit.py
```

## Giới hạn quan sát được

- Kiểm tra parity dựa trên hình học chiếu 2D: với người ngồi nghiêng hẳn sang một bên hoặc bắt chéo cổ tay, cổ tay/khuỷu tay có thể giao nhau hợp lệ nên bộ lọc chỉ cảnh báo mạnh với các cặp trục chính (mắt, tai, vai, hông) hoặc khi vai đang hướng chính diện.
- Bộ kiểm tra không thay thế gold của Coach để phát hiện box thiếu trên vùng ảnh quá tối nếu không có ảnh JPEG đi kèm.
