# Báo cáo cá nhân · Day 25

- **Họ và tên:** Vũ Văn Thắng
- **Mã học viên:** `2A202603239` (MSSV số đối chiếu `TEAM.md`: `202603239`)
- **Lớp:** `K5-L2` · **Mã vai:** `P1` (làm cá nhân toàn bộ quy trình T1–T8 trên 6 lô `lo1`–`lo6`)

## Phần việc đã thực hiện

1. Khởi tạo fork public `K5-L2-DAY25-2A202603239-Batch-Audit`, giải mã `d25-lots.enc`, bật CVAT local (`http://localhost:8080`) và tạo đủ các task `D25-2A202603239-lo1`…`lo6`, `T1-s05f14`, và `lo*-fixed`.
2. **T1:** Đo mốc đối chiếu trên frame Day 24 `s05f14` (sửa 10 box đầu + thêm 2 box `E5`, công sửa `4,0/26` tiết kiệm `84,6%`; so với `day24_v1.csv` công `11,0/18` tiết kiệm `38,9%`) → `ket-qua/prelabel_report.md`.
3. **T2–T3:** Push `ket-qua/audit_plan.md` (giữ 40 lượt soi), cài đặt 5 quy tắc `batch_rule_*` trong `src/batch_checks.py`, chạy sinh `batch_report.json` & `flags.csv`, viết `script_note.md`.
4. **T4:** Mở `18` box Vòng 2 + `12` box Vòng 3 (`30/40` lượt trong `audit_log.csv`), sửa 4 lô lỗi bằng `fix_lot.py` (`lo1`, `lo3`, `lo4`, `lo6`), đưa `batch_report_sau_sua.json` về `L-NONE` cả 6 lô.
5. **T5–T8:** Viết `model_defect_report.md` (đối chiếu số liệu Day 24 N26), 4 phiếu `TK-1`…`TK-4`, chấm đủ `60` box QC trong `qc.csv`, chốt `decision.md` & `diagnosis.json` (tag `lock-d25`), xuất 5 slide `present.pdf` và báo cáo hoàn chỉnh (tag `submit-d25`).

