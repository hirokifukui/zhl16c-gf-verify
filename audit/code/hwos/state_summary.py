# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Hiroki Fukui.
"""Least GF margin of the hwOS planner's own simulated tissues (p2_deco_state*.c log), per grid line.
Each plan event gives the margin on arrival at a depth (R, tissue before the exposure) and at the end of the exposure
(E), with the engine's coefficients and its GF rule; the last plan block of each line is the plan the driver prints.
usage: python3 state_summary.py STATE_LOG DRIVER_OUT [LABEL]  -> one summary line; lines flagged 0x80 are excluded."""
import sys
warn = {" ".join(l.split()[:4]) for l in open(sys.argv[2]) if int(l.split("|")[0].split()[5], 16) & 0x80}
ev, cur = {}, None
for l in open(sys.argv[1]):
    p = l.split()
    if p[0] == "ROW": cur = " ".join(p[1:5]); ev[cur] = ([], [])
    elif p[0] == "PLAN": ev[cur] = ([], [])
    elif p[0] == "R": ev[cur][0].append(float(p[3]))
    elif p[0] == "E": ev[cur][1].append(float(p[4]))
rows = {k: v for k, v in ev.items() if k not in warn}
bad = [k for k, (r, e) in rows.items() if min(r + e) < 0]
arr = sum(1 for r, e in rows.values() if min(r) < 0 <= min(e))
lab = sys.argv[3] if len(sys.argv) > 3 else sys.argv[1]
print(f"{lab}: lines {len(rows)} (excl. {len(warn)} flagged 0x80), margin < 0 at some event {len(bad)} "
      f"(arrival only {arr}), least margin {min(min(r + e) for r, e in rows.values()):.9g}")
