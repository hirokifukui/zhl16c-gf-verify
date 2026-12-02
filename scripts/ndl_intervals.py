"""Equivalent-GF sets of published NDL tables by the G_d(n) method.

Fixed reference protocol (maxgf.py): ZHL-16C 1b, N2 0.79, vapour 0.0627 bar,
surface 1.0 bar, 10 m = 1 bar, surface equilibrium. Common paths: descent 18 m/min,
direct ascent 9 m/min. Two time conventions:
  'dwell'  : tabulated time = time at depth after arrival;
  'total'  : tabulated time = from leaving the surface to leaving the bottom.
G_d(n) = certified GF (finite maximum, 40-digit enclosure) of descent - n - ascent.
G_d is non-decreasing in n, so a displayed largest whole-minute NDL n is consistent with
constant GF g iff G_d(n) <= g < G_d(n+1). These are quantisation-consistent sets,
not statistical intervals. Display caps give one-sided constraints.

DSAT rows 48-57 m (Oceanic Pro Plus 2 manual r05 p. 46 / r07 p. 18:
metric values 7, 6, 6, 5 min); the manufacturer's plan-mode rates (descent and ascent
18 m/min, same pages) are reported as a separate variant 'DSAT (18/18)'.
Printed sets use the inner enclosure [upper end of G(n), lower end of G(n+1)),
lower bound rounded up and upper bound rounded down, with as many decimals
(at least six) as are needed for the printed bounds to differ."""
import itertools
from fractions import Fraction
from maxgf import certify, fmt_up, fmt_down

DESC, ASC = 18, 9

TABLES = {
 # TUSA Talis IQ-1201 owner's manual 12-5355-r01, PZ+ sea level, metres (same as IQ-650 doc)
 "PZ+": dict(zip(range(9, 58, 3), (217, 115, 68, 50, 36, 27, 20, 16, 13, 10, 9, 8, 6, 6, 5, 5, 5))),
 # TUSA IQ-1204 Japanese manual (2nd and 4th editions), first-dive NDL guide
 "IQ-1204 SF0": dict(zip(range(9, 49, 3), (200, 104, 66, 46, 35, 25, 20, 16, 14, 11, 9, 8, 7, 6))),
 "IQ-1204 SF1": dict(zip(range(9, 49, 3), (200, 95, 60, 44, 33, 23, 19, 16, 13, 11, 9, 8, 7, 6))),
 "IQ-1204 SF2": dict(zip(range(9, 49, 3), (180, 80, 52, 39, 30, 22, 17, 15, 13, 11, 8, 7, 6, 5))),
 # Oceanic Pro Plus 2 manual (12-2328 r05 p. 46; r07 p. 18), DSAT, metric values (parenthesised)
 "DSAT": dict(zip(range(9, 58, 3), (283, 144, 85, 59, 41, 32, 25, 20, 17, 14, 11, 9, 8, 7, 6, 6, 5))),
 # Suunto D9 user guide, Table 9.1 (P0/A0, first dive of a series); same values in the Cobra2 guide (Table 9.1)
 "Suunto RGBM P0": dict(zip(range(12, 46, 3), (124, 72, 52, 37, 29, 23, 18, 13, 11, 9, 7, 6))),
}
RATES = {"PZ+": (18, 9), "IQ-1204 SF0": (18, 9), "IQ-1204 SF1": (18, 9), "IQ-1204 SF2": (18, 9),
         "DSAT": (18, 9), "DSAT (18/18)": (18, 18), "Suunto RGBM P0": (18, 9)}
TABLES["DSAT (18/18)"] = TABLES["DSAT"]
CAPS = {("IQ-1204 SF0", 9), ("IQ-1204 SF1", 9)}   # 200 = display cap
INF = None


def plan(depth, n, conv, desc=DESC, asc=ASC):
    td = Fraction(depth, desc)
    hold = Fraction(n) - td if conv == "total" else Fraction(n)
    if hold < 0:
        return None
    return [("move", 0.0, depth, td), ("stay", depth, depth, hold), ("move", depth, 0.0, Fraction(depth, asc))]


_cache = {}
def G(depth, n, conv, name="PZ+"):
    """interval enclosure of G_d(n) (None if the plan does not exist)."""
    desc, asc = RATES[name]
    key = (depth, n, conv, desc, asc)
    if key not in _cache:
        p = plan(depth, n, conv, desc, asc)
        _cache[key] = None if p is None else certify(p)["g"]
    return _cache[key]


