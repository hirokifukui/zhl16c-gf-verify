"""Witness for S6: with constant target depths within ±0.1 m and rates in range, one constant GF (0.844)
fits all five UEMIS SDA means within ±2 min. Certified GF of descent / stay / direct ascent at t - 2 and t + 2.
Run: python3 uemis_depth_witness.py   (writes uemis_depth_witness_out.md)"""
from fractions import Fraction as F
import maxgf as M

ROWS = [  # nominal msw, target depth, descent, ascent (m/min), mean (min) from Table 3
    (15, F("15.0"), 18, 9, F("70.0")), (20, F("20.1"), 20, 12, F("33.3")), (30, F("30.0"), 18, 9, F("15.7")),
    (40, F("40.0"), F("16.7"), 6, F("11.5")), (50, F("49.9"), F("16.7"), 12, F("8.7"))]
G = F("0.844")


def E(d, vd, va, t):
    td = d / F(vd)
    return M.certify([("move", 0, d, td), ("stay", d, d, t - td), ("move", d, 0, d / F(va))])["g"]


lines = ["# uemis_depth_witness.py output", "",
         "| nominal msw | target depth (m) | descent | ascent | mean (min) | GF at mean - 2 | GF at mean + 2 | contains 0.844 |",
         "|---:|---:|---:|---:|---:|---|---|---|"]
lo_all, hi_all, ok = F(0), F(9), True
for n, d, vd, va, t in ROWS:
    a, b = E(d, vd, va, t - 2), E(d, vd, va, t + 2)
    inside = M.to_frac(a, "hi") < G < M.to_frac(b, "lo")
    ok &= inside
    lo_all, hi_all = max(lo_all, M.to_frac(a, "hi")), min(hi_all, M.to_frac(b, "lo"))
    lines.append(f"| {n} | {float(d):g} | {float(vd):g} | {va} | {float(t):g} | ≤ {M.fmt_up(a, 8)} | ≥ {M.fmt_down(b, 8)} | {'yes' if inside else 'no'} |")
lines += ["", f"All five windows contain GF 0.844: {ok}. Common range contains [{M.fmt_up(M.q(lo_all), 8)}, {M.fmt_down(M.q(hi_all), 8)}]."]
open("uemis_depth_witness_out.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
