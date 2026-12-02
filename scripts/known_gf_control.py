"""Control: NDLs of a known algorithm on the reference scale (S6).
DecoTengu 0.14.1 public API (Engine.calculate; NDL = longest whole-minute bottom time, counted from leaving the
surface, with an empty decompression table), air, descent 18 and ascent 9 m/min, DecoTengu's own pressure map;
ZH_L16C_GF and ZH_L16B_GF at 85/85 and 30/85. Each NDL n is consistent with the constant GFs in
[E_d(n), E_d(n+1)) on the reference scale (descent 18 m/min, stay until n, direct ascent 9 m/min); with a
whole-minute error e the sets widen to [E_d(n - e), E_d(n + 1 + e)).
Run: PYTHONPATH=<decotengu-0.14.1 dir> python3 known_gf_control.py"""
import math
from fractions import Fraction as F
import decotengu
from decotengu.model import ZH_L16C_GF, ZH_L16B_GF
from maxgf import certify, to_frac

DEPTHS = (15, 20, 30, 40, 50)


def ndl(model_cls, gl, gh, d):
    def nostop(n):
        e = decotengu.create()
        e.model = model_cls(); e.model.gf_low, e.model.gf_high = gl, gh
        e.descent_rate, e.ascent_rate = 18, 9
        e.add_gas(0, 21)
        list(e.calculate(d, n))
        return len(e.deco_table) == 0
    n = math.ceil(d / 18)
    while nostop(n + 1):
        n += 1
    return n


def E(d, t):
    td = F(d, 18)
    return certify([("move", 0, d, td), ("stay", d, d, F(t) - td), ("move", d, 0, F(d, 9))])["g"]


def fit(ns, e):
    lo = max(to_frac(E(d, max(F(n - e), F(d, 18) + F(1, 100))), "hi") for d, n in zip(DEPTHS, ns))
    hi = min(to_frac(E(d, n + 1 + e), "lo") for d, n in zip(DEPTHS, ns))
    return "fit" if lo < hi else ("no fit" if min(to_frac(E(d, n + 1 + e), "hi") for d, n in zip(DEPTHS, ns))
                                  <= max(to_frac(E(d, max(F(n - e), F(d, 18) + F(1, 100))), "lo") for d, n in zip(DEPTHS, ns))
                                  else "undetermined")


lines = ["# known_gf_control.py output", "",
         "| model, GF | NDL at 15, 20, 30, 40, 50 m (min) | one constant GF within 0 / 1 / 2 / 3 whole minutes |",
         "|---|---|---|"]
for name, cls in (("ZH-L16C-GF", ZH_L16C_GF), ("ZH-L16B-GF", ZH_L16B_GF)):
    for gl, gh in ((0.85, 0.85), (0.30, 0.85)):
        ns = [ndl(cls, gl, gh, d) for d in DEPTHS]
        lines.append(f"| {name}, {round(gl*100)}/{round(gh*100)} | {', '.join(map(str, ns))} | {' / '.join(fit(ns, e) for e in range(4))} |")
# constant-GF sets matching all five ZH-L16C-GF 85/85 NDLs with no error, on the reference scale and with
# only the surface pressure and depth conversion changed to DecoTengu's (1.01325 bar, 0.09985 bar/m)
import maxgf as MG
from maxgf import fmt_down, fmt_up
ns = [ndl(ZH_L16C_GF, 0.85, 0.85, d) for d in DEPTHS]
lines += ["", "Constant GFs reproducing all five ZH-L16C-GF 85/85 NDLs with no error (intersection of [E_d(n), E_d(n+1))):", ""]
for label, surf, g in (("reference protocol (1 bar, 0.1 bar/m)", "1", F(1, 10)),
                       ("surface pressure and depth conversion of DecoTengu (1.01325 bar, 0.09985 bar/m)", "1.01325", F("0.09985"))):
    MG.set_pressure(surf, g)
    lo = max(E(d, n) for d, n in zip(DEPTHS, ns)); hi = min(E(d, n + 1) for d, n in zip(DEPTHS, ns))
    lo_s, hi_s = fmt_down(lo, 6), fmt_up(hi, 6)
    contains = to_frac(lo, "hi") <= F(85, 100) < to_frac(hi, "lo")
    excludes = F(85, 100) < to_frac(lo, "lo") or to_frac(hi, "hi") <= F(85, 100)
    lines.append(f"- {label}: the set is [l, u) with l in [{fmt_down(lo, 9)}, {fmt_up(lo, 9)}] and u in "
                 f"[{fmt_down(hi, 9)}, {fmt_up(hi, 9)}] (enclosing interval [{fmt_down(lo, 6)}, {fmt_up(hi, 6)}]); "
                 f"nominal 0.85 {'inside' if contains else ('outside' if excludes else 'undetermined')}")
MG.set_pressure("1", F(1, 10))
lines += ["", "DecoTengu's no-stop check (Engine._ndl_ascent) ascends to the surface with GF_high and checks the ceiling on "
          "arrival, so GF_low does not affect the NDLs."]
open("known_gf_control_out.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
