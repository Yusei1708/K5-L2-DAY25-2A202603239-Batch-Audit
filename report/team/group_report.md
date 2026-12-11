# Báo cáo nhóm · Day 25

- **Mã nhóm / Mã học viên:** `2A202603239` (làm **cá nhân**, mã vai `P1`, MSSV số trong bảng `TEAM.md`: `202603239`) · **Lớp:** `K5-L2`
- **Phân công:** Xem [TEAM.md](../../TEAM.md) — cá nhân `P1` (Vũ Văn Thắng) đảm nhiệm đầy đủ 3 vòng và 6 lô `lo1`–`lo6` trên CVAT local (`http://localhost:8080`, các task `D25-2A202603239-lo1`…`lo6` và bản kiểm chứng `lo*-fixed`).

## Tổng hợp 6 batch

| Batch | Số box (≤50m) | Chẩn đoán ban đầu | Phép sửa giữ lại (`fix_lot.py`) | Kết quả QC (`qc.csv`, 60 box) | Quyết định cuối | Nguyên nhân gốc |
| --- | ---: | --- | --- | --- | --- | --- |
| `lo1` | 219 | `L-XY` (dịch `+0,40; -0,40 m`, `shift_mag=0,43 m`, điểm vào box tăng `+43,6%` khi dịch lại) | `--dx -0.40 --dy 0.40` (`ALL`, 220 box) → `lo1_fixed.json` | `12` box: `3 OK`, `3 nhe`, `4 chinh`, `2 nang` (`E6` nóc xe ego & bụi cây lẻ) | **Release** | `quy trình` (bản gốc) |
| `lo2` | 114 | `L-NONE` (`Car` `4,39×1,83×1,56 m`, `dz_g=+0,079 m`, `shift=(0,0)`) | Không sửa (giữ bản gốc) | `9` box: `6 OK`, `2 nhe`, `1 chinh`, `0 nang` | **Release** | — |
| `lo3` | 183 | `L-YAW` (`8/9 = 88,9%` `Cyclist` ngược `180°` so với `Car` song song trong `8 m`) | `--class Cyclist --dyaw 3.141593` (`38` box) → `lo3_fixed.json` | `11` box: `3 OK`, `2 nhe`, `5 chinh`, `1 nang` (`E1=0/11`, còn `E4/E6` lẻ) | **Release** | `nhãn` (bản gốc) |
| `lo4` | 170 | `L-SIZE` (`135` `Car` `3,54×1,49×1,27 m`, `0%` Bảng 4.3, `E3=35,6%`) | `--class Car --scale-l 1.17 --scale-w 1.17 --scale-h 1.17 --keep-base` → `lo4_fixed.json` | `11` box: `7 OK`, `2 nhe`, `1 chinh`, `1 nang` (`E3=0/11`) | **Release** | `quy trình` (bản gốc) |
| `lo5` | 182 | `L-NONE` (`Car` `dz_g=+0,143 m`, `Cyclist` `+0,026 m`) | Không sửa (giữ bản gốc) | `9` box: `3 OK`, `4 nhe`, `2 chinh`, `0 nang` (`E4/E6` lẻ) | **Release** | — |
| `lo6` | 192 | `L-Z` (`Car` `dz_g=+0,518 m`, `E2=71,1%`, `Cyclist` `+0,555 m`) | `--dz -0.50` (`ALL`, 192 box) → `lo6_fixed.json` | `8` box: `2 OK`, `2 nhe`, `2 chinh`, `2 nang` (`E2=0/8`; `3 E6` lỗi lẻ PP) | **Release** | `cảm biến` (bản gốc) |

## Dẫn chứng trong thư mục bài nộp (`ket-qua/`)

- **T1 (Mốc đối chiếu Day 24 `s05f14`):** [prelabel_report.md](../../ket-qua/prelabel_report.md) — sửa 10 box đầu + thêm 2 box `E5` tốn `4,0` công so với `26,0` vẽ mới (tiết kiệm `84,6%`); toàn frame so với `day24_v1.csv` tốn `11,0` công so với `18,0` (tiết kiệm `38,9%`).
- **T2 (Kế hoạch & ngân sách):** [audit_plan.md](../../ket-qua/audit_plan.md) — đã push trước hạn tại commit `61c0f30` và ghi thay đổi Vòng 2/Vòng 3 lúc `16:10` ở mục 5.
- **T3 (Script đo cả lô):** [batch_checks.py](../../src/batch_checks.py), [batch_report.json](../../ket-qua/batch_report.json), [flags.csv](../../ket-qua/flags.csv), [script_note.md](../../ket-qua/script_note.md).
- **T4 (Soi, sửa & xác minh):** [audit_log.csv](../../ket-qua/audit_log.csv) (đúng `30/40` lượt `opened=Y`: `18` Vòng 2 + `12` Vòng 3), [fix_log.csv](../../ket-qua/fix_log.csv), [batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json) (`6/6` lô đạt `L-NONE`), cùng 4 tệp `lo1_fixed.json`, `lo3_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json`.
- **T5 (Lỗi model & phiếu lỗi):** [model_defect_report.md](../../ket-qua/model_defect_report.md) và 4 phiếu [TK-1.md](../../ket-qua/tickets/TK-1.md), [TK-2.md](../../ket-qua/tickets/TK-2.md), [TK-3.md](../../ket-qua/tickets/TK-3.md), [TK-4.md](../../ket-qua/tickets/TK-4.md).
- **T6 (QC & phán quyết):** [qc.csv](../../ket-qua/qc.csv), [decision.md](../../ket-qua/decision.md), [diagnosis.json](../../ket-qua/diagnosis.json) (đã khóa tại tag `lock-d25`).
- **T7–T8 (Slide trình bày):** [present.pdf](../../ket-qua/present.pdf) (5 slide chỉ gồm bảng, biểu đồ và sơ đồ).

## Kiểm chứng hỗ trợ AI (theo RULES.md)

Trong quá trình làm bài có sử dụng công cụ AI hỗ trợ trích xuất ảnh lưới tọa độ BEV/Side/Front + chiếu 3D lên 7 camera (`local/tools/`), gợi ý hàm kiểm tra trong `src/batch_checks.py` và kiểm soát quy trình `labkit`. Mọi quy tắc và kết quả đều được kiểm chứng độc lập bằng: (1) chạy `17` unit test (`python -m unittest discover tests`), (2) đọc trực tiếp toàn bộ `30` box T4 và `60` box QC trên ảnh chiếu camera + LiDAR 3 góc nhìn, (3) đẩy bản sửa lên các task CVAT `D25-2A202603239-lo*-fixed` để kiểm tra hình học và vượt qua toàn bộ kiểm định `labkit` (`plan`, `script`, `audit`, `lock`, `submit`).

## Kết luận và điều bỏ sót

- Cả 4 lô lỗi (`lo1`, `lo3`, `lo4`, `lo6`) đều khắc phục hoàn toàn bằng biến đổi đồng loạt và giữ **Release** cùng với 2 lô sạch (`lo2`, `lo5`).
- **Điều bỏ sót tự nhận:** Chưa thêm bộ lọc hậu xử lý loại box ma sát xe thu (`r < 1,5 m`, chiếm `5/60` mẫu QC ở `lo1/lo4/lo6`), chưa mở kiểm riêng class `Bus` (`n=2` ở `lo2`), và chưa quét đủ toàn bộ `E5` bỏ sót vật thể ở tầm xa `30–50 m`. (Chưa đổi quyết định sau khóa nên không tạo `verdict_revised.json`.)
