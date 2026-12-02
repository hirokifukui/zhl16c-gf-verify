"""Data for Figures S3, S4 and S1 (JSON).
Figure S3 from ndl_intervals (inner enclosures of [G_d(n), G_d(n+1))).
Figure S4 from impl_maxgf_out.csv (g*, Hmin and active endpoint of every reconstruction plan)
and native_runs_out.json (official DecoTengu 0.14.1 schedules, rescored).
Run impl_maxgf.py and native_runs.py first."""
import csv, json
from fractions import Fraction
from ndl_intervals import TABLES, CAPS, G

mid = lambda a, b: float((Fraction(a) + Fraction(b)) / 2)
out = {"ndl": {}, "cert": {}, "hmin": {}, "active": {}, "official": {}}
for name in ("PZ+", "IQ-1204 SF0", "IQ-1204 SF2", "DSAT", "Suunto RGBM P0"):
    for conv in ("dwell", "total"):
        rows = []
        for d, n in TABLES[name].items():
            if (name, d) in CAPS or d < 12:
                continue
            lo, hi = G(d, n, conv, name), G(d, n + 1, conv, name)
            rows.append([d, n, float(lo.b), float(hi.a)])
        out["ndl"][f"{name}|{conv}"] = rows
key = {"30/70": "0.3/0.7", "40/85": "0.4/0.85", "50/80": "0.5/0.8"}
for r in csv.DictReader(open("impl_maxgf_out.csv")):
    k = key[r["setting"]]
    out["cert"].setdefault(k, {}).setdefault(r["reconstruction"], []).append(mid(r["g_star_lo"], r["g_star_hi"]))
    h = mid(r["Hmin_lo"], r["Hmin_hi"]) if r["Hmin_lo"] else None
    out["hmin"].setdefault(k, {}).setdefault(r["reconstruction"], []).append(h)
    out["active"].setdefault(k, {}).setdefault(r["reconstruction"], []).append([r["profile"], r["Hmin_active"], r["pair_verdict"]])
for r in json.load(open("native_runs_out.json")):
    if r["src"] == "DecoTengu 0.14.1 ZH_L16C_GF":
        out["official"].setdefault(r["setting"], []).append([r["profile"], float(Fraction(r["g_star"])),
                                                              float(Fraction(r["Hmin"])), r["v"]])
# Figure S4b: official DecoTengu schedules, least GF_high under DecoTengu's own pressure map
import decotengu, maxgf as M, native_runs as N
from fractions import Fraction as Fr
from fractions import Fraction as _Fr
D142 = _Fr(71, 5)   # 14.2 m = 2.42 bar, exact decimal input (not the binary64 value of 14.2)
M.set_pressure("1.01325", "0.09985")
out["official_native"] = {}
for prof, dw in ((30, 25), (40, 20), (45, 30), (50, 25)):
    st = N.decotengu_run(prof, dw, 0.40, 0.85, decotengu.ZH_L16C_GF)
    h = M.h_min(N.path([(prof, dw)], st), Fr("0.4"), st[0][0])
    out["official_native"].setdefault("40/85", []).append([f"{prof}m/{dw}", mid(M.to_frac(h["H"], "lo"), M.to_frac(h["H"], "hi"))])
M.set_pressure("1", Fr(1, 10))
# Figure S1b: least compliant GF_high against GF_low on the 800-min example (anchor 6 m)
S = [("move", 0, D142, 60), ("stay", D142, D142, 10080), ("move", D142, 6, 755), ("move", 6, 0, 800)]
out["slow"] = []
for L in ("0.1925", "0.195", "0.1975", "0.1995", "0.2", "0.2025", "0.205", "0.2075", "0.21", "0.2125", "0.215", "0.2175", "0.22", "0.225"):
    b = M.h_min_bracket(S, L, 6)
    out["slow"].append([float(Fr(L)), float((b["lo"] + b["hi"]) / 2), mid(M.to_frac(b["endpoint"]["H"], "lo"), M.to_frac(b["endpoint"]["H"], "hi"))])
out["slow_feasible_from"] = float(M.to_frac(max(M.rhos(M.vertices(S)[3][3], 6.0), key=lambda x: x.a), "hi"))
# Figure S3 addition: chamber-measured no-stop times (sayer_rescore.py)
import statistics
_rows = [l.split("|") for l in open("sayer_rescore_out.md") if l.startswith("| ") and "(table)" not in l and "model" not in l]
out["sayer"] = []
for _k, _d in zip(range(2, 7), (15, 20, 30, 40, 50)):
    _v = sorted(float(r[_k]) for r in _rows if r[_k].strip())
    out["sayer"].append([_d, _v[0], statistics.median(_v), _v[-1]])
json.dump(out, open("fig_data.json", "w"), indent=1, ensure_ascii=False)
print("ok")
