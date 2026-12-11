# Kế hoạch kiểm định · Nhóm 2A202603239 (Cá nhân · Vũ Văn Thắng)

Dữ liệu thống kê trước khi mở box (`python check_setup.py --data data --counts`):
- `lo1`: 6 frame · Car 142, Cyclist 69, Pedestrian 9 (tổng 220)
- `lo2`: 6 frame · Bus 4, Car 82, Cyclist 34, Pedestrian 14, Truck 11 (tổng 145)
- `lo3`: 6 frame · Car 138, Cyclist 38, Pedestrian 7 (tổng 183)
- `lo4`: 6 frame · Car 135, Cyclist 30, Pedestrian 5 (tổng 170)
- `lo5`: 6 frame · Car 123, Cyclist 49, Pedestrian 10 (tổng 182)
- `lo6`: 6 frame · Car 128, Cyclist 59, Pedestrian 5 (tổng 192)

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (`L-Z` — Sai độ cao hàng loạt):** Một hoặc nhiều lô trong `lo1`–`lo6` có độ lệch độ cao đáy có hệ thống (do lệch hiệu chuẩn trục Z hoặc dịch pre-label) trên cả một class (`n ≥ 5`). **Bác bỏ nếu** `|median(base - ground_z)| ≤ 0,20 m` và `|median(base) - REF_BASE| ≤ 0,25 m` trên mọi class có `n ≥ 5`, đồng thời tỉ lệ cờ `E2 ≤ 0,20`.
- **H2 (`L-SIZE` — Sai kích thước hàng loạt):** Một lô có phép co giãn/sai kích thước hệ thống trên một class (`n ≥ 5`, ví dụ `Car`, `Cyclist`, `Truck`, `Bus`), thể hiện qua tỉ lệ box nằm trong Bảng 4.3 thấp hoặc kích thước trung vị lệch đều so với chuẩn tham chiếu (`Car` `4,42 × 1,80 × 1,55 m`). **Bác bỏ nếu** `in_table_4_3 ≥ 0,50`, tỉ lệ cờ `E3 ≤ 0,35`, và các tỉ số trung vị `l/4,42`, `w/1,80`, `h/1,55` của `Car` nằm trong `[0,85; 1,15]`.
- **H3 (`L-YAW` — Lệch/ngược hướng hàng loạt):** Một lô bị đảo hướng hoặc xoay góc hệ thống trên `Cyclist` hoặc `Car/Truck/Bus`. **Bác bỏ nếu** tỉ lệ cặp `Cyclist` lệch yaw `> 135°` so với `Car` gần nhất trong bán kính `8 m` dưới `0,50` (khi có `≥ 3` cặp), và sai số góc trục chính PCA 2D trung vị trên xe có đủ điểm (`n ≥ 5`, ≥ 25 điểm/box) không vượt quá `20°` (kèm xác minh camera với lỗi 180°).
- **H4 (`L-XY` — Lệch vị trí mặt bằng hàng loạt):** Một lô bị dịch chuyển có hệ thống theo `(x, y)` trên cả một class (`n ≥ 5`) so với cụm điểm LiDAR thực tế của vật thể. **Bác bỏ nếu** độ lệch ngang trung vị `hypot(median_dx, median_dy) ≤ 0,25 m` hoặc không có sự đồng nhất hướng dịch giữa các box trong class.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box `(z − h/2)` & độ lệch mặt đất `(base − ground_z)` | Car, Truck, Bus, Cyclist, Pedestrian (`n ≥ 5`) | `ctx.ground_z` quanh box và `REF_BASE` trong README | `\|med_dz_ground\| > 0,20 m` (hoặc `\|med_base − REF_BASE\| > 0,25 m`) → `L-Z` |
| Trung vị `l, w, h` & tỉ lệ trong Bảng 4.3 & tỉ lệ cờ `E3` | Car, Truck, Bus, Cyclist, Pedestrian (`n ≥ 5`) | Bảng 4.3 & Car điển hình `4,42 × 1,80 × 1,55 m` | `trong_bang_4_3 < 0,50` hoặc `E3_rate > 0,35` hoặc `Car` lệch `> ±15%` → `L-SIZE` |
| Độ lệch tâm ngang có dấu `(dx, dy)` & cục bộ `(du, dv)` | Car, Truck, Bus, Cyclist, Pedestrian (`n ≥ 5`) | Tâm cụm điểm LiDAR nâng cao trong cửa sổ mở rộng `+1,5 m` | `hypot(med_dx, med_dy) > 0,25 m` và đồng nhất hướng → `L-XY` |
| Tỉ lệ `Cyclist` ngược đầu so với `Car` trong `8 m` & góc PCA 2D | Cyclist (vs Car), Car/Truck/Bus (PCA) | `ctx.neighbors(box, 8.0)` & trục chính cụm điểm LiDAR | `flip_rate ≥ 0,50` (`n_pairs ≥ 3`) hoặc `PCA_err > 20°` (`n ≥ 5`) → `L-YAW` |
| Tỉ lệ box thiếu điểm `E6` & tỉ lệ cặp box trùng (`BEV IoU > 0,5`) | Toàn lô (`n ≥ 10`) | `ctx.points_in(box)` & cặp box cùng frame | `E6_rate > 0,40` hoặc `dup_rate > 0,20` → `L-OTHER` |