def interval(name, d, n, conv):
    """(G(n), G(n+1)) enclosures; G(n+1) = INF for a display cap."""
    lo = G(d, n, conv, name)
    hi = INF if (name, d) in CAPS else G(d, n + 1, conv, name)
    return lo, hi


def fmt_set(lo, hi, nd=6):
    """inner set [lo.hi rounded up, hi.lo rounded down), enough digits to keep it non-empty."""
    if hi is INF:
        return fmt_up(lo, nd), "cap"
    for k in range(nd, 16):
        a, b = fmt_up(lo, k), fmt_down(hi, k)
        if Fraction(a) < Fraction(b):
            return a, b
    return fmt_up(lo, 15), fmt_down(hi, 15)


def disjoint(name, r1, r2, conv):
    (lo1, hi1), (lo2, hi2) = interval(name, *r1, conv), interval(name, *r2, conv)
    up = lambda h: float("inf") if h is INF else h.b
    return max(lo1.a, lo2.a) >= min(up(hi1), up(hi2))


def common_gf(name, rows, conv, err=0):
    """certified non-empty intersection of GFs reproducing each n within +-err minutes:
    returns (L, H) inner bounds if L < H is certain, 'empty' if outer bounds are disjoint,
    'undetermined' otherwise."""
    Li, Hi, Lo, Ho = 0, float("inf"), 0, float("inf")
    for d, n in rows:
        g_lo = G(d, n - err, conv, name) if n - err > 0 else None
        g_hi = INF if (name, d) in CAPS else G(d, n + err + 1, conv, name)
        if g_lo is not None:
            Li, Lo = max(Li, g_lo.b), max(Lo, g_lo.a)
        if g_hi is not INF:
            Hi, Ho = min(Hi, g_hi.a), min(Ho, g_hi.b)
    if Li < Hi:
        return (Li, Hi)
    if Lo >= Ho:
        return "empty"
    return "undetermined"


def minimax(name, rows, conv):
    for e in range(0, 200):
        r = common_gf(name, rows, conv, e)
        if isinstance(r, tuple):
            return e, r
        if r == "undetermined":
            return e, "undetermined"


if __name__ == "__main__":
    from mpmath import iv
    out = []
    for name, tbl in TABLES.items():
        for conv in ("dwell", "total"):
            desc, asc = RATES[name]
            out.append(f"\n## {name} — convention: {conv} (descent {desc}, ascent {asc} m/min)")
            out.append("| depth m | n | lower: G(n) | upper: G(n+1) |")
            out.append("|---:|---:|---:|---:|")
            for d, n in tbl.items():
                lo, hi = interval(name, d, n, conv)
                a, b = fmt_set(lo, hi)
                out.append(f"| {d} | {n} | {a} | {b} |")
            rows = list(tbl.items())
            dis = [(r1[0], r2[0]) for r1, r2 in itertools.combinations(rows, 2) if disjoint(name, r1, r2, conv)]
            out.append(f"certified disjoint depth pairs (no common constant GF): {len(dis)} of {len(rows)*(len(rows)-1)//2}; "
                       f"12 m and 18 m disjoint: {(12, 18) in dis}")
            e2, r2 = minimax(name, [(d, n) for d, n in rows if d in (12, 18)], conv)
            out.append(f"minimax |error| with one constant GF, 12 m and 18 m rows only: {e2} min")
            for lo_d, hi_d in ((9, 57), (12, 57), (12, 48), (12, 33)):
                sub = [(d, n) for d, n in rows if lo_d <= d <= hi_d]
                if len(sub) < 2:
                    continue
                e, r = minimax(name, sub, conv)
                rs = r if isinstance(r, str) else f"[{fmt_up(iv.mpf(r[0]), 6)}, {fmt_down(iv.mpf(r[1]), 6)})"
                out.append(f"minimax |error| with one constant GF, {sub[0][0]}–{sub[-1][0]} m: {e} min (GF in {rs})")
    text = "\n".join(out)
    print(text)
    open("ndl_intervals_out.md", "w").write("# Output of ndl_intervals.py\n" + text + "\n")
