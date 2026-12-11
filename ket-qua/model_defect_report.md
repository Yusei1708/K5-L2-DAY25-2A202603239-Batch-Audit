# Báo cáo lỗi model · Nhóm 2A202603239 (Cá nhân · Vũ Văn Thắng)

## 1. Tóm tắt

Trong 6 lô pre-label (`lo1`–`lo6`, tổng `1.060` box trong bán kính `50 m`), kiểm định tự động và mở kiểm trực quan `30/40` box phát hiện **4 lô mắc lỗi cả lô** rõ rệt: `lo1` (`L-XY`, dịch lệch ngang `+0,40; -0,40 m`), `lo3` (`L-YAW`, `8/9` cặp `Cyclist` song song `Car` bị ngược đầu `180°`), `lo4` (`L-SIZE`, toàn bộ `135` `Car` bị thu nhỏ `~0,85×` với `0%` đạt Bảng 4.3), và `lo6` (`L-Z`, toàn lô lơ lửng `+0,52 m`, `E2=71,1%` trên `Car`). Hai lô còn lại (`lo2` không có `pp_score` và `lo5` của PointPillars) đạt `L-NONE`, chỉ còn lỗi lẻ do model (box ma trên hàng rào/tán cây ở tầm xa, `Pedestrian` nhỏ bị thưa/lơ lửng). Cả 4 lô lỗi đã được sửa hàng loạt bằng `scripts/fix_lot.py` (đưa `batch_report_sau_sua.json` về `L-NONE` trên cả 6 lô, giảm cờ box từ `516` xuống `396`) và xác minh lại trên `12` box mới ở Vòng 3.

## 2. Lỗi theo class × khoảng cách × batch

Số liệu trích xuất trước khi sửa từ `ket-qua/flags.csv` (cờ box `E2`, `E3`, `E6`) và `ket-qua/batch_report.json` trên toàn bộ box trong `50 m` (dạng `số box bị cờ / tổng box (tỉ lệ%)`):

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 10/29 (34%) | 22/55 (40%) | 24/57 (42%) | `flags.csv`, `batch_report.json` (`L-XY`) |
| lo1 | Cyclist | 7/9 (78%) | 23/35 (66%) | 8/25 (32%) | `flags.csv`, `batch_report.json` (`L-XY`) |
| lo1 | Pedestrian | 0/1 (0%) | 2/3 (67%) | 4/5 (80%) | `flags.csv` |
| lo2 | Car | 1/17 (6%) | 3/17 (18%) | 4/27 (15%) | `flags.csv`, `audit_log.csv` |
| lo2 | Truck | 0/3 (0%) | 1/3 (33%) | 0/2 (0%) | `flags.csv` |
| lo2 | Bus | 0/0 (—) | 0/0 (—) | 1/2 (50%) | `flags.csv` |
| lo2 | Cyclist | 0/3 (0%) | 5/16 (31%) | 4/11 (36%) | `flags.csv` |
| lo2 | Pedestrian | 1/3 (33%) | 0/5 (0%) | 1/5 (20%) | `flags.csv` |
| lo3 | Car | 4/31 (13%) | 6/43 (14%) | 23/64 (36%) | `flags.csv` |
| lo3 | Cyclist | 4/9 (44%) | 5/15 (33%) | 6/14 (43%) | `flags.csv`, `batch_report.json` (`L-YAW`: 8/9 ngược `180°`) |
| lo3 | Pedestrian | 0/0 (—) | 1/3 (33%) | 2/4 (50%) | `flags.csv` |
| lo4 | Car | 17/28 (61%) | 24/51 (47%) | 24/56 (43%) | `flags.csv`, `batch_report.json` (`L-SIZE`: 0% trong Bảng 4.3) |
| lo4 | Cyclist | 3/4 (75%) | 10/16 (62%) | 1/10 (10%) | `flags.csv` |
| lo4 | Pedestrian | 0/0 (—) | 0/2 (0%) | 2/3 (67%) | `flags.csv` |
| lo5 | Car | 8/29 (28%) | 17/36 (47%) | 16/58 (28%) | `flags.csv` |
| lo5 | Cyclist | 3/4 (75%) | 9/24 (38%) | 6/21 (29%) | `flags.csv` |
| lo5 | Pedestrian | 2/2 (100%) | 3/6 (50%) | 2/2 (100%) | `flags.csv`, `audit_log.csv` (`E6` bụi cây) |
| lo6 | Car | 29/32 (91%) | 32/51 (63%) | 32/45 (71%) | `flags.csv`, `batch_report.json` (`L-Z`: +0,518 m) |
| lo6 | Cyclist | 9/9 (100%) | 25/31 (81%) | 6/19 (32%) | `flags.csv`, `batch_report.json` (`L-Z`: +0,555 m) |
| lo6 | Pedestrian | 0/0 (—) | 2/3 (67%) | 2/2 (100%) | `flags.csv`, `batch_report.json` (`L-Z`: +0,873 m) |

