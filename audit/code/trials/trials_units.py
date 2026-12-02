"""Certified GF of the five trial schedules under three depth-pressure readings (surface 1 bar, air, 1b, W 0.0627).
  atm33 : 33 fsw = 1 atm (101.325 kPa)            -> 1 fsw = 0.0307045 bar
  navy  : 1 fsw = 3.0643 kPa (Andrew & Doolette footnote)
  msw   : DNC metric depths 40/6/3 msw, 0.1 bar/m, travel 18.288/9.144 m/min (= 60/30 fsw/min at 0.3048 m/fsw)
Descent 60 fsw/min, ascent 30 fsw/min; BT = leaving surface to leaving bottom. g* upper end printed to 6 digits."""
from fractions import Fraction as F
import maxgf as M
TR = [("NEDU shallow", 170, 30, [(40, 9), (30, 20), (20, 52), (10, 93)]),
      ("NEDU deep", 170, 30, [(70, 12), (60, 17), (50, 15), (40, 18), (30, 23), (20, 17), (10, 72)]),
      ("VVal-79 132/20", 132, 20, [(20, 9)]),
      ("DNC 7 min", 132, 20, [(20, 7)]),
      ("DNC 7+3 min", 132, 20, [(20, 7), (10, 3)])]
METRIC = {"DNC 7 min": (40, 20, [(6, 7)]), "DNC 7+3 min": (40, 20, [(6, 7), (3, 3)])}

def plan_fsw(D, BT, stops, bar_per_fsw):
    m = bar_per_fsw * 10                    # reference model: 10 m = 1 bar
    Dm = D * m; td = F(D, 60)
    segs = [("move", 0, Dm, td), ("stay", Dm, Dm, F(BT) - td)]; cur = Dm
    for d, t in stops:
        x = d * m; segs += [("move", cur, x, (cur - x) / (30 * m)), ("stop", x, x, F(t))]; cur = x
    segs.append(("move", cur, 0, cur / (30 * m)))
    return segs

def plan_msw(D, BT, stops):
    dr, ar = F(18288, 1000), F(9144, 1000)
    D = F(D); td = D / dr
    segs = [("move", 0, D, td), ("stay", D, D, F(BT) - td)]; cur = D
    for d, t in stops:
        x = F(d); segs += [("move", cur, x, (cur - x) / ar), ("stop", x, x, F(t))]; cur = x
    segs.append(("move", cur, 0, cur / ar))
    return segs

conv = {"atm33": F(101325, 33 * 10**5), "navy": F(30643, 10**6)}
print("schedule".ljust(16), "atm33".rjust(9), "navy".rjust(9), "msw".rjust(9))
for name, D, BT, st in TR:
    row = [M.fmt_up(M.certify(plan_fsw(D, BT, st, conv[k]))["g"], 6) for k in ("atm33", "navy")]
    row.append(M.fmt_up(M.certify(plan_msw(*METRIC[name]))["g"], 6) if name in METRIC else "-")
    print(name.ljust(16), *[r.rjust(9) for r in row])
