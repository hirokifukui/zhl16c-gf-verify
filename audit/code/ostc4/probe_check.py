# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Hiroki Fukui.
"""Big OSTC residual rows: compare the tissue state OSTC used to place the first stop (the rolled-back
3-m probe ascent) with the state on actual arrival at that stop. Reference variant: W 0.0493, initial 0.7902."""
import sys
from fractions import Fraction as F
import maxgf as M
from mpmath import iv
_b = M._Consts.build
def b(self):
    _b(self); self.W = M.q("0.0493")
M._Consts.build = b; M.K.build()
M.equilibrium = lambda: [M.q("0.7902") * (M.K.SURF - M.K.W)] * 16
def ceil_depth(P, g):
    # depth (m) where rho = g, per compartment: (p - A)/(a + cA) = g  ->  A = (p - g a)/(1 + g c)
    g = M.q(g); return max(((p - g * a) / (1 + g * c) - M.K.SURF) / M.K.G for p, a, c in zip(P, M.K.A, M.K.C))
for D, BT, gl, path_to_probe, probe, arrive in [
    (30, 25, "0.40", [(30, 20, 60), (20, 10, 60)], (10, F(10) - F("3.33334"), 21), (10, 9, 6)),
    (45, 15, "1.00", [(45, 35, 60), (35, 25, 60), (25, 15, 60), (15, 5, 60)], (5, F(5) - F("3.33334"), 21), (5, 3, 13))]:
    P = M.equilibrium(); P = M.propagate(P, 0, D, F(D, 18)); P = M.propagate(P, D, D, F(BT) - F(D, 18))
    for a, c, s in path_to_probe: P = M.propagate(P, a, c, F(s, 60))
    Pp = M.propagate(P, probe[0], probe[1], F(probe[2], 60))
    Pa = M.propagate(P, arrive[0], arrive[1], F(arrive[2], 60))
    cp, ca = ceil_depth(Pp, gl), ceil_depth(Pa, gl)
    print(f"{D}/{BT} GF_low {gl}: ceiling after the rolled-back probe ({float(probe[1]):.3f} m) = {float(cp.b):.3f} m; "
          f"ceiling on arrival at {arrive[1]} m = {float(ca.a):.3f}..{float(ca.b):.3f} m; "
          f"max rho at arrival = {float(max(r.b for r in M.rhos(Pa, arrive[1]))):.5f}")
