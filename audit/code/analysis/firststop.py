"""Rows violating with the anchor at the deepest stop: is the arrival at the deepest stop itself violating?"""
import sys, json
from fractions import Fraction as F
import maxgf as M
RATE = 18
def segs_of(line):
    head, tail = line.split("|", 1)
    d, bt = F(head.split()[0]), F(head.split()[1]); td = d / RATE
    segs = [("move", 0, d, td), ("stay", d, d, bt - td)]
    for st in tail.strip().strip(";").split(";"):
        p = st.split()
        if not p: continue
        k, a, b, t = p[0], *(F(x) for x in p[1:4])
        a = a.limit_denominator(10**6); b = b.limit_denominator(10**6); t = t.limit_denominator(10**9)
        segs.append(("move", a, b, t) if k == "A" else ("stop", a, a, t))
    return head.split(), segs
viol = arr = 0; other = []
for line in open(sys.argv[1]):
    h, segs = segs_of(line)
    stops = [s[1] for s in segs if s[0] == "stop"]
    if not stops: continue
    anc = max(stops); L, H = F(int(h[2]), 100), F(int(h[3]), 100)
    if M.complies(segs, L, H, anc)["verdict"] != "violate": continue
    viol += 1
    P = M.equilibrium()
    for k, d0, d1, T in segs:
        P = M.propagate(P, d0, d1, T)
        if k == "move" and d1 == anc and d0 > d1:
            break
    if any((M.q(L) - r).b < 0 for r in M.rhos(P, anc)): arr += 1
    else: other.append(" ".join(h[:4]))
print(f"violate {viol}; already at arrival at the deepest stop {arr}; elsewhere {len(other)}: {other}")
