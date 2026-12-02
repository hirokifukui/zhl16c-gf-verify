"""Sensitivity of the 90-plan reconstruction verdicts to the reference pressure map:
pair verdicts and g* > GF_high counts per setting under four maps (surface bar, bar/m),
tissues equilibrated at that surface pressure; schedules and anchors unchanged."""
from dataclasses import replace
from fractions import Fraction
from engine import Model
from impls import IMPL, GFS, PROF
import maxgf as M
MAPS = [("1", "0.1"), ("1", "0.09985"), ("1.01325", "0.1"), ("1.01325", "0.09985")]
plans = []
for gl, gh in GFS:
    for name, p in IMPL.items():
        m = Model(replace(p, gf_lo=gl, gf_hi=gh))
        for pn, pr in PROF:
            r = m.plan(pr)
            plans.append((f"{int(gl*100)}/{int(gh*100)}", name, pn, Fraction(str(gl)), Fraction(str(gh)), r["segs"], r["first"]))
print("| map (surface bar, bar/m) | setting | g* > GF_high | pair violated | violated by reconstruction |")
print("|---|---|---:|---:|---|")
for s, g in MAPS:
    M.set_pressure(s, g)
    for st in ("30/70", "40/85", "50/80"):
        sub = [x for x in plans if x[0] == st]
        gv = sum(M.certify(x[5])["g"].a > M.q(x[4]).b for x in sub)
        vv = [x for x in sub if M.complies(x[5], x[3], x[4], x[6])["verdict"] == "violate"]
        by = {}
        for x in vv: by[x[1]] = by.get(x[1], 0) + 1
        print(f"| {s}, {g} | {st} | {gv} | {len(vv)} | {', '.join(f'{k} {v}' for k, v in by.items())} |", flush=True)
M.set_pressure("1", Fraction(1, 10))
