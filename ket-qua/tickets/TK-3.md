# TK-3 · Thu nhỏ kích thước toàn bộ class Car ở lo4 (L-SIZE)

- **Mã:** TK-3
- **Batch:** lo4
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-SIZE
- **Hiện tượng:** Tất cả `135` box `Car` trong `lo4` bị thu nhỏ đồng đều xuống còn `~0,85×` kích thước bình thường (trung vị `3,54 × 1,49 × 1,27 m` so với `4,02–4,12 × 1,73–1,74 × 1,49–1,50 m` ở các lô sạch), khiến **`0,0%` (`0/135`)** nằm trong Bảng 4.3 và `35,6%` (`48/135`) vượt ngưỡng `E3` (`±15%`).
- **Bằng chứng:** `batch_report.json` báo `lo4: L-SIZE` (`in_table_4_3_car=0,0`, `e3_rate_car=0,356`, `car_ratio_vs_ref=[0,801; 0,826; 0,822]`, còn `Cyclist` `in_table_4_3=0,967` bình thường); `audit_log.csv` dòng 11–13 (`s02f27:p7`, `s04f07:p1` hộp `Car` nhỏ hơn hẳn cụm điểm xe trên `cam05`; `s02f27:p1` `Cyclist` bình thường trên `cam08`).
- **Ví dụ:** `s02f27:p7` (Car `3,98 × 1,50 × 1,27 m`), `s04f07:p1` (Car `3,66 × 1,54 × 1,36 m`, `211` điểm bị tràn khỏi vỏ hộp trên `Side/Front`).
- **Tác động:** Ảnh hưởng `135` box `Car` (`79,4%` tổng số box của `lo4`); nếu Release sẽ làm sai lệch kích thước xe và giảm mạnh IoU 3D.
- **Đề nghị:** Kiểm tra lại anchor size hoặc bước hậu xử lý scale kích thước riêng cho class `Car` trước khi xuất dữ liệu.
- **Đã làm:** Đã phóng đại `1,17×` cho `l, w, h` của riêng `135` box `Car` với `--keep-base` để giữ nguyên đáy bám mặt đất (`ket-qua/lo4_fixed.json`), đưa `Car` về trung vị `4,14 × 1,74 × 1,49 m` (`61%` trong Bảng 4.3, `E3=0,7%`); xác minh đạt trên `s03f52:p42` và `s04f07:p6`.
