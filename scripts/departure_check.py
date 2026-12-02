"""Moves decided from the departure state (S3 item 14; Lean: Deco/Departure.lean, departure_move_safe).

Premises of departure_move_safe for one constant-rate ascent with fixed gas and GF rising linearly:
  (1) the tissue at departure complies at departure, with the departure GF;
  (2) the tissue at departure passes the destination check (destination ambient, destination GF);
  (3) inspired inert-gas pressure at departure does not exceed destination ambient pressure.
Part A: in the reference model, premise (3) for every 3-m step on air (exact rationals).
Part B: DecoTengu 0.14.1, ZH_L16C_GF, air, its own model and pressure map; 4 square profiles x 3 settings; every
        ascent that follows a decompression stop; premises (1)-(3) evaluated with DecoTengu's own ceiling_limit.
Part C: a long move breaking premise (3): compartment 1, GF 0.40, 50 m to the surface in 5 min, reference model.
Run: PYTHONPATH=<decotengu-0.14.1 dir> python3 departure_check.py   (writes departure_check_out.txt)"""
from fractions import Fraction as F
import decotengu
import maxgf as M

out = ["# departure_check.py output", ""]
# A: reference model, 3-m steps on air: 0.79 (A0 - 0.0627) <= A0 - 0.3 for A0 >= 1.3 bar
f, w = F("0.79"), F("0.0627")
margin = lambda A0: (A0 - F(3, 10)) - f * (A0 - w)
steps = [F(13, 10) + F(3, 10) * j for j in range(30)]          # 3 m ... 90 m
assert all(margin(A0) > 0 for A0 in steps) and margin(F(13, 10)) == min(margin(A0) for A0 in steps)
out.append(f"A. Reference model, air: destination ambient minus inspired N2 at departure, every 3-m step from 3 to 90 m: "
           f"> 0; smallest {float(margin(F(13, 10))):.6f} bar (step 3 m -> surface); the margin grows with depth")
# B: DecoTengu runs
n_moves = 0; mins = [None] * 3
for gl, gh in ((.30, .70), (.40, .85), (.50, .80)):
    for d, bt in ((30, 25), (40, 20), (45, 30), (50, 25)):
        e = decotengu.create(); e.model = decotengu.ZH_L16C_GF(); e.model.gf_low, e.model.gf_high = gl, gh
        e.add_gas(0, 21)
        steps_ = list(e.calculate(d, bt + d / e.descent_rate))
        for s0, s1 in zip(steps_, steps_[1:]):
            if not (s0.phase == "deco_stop" and s1.phase == "ascent"):
                continue
            n_moves += 1
            m = (s0.abs_p - e.model.ceiling_limit(s0.data, gf=s0.data.gf),
                 s1.abs_p - e.model.ceiling_limit(s0.data, gf=s1.data.gf),
                 s1.abs_p - 0.79 * (s0.abs_p - e.model.water_vapour_pressure))
            mins = [x if y is None else min(x, y) for x, y in zip(m, mins)]
assert n_moves == 69 and min(mins) > 0
out.append(f"B. DecoTengu 0.14.1 (own model and pressure map), 4 profiles x 3 settings: {n_moves} ascents after a stop "
           f"({16 * n_moves} compartment checks); smallest margins (bar of ambient pressure): premise 1 {mins[0]:.6f}, "
           f"premise 2 {mins[1]:.6f}, premise 3 {mins[2]:.6f}")
# C: long move, reference model, compartment 1
k, a, c = M.K.K[0], M.K.A[0], M.K.C[0]
g = M.q("0.40"); p0 = M.q("1.774943")
B1 = M.amb(0) + g * (a + c * M.amb(0))
P = M.propagate([p0] * 16, 50, 0, 5)[0]
assert p0.b <= B1.a and P.a > B1.b and M.insp(50).a > M.amb(0).b
out.append(f"C. Compartment 1, GF 0.40, 50 m -> surface in 5 min from tissue {M.fmt_near(p0, 6)} bar: destination bound "
           f"{M.fmt_near(B1, 6)} bar (destination check passes); arrival tissue in [{M.fmt_down(P, 6)}, {M.fmt_up(P, 6)}] bar "
           f"(violates); inspired N2 at departure {M.fmt_near(M.insp(50), 4)} bar > destination ambient 1 bar (premise 3 fails)")
open("departure_check_out.txt", "w").write("\n".join(out) + "\n")
print("\n".join(out))
