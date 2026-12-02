# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Hiroki Fukui.
"""hwOS driver output (hwOS metres, 1 m = 0.09807 bar) -> reference depths (10 m = 1 bar) for score2.py.
Bottom depth is the grid depth (fed at 100 mbar/m); stops, anchor: hwOS metres x 0.9807."""
import sys
from decimal import Decimal as D
K = D("0.9807")
for line in sys.stdin:
    head, tail = line.split("|", 1)
    h = head.split(); dep = D(h[0])
    out = []
    first = True
    for seg in tail.strip().strip(";").split(";"):
        p = seg.split()
        k, a, b, t = p[0], D(p[1]), D(p[2]), p[3]
        a = dep if first else (a * K).normalize()
        b = (b * K).normalize()
        first = False
        out.append(f"{k} {a} {b} {t};")
    print(f"{h[0]} {h[1]} {h[2]} {h[3]} {(D(h[4]) * K).normalize()} {h[5] if len(h) > 5 else ''} | " + " ".join(out))
