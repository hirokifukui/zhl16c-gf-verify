"""Pressure-map sensitivity of the DecoTengu comparison, Baker
one-factor (a-coefficient) comparison, and raw gfdeco.f inputs/outputs (supplement/reference_planner/reconstructions.md).

(1) The 12 DecoTengu square-profile conditions are scored with the reconstruction's
    schedule and with the official DecoTengu 0.14.1 schedule under four
    depth-to-pressure maps (surface pressure, bar per metre); tissues start in
    equilibrium at that surface pressure. Stop lists, travel times, each schedule's
    own anchor, C-1b nitrogen coefficients, gas and water vapour are unchanged.
    DecoTengu's own map is 1.01325 bar and 0.09985 bar/m.
(2) gfdeco.f with only its nitrogen a-coefficients replaced by the ZHL-16C 1b values
    (msw units; b-coefficients, half-times and stop rules unchanged), same inputs.
(3) For every gfdeco.f run: GFDECO.SET, GFDECO.IN, GFDECO.OUT, DIVEDATA.OUT, and a
    table of printed run times and physical waits (run-time increment minus travel
    at 10 m/min).

usage: PYTHONPATH=DECOTENGU_SRC_DIR python3 native_variants.py GFDECO_F OUTDIR
"""
import hashlib, os, re, subprocess, sys
from dataclasses import replace
from fractions import Fraction as Fr
import maxgf as M
from engine import Model
from impls import IMPL, GFS, PROF
if len(sys.argv) != 3:
    sys.exit("usage: python3 native_variants.py GFDECO_F OUT_DIR   (with the DecoTengu 0.14.1 source on PYTHONPATH)")
import native_runs as N
import decotengu
GF_SRC, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(OUT, exist_ok=True)
FLAGS = ["gfortran", "-std=legacy"]
C1B_MSW = "11.696 10.000 8.618 7.562 6.200 5.043 4.410 4.000 3.750 3.500 3.295 3.065 2.835 2.610 2.480 2.327".split()


def build(src, exe):
    subprocess.run(FLAGS + ["-o", exe, src], check=True, capture_output=True)
    return exe


src = open(GF_SRC).read()
blk = re.search(r"      DATA AN2\(1\).*?AN2\(16\)/[\d.]+/\n", src, re.S).group(0)
new = blk
for i, v in enumerate(C1B_MSW, 1):
    new = re.sub(rf"AN2\({i}\)/[\d.]+/", f"AN2({i})/{v}/", new)
srcC = src.replace(blk, new)
open(f"{OUT}/gfdeco_C1b_a.f", "w").write(srcC)
exeB = build(GF_SRC, f"{OUT}/gfdeco_B")
exeC = build(f"{OUT}/gfdeco_C1b_a.f", f"{OUT}/gfdeco_C1b_a")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
L_ = ["# native_variants.py output", "",
      f"gfdeco.f SHA-256 {sha(GF_SRC)}; one-factor variant gfdeco_C1b_a.f SHA-256 {sha(OUT + '/gfdeco_C1b_a.f')} "
      "(nitrogen a-coefficients replaced by ZHL-16C 1b, msw; nothing else changed).",
      f"Compile: {' '.join(FLAGS)} -o gfdeco gfdeco.f", ""]

# ---------------------------------------------------------------- (2)+(3) Baker
L_ += ["## Baker gfdeco.f: original (ZH-L16B/GF) and a-coefficient switch to C-1b, scored in the reference model", "",
       "| setting | profile | B: printed run times at stop ends (m:min) | B: physical waits (min) | B sum | B g* | B pair | "
       "C-a: physical waits sum | C-a g* | C-a Hmin@L | C-a pair |", "|---|---|---|---|---:|---:|---|---:|---:|---:|---|"]
cnt = {"B": 0, "C": 0}
for L, H in GFS:
    for name, prof in PROF:
        tag = f"{int(L*100)}_{int(H*100)}_{len(prof)}_{prof[0][0]}_{prof[0][1]}"
        stB, firstB, mdl = N.baker_run(prof, L, H, binary=exeB, keep=f"{OUT}/baker_io/B_{tag}")
        rtB = N.baker_run.last_runtimes
        stC, firstC, _ = N.baker_run(prof, L, H, binary=exeC, keep=f"{OUT}/baker_io/C1b_a_{tag}")
        cB, hB, vB = N.score(prof, stB, firstB, L, H)
        cC, hC, vC = N.score(prof, stC, firstC, L, H)
        cnt["B"] += vB["verdict"] == "violate"; cnt["C"] += vC["verdict"] == "violate"
        L_.append(f"| {int(L*100)}/{int(H*100)} | {name} | {' '.join(f'{d}:{r}' for d, r in rtB)} | "
                  f"{' '.join(f'{float(t):.2f}' for _, t in stB)} | {float(sum(t for _, t in stB)):.2f} | "
                  f"{M.fmt_near(cB['g'], 6)} | {vB['verdict']} | {float(sum(t for _, t in stC)):.2f} | "
                  f"{M.fmt_near(cC['g'], 6)} | {M.fmt_near(hC['H'], 6)} | {vC['verdict']} |")
L_ += ["", f"Nominal pair violated in the reference model: B coefficients {cnt['B']}/15; C-1b a-coefficients {cnt['C']}/15.", ""]

# ---------------------------------------------------------------- (1) pressure maps
MAPS = [("1", "0.1"), ("1", "0.09985"), ("1.01325", "0.1"), ("1.01325", "0.09985")]
conds = []
for L, H in GFS:
    for name, prof in PROF:
        if len(prof) != 1:
            continue
        rr = Model(replace(IMPL["DecoTengu(16C)"], gf_lo=L, gf_hi=H)).plan(prof)
        st = N.decotengu_run(prof[0][0], prof[0][1], L, H, decotengu.ZH_L16C_GF)
        conds.append((L, H, name, rr["segs"], rr["first"], N.path(prof, st), st[0][0]))
L_ += ["## DecoTengu 0.14.1: verdict of the nominal pair under four pressure maps (12 conditions)", "",
       "Margin = largest (required GF − scheduled GF) at segment endpoints; interior checked where the rate condition fails.", "",
       "| surface bar | bar/m | reconstruction violations | official violations | verdicts that differ |", "|---:|---:|---:|---:|---:|"]
detail = []
for s, g in MAPS:
    M.set_pressure(s, g)
    vr = [M.complies(c[3], Fr(str(c[0])), Fr(str(c[1])), c[4])["verdict"] for c in conds]
    vo = [M.complies(c[5], Fr(str(c[0])), Fr(str(c[1])), c[6])["verdict"] for c in conds]
    for c, a, b in zip(conds, vr, vo):
        r = M.complies(c[5], Fr(str(c[0])), Fr(str(c[1])), c[6])
        detail.append((s, g, f"{int(c[0]*100)}/{int(c[1]*100)}", c[2], a, b, -r["worst"][0]))
    L_.append(f"| {s} | {g} | {vr.count('violate')} | {vo.count('violate')} | {sum(x != y for x, y in zip(vr, vo))} |")
M.set_pressure("1", Fr(1, 10))
L_ += ["", "| map | setting | profile | reconstruction | official | official margin |", "|---|---|---|---|---|---:|"]
for s, g, st_, pr, a, b, m in detail:
    L_.append(f"| {s}/{g} | {st_} | {pr} | {a} | {b} | {M.fmt_near(m, 9)} |")
txt = "\n".join(L_)
open("native_variants_out.md", "w").write(txt + "\n")
print(txt)
