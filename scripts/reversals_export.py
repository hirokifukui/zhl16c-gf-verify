"""Grid of GF_low steps that lengthen total stop time (supplement/reference_planner/reversals.csv).
usage: python3 reversals_export.py [OUT_CSV]   (default: reversals.csv in the current directory)"""
import sys
import csv, itertools
from engine import Params, Model
gfs = [x/100 for x in range(30, 101, 5)]
rows = []
for res in (1.0, 0.1):
    for D, BT, gh in itertools.product(range(21, 61, 3), [5, 10, 20, 30, 45, 60], [0.7, 0.85, 1.0]):
        prev = None
        for gl in gfs:
            if gl > gh: break
            m = Model(Params(gf_lo=gl, gf_hi=gh, v_up=9, check="exact", ndl_rule="gf_lo", stop_res=res))
            r = m.plan([(D, BT)])
            if not r["ok"]: continue
            if prev and r["total_stop"] > prev[1] + 1e-9:
                rows.append(dict(stop_resolution_min=res, depth_m=D, bottom_min=BT, gf_high=gh,
                                 gf_low_from=prev[0], gf_low_to=gl, stop_from=round(prev[1], 2),
                                 stop_to=round(r["total_stop"], 2), anchor_from_m=prev[2], anchor_to_m=r["first"]))
            prev = (gl, r["total_stop"], r["first"])
with open(sys.argv[1] if len(sys.argv) > 1 else "reversals.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), sum(r["stop_resolution_min"] == 1.0 for r in rows), sum(r["stop_resolution_min"] == 0.1 for r in rows))
