# TEAM · Day 25

- Mã nhóm: 2A202603239 (Cá nhân — Mã HV: 2A202603239)
- Lớp: K5-L2

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. Thực hiện theo hình thức **cá nhân** (1 thành viên `P1` đảm nhiệm đủ 3 vòng và toàn bộ 6 lô `lo1` … `lo6`).

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 202603239 | Vũ Văn Thắng | P1 | Toàn bộ 6 lô lo1–lo6 (làm cá nhân, Mã HV đầy đủ: 2A202603239): T1–T8, script, audit, sửa lô, QC, báo cáo |

## Chia vòng

Thực hiện cá nhân nên `P1` phụ trách cả 3 vòng (Đọc báo cáo script → Mở box và sửa → Xác minh sau sửa) cho toàn bộ 6 lô `lo1`–`lo6` trên cùng máy cục bộ (`http://localhost:8080`).

| Vòng | P1 |
| --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2, lo3, lo4, lo5, lo6 |
| 2 · Mở box và sửa | lo1, lo2, lo3, lo4, lo5, lo6 |
| 3 · Xác minh sau sửa | lo1, lo2, lo3, lo4, lo5, lo6 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 (Vũ Văn Thắng) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P1 (Vũ Văn Thắng) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P1 (Vũ Văn Thắng) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P1 (Vũ Văn Thắng) |
| Trình bày, tên tệp, slide | P1 (Vũ Văn Thắng) |

Tất cả 6 task CVAT nằm trên máy cục bộ (`http://localhost:8080`). Sau khi mở box và sửa, ghi nhận quyết định thay đổi đưa vào slide 4.
