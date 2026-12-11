# TK-4 · Toàn lô lo6 lơ lửng +0,52 m trên mặt đất (L-Z) và lỗi box ma/thiếu occluded của model

- **Mã:** TK-4
- **Batch:** lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** Toàn bộ `192` box trong `lo6` bị nâng cao hơn mặt đất cục bộ khoảng `+0,52 m` (`Car` `dz_g=+0,518 m` với `E2=71,1%`, `Cyclist` `dz_g=+0,555 m` với `E2=67,8%`, `Pedestrian` `dz_g=+0,873 m` với `E2=80,0%`); đồng thời trên cả 5 lô PointPillars (`lo1`, `lo3`–`lo6`) đều xuất hiện lỗi lẻ `E6` box ma trên bụi cây/hàng rào và `0/915` box được gắn cờ `occluded`.
- **Bằng chứng:** `batch_report.json` báo `lo6: L-Z` (`median_dz_ground_car=0,518`, `iqr=0,331`, `e2_rate_car=0,711`, `suggested_dz_car=-0,518`); `audit_log.csv` dòng 17–19 (`s01f43:p10` `dz_g=+0,526 m`, `s01f56:p3` `dz_g=+0,454 m`, `s02f34:p4` `dz_g=+0,480 m`) và dòng 16, 21, 26, 30 (`E6` trên tán cây/hàng rào ở `lo5`, `lo1`, `lo4`, `lo6`).
- **Ví dụ:** `s01f43:p10` (Car `r=8,1 m`, `1.357` điểm, đáy `-1,29 m` lơ lửng trên mặt đường `-1,81 m` ở `cam01`), `s05f19:p7` (`lo5` Pedestrian box ma trên bụi cây `dz_g=+0,856 m`).
- **Tác động:** `192` box ở `lo6` hỏng độ cao `Z` nếu không hạ xuống; riêng lỗi lẻ `E6` trên bụi cây (`Pedestrian`/`Car` điểm thấp) và thiếu thuộc tính `occluded` làm tăng công lọc nhiễu khi hậu kiểm.
- **Đề nghị:** Kiểm tra chiều cao cảm biến LiDAR `ground_z` khi sinh pre-label ở `lo6`, đồng thời bổ sung bộ lọc loại `E6` trên bụi cây/tán lá (lọc theo mật độ chiều cao/ngưỡng điểm `score < 0,45`) và nhánh dự đoán `occluded`.
- **Đã làm:** Đã dịch `--dz -0.50` cho toàn bộ `192` box của `lo6` (`ket-qua/lo6_fixed.json`), đưa `Car dz_g` về `+0,018 m` (`E2` giảm từ `71,1%` xuống `28,9%`) và `Cyclist dz_g` về `+0,055 m`, xác minh đạt trên `s01f43:p19` (`dz_g=+0,057 m`) và `s05f41:p4` (`dz_g=+0,164 m`).
