"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

CAR_REF_SIZE = (4.42, 1.80, 1.55)


def _yaw_diff(a, b):
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


def _yaw_diff_mod180(a, b):
    d = abs(a - b) % math.pi
    return min(d, math.pi - d)


def _elevated_window(box, ctx, pad=1.2):
    pts, u, v = ctx.footprint(box)
    ground = ctx.ground_z(box)
    floor = (ground if ground is not None else base(box)) + 0.25
    ceil = (ground if ground is not None else base(box)) + 4.0
    return pts[(u <= box["l"] / 2 + pad) & (v <= box["w"] / 2 + pad) & (pts[:, 2] >= floor) & (pts[:, 2] <= ceil)]


def batch_rule_base(lot, ctx):
    """Median box base vs local ground_z (preferred) and REF_BASE fallback per class (L-Z)."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 5:
            continue
        values = [base(b) for b in group]
        median = round(statistics.median(values), 3)
        key = cls.lower()
        evidence[f"median_base_{key}"] = median
        evidence[f"n_{key}"] = len(group)

        dz_ground = sorted(base(b) - g for b in group if (g := ctx.ground_z(b)) is not None)
        e2_rate = sum(bool(rule_base(b, ctx)) for b in group) / len(group)
        evidence[f"e2_rate_{key}"] = round(e2_rate, 3)

        if len(dz_ground) >= 5:
            med_dz = round(statistics.median(dz_ground), 3)
            iqr_dz = round(float(np.percentile(dz_ground, 75) - np.percentile(dz_ground, 25)), 3)
            evidence[f"median_dz_ground_{key}"] = med_dz
            evidence[f"iqr_dz_ground_{key}"] = iqr_dz
            if len(dz_ground) >= 10 and abs(med_dz) > 0.30 and e2_rate > 0.50 and iqr_dz < 0.55:
                flag = True
                evidence[f"ref_{key}"] = ref
                evidence[f"suggested_dz_{key}"] = round(-med_dz, 3)
        elif abs(median - ref) > 0.30:
            flag = True
            evidence[f"ref_{key}"] = ref
            evidence[f"suggested_dz_{key}"] = round(ref - median, 3)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Median dimensions, Table 4.3 in-bounds ratio, and E3 rate per class (L-SIZE)."""
    evidence, flag = {}, False
    for cls, bounds in SIZES.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 10:
            continue
        key = cls.lower()
        med_l = round(statistics.median(b["l"] for b in group), 3)
        med_w = round(statistics.median(b["w"] for b in group), 3)
        med_h = round(statistics.median(b["h"] for b in group), 3)
        in_43 = sum(all(lo <= b[ax] <= hi for ax, (lo, hi) in zip("lwh", bounds)) for b in group) / len(group)
        e3_rate = sum(bool(rule_size(b, ctx)) for b in group) / len(group)
        evidence[f"n_{key}"] = len(group)
        evidence[f"median_lwh_{key}"] = [med_l, med_w, med_h]
        evidence[f"in_table_4_3_{key}"] = round(in_43, 3)
        evidence[f"e3_rate_{key}"] = round(e3_rate, 3)

        cls_flag = e3_rate > 0.30 or (len(group) >= 15 and in_43 < 0.25)
        if cls == "Car":
            ratios = [round(med_l / CAR_REF_SIZE[0], 3), round(med_w / CAR_REF_SIZE[1], 3), round(med_h / CAR_REF_SIZE[2], 3)]
            evidence["car_ratio_vs_ref"] = ratios
            if any(abs(r - 1.0) > 0.15 for r in ratios):
                cls_flag = True
        if cls_flag:
            flag = True
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def batch_rule_xy(lot, ctx):
    """Coarse-to-fine 2D global shift search maximizing capped in-box elevated LiDAR points (L-XY)."""
    evidence, flag = {}, False
    samples = []
    for b in lot:
        pts, _, _ = ctx.footprint(b)
        g = ctx.ground_z(b)
        floor = (g if g is not None else base(b)) + 0.25
        ceil = (g if g is not None else base(b)) + 3.5
        rad = max(b["l"], b["w"]) / 2.0 + 1.8
        m = (np.hypot(pts[:, 0] - b["x"], pts[:, 1] - b["y"]) <= rad) & (pts[:, 2] >= floor) & (pts[:, 2] <= ceil)
        sub = pts[m, :2]
        if len(sub) >= 10:
            c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
            samples.append((b["x"], b["y"], b["l"] / 2.0, b["w"] / 2.0, c, s, sub))
    if len(samples) < 5:
        return {"flag": False, "type": "L-NONE", "evidence": evidence}

    def eval_shift(sx, sy):
        cap = tot = 0
        for bx, by, hl, hw, c, s, sub in samples:
            dx = sub[:, 0] - (bx + sx)
            dy = sub[:, 1] - (by + sy)
            u = np.abs(c * dx + s * dy)
            v = np.abs(-s * dx + c * dy)
            cnt = int(np.count_nonzero((u <= hl) & (v <= hw)))
            tot += cnt
            cap += min(cnt, 30)
        return cap, tot

    zero_cap, zero_tot = eval_shift(0.0, 0.0)
    best = (zero_cap, zero_tot, 0.0, 0.0)
    for sx in np.linspace(-1.2, 1.2, 13):
        for sy in np.linspace(-1.2, 1.2, 13):
            cap, tot = eval_shift(float(sx), float(sy))
            if (cap, tot) > (best[0], best[1]):
                best = (cap, tot, float(sx), float(sy))
    cx0, cy0 = best[2], best[3]
    for sx in np.linspace(cx0 - 0.2, cx0 + 0.2, 9):
        for sy in np.linspace(cy0 - 0.2, cy0 + 0.2, 9):
            cap, tot = eval_shift(float(sx), float(sy))
            if (cap, tot) > (best[0], best[1]):
                best = (cap, tot, float(sx), float(sy))

    best_cap, best_tot, best_dx, best_dy = best
    best_dx, best_dy = round(best_dx, 3), round(best_dy, 3)
    mag = round(math.hypot(best_dx, best_dy), 3)
    gain_cap = round((best_cap - zero_cap) / max(zero_cap, 1), 3)
    gain_tot = round((best_tot - zero_tot) / max(zero_tot, 1), 3)

    evidence.update({
        "n_xy_boxes": len(samples),
        "suggested_dx": best_dx,
        "suggested_dy": best_dy,
        "shift_mag": mag,
        "zero_cap": zero_cap,
        "best_cap": best_cap,
        "gain_cap_pct": round(gain_cap * 100, 1),
        "zero_tot_pts": zero_tot,
        "best_tot_pts": best_tot,
        "gain_tot_pct": round(gain_tot * 100, 1),
    })
    if mag >= 0.25 and gain_cap >= 0.05:
        flag = True
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """Cyclist vs nearest Car & parallel Car within 8m (>135 deg) + Vehicle PCA error (L-YAW)."""
    evidence, flag = {}, False

    cyc_pairs, cyc_flips = 0, 0
    par_pairs, par_flips = 0, 0
    for b in lot:
        if b["label"] != "Cyclist":
            continue
        cars = [n for n in ctx.neighbors(b, 8.0) if n["label"] == "Car"]
        if not cars:
            continue
        nearest = min(cars, key=lambda c: math.hypot(c["x"] - b["x"], c["y"] - b["y"]))
        cyc_pairs += 1
        if _yaw_diff(b["yaw"], nearest["yaw"]) > math.radians(135):
            cyc_flips += 1
        par_cars = [c for c in cars if _yaw_diff_mod180(b["yaw"], c["yaw"]) < math.radians(35)]
        if par_cars:
            pnear = min(par_cars, key=lambda c: math.hypot(c["x"] - b["x"], c["y"] - b["y"]))
            par_pairs += 1
            if _yaw_diff(b["yaw"], pnear["yaw"]) > math.radians(135):
                par_flips += 1

    if cyc_pairs:
        evidence["cyclist_car_pairs_8m"] = cyc_pairs
        evidence["cyclist_flip_rate"] = round(cyc_flips / cyc_pairs, 3)
    if par_pairs:
        par_rate = round(par_flips / par_pairs, 3)
        evidence["parallel_pairs_8m"] = par_pairs
        evidence["parallel_flip_rate"] = par_rate
        if par_pairs >= 5 and par_rate >= 0.65:
            flag = True
            evidence["note_camera_verify"] = "Can xac nhan bang anh camera >= 2 lan"

    for cls in ("Car", "Truck", "Bus"):
        errs = []
        for b in lot:
            if b["label"] != cls:
                continue
            pts = ctx.points_in(b)
            ground = ctx.ground_z(b)
            floor = (ground if ground is not None else base(b)) + 0.25
            elev = pts[pts[:, 2] >= floor, :2]
            if len(elev) < 25:
                continue
            xy = elev - elev.mean(axis=0)
            vals, vecs = np.linalg.eigh(np.cov(xy.T))
            if vals[0] <= 1e-6 or vals[1] / vals[0] < 3.0:
                continue
            pca_yaw = math.atan2(vecs[1, 1], vecs[0, 1])
            errs.append(math.degrees(_yaw_diff_mod180(b["yaw"], pca_yaw)))
        if len(errs) >= 5:
            med_err = round(statistics.median(errs), 2)
            evidence[f"pca_n_{cls.lower()}"] = len(errs)
            evidence[f"pca_median_err_deg_{cls.lower()}"] = med_err
            if med_err > 20.0:
                flag = True

    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_other(lot, ctx):
    """Other lot-wide anomalies: excessive E6 empty boxes or duplicate overlapping boxes (L-OTHER)."""
    evidence, flag = {}, False
    if len(lot) >= 10:
        e6_rate = sum(bool(rule_points(b, ctx)) for b in lot) / len(lot)
        evidence["e6_rate"] = round(e6_rate, 3)
        dups = 0
        for b in lot:
            nbs = ctx.neighbors(b, 1.0)
            if any(abs(o["x"] - b["x"]) < 0.5 and abs(o["y"] - b["y"]) < 0.5 for o in nbs):
                dups += 1
        dup_rate = dups / len(lot)
        evidence["near_dup_rate"] = round(dup_rate, 3)
        if e6_rate > 0.40 or dup_rate > 0.20:
            flag = True
    return {"flag": flag, "type": "L-OTHER" if flag else "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
