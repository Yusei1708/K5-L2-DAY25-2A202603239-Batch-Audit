# TK-1 · Lệch vị trí ngang toàn lô lo1 (L-XY)

- **Mã:** TK-1
- **Batch:** lo1
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-XY
- **Hiện tượng:** Toàn bộ 220 box trong `lo1` bị dịch lệch ngang khoảng `(+0,40; -0,40) m` trên mặt bằng XY so với cụm điểm LiDAR thực tế, khiến tổng điểm nổi rơi vào trong box giảm còn `31.062` (tăng `+46,9%` lên `45.625` khi dịch lại `(-0,40; +0,40) m`).
- **Bằng chứng:** `batch_report.json` báo `lo1: L-XY` (`suggested_dx=-0,25`, `suggested_dy=+0,35`, `shift_mag=0,43 m`, `gain_cap_pct=14,0%`, `gain_tot_pct=43,6%`); `audit_log.csv` các dòng 2–4 (`s01f29:p10`, `s03f21:p26`, `s05f39:p33`) xác nhận trên BEV lưới và `cam01`/`cam08` box bị trượt sang phải (`-Y`) và tiến lên (`+X`) so với thân xe/xe đạp.
- **Ví dụ:** `s05f39:p33` (Car, `r=20,3 m`, `cam01` box trượt khỏi chiếc Tesla trắng `d_xy=(+1,22; -0,55) m`), `s03f21:p26` (Cyclist, `d_xy=(+0,56; -0,46) m`), `s01f29:p10` (Car).
- **Tác động:** Ảnh hưởng cả `220` box (`142 Car`, `69 Cyclist`, `9 Pedestrian`); nếu Release nguyên gốc, IoU BEV giảm mạnh và `Cyclist` hẹp (`0,70 m`) dễ trượt hoàn toàn khỏi cụm điểm (`IoU < 0,5`).
- **Đề nghị:** Đội model/pipeline kiểm tra lại phép biến đổi extrinsic hoặc offset tọa độ đầu ra của lô `lo1` trước khi xuất `prelabel.json`.
- **Đã làm:** Đã áp dụng `scripts/fix_lot.py --dx -0.40 --dy 0.40` cho cả `220` box tạo `ket-qua/lo1_fixed.json` (`batch_report_sau_sua.json` hết cờ `L-XY`), và xác minh trên 3 box mới (`s01f59:p23`, `s01f59:p31`, `s05f39:p24`). Còn lại 1 vài lỗi lẻ `E4`/`E6` trên hàng rào/bãi xe.
