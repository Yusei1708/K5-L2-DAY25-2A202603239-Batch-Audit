# TK-2 · Cyclist ngược hướng 180 độ toàn lô lo3 (L-YAW)

- **Mã:** TK-2
- **Batch:** lo3
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-YAW
- **Hiện tượng:** Toàn bộ `38` box thuộc class `Cyclist` trong `lo3` bị đảo ngược hướng yaw `180°` so với chiều di chuyển thực tế và so với các xe `Car` chạy song song (`8/9 = 88,9%` cặp `Cyclist–Car` song song trong `8 m` lệch `> 135°`), trong khi `Car` vẫn đúng hướng.
- **Bằng chứng:** `batch_report.json` báo `lo3: L-YAW` (`parallel_pairs_8m=9`, `parallel_flip_rate=0,889`); `audit_log.csv` các dòng 8–10 (`s01f33:p9`, `s01f33:p23` ngược `180°` trên `cam01`; `s03f14:p5` `Car` đúng hướng trên `cam05`).
- **Ví dụ:** `s01f33:p9` (Cyclist, `yaw=191°` quay đuôi về phía trước trên `cam01`), `s01f33:p23` (Cyclist, `yaw=292°` quay ngược chiều xe máy trên `cam01`).
- **Tác động:** Ảnh hưởng toàn bộ `38` box `Cyclist` của `lo3`; nếu Release mà không sửa, mọi box `Cyclist` đều dính lỗi `E1` (ngược hướng `> 90°`), làm hỏng bài toán dự đoán quỹ đạo người đi xe đạp.
- **Đề nghị:** Đội model kiểm tra lại quy ước góc `yaw` hoặc bước gán nhãn chuẩn/augment cho riêng class `Cyclist` (tránh trộn quy ước `+π`).
- **Đã làm:** Đã xoay `+3.141593 rad` riêng class `Cyclist` (`38` box) tạo `ket-qua/lo3_fixed.json`, xác minh lại trên `3` box `Cyclist` mới ở Vòng 3 (`s03f45:p2`, `s03f45:p4`, `s04f59:p14` đều đúng mặt trước trắng trên `cam08`/`cam06`).
