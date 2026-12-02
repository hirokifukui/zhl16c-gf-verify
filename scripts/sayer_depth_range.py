"""Chamber no-stop times with the target depth uncertain by ±0.1 m (S6 sensitivity).

Sayer et al. report brief manual adjustments of about ±0.1 msw after compression. Here each tested depth d is
replaced by a constant target depth d' in [d - 0.1, d + 0.1], chosen independently per depth, together with any
descent rate vd in [16.7, 20] m/min and direct ascent rate va in [6, 12] m/min (constant within each move), as in
sayer_rate_ranges.py. This is a sensitivity analysis of a constant target depth, not a reconstruction of the
chamber pressure history; surface pressure, gas, coefficients and pressure map stay fixed.

Bounds, all certified by interval arithmetic:
- For fixed t, depth over time is pointwise non-decreasing in vd and in d', so the bottom tissue state is
  componentwise non-decreasing in both. On a depth piece [da, db] the states at (vd = 16.7, da) and
  (vd = 20, db) bound all others.
- rho = (P - A)/(a + cA) increases with P and decreases with A, so the bottom rho is bounded below by the low
  state at ambient(db) and above by the high state at ambient(da).
- The surface state after the ascent is enclosed on each depth piece with the start tissue as the interval hull
  of the two bounding states, the inspired start pressure as an interval over [da, db], and the duration
  d'/va in [da/12, db/6] split into 128 closed pieces (monotone factors as in sayer_rate_ranges.py).
The depth interval is split into NDEPTH pieces. Paired test as in sayer_rate_ranges.py:
excluded within e minutes by d1 < d2 if lowerE_{d2}(t_{d2} - e) > upperE_{d1}(t_{d1} + e).
Run: python3 sayer_depth_range.py   (writes sayer_depth_range_out.md, sayer_depth_range.json)"""
import json
from fractions import Fraction as F
from mpmath import iv
import maxgf as M
from sayer_rescore import DATA, DEPTHS

MODELS = [r for r in DATA if "(table)" not in r[0]]
VD = (F(167, 10), F(20))
DD = F(1, 10)
NDEPTH = 8
NPIECE = 128


def bottom(d, t, vd):
    td = F(d) / vd
    assert t >= td
    P = M.propagate(M.equilibrium(), 0, d, td)
    return M.propagate(P, d, d, t - td)


def amb_iv(da, db):
    return M.K.SURF + M.K.G * iv.mpf([M.q(da).a, M.q(db).b])


def phi(x):
    return (1 - iv.exp(-x)) / x


def ascent_state(p, k, pi0, pi1, ta, tb):
    """P(T) = pi1 - D phi(kT) + (p - pi0) exp(-kT), D = pi1 - pi0, for T in [ta, tb]; p and pi0 intervals."""
    D = pi1 - pi0
    x1, x2 = k * M.q(ta), k * M.q(tb)
    ph = iv.mpf([phi(x2).a, phi(x1).b])
    ex = iv.mpf([iv.exp(-x2).a, iv.exp(-x1).b])
    return pi1 - D * ph + (p - pi0) * ex


_c = {}


def bounds(d, t):
    """Certified (lower, upper) of the certified GF over all target depths, descent and ascent rates."""
    key = (d, t)
    if key in _c:
        return _c[key]
    low = None; high = 0
    pi1 = M.insp(0)
    for j in range(NDEPTH):
        da = d - DD + 2 * DD * j / NDEPTH
        db = d - DD + 2 * DD * (j + 1) / NDEPTH
        Pl, Ph = bottom(da, t, VD[0]), bottom(db, t, VD[1])
        Ahi, Alo = M.amb(db), M.amb(da)
        bl = [(p - Ahi) / (a + c * Ahi) for p, a, c in zip(Pl, M.K.A, M.K.C)]
        bh = [(p - Alo) / (a + c * Alo) for p, a, c in zip(Ph, M.K.A, M.K.C)]
        P = [iv.mpf([x.a, y.b]) for x, y in zip(Pl, Ph)]
        pi0 = M.K.F * (amb_iv(da, db) - M.K.W)
        lo_t, hi_t = F(da) / 12, F(db) / 6
        s_lo = [None] * 16; s_hi = [None] * 16
        for m in range(NPIECE):
            a = lo_t + (hi_t - lo_t) * m / NPIECE
            b = lo_t + (hi_t - lo_t) * (m + 1) / NPIECE
            Ps = [ascent_state(p, k, pi0, pi1, a, b) for p, k in zip(P, M.K.K)]
            for i, r in enumerate(M.rhos(Ps, 0)):
                s_lo[i] = r.a if s_lo[i] is None else min(s_lo[i], r.a)
                s_hi[i] = r.b if s_hi[i] is None else max(s_hi[i], r.b)
        lj = max(max(bl[i].a, s_lo[i]) for i in range(16))
        hj = max(max(bh[i].b, s_hi[i]) for i in range(16))
        low = lj if low is None else min(low, lj)
        high = max(high, hj)
    _c[key] = (M.to_frac(iv.mpf(low), "lo"), M.to_frac(iv.mpf(high), "hi"))
    return _c[key]


def gap(r, d1, d2, e):
    t = {d: F(str(x)) for d, x in zip(DEPTHS, r[1:]) if x is not None}
    if d1 not in t or d2 not in t:
        return None
    return bounds(d2, t[d2] - e)[0] - bounds(d1, t[d1] + e)[1]


PAIRS = [(a, b) for i, a in enumerate(DEPTHS) for b in DEPTHS[i + 1:]]

if __name__ == "__main__":
    res = {}
    lines = ["# sayer_depth_range.py output", "",
             "Constant target depth within ±0.1 m of each tested depth, descent 16.7–20 and direct ascent 6–12 m/min, "
             "chosen independently per depth.", ""]
    for e in (F(1), F(2)):
        g = [(gap(r, 15, 50, e), r[0]) for r in MODELS]
        ex = [x for x in g if x[0] > 0]
        rest = [n for x, n in g if not x > 0]
        other = {}
        for name in rest:
            r = next(m for m in MODELS if m[0] == name)
            hits = [(d1, d2, gap(r, d1, d2, e)) for d1, d2 in PAIRS]
            hits = [h for h in hits if h[2] is not None and h[2] > 0]
            other[name] = hits
        res[str(e)] = {"excluded_by_15_50": len(ex), "smallest_15_50_gap_lower_bound": float(min(ex)[0]),
                       "not_excluded_by_15_50": rest,
                       "excluded_by_another_pair": {n: [[d1, d2, float(gg)] for d1, d2, gg in h] for n, h in other.items() if h},
                       "not_excluded_by_any_pair": [n for n, h in other.items() if not h]}
        lines.append(f"- ±{e} min: 15 and 50 msw alone exclude one constant GF for {len(ex)}/43 models "
                     f"(smallest certified gap > {M.fmt_down(min(ex)[0], 9)}).")
        for n, h in other.items():
            if h:
                d1, d2, gg = max(h, key=lambda x: x[2])
                lines.append(f"  - {n}: excluded by {d1} and {d2} msw (gap > {M.fmt_down(gg, 9)}).")
            else:
                lines.append(f"  - {n}: no pair of depths excludes one GF (bounds of this test).")
    json.dump(res, open("sayer_depth_range.json", "w"), indent=1)
    open("sayer_depth_range_out.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
