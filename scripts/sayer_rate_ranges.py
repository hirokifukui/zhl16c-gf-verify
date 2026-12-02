"""Chamber no-stop times under continuous ranges of descent and ascent rate (S6).

At each depth, descent at any constant rate vd in [16.7, 20] m/min and direct ascent at any constant rate
va in [6, 12] m/min, chosen independently per depth. Reference gas, coefficients and pressure map are fixed.
E_d(t; vd, va): certified GF (endpoint maximum) of descent at vd, stay until t, ascent at va.

Bounds used, all certified by interval arithmetic:
- For fixed t, depth over time is pointwise non-decreasing in vd, so every tissue pressure at the bottom is
  non-decreasing in vd (inspired pressure rises with depth; Schreiner/Haldane weights are positive). Bottom
  states at vd = 16.7 and vd = 20 bound all others componentwise.
- Surface tissue after an ascent of duration ta = d/va in [d/12, d/6] is non-decreasing in the bottom state;
  its dependence on ta is enclosed by splitting [d/12, d/6] into 128 closed pieces and evaluating Schreiner's
  solution with ta as an interval on each piece.
- Lower bound of E: max over compartments of max(rho at bottom (vd = 16.7), min over pieces of rho at the
  surface from the vd = 16.7 state). Upper bound: max(0, rho at bottom (vd = 20), max over pieces of rho at
  the surface from the vd = 20 state). The descent end needs no bound (tissue below ambient; rise_safe_anyGF).
Paired test: a model is excluded within e minutes using depths d1 < d2 if lowerE_{d2}(t_{d2} - e) >
upperE_{d1}(t_{d1} + e): then no constant GF fits both, whatever rates were used.
Run: python3 sayer_rate_ranges.py   (writes sayer_rate_ranges_out.md, sayer_rate_ranges.json)"""
import json
from fractions import Fraction as F
from mpmath import iv
import maxgf as M
from sayer_rescore import DATA, DEPTHS

MODELS = [r for r in DATA if "(table)" not in r[0]]
VD = (F(167, 10), F(20))
NPIECE = 128


def bottom(d, t, vd):
    td = F(d) / vd
    assert t >= td
    P = M.propagate(M.equilibrium(), 0, d, td)
    return M.propagate(P, d, d, t - td)


def phi(x):
    """(1 - exp(-x)) / x for an interval x > 0 (point value)."""
    return (1 - iv.exp(-x)) / x


def ascent_state(p, k, pi0, pi1, ta, tb):
    """Enclosure of the tissue pressure after a linear-inspired move pi0 -> pi1 lasting T in [ta, tb]:
    P(T) = pi1 - D phi(kT) + (p - pi0) exp(-kT), D = pi1 - pi0, written so that each T-dependent factor is
    monotone in T (phi and exp(-kT) decrease), and evaluated at the two ends of [ta, tb]."""
    D = pi1 - pi0
    x1, x2 = k * M.q(ta), k * M.q(tb)
    ph = iv.mpf([phi(x2).a, phi(x1).b])
    ex = iv.mpf([iv.exp(-x2).a, iv.exp(-x1).b])
    return pi1 - D * ph + (p - pi0) * ex


def surface_range(P, d):
    """[min lower, max upper] of each compartment's rho at the surface over ascent durations d/12..d/6."""
    lo_t, hi_t = F(d, 12), F(d, 6)
    out_lo = [None] * 16; out_hi = [None] * 16
    pi0, pi1 = M.insp(d), M.insp(0)
    for j in range(NPIECE):
        a = lo_t + (hi_t - lo_t) * j / NPIECE
        b = lo_t + (hi_t - lo_t) * (j + 1) / NPIECE
        Ps = [ascent_state(p, k, pi0, pi1, a, b) for p, k in zip(P, M.K.K)]
        for i, r in enumerate(M.rhos(Ps, 0)):
            out_lo[i] = r.a if out_lo[i] is None else min(out_lo[i], r.a)
            out_hi[i] = r.b if out_hi[i] is None else max(out_hi[i], r.b)
    return out_lo, out_hi


_c = {}


def bounds(d, t):
    key = (d, t)
    if key not in _c:
        Pl, Ph = bottom(d, t, VD[0]), bottom(d, t, VD[1])
        bl, bh = M.rhos(Pl, d), M.rhos(Ph, d)
        sl, _ = surface_range(Pl, d)
        _, sh = surface_range(Ph, d)
        low = max(max(bl[i].a, sl[i]) for i in range(16))
        high = max(iv.mpf(0).b, max(max(bh[i].b, sh[i]) for i in range(16)))
        _c[key] = (M.to_frac(iv.mpf(low), "lo"), M.to_frac(iv.mpf(high), "hi"))
    return _c[key]


def gap(r, d1, d2, e):
    t = {d: F(str(x)) for d, x in zip(DEPTHS, r[1:]) if x is not None}
    if d1 not in t or d2 not in t:
        return None
    return bounds(d2, t[d2] - e)[0] - bounds(d1, t[d1] + e)[1]


res = {}
lines = ["# sayer_rate_ranges.py output", "",
         "Descent 16.7–20 m/min and direct ascent 6–12 m/min, chosen independently per depth (constant within each move).", ""]
for e in (F(1), F(2)):
    g = [(gap(r, 15, 50, e), r[0]) for r in MODELS]
    ex = [x for x in g if x[0] > 0]
    rest = [x for x in g if not x[0] > 0]
    extra = []
    for _, name in rest:
        r = next(m for m in MODELS if m[0] == name)
        for d1, d2 in ((20, 50), (15, 40), (20, 40), (15, 30)):
            gg = gap(r, d1, d2, e)
            if gg is not None and gg > 0:
                extra.append((name, d1, d2, gg)); break
    res[str(e)] = {"excluded_by_15_50": len(ex), "smallest_15_50_gap_lower_bound": float(min(ex)[0]),
                   "others": [[n, d1, d2, float(gg)] for n, d1, d2, gg in extra],
                   "not_excluded": [n for _, n in rest if n not in [x[0] for x in extra]]}
    lines.append(f"- ±{e} min: 15 and 50 msw alone exclude one constant GF for {len(ex)}/43 models "
                 f"(smallest certified gap > {M.fmt_down(min(ex)[0], 9)}).")
    for n, d1, d2, gg in extra:
        lines.append(f"  - {n}: excluded by {d1} and {d2} msw (gap > {M.fmt_down(gg, 9)}).")
    if res[str(e)]["not_excluded"]:
        lines.append(f"  - not excluded: {res[str(e)]['not_excluded']}")
json.dump(res, open("sayer_rate_ranges.json", "w"), indent=1)
open("sayer_rate_ranges_out.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
