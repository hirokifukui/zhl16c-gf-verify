"""Machine-readable summary of the chamber no-stop times of Sayer et al. (2014) on the reference scale.
Every number quoted for these data in S6 and Section 4.2 of the paper
letter is generated here (sayer_summary.json, sayer_summary_out.md); check_numbers.py compares the text.

Equivalent GF E_d(t): certified GF (interval arithmetic, maxgf.certify) of descent at `desc` m/min,
stay until the dive duration t, direct ascent at `asc` m/min. E_d is non-decreasing in t.
A model is reproduced within e minutes if the closed sets [E_d(t_d - e), E_d(t_d + e)] intersect.
Paired test: E_50(t_50 - e) > E_15(t_15 + e) certifies that no constant GF fits both depths within e.
Continuous tolerance: smallest e with a common GF, bracketed by certified verdicts to 1e-6 min.
Run: python3 sayer_summary.py"""
import json, statistics
from fractions import Fraction as F
from maxgf import certify, fmt_near, fmt_down, fmt_up, to_frac
from sayer_rescore import DATA, DEPTHS

MODELS = [r for r in DATA if "(table)" not in r[0]]
SCEN = [("primary", 18, 9), ("descent 16.7", F(167, 10), 9), ("descent 20", 20, 9),
        ("ascent 6", 18, 6), ("ascent 12", 18, 12), ("instantaneous descent", None, 9)]
_c = {}


def E(d, t, desc, asc):
    t = F(t)
    key = (d, t, desc, asc)
    if key not in _c:
        if desc is None:
            # instantaneous descent: tissues at surface equilibrium on arrival at depth
            assert t >= 0
            segs = [("stay", d, d, t), ("move", d, 0, F(d, asc))]
        else:
            td = F(d) / F(desc)
            assert t >= td, "dive duration shorter than the descent"
            segs = [("move", 0, d, td), ("stay", d, d, t - td), ("move", d, 0, F(d, asc))]
        _c[key] = certify(segs)["g"]
    return _c[key]


def tmin(d, s):
    """Shortest physical dive duration at depth d under scenario s (descent time; 0 if instantaneous)."""
    return F(0) if s[0] is None else F(d) / F(s[0])


def lower(d, t, e, s):
    """Lower end of the admissible duration window [t - e, t + e], clipped to physical durations."""
    return max(t - e, tmin(d, s))


def rows_of(r):
    return [(d, F(str(t))) for d, t in zip(DEPTHS, r[1:]) if t is not None]


def common(rows, e, s):
    lo_in = lo_out = F(0); hi_in = hi_out = F(9)
    for d, t in rows:
        a, b = E(d, lower(d, t, e, s), *s), E(d, t + e, *s)
        lo_in, lo_out = max(lo_in, to_frac(a, "hi")), max(lo_out, to_frac(a, "lo"))
        hi_in, hi_out = min(hi_in, to_frac(b, "lo")), min(hi_out, to_frac(b, "hi"))
    if lo_in <= hi_in:
        return "yes"
    if lo_out > hi_out:
        return "no"
    return "undetermined"


def cont_tol(rows, s, width=F(1, 10**6)):
    lo, hi = F(0), F(12)
    assert common(rows, lo, s) == "no" and common(rows, hi, s) == "yes"
    while hi - lo > width:
        m = (lo + hi) / 2
        v = common(rows, m, s)
        if v == "yes":
            hi = m
        elif v == "no":
            lo = m
        else:
            raise RuntimeError("undetermined")
    return lo, hi


def grid_tol(rows, s):
    e = F(0)
    while common(rows, e, s) != "yes":
        e += F(1, 4)
    return e


def mid(x):
    return (to_frac(x, "lo") + to_frac(x, "hi")) / 2