*Lưu ý đặc thù model trên cả 5 lô PointPillars (`lo1`, `lo3`, `lo4`, `lo5`, `lo6`):* Tỉ lệ box ma (`E6`) và `Pedestrian` lệch (`50–100%`) tăng ở dải `15–50 m` (tổng cộng `49` cờ `E6` trên 5 lô PP so với chỉ `1` cờ `E6` ở `lo2`), và `Car` thường hơi nhỏ bề dài (`4,02–4,12 m`, khoảng `53–69%` đạt Bảng 4.3 ở lô bình thường).

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | `quy trình` (hoặc hậu xử lý tọa độ lô) | Toàn bộ 220 box (`Car`, `Cyclist`, `Pedestrian`) bị dịch đồng loạt `(+0,40; -0,40) m`; sửa `--dx -0,40 --dy 0,40` làm điểm nổi lọt vào box tăng `+46,9%` (`31.062 → 45.625`). |
| lo2 | Không có lỗi cả lô (`L-NONE`) | Không có `pp_score`, `Car` `4,39×1,83×1,56 m`, `dz_g=+0,079 m`, tối ưu dịch `(0,00; 0,00) m`; 3/3 box mở Vòng 2 đều `OK`. |
| lo3 | `nhãn` / `model` (quy ước yaw riêng class `Cyclist`) | Chỉ `Cyclist` (`n=38`) bị đảo `180°` (`8/9 = 88,9%` ngược với `Car` song song trong `8 m`), trong khi `Car` (`n=138`) hoàn toàn đúng hướng. Xác nhận qua `cam01` ở Vòng 2 và `cam08`/`cam06` ở Vòng 3. |
| lo4 | `quy trình` (scale nhầm riêng class `Car`) | `135/135` `Car` bị thu nhỏ `~0,85×` (`3,54×1,49×1,27 m`, `0,0%` Bảng 4.3), trong khi `Cyclist` bình thường (`96,7%` Bảng 4.3). Phục hồi `1,17×` đưa `Car` về `4,14×1,74×1,49 m` (`61%` Bảng 4.3). |
| lo5 | Không có lỗi cả lô (`L-NONE`); lỗi lẻ do `model` | `Car` (`dz_g=+0,143 m`) và `Cyclist` (`dz_g=+0,026 m`) chuẩn; phần `Pedestrian` (`n=10`) bị cờ `E2` cao do `model` dự đoán nhầm bụi cây (`s05f19:p7`, `dz_g=+0,856 m`). |
| lo6 | `cảm biến` / `quy trình` (lệch offset trục Z toàn lô) | Cả `Car` (`+0,518 m`), `Cyclist` (`+0,555 m`) và `Pedestrian` (`+0,873 m`) đều lơ lửng đồng đều (`IQR=0,331 m` trên `Car`); sửa `--dz -0,50` hạ `Car` về `dz_g=+0,018 m`. |

## 4. So với Day 24

Đối chiếu trực tiếp với các điểm yếu thực tế của nhóm N26 ở Day 24 (`member_report_v0.md` — tổng hợp `audit_log_r1.csv` trên `L4` và tự soát `checks.py` trên `L5`):
1. **Lỗi `E3` (kích thước) và `E2` (độ cao đáy) khác nhau về bản chất:** Ở Day 24, thành viên `TH` tự soát `r1_L5_T.csv` (`132` box) ghi nhận **`4` cờ `R_SIZE` do người gán vẽ `Truck` quá rộng (`3,05–3,38 m > 2,99 m`)** và **`2` cờ `R_DAY` cục bộ (đáy lệch `0,32–0,36 m`)** — đây là sai số đơn lẻ khi thao tác tay trên từng hộp. Ngược lại, ở Day 25 model/quy trình tạo lỗi **hệ thống theo cả lô**: `lo4` thu nhỏ đồng loạt `135` box `Car` (`3,54×1,49×1,27 m`), còn `lo6` nâng toàn bộ `192` box lên `+0,52 m`.
2. **Lỗi `E6` (box ma), `E8` (che khuất) và `E1` (ngược hướng):** Ở Day 24 (`L4` của `VU`, `9` lỗi / `88` box, và bảng lỗi lặp lại toàn `L4`), người gán bỏ sót `E8` che khuất **`14` lần**, `E5` thiếu box **`11` lần**, `E6` box ma **`6` lần**, `E1` ngược đầu **`5` lần** (`1` lần trực tiếp do tác giả). Ở Day 25, PointPillars **không điền bất kỳ cờ `occluded` nào (`0/915` box ở 5 lô PP)**, tạo box ma trên bụi cây/hàng rào/tán cây ở cả 5 lô (`s05f19:p7` ở `lo5`, `s01f59:p31` ở `lo1`, `s03f52:p39` ở `lo4`, `s01f56:p31` ở `lo6`), và ở `lo3` đảo ngược `180°` cả class `Cyclist`.
3. **Mức độ tốn công và khả năng sửa:** Lỗi người gán ở Day 24 rời rạc nên phải mở sửa tay từng box; lỗi cả lô ở Day 25 sửa được bằng 1 phép biến đổi hình học (`fix_lot.py`), giảm `120` cờ box (`516 → 396`).

## 5. Chưa xem

- Trong chặng T4, mới mở `30/1.060` box (`2,83%`) để giữ trong ngân sách `40` lượt (còn chờ kiểm thêm `60` box độc lập ở QC T6).
- Với `lo2`, chưa mở riêng class `Bus` (`n=2`, đều ở `30–50 m`) và `Pedestrian` (`n=13`) ở Vòng 2 do ưu tiên `Car`, `Truck`, `Cyclist`; sẽ kiểm tra thêm nếu xuất hiện trong mẫu QC T6.
- Các lô đều chưa quét toàn bộ frame để đếm hết số lượng vật thể bị bỏ sót (`E5`) hoặc gán sai class ở dải xa `30–50 m` (ngoài các cụm phát hiện sơ bộ bằng BEV) vì ngoài phạm vi sửa toàn lô của `fix_lot.py`.