Ngoài ngưỡng từng lô, script sẽ in bảng tổng hợp đặt **6 lô cạnh nhau** để phân biệt lỗi cả lô riêng biệt với lỗi cố hữu của model trên tất cả các lô.

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 4 | 2 | 1 | 7 |
| lo2 | 0 | 4 | 2 | 1 | 7 |
| lo3 | 0 | 4 | 2 | 1 | 7 |
| lo4 | 0 | 4 | 2 | 1 | 7 |
| lo5 | 0 | 4 | 2 | 0 | 6 |
| lo6 | 0 | 4 | 2 | 0 | 6 |
| **Cộng** | **0** | **24** | **12** | **4** | **40** |

Cách rút box: Với lô có cờ từ script, chọn tối đa 3 box mang cờ nặng/đại diện nhất cho class bị nghi + 1 box đối chiếu (hoặc box `Cyclist`/`Car` cạnh nhau nếu nghi `L-YAW`); với lô không có cờ, chọn ngẫu nhiên theo `random.seed("2A202603239")` trải đều qua các frame và class (ưu tiên kiểm `Car`/`Cyclist`/`Truck` để tránh sót lỗi quay 180° mà script khó bắt). Ở Vòng 3, mở ít nhất 2 box **khác** chưa mở ở Vòng 2 cho mỗi lô đã sửa để xác minh sau sửa. Mục dự phòng (4 lượt) chỉ dùng khi Vòng 2 cho kết quả phân vân hoặc xuất hiện cảnh báo phụ.

## 4. Khi nào dừng, khi nào kết luận

- **Script cảnh báo một batch:** mở tối đa **3** box đại diện cho cảnh báo đó, xem đồng thời BEV lưới, góc nhìn bên `(u, z)` / trước `(v, z)` và ảnh camera chiếu 3D để xác nhận trước khi chạy phép sửa cả lô.
- **Coi batch không có lỗi hàng loạt khi:** không có chỉ số `batch_rule_*` nào vượt ngưỡng (hoặc sai lệch giống hệt các lô còn lại do đặc thù model), và khi mở ngẫu nhiên **2–3** box có seed không thấy lỗi lặp có hệ thống (`≤ 1` lỗi lẻ trên mẫu mở).
- **Kết luận là lỗi hàng loạt (`L-*`) khi:** vừa có tín hiệu định lượng trên script (`n ≥ 5`, độ lệch vượt ngưỡng và tách biệt rõ so với các lô sạch khác), vừa được xác nhận trực quan trên các box mở ở Vòng 2 cùng nguyên nhân nhất quán (lơ lửng/lún mặt đất, co giãn kích thước, dịch chuyển ngang hoặc đảo hướng). Nếu sau khi sửa bằng `fix_lot.py` chỉ số về mức bình thường và Vòng 3 (`≥ 2` box khác) xác nhận đạt, quyết định **Release**; nếu vẫn còn lỗi cả lô hoặc không sửa được bằng biến đổi đồng loạt, chọn **Rework**; nếu bằng chứng mơ hồ hoặc số box đủ điều kiện quá ít (`< 8` box trong 50 m), chọn **Hold**.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 16:10: Điều chỉnh phân bổ thực tế từ 4+2 lượt/lô sang **3 lượt Vòng 2 cho cả 6 lô (18 lượt) + 3 lượt Vòng 3 cho 4 lô có sửa (`lo1`, `lo3`, `lo4`, `lo6` = 12 lượt), tổng 30/40 lượt** (còn dư 10 lượt dự phòng) vì `lo2` và `lo5` sạch (`L-NONE`) không phát sinh bản sửa nên không cần mở lại Vòng 3, đồng thời tăng Vòng 3 lên 3 box/lô để xác minh chắc chắn cả class chính và phụ sau sửa.