out = {"models": len(MODELS), "cells": sum(len(rows_of(r)) for r in MODELS), "scenarios": {}}
md = ["# sayer_summary.py output", ""]
for name, desc, asc in SCEN:
    s = (desc, asc)
    S = {}
    Es = {r[0]: {d: E(d, t, *s) for d, t in rows_of(r)} for r in MODELS}
    S["E50_above_1"] = sum(to_frac(Es[n][50], "lo") > 1 for n in Es)
    S["E50_above_1_undetermined"] = sum(to_frac(Es[n][50], "lo") <= 1 < to_frac(Es[n][50], "hi") for n in Es)
    S["E50_above_E15"] = sum(to_frac(Es[n][50], "lo") > to_frac(Es[n][15], "hi") for n in Es)
    dec = []
    mono = 0
    for n in Es:
        ds = sorted(Es[n]); ok = True
        for a, b in zip(ds, ds[1:]):
            if to_frac(Es[n][b], "hi") < to_frac(Es[n][a], "lo"):
                ok = False; dec.append([n, a, b, fmt_near(Es[n][a], 3), fmt_near(Es[n][b], 3)])
            elif not to_frac(Es[n][b], "lo") > to_frac(Es[n][a], "hi"):
                raise RuntimeError("adjacent order undetermined")
        mono += ok
    S["monotone_all_steps"] = mono
    S["decreases"] = dec
    paired = {}
    for e in (F(1), F(2), F(9, 4), F(5, 2)):
        gaps = []
        for r in MODELS:
            t = dict(rows_of(r))
            g = E(50, lower(50, t[50], e, s), *s) - E(15, t[15] + e, *s)
            gaps.append((to_frac(g, "lo"), to_frac(g, "hi"), r[0]))
        cert = sum(g[0] > 0 for g in gaps)
        alld = sum(common(rows_of(r), e, s) == "no" for r in MODELS)
        m = min(gaps)
        paired[str(e)] = {"paired_15_50_disjoint": cert, "all_depths_no_fit": alld,
                          "smallest_gap": [float(m[0]), float(m[1]), m[2]]}
    S["paired"] = paired
    if name in ("primary", "instantaneous descent"):
        ct = [(cont_tol(rows_of(r), s), r[0]) for r in MODELS]
        ct.sort(key=lambda x: x[0][0])
        gt = sorted(grid_tol(rows_of(r), s) for r in MODELS)
        S["continuous_tolerance_min_median_max"] = [[float(ct[i][0][0]), float(ct[i][0][1]), ct[i][1]] for i in (0, 21, 42)]
        S["quarter_grid_tolerance_min_median_max"] = [float(gt[0]), float(gt[21]), float(gt[42])]
    stats = {}
    for d in DEPTHS:
        v = sorted(mid(Es[n][d]) for n in Es if d in Es[n])
        stats[d] = {"n": len(v), "min": float(v[0]), "median": float(statistics.median(v)), "max": float(v[-1]),
                    "above_1": sum(to_frac(Es[n][d], "lo") > 1 for n in Es if d in Es[n])}
    S["depth_stats"] = stats
    out["scenarios"][name] = S
    md.append(f"## {name} (descent {desc if desc is not None else 'instantaneous'}, ascent {asc} m/min)")
    md.append(f"- E50 > 1: {S['E50_above_1']}/43; E50 > E15: {S['E50_above_E15']}/43; increasing at every measured step: {mono}/43")
    md.append(f"- decreases: {dec}")
    for e, p in paired.items():
        md.append(f"- ±{float(F(e)):g} min: 15+50 m alone disjoint {p['paired_15_50_disjoint']}/43; all depths no fit "
                  f"{p['all_depths_no_fit']}/43; smallest paired gap {p['smallest_gap'][0]:+.8f} ({p['smallest_gap'][2]})")
    if "continuous_tolerance_min_median_max" in S:
        md.append(f"- continuous tolerance min/median/max: {S['continuous_tolerance_min_median_max']}; "
                  f"0.25-min grid: {S['quarter_grid_tolerance_min_median_max']}")
    for d, st in stats.items():
        md.append(f"- {d} msw: n {st['n']}, {st['min']:.4f} / {st['median']:.4f} / {st['max']:.4f}, above 1: {st['above_1']}")
    md.append("")

# UEMIS SDA at 50 msw: equivalent GF at the published mean and the time at which E = 1, per ascent rate
t50 = dict(rows_of(next(r for r in MODELS if r[0] == "UEMIS SDA")))[50]
U = {}
for asc in (9, 6):
    lo, hi = F(8), F(9)
    assert to_frac(E(50, lo, 18, asc), "hi") < 1 < to_frac(E(50, hi, 18, asc), "lo")
    while hi - lo > F(1, 10**8):
        m = (lo + hi) / 2
        g = E(50, m, 18, asc)
        if to_frac(g, "hi") < 1:
            lo = m
        elif to_frac(g, "lo") > 1:
            hi = m
        else:
            raise RuntimeError("crossing undetermined")
    g87 = E(50, t50, 18, asc)
    U[str(asc)] = {"E50_at_mean": [fmt_down(g87, 9), fmt_up(g87, 9)],
                   "E_equals_1_at_min": [fmt_down(lo, 8), fmt_up(hi, 8)]}
out["UEMIS_50msw_by_ascent_rate"] = U
md.append(f"UEMIS SDA, 50 msw (published mean {float(t50)} min, descent 18 m/min):")
for asc, u in U.items():
    md.append(f"- ascent {asc} m/min: E at the mean in [{u['E50_at_mean'][0]}, {u['E50_at_mean'][1]}]; "
              f"E = 1 at t in [{u['E_equals_1_at_min'][0]}, {u['E_equals_1_at_min'][1]}] min")

# manufacturer table against chamber mean, same models (Suunto P0/A0 table: 15 m 72 min, 30 m 18 min)
manual = {15: 72, 30: 18}
cmp_rows = []
for nm in ("Suunto D9", "Suunto Cobra 2"):
    t = dict(rows_of(next(r for r in MODELS if r[0] == nm)))
    for d in (15, 30):
        cmp_rows.append([nm, d, manual[d], float(t[d]), float(t[d] - manual[d]), float(t[d] - manual[d] - F(d, 18))])
out["manual_vs_chamber"] = cmp_rows
md.append("Manual NDL vs chamber mean (chamber minus manual, min): if the manual counts from leaving the surface; "
          "if it counts time at depth (18 m/min descent added):")
for r in cmp_rows:
    md.append(f"- {r[0]} {r[1]} m: manual {r[2]}, chamber {r[3]}, {r[4]:+.2f}, {r[5]:+.2f}")
json.dump(out, open("sayer_summary.json", "w"), indent=1)
open("sayer_summary_out.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))