## Phiếu cá nhân (`ngay-25/phieu-ca-nhan.md`)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s05f14`) | Pre-label `Car` gần tiết kiệm `38,9%` công (`11,0` vs `18,0`), nhưng score thấp `<0,55` nhiều box ma và `p7` (`score=0,864`) lộn `180°` | `p3` (`dz=+0,53m`), `p4` (`+0,31m`), `p7` ngược đầu trên `cam08`, `p23` trên tán cây, `p24` (`r=0,3m`) trên nóc xe ego, sót Truck `C24` | Kiểm tra kỹ đầu-đuôi trên camera và thêm ngưỡng lọc `score`/`r < 1,5m` |
| Lô của tôi ở vòng 1 (`lo1`–`lo6`) | `lo1: L-XY`, `lo3: L-YAW` (`Cyclist`), `lo4: L-SIZE` (`Car`), `lo6: L-Z`; `lo2` và `lo5` sạch (`L-NONE`) | `lo1` tối ưu dịch `(-0,25;+0,35)m` tăng `+43,6%` điểm; `lo3` `8/9` `Cyclist` ngược `Car`; `lo4` `Car` `0%` Bảng 4.3; `lo6` `dz_g=+0,518m` | Mở tối đa 3 box/lô ở Vòng 2 để xác nhận trên ảnh camera & BEV trước khi sửa |
| Lô của tôi ở vòng 2 (`lo1`–`lo6`) | Xác nhận đúng cả 4 lỗi lô và sửa thành công bằng `fix_lot.py`; `lo2` và `lo5` giữ nguyên bản gốc | `lo1 s05f39:p33` trượt khỏi Tesla trắng; `lo3 s01f33:p9,p23` ngược trên `cam01`; `lo4 s04f07:p1` bị co nhỏ `~0,85×`; `lo6 s01f43:p10` lơ lửng `+0,526m` | Mở lại 3 box **khác** mỗi lô đã sửa ở Vòng 3 để xác minh |
| Lô của tôi ở vòng 3 (`lo1,3,4,6`) | Cả 4 bản sửa `lo*_fixed.json` hết lỗi cả lô và không tạo tác dụng phụ | `lo1 s05f39:p24` nằm giữa cụm điểm; `lo3 s03f45:p2,p4` mặt trắng đúng đầu xe; `lo4 s03f52:p42` đạt `3,99×1,80×1,54m`; `lo6 s01f43:p19` `dz_g=+0,057m` | Rút mẫu `60` box QC độc lập (`seed="2A202603239"`) |
| Một cảnh báo của script mà tôi cho là nhầm | Cảnh báo `L-Z` của `REF_BASE` trên `Pedestrian` ở `lo3` (`n=7`) và `L-SIZE` trên `Pedestrian` ở `lo5` (`n=10`) ở phiên bản đầu | `lo3` `Pedestrian` `median_base=-1,73m` lệch `-0,27m` so với `-1,46m`, nhưng `median_dz_ground=0,005m` (đường thực tế thấp hơn `-1,46m`); `lo5` `Ped` `l=0,98m` nhưng `E3=0,30` | Sửa script ưu tiên `ground_z` (khi đủ `n≥10` và `IQR<0,55m`) và so chéo 6 lô |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | T1: `s05f14:p7` (`Car`, `pp_score=0,864`); T4 QC: `lo1 s03f21:p20` | `p7` điểm score rất cao `0,864` nhưng nhìn `cam08` đầu xe MPV quay `-Y (270°)` chứ không phải `90,8°`, kèm lơ lửng `+0,43m`; `lo1 s03f21:p20` nhìn trên `cam01` là bãi xe đạp chứ không phải `Car` | Luôn kiểm chiếu camera thực tế thay vì chỉ nhìn score hay hình BEV |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: Ở `lo6`, mẫu QC `8` box có `3` lỗi lẻ `E6` (`s03f57:p33` bụi cỏ, `s04f47:p11` & `s05f41:p23` trên xe ego) khiến `qc_sample.py` gợi ý `Rework`, nhưng đối chiếu toàn lô thấy `E6` trên `lo6` chỉ là `8/192 (4,2%)` và `E2=0/8`, nên tôi giữ **Release** và đưa lỗi `E6` về `TK-4` (đồng thời tự nhắc cần lọc bỏ box ma vùng `r < 1,5 m` ở các pipeline sau).

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   - **Lỗi một box** (`E1`–`E8`) chỉ xảy ra rời rạc trên từng hộp đơn lẻ do nhiễu cục bộ (như `s05f19:p7` ở `lo5` nhận nhầm bụi cây làm `Pedestrian`), còn phần lớn các box khác trong lô vẫn đúng. **Lỗi cả lô** (`L-*`) là sai lệch cùng một kiểu lặp đi lặp lại có hệ thống trên toàn bộ lô hoặc toàn bộ một class (`n ≥ 5`), sửa được bằng một phép biến đổi đồng loạt (`fix_lot.py`).
   - Ví dụ mã **`L-Z`** ở **`lo6`**: trên `128` box `Car`, trung vị độ lệch đáy so với mặt đất LiDAR quanh box là **`median_dz_ground_car = +0,518 m`** (`IQR = 0,331 m`, tỉ lệ cờ `E2 = 71,1%`), và trên `59` `Cyclist` là **`+0,555 m`** (`E2 = 67,8%`). Người khác có thể xác minh lại bằng lệnh `python src/batch_checks.py data --out ...` kiểm tra `batch_report.json` phần `lo6` và mở các box `s01f43:p10` (`dz_g = +0,526 m`) hoặc `s01f56:p3` (`dz_g = +0,454 m`).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   - **Giữ phép sửa** khi toàn bộ các chỉ số ở `batch_report_sau_sua.json` hết cờ lỗi cả lô (`L-NONE`), các chỉ số hình học tiến sát chuẩn/mặt đất hơn và không làm lô xấu đi (cờ mới không tăng, không lệch ngược chiều ở class khác); **hoàn tác** ngay nếu chỉ số tệ đi hoặc phát sinh lỗi cả lô mới.
   - Ví dụ trên **`lo4`** (`--class Car --scale-l 1.17 --scale-w 1.17 --scale-h 1.17 --keep-base`): trước sửa `135` box `Car` có trung vị kích thước **`3,54 × 1,49 × 1,27 m`**, tỉ lệ đạt Bảng 4.3 là **`0,000`** (`0%`), tỉ lệ lỗi `E3` là **`35,6%`**; sau sửa kích thước trung vị đạt **`4,14 × 1,74 × 1,49 m`**, tỉ lệ đạt Bảng 4.3 tăng lên **`0,610`** (`61%`), `E3` giảm còn **`0,7%`** (tổng số cờ của `lo4` giảm từ `110` xuống `62`), trong khi `median_base_car` giữ nguyên ở `-1,70 m`. Xác minh lại ở Vòng 3 bằng cách mở **`≥ 2` box khác** chưa từng mở ở Vòng 2 (ví dụ `s03f52:p42` đạt `3,99 × 1,80 × 1,54 m` với `696` điểm và `s04f07:p6` đạt `4,75 × 1,85 × 1,51 m` với `4.414` điểm, khớp khít thân xe trên `cam01`/`cam08`).

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   - Chọn quyết định **`Hold`** (giữ nguyên `Hold` từ lúc khóa bài `lock-d25` cho tới khi nộp `submit-d25`, không được đổi sang Release/Rework).
   - Ghi rõ lý do thiếu mẫu vào trường **`"qc_shortfall"`** ngay trong mục của lô đó ở **`ket-qua/diagnosis.json`** (ví dụ `"qc_shortfall": "Chỉ còn 7 box đủ điều kiện trong bán kính 50 m sau sửa"`) và ghi kèm số lượng thực tế vào **`ket-qua/decision.md`**.
