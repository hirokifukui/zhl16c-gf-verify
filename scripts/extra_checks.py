"""Further analyses (reference protocol unless stated).

(1) DecoTengu one-factor: the reconstruction with its move-permission rule changed from
    the destination check ("dest": tissue propagated to the next stop) to the departure
    check ("depart": next stop allowed from the tissue state at departure, as DecoTengu
    0.14.1 _can_ascend after _deco_stop). Everything else unchanged. Compared with the
    official 0.14.1 schedules: identical stop lists, stop-time differences, and verdict
    disagreements under the four pressure maps; and the 40/85 counts of the 30-plan set
    with the other five reconstructions fixed.
(2) Official-output example: DecoTengu 0.14.1, 30/70, 40 m/20 min, its own anchor.
(3) hwOS reconstruction rescored under its own depth conversion (1.01325 bar,
    0.09807 bar/m), schedules and anchors fixed.
usage: PYTHONPATH=DECOTENGU_SRC python3 extra_checks.py"""
from dataclasses import replace
from fractions import Fraction as Fr
import decotengu
import maxgf as M
import native_runs as N
from engine import Model
from impls import IMPL, GFS, PROF

out = ["# extra_checks.py output", ""]
MAPS = [("1", "0.1"), ("1", "0.09985"), ("1.01325", "0.1"), ("1.01325", "0.09985")]

# ---------------------------------------------------------------- (1)
sq = [(n, p) for n, p in PROF if len(p) == 1]
rows = []
for L, H in GFS:
    for name, prof in sq:
        off = N.decotengu_run(prof[0][0], prof[0][1], L, H, decotengu.ZH_L16C_GF)
        res = {}
        for rule in ("dest", "depart"):
            r = Model(replace(IMPL["DecoTengu(16C)"], gf_lo=L, gf_hi=H, check=rule)).plan(prof)
            res[rule] = r
        rows.append((L, H, name, prof, off, res))
out += ["## (1) DecoTengu reconstruction: destination vs departure move-permission rule", "",
        "| rule | identical stop lists | official − reconstruction stop time (min) |", "|---|---:|---|"]
for rule in ("dest", "depart"):
    same = 0; diffs = []
    for L, H, name, prof, off, res in rows:
        st = [(d, Fr(str(t))) for d, t in res[rule]["stops"]]
        so = [(d, Fr(str(t))) for d, t in off]
        same += st == so
        diffs.append(float(sum(t for _, t in so) - sum(t for _, t in st)))
    out.append(f"| {rule} | {same}/12 | {min(diffs):+g} to {max(diffs):+g} |")
out += ["", "| surface bar | bar/m | verdicts differing: dest reconstruction vs official | departure reconstruction vs official |", "|---:|---:|---:|---:|"]
for s, g in MAPS:
    M.set_pressure(s, g)
    cnt = {"dest": 0, "depart": 0}
    for L, H, name, prof, off, res in rows:
        vo = M.complies(N.path(prof, off), Fr(str(L)), Fr(str(H)), off[0][0])["verdict"]
        for rule in cnt:
            r = res[rule]
            cnt[rule] += M.complies(r["segs"], Fr(str(L)), Fr(str(H)), r["first"])["verdict"] != vo
    out.append(f"| {s} | {g} | {cnt['dest']}/12 | {cnt['depart']}/12 |")
M.set_pressure("1", Fr(1, 10))

out += ["", "## (1b) 40/85, 30 plans (five profiles × six reconstructions), DecoTengu rule varied", "",
        "| DecoTengu rule | g* > 0.85 | pair 40/85 violated | DecoTengu 45 m/30 min: g*, Hmin | 50 m/25 min: g*, Hmin |", "|---|---:|---:|---|---|"]
