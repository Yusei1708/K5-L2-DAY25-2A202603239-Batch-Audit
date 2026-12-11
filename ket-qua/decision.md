# Quyết định cho 6 batch · Nhóm 2A202603239 (Cá nhân · Vũ Văn Thắng)

Seed QC: `random.seed("2A202603239")` · lệnh: `python scripts/qc_sample.py draw data --group 2A202603239 --fixed ket-qua --out ket-qua/qc.csv` · số box: 60 (lo1: 12, lo2: 9, lo3: 11, lo4: 11, lo5: 9, lo6: 8)

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---:|---:|---|---|
| lo1 | **Release** | `L-XY` (đã sửa `lo1_fixed.json`) | 4 | 2 | `quy trình` (bản gốc) | Trước sửa `shift_mag=0,43 m`; sau `--dx -0,40 --dy 0,40` điểm nổi vào box tăng `+46,9%` (`31.062 → 45.625`), `batch_report_sau_sua=L-NONE`, QC `E6 3/12` (lỗi lẻ PP, toàn lô `18/219 = 8,2%`). |
| lo2 | **Release** | `L-NONE` | 1 | 0 | — | Không cờ trước/sau; `Car` `4,39×1,83×1,56 m`, `dz_g=+0,079 m`; QC chỉ có `1/9` `chinh` (`E6`), `0/9` `nang`. |
| lo3 | **Release** | `L-YAW` `Cyclist` (đã sửa `lo3_fixed.json`) | 5 | 1 | `nhãn` / `model` (bản gốc) | Trước sửa `8/9` (`88,9%`) `Cyclist` ngược `180°` so với `Car` song song; sau `--class Cyclist --dyaw +3,141593` còn `1/9` (`11,1%`), QC `E1 = 0/11`, `E4 = 3/11` (xe đạp công cộng/ba gác gán nhầm Car — lỗi lẻ model). |
| lo4 | **Release** | `L-SIZE` `Car` (đã sửa `lo4_fixed.json`) | 1 | 1 | `quy trình` (bản gốc) | Trước sửa `135` `Car` `3,54×1,49×1,27 m` (`0%` Bảng 4.3); sau `--scale 1,17 --keep-base` đạt `4,14×1,74×1,49 m` (`61%` Bảng 4.3, `E3=0,7%`), QC `7/11 OK`, `0/11 E3`. |
| lo5 | **Release** | `L-NONE` | 2 | 0 | — | `Car` (`dz_g=+0,143 m`) và `Cyclist` (`dz_g=+0,026 m`) chuẩn; QC `0/9 nang`, `2/9 chinh` (`E4=1, E6=1` lỗi lẻ PP). |
| lo6 | **Release** | `L-Z` (đã sửa `lo6_fixed.json`) | 2 | 2 | `cảm biến` (bản gốc) | Trước sửa `dz_g=+0,518 m` (`E2=71,1%` `Car`); sau `--dz -0,50` đạt `dz_g=+0,018 m`, `0/8 E2` trong QC. Giữ Release dù `qc_sample.py` gợi ý Rework từ `E6 3/8`: cả 3 `E6` (2 box ma trên nóc xe ego `r≤1,1 m`, 1 bụi cỏ) là lỗi lẻ chung của model PointPillars (toàn lô `lo6` chỉ có `8/192 = 4,2%` cờ `E6`, thấp hơn `lo1/lo4/lo5`), đã lập phiếu `TK-4`. |

Luật quyết định nhóm dùng: **Giữ đúng luật trong README.** Quyết định áp dụng cho tệp cuối (`final_file`) sau khi sửa bằng `fix_lot.py`. Hai lô `lo2`, `lo5` sạch (`L-NONE`) và bốn lô `lo1`, `lo3`, `lo4`, `lo6` đã khắc phục xong hoàn toàn lỗi cả lô (`batch_report_sau_sua.json` là `L-NONE` cả 6 lô, `0` lỗi cả lô lặp lại trong QC). Các lỗi lẻ `E6`/`E4` của cùng model PointPillars (xuất hiện tương tự ở mọi lô PP `lo1`, `lo3`–`lo6`) được chuyển sang báo cáo lỗi model và các phiếu `TK-1`…`TK-4`, nên cả 6 lô đều đạt **Release**.
