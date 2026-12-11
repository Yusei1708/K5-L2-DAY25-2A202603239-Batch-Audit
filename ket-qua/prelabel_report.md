# Pre-label có tiết kiệm công không · Nhóm 2A202603239 (Cá nhân)

Frame Day 24 đã đo: `s05f14` · bản CSV sau khi sửa: `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost ... --frame s05f14`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa (`local/t1_pre.csv` → `local/t1_final.csv`) | 20 | 4 | 0 | 2 | 4,0 |
| pre-label → Day 24 v1 (`local/t1_pre.csv` → `local/day24_v1.csv`) | 6 | 8 | 10 | 4 | 11,0 |
| bản bạn sửa → Day 24 v1 (`local/t1_final.csv` → `local/day24_v1.csv`) | 8 | 8 | 10 | 2 | 9,0 |

Vẽ mới toàn bộ tốn 1 × số box (18,0 công theo `day24_v1.csv`; 26,0 công theo `t1_final.csv`). Sửa pre-label tiết kiệm được: **38,9%** (`1 - 11,0/18,0 = 0,389`) so với vẽ từ đầu theo chuẩn Day 24 v1 trên toàn frame (và **84,6%** ở phạm vi T1 chỉ chỉnh 10 box đầu + thêm 2 box E5 bỏ sót gần; sau khi xử lý 10 box đầu và thêm 2 box E5, công lệch còn lại so với `day24_v1` giảm từ `11,0` xuống `9,0`).

Một lỗi `checks.py` bắt được: **E2** trên `p3` (`R_DAY`: đáy `-1,35 m` lơ lửng `+0,53 m` so với mặt đường `-1,88 m`) và `p4` (`R_DAY`: đáy `-1,48 m` lơ lửng `+0,31 m` so với `-1,79 m`). · Một lỗi nó bỏ sót: **E1 ngược hướng 180°** trên `p7` (`pp_id=6`, `yaw=90,8°` trong khi trên `cam08` đầu chiếc MPV trắng quay hướng `-Y ≈ 270°` về phía xe thu) — `R_NGUOC_DAU` bỏ sót vì quanh `p7` không đủ 2 xe hàng xóm song song cùng hướng, và **E6 box ma trên bụi cây/tán lá/xe thu** trên `p21` (`r=16,3m` bụi cây, không kích hoạt `R_MA_DAT` hay `R_PTS` vì có 106 điểm lá) và `p24` (`r=0,3m` trên nóc xe thu).

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s05f14 | p1 (`pp_id=0`) | Car | 0,970 | Xe sedan bạc chạy cùng chiều phía trước (`r=14,1m`, `627` điểm LiDAR), khớp rõ trên `cam01`, chỉ cần hạ đáy nhẹ `-0,20m` sát `ground_z=-1,83m`. |
| s05f14 | p8 (`pp_id=7`) | Car | 0,849 | Xe phía sau ở `r=42,3m`, `72` điểm LiDAR bám đúng thân xe, `l×w×h=4,41×1,87×1,48m` trong Bảng 4.3, đáy lệch mặt đất chỉ `+0,04m`, hướng `268,8°` đúng trên `cam09`. |
| s05f14 | p9 (`pp_id=8`) | Car | 0,845 | Xe phía làn đối diện sau hàng rào (`r=8,1m`, `1026` điểm), `l×w×h=4,55×1,80×1,49m` chuẩn Bảng 4.3, đáy khớp mặt đất (`dz=-0,004m`), hướng `88,2°` chuẩn, chỉ bật thêm cờ `occluded=1`. |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s05f14 | p21 (`pp_id=20`) | Car | 0,423 | Box gắn nhầm lên bụi cây rậm ven đường (`cam07`, `l×w×h=4,02×1,70×1,36m` ngoài Bảng 4.3, `d_xy=(-1,78;0,33)m`), không phải ô tô. |
| s05f14 | p23 (`pp_id=22`) | Cyclist | 0,357 | Box ma (`E6`) trên tán cây ở độ cao `z=+0,46m`, đáy box lơ lửng **`+1,33m`** so với `ground_z=-1,81m` (`cam01`), điểm chỉ là tán lá trên cao. |
| s05f14 | p24 (`pp_id=23`) | Car | 0,318 | Box ma (`E6`) ngay tại tâm xe thu (`r=0,3m`, `x=-0,28; y=-0,01`), lơ lửng `+0,42m` (`dz_g=+0,425m`), bắt nhầm nóc/cảm biến của chính xe ego. |

Tôi tin model ở **class `Car` rõ điểm trên mặt đường thoáng (`pp_score ≥ 0,80`, tầm `5–40 m`, không bị che khuất nặng)** vì vị trí BEV và hướng chạy phần lớn bám đúng cụm điểm LiDAR, giúp tiết kiệm ~39%–85% công vẽ lại; ngược lại **không tin** các box có `pp_score < 0,55` (rất dễ tạo box ma trên bụi cây/tán lá/xe ego), và vẫn phải kiểm bằng camera cho hướng đầu-đuôi (`p7` dù `pp_score=0,864` vẫn bị lộn 180°) và kiểm cụm điểm dư cho `E5` (model bỏ sót `Truck` cụm `C24` ở `(-1,37; 33,78)` và `Cyclist` cụm `C13` ở `(18,78; 16,95)`).

*(T1 chỉ mở frame Day 24 `s05f14`, không mở box nào thuộc 6 lô `lo1`–`lo6` của Day 25 nên tốn `0` lượt ngân sách.)*
