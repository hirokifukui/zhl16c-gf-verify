# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Hiroki Fukui.
"""hwOS planner's own simulated path (last PLAN block of each ROW in the observation log) -> driver format in
reference depths. Each exposure E m n: n = 0 -> 6 s, n > 0 -> n minutes, at m hwOS metres (x 0.9807 = reference m);
the change of depth before an exposure is instantaneous (the planner exposes the tissue at the new depth)."""
import sys
from decimal import Decimal as D
K = D("0.9807")
anch = {}
for l in open(sys.argv[2]):
    h = l.split("|")[0].split(); anch[tuple(h[:4])] = D(h[4])
rows, cur = [], None
for l in open(sys.argv[1]):
    p = l.split()
    if p[0] == "ROW": cur = [p[1:5], []]; rows.append(cur)
    elif p[0] == "PLAN": cur[1] = []
    elif p[0] == "E": cur[1].append((int(p[1]), int(p[2])))
VAR = sys.argv[3] if len(sys.argv) > 3 else ""
for key, ev in rows:
    dep = D(key[0]); pos = dep; segs = []; prev_m = None
    for m, n in ev:
        if "fill" in VAR and prev_m is not None and prev_m - m > 1:
            for mm in range(prev_m - 1, m, -1):          # time the planner skipped: 6 s per metre
                y = (D(mm) * K).normalize()
                segs.append(f"A {pos} {y} 0;"); pos = y; segs.append(f"S {y} {y} {D(6)/D(60)};")
        x = (D(m) * K).normalize()
        if "linear" in VAR and n == 0 and x < pos:
            segs.append(f"A {pos} {x} {D(6)/D(60)};"); pos = x       # continuous 1-m ascent in 6 s
        else:
            if x != pos: segs.append(f"A {pos} {x} 0;"); pos = x
            segs.append(f"S {x} {x} {D(6)/D(60) if n == 0 else n};")
        prev_m = m
    if pos != 0: segs.append(f"A {pos} 0 0;")
    print(f"{key[0]} {key[1]} {key[2]} {key[3]} {(anch[tuple(key)] * K).normalize()} | " + " ".join(segs))
