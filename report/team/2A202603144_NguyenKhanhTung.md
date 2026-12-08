# Báo cáo cá nhân Day 22 OMS

- **Họ tên**: Nguyễn Khánh Tùng
- **MSSV**: 2A202603144
- **GitHub**: `@sfpcshch`
- **Vai trò**: Trưởng nhóm & Reviewer (C1, C4, C5, Bonus)

## Phần việc phụ trách

- Cài đặt môi trường `.venv`, chạy `preflight`, giải nén và cài gói đề `class-a-student` (`install-pack`), kiểm tra SHA-256 cho 20 ảnh `d22_wa01.jpg`–`d22_wa20.jpg` và đối chiếu seat map `zoe_rear_v1`.
- Đóng vai trò Reviewer chính: tổng hợp kiểm tra cấu trúc bản `before` và `after`, đối chiếu 2 lượt cho các ảnh `d22_wa08, wa11, wa13, wa15, wa17, wa20`, điền đầy đủ phiếu QC 4 (`qc/qc_form.csv`) và nhật ký rà soát (`qc/review_log.csv`).
- Tổng hợp báo cáo nhóm (`report/team/group_report.md`), xây dựng công cụ kiểm định bổ sung `src/oms_qc_audit.py` kèm unit test `tests/test_bonus_oms_qc_audit.py`, chạy `strip-metadata`, `verify-submission`, commit và gắn tag `day22-submission`.

## Đóng góp và kiểm chéo

- Thực hiện kiểm tra toàn bộ 20 ảnh trên ảnh gốc và ảnh tăng sáng (gamma boost) để rà soát các vùng cực tối (`mean_luma < 15`), qua đó phát hiện bổ sung box `child_seat` bị thiếu tại `d22_wa09.jpg` (`bfbfd55b1e3ce714-b1`), siết lại biên cánh trái `child_seat` tại `d22_wa04.jpg`/`d22_wa06.jpg` (`(26, 172, 396, 639)`), tinh chỉnh khớp tay giải phẫu trên `d22_wa03.jpg` S3 và `d22_wa09.jpg` S5, và chốt xử lý ca `UNCERTAIN_SCOPE` (`R_SCOPE`) tại `d22_wa05.jpg`.
- Kiểm chéo toàn bộ phần gán của 3 thành viên còn lại:
  - Với phần của Võ Tiến Phát (`wa01`–`wa05`): kiểm tra xác nhận 100% seat `S3/S5`, bật lại `can_review=true` cho trẻ ở `d22_wa04.jpg`, và xác nhận giới hạn `4` điểm visible ở `d22_wa05.jpg`.
  - Với phần của Phạm Đức Thọ (`wa06`–`wa10`): kiểm tra đối chiếu `d22_wa08.jpg` (siết box người lớn S5 về `xtl=525`, chỉnh vai trái ảnh ID `7` của trẻ S3 về `(236,340)`) và bổ sung `child_seat` vùng tối `d22_wa09.jpg`.
  - Với phần của Đinh Thành Vinh (`wa11`–`wa20`): xác nhận đã sửa triệt để `3` lỗi ERROR trong `work_noisy.xml` và bổ sung đủ 4 trẻ em bị bỏ sót (`wa13, wa17, wa18, wa20`) cùng `child_seat` sau lưng trẻ ở `wa15`.
- **Ca điển hình đã giải quyết**: `d22_wa08.jpg` (ảnh đối chiếu 2 lượt cả OMS và Pose) — giải quyết bất đồng vị trí vai trái ảnh (ID `7`) của trẻ S3 bị đẩy cao lên vùng tóc và bật `can_review=true` cho box `2e0451039b057f52-b2`, đồng thời chuẩn hóa biên trái box người lớn S5 `2e0451039b057f52-b3`.

## Bằng chứng

- Ảnh và UID chính: `d22_wa05.jpg` (`ccd364e53932983f-b1`, `b2`, `p1`), `d22_wa08.jpg` (`2e0451039b057f52-b2`, `b3`, `p1`, `p2`), `d22_wa09.jpg` (`bfbfd55b1e3ce714-b1`).
- Hồ sơ QC & công cụ: `qc/qc_form.csv`, `qc/review_log.csv`, `report/team/group_report.md`, `src/oms_qc_audit.py`, `tests/test_bonus_oms_qc_audit.py`.
- Kết quả checker cuối: `n_error = 0`, `R_CHILD_REVIEW_FLAG = 0`, `verify-submission` pass và `39/39` test `pytest` pass.