for rule in ("dest", "depart"):
    ng = nv = 0; ex = {}
    for name, p in IMPL.items():
        pp = replace(p, gf_lo=0.40, gf_hi=0.85, check=rule) if name == "DecoTengu(16C)" else replace(p, gf_lo=0.40, gf_hi=0.85)
        m = Model(pp)
        for pn, pr in PROF:
            r = m.plan(pr)
            c = M.certify(r["segs"]); h = M.h_min(r["segs"], Fr("0.4"), r["first"])
            ng += c["g"].a > M.q(Fr("0.85")).b
            nv += M.complies(r["segs"], Fr("0.4"), Fr("0.85"), r["first"])["verdict"] == "violate"
            if name == "DecoTengu(16C)" and len(pr) == 1 and pr[0] in ((45, 30), (50, 25)):
                ex[pr[0]] = f"{M.fmt_near(c['g'], 6)}, {M.fmt_near(h['H'], 6)}"
    out.append(f"| {rule} | {ng} | {nv} | {ex[(45, 30)]} | {ex[(50, 25)]} |")

# ---------------------------------------------------------------- (2)
off = N.decotengu_run(40, 20, 0.30, 0.70, decotengu.ZH_L16C_GF)
seg = N.path([(40, 20)], off); a = off[0][0]
c = M.certify(seg); h = M.h_min(seg, Fr("0.3"), a)
act = h["active"][0]
out += ["", "## (2) Official DecoTengu 0.14.1 schedule, 30/70, 40 m/20 min", "",
        f"stops {N.fmt_stops(off)}; anchor {a} m",
        f"g* = {M.fmt_near(c['g'], 9)} (compartment {c['witnesses'][0]['compartment']}, depth {c['witnesses'][0]['depth_m']} m)",
        f"least compliant GF_high at GF_low 0.30 = {M.fmt_near(h['H'], 9)} (binding: {act['depth_m']} m, compartment {act['compartment']}); rate condition holds: {h['rate_ok']}",
        f"constant GF 0.693: {M.complies(seg, Fr('0.693'), Fr('0.693'), None)['verdict']}; pair (0.30, 0.693): {M.complies(seg, Fr('0.3'), Fr('0.693'), a)['verdict']}; "
        f"generating pair (0.30, 0.70): {M.complies(seg, Fr('0.3'), Fr('0.7'), a)['verdict']}"]

# ---------------------------------------------------------------- (3)
out += ["", "## (3) hwOS reconstruction, pair verdicts by scoring pressure map (schedules and anchors fixed)", "",
        "| surface bar | bar/m | 30/70 | 40/85 | 50/80 | total | g* range at 40/85 |", "|---:|---:|---:|---:|---:|---:|---|"]
plans = {}
for L, H in GFS:
    m = Model(replace(IMPL["hwOS"], gf_lo=L, gf_hi=H))
    plans[(L, H)] = [m.plan(pr) for _, pr in PROF]
for s, g in [("1", "0.1"), ("1.01325", "0.09985"), ("1.01325", "0.09807")]:
    M.set_pressure(s, g)
    per = []; gs = []
    for L, H in GFS:
        v = sum(M.complies(r["segs"], Fr(str(L)), Fr(str(H)), r["first"])["verdict"] == "violate" for r in plans[(L, H)])
        per.append(v)
        if (L, H) == (0.40, 0.85):
            gs = [M.certify(r["segs"])["g"] for r in plans[(L, H)]]
    order = {(0.30, 0.70): 0, (0.40, 0.85): 1, (0.50, 0.80): 2}
    pv = [per[[k for k in GFS].index(x)] for x in sorted(order, key=order.get)]
    out.append(f"| {s} | {g} | {pv[0]}/5 | {pv[1]}/5 | {pv[2]}/5 | {sum(per)}/15 | "
               f"{M.fmt_near(min(gs, key=lambda x: x.a), 6)}–{M.fmt_near(max(gs, key=lambda x: x.b), 6)} |")
M.set_pressure("1", Fr(1, 10))
txt = "\n".join(out)
open("extra_checks_out.md", "w").write(txt + "\n")
print(txt)
