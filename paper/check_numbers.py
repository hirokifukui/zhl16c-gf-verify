"""Check the numbers stated in the manuscript against the committed outputs.
usage: python3 check_numbers.py AUDIT_RESULTS_DIR MANUSCRIPT.md
Each check computes a value from the outputs, formats it as the manuscript states it, and requires that exact text
to appear in the manuscript. Exit 1 if any check fails."""
import json, os, re, statistics as S, sys

RES, MS = sys.argv[1], open(sys.argv[2]).read()
P = lambda *a: os.path.join(RES, *a)
rows = lambda f: [json.loads(l) for l in open(P(f))]
INC = {(float(h[0]), float(h[1]), (int(h[2]), int(h[3]))) for h in
       (l.split("|")[0].split() for l in open(P("hwos", "hw_ref.txt"))) if len(h) > 5 and int(h[5], 16) & 0x80}


def nv(f, hw=False):
    R = rows(f)
    if hw: R = [r for r in R if (r["depth"], r["bt"], tuple(r["gf"])) not in INC]
    return sum(r["verdict"] == "violate" for r in R), len(R), min(r["worst_slack_lo"] for r in R)


def imp(f):
    R = rows(f); rep = [r for r in R if r["outcome"] == "repaired"]; ex = [r["extra_s"] for r in rep]
    return R, rep, ex


def summ(f, pat):
    return re.search(pat, open(P(f)).read()).group(1)


checks = []
c = lambda what, text: checks.append((what, text))
v, n, ws = nv("divedeco/dd2_1_t1.jsonl"); c("dive-deco 1 s violations", f"{v} when it was logged every second (worst margin {ws:.3f})")
v, n, _ = nv("divedeco/dd2_single_t1.jsonl"); c("dive-deco single violations", f"{v} of {n} schedules violated when the bottom was logged once")
c("dive-deco after D1", f"gave {nv('divedeco/dd3_1_t1.jsonl')[0]} violations in both conditions" if nv("divedeco/dd3_single_t1.jsonl")[0] == 0 else "MISMATCH")
v, n, ws = nv("ostc4/o_single_nat.jsonl"); assert n == 720; c("OSTC4 single", "same counts" if (v, n) == nv("ostc4/o_step1_nat.jsonl")[:2] else "MISMATCH")
v1, n1, ws1 = nv("ostc4/o_step1_nat.jsonl"); f1n = nv("ostc4/of_step1_nat.jsonl")[0]; o1s, f1s = nv("ostc4/o_step1_own.jsonl")[0], nv("ostc4/of_step1_own.jsonl")[0]
c("OSTC4 1 s", f"{v1} of {n1} stop tables, followed at 10 m/min, violated on the common reference coefficients (worst margin {ws1:.3f}) and {f1n} after the correction")
c("OSTC4 1 s own", f"on OSTC4's own constants, {o1s} and {f1s}. Calling the planner once at the end of the bottom gave the same counts" if (o1s, f1s) == (nv("ostc4/o_single_own.jsonl")[0], nv("ostc4/of_single_own.jsonl")[0]) else "MISMATCH")
c("OSTC4 1 s abstract", f"{v1} of {n1} schedules violated on reference coefficients and {f1n} after correcting them; on OSTC4's own constants {o1s} and {f1s} did on the rebuilt stop tables, but only {nv('ostc4/a605_W0493_F7902.jsonl')[0]} of {len(rows('ostc4/a605_W0493_F7902.jsonl'))} along the ascent the corrected planner adopted")
c("OSTC4 fix identical", "with the table corrected the same schedule in all 720 profiles" if open(P("ostc4", "of_step1.txt")).read() == open(P("ostc4", "of_single.txt")).read() else "MISMATCH")
c("OSTC4 single after D3", f"and {nv('ostc4/of_single_nat.jsonl')[0]} after the correction")
c("OSTC4 10 s", f"then the counts were {nv('ostc4/o_step10_nat.jsonl')[0]} and {nv('ostc4/of_step10_nat.jsonl')[0]} on the common coefficients" if nv("ostc4/o_step10_nat.jsonl")[0] == nv("ostc4/of_step10_nat.jsonl")[0] else "MISMATCH")
o1, f1, o10, f10 = (nv(f"ostc4/{k}_own.jsonl")[0] for k in ("o_single", "of_single", "o_step10", "of_step10"))
c("OSTC4 own 10 s", f"and {o10} and {f10} on OSTC4's own")
# where the remaining own-constant violations sit, and whether the planner's own ascent complies
keyl = lambda l: tuple(l.split("|")[0].split()[:4])
FS = [l for l in open(P("ostc4", "of_single.txt")) if "|" in l]
FR = rows("ostc4/of_single_own.jsonl")
AD = {(f"{r['depth']:g}", f"{r['bt']:g}", str(r["gf"][0]), str(r["gf"][1])): r["verdict"] for r in rows("ostc4/a605_W0493_F7902.jsonl")}
arr = adopt_ok = 0
for l, r in zip(FS, FR):
    if r["verdict"] != "violate": continue
    stops = [float(x.split()[1]) for x in l.split("|")[1].split(";") if x.split() and x.split()[0] == "S"]
    if stops and r["worst_depth"] in stops and r["worst_depth"] != max(stops): arr += 1
    k = (f"{float(keyl(l)[0]):g}", f"{float(keyl(l)[1]):g}", keyl(l)[2], keyl(l)[3])
    if AD.get(k) == "comply": adopt_ok += 1
c("OSTC4 own residual", f"Of the {f1}, {arr} violate on arrival at a stop above the first, and {adopt_ok} comply along the ascent the planner itself adopted")
c("OSTC4 adopted, own", f"and {nv('ostc4/a605_W0493_F7902.jsonl')[0]} with OSTC4's initial state as well")
c("OSTC4 adopted, W only", f"{nv('ostc4/a605_W0493.jsonl')[0]} schedules violated with the reference water-vapour pressure replaced")
c("OSTC4 adopted paths", f"({len(rows('ostc4/a605_W0493.jsonl'))} continuous paths)")
fs = open(P("ostc_first_stop_ceiling.txt")).read()
tr = [float(x) for x in re.findall(r"TRIAL_CEILING_M ([\d.]+)", fs)]; ar = [float(x) for x in re.findall(r"ARRIVAL_CEILING_M ([\d.]+)", fs)]
c("OSTC4 first stop 1", f"he ceiling was {tr[0]:.3f} m after the trial and {ar[0]:.3f} m on arrival at the 9 m stop")
c("OSTC4 first stop 2", f"and {tr[1]:.3f} m and {ar[1]:.3f} m at the 3 m stop")
hs = summ("hw_state.txt", r"margin < 0 at some event (\d+)"); ha = summ("hw_state.txt", r"arrival only (\d+)")
hm = float(summ("hw_state.txt", r"least margin (\S+)")); hsm = float(summ("hw_state_strict.txt", r"least margin (\S+)"))
c("hwOS own state", f"left its GF line in {hs} of 719 complete schedules (worst {hm:.4f}); in {ha} of them only")
c("hwOS own state strict", f"none remained (least margin +{hsm:.7f})")
c("hwOS internal", f"prepended, gave {nv('hwos/hw_internal_own.jsonl', True)[0]} and {nv('hwos/hw_internal_strict_own.jsonl', True)[0]}")
v, n, ws = nv("hwos/hw_own.jsonl", True); v2 = nv("hwos/hw_strict_own.jsonl", True)[0]
c("hwOS displayed", f"{v} of {n} schedules exceeded GF_high at surfacing (worst {ws:.4f}); with the exact round-up, {v2}")
v, n, ws = nv("subsurface/ss_own.jsonl"); c("Subsurface displayed", f"{v} of {n} schedules exceeded GF_high at surfacing (worst margin {ws:.4f}")
si = summ("ss_internal.txt", r"above GF_high (\d+)"); sx = float(summ("ss_internal.txt", r"largest excess (\S+)"))
c("Subsurface internal", f"exceeded GF_high in {si} (64 in both, 6 only internally; largest excess {sx:.4f})")
sf = nv('subsurface/ss_final_own.jsonl')[0]; sfi = int(summ("ss_internal_final.txt", r"above GF_high (\d+)"))
c("Subsurface final", "removed every violation in both views" if (sf, sfi) == (0, 0) else f"MISMATCH final {sf}/{sfi}")
c("Subsurface 0.79 scorer", f"from 0.79 instead gives {nv('subsurface/ss_nat.jsonl')[0]} violations")
ss790 = summ('ss_internal_init790.txt', r'above GF_high (\d+)')
c("Subsurface init790", f"gives {nv('subsurface/ss_init790_own.jsonl')[0]} violations ({ss790} internally)")
R, rep, ex = imp("impact/impact_dd2_1_t1.jsonl")
fr = max(r["extra_s"] / 60 / r["tst_min"] for r in rep if r["tst_min"] > 0)
c("impact dive-deco", f"{len(rep)} of {len(R)} schedules were repaired by extending existing stops (median {S.median(ex):g} s, maximum {max(ex)} s; at most {100 * fr:.0f}% of a schedule's own stop time); {len(R) - len(rep)} violated")
c("impact dive-deco distance", f"The largest ceiling distance was {max(r['gap_fixed_m'] for r in R):.2f} m")
R, rep, ex = imp("impact/impact_o_step1_nat.jsonl")
c("impact OSTC4", f"median of {S.median(ex):g} s and at most {max(ex)} s ({len(rep)} of {len(R)} repaired; {max(r['gap_fixed_m'] for r in R):.2f} m with the GF frozen at the evidence point, {max(r['gap_line_m'] for r in R):.2f} m")
R, rep, ex = imp("impact/impact_hw_own.jsonl"); c("impact hwOS", f"hwOS at most {max(ex)} s (median {S.median(ex):g} s; {max(r['gap_fixed_m'] for r in R):.2f} m)")
R, rep, ex = imp("impact/impact_ss_own.jsonl"); c("impact Subsurface", f"Subsurface at most {max(ex)} s (median {S.median(ex):g} s; {1000 * max(r['gap_fixed_m'] for r in R):.0f} mm)")
c("abstract extra stop", f"repaired most violating schedules (median {S.median(imp('impact/impact_ss_own.jsonl')[2]):g}–{S.median(imp('impact/impact_dd2_1_t1.jsonl')[2]):g} s per planner); {len(imp('impact/impact_dd2_1_t1.jsonl')[0]) - len(imp('impact/impact_dd2_1_t1.jsonl')[1])} dive-deco schedules violated before or at their first stop")
c("abstract dive-deco", f"dive-deco violated {nv('divedeco/dd2_1_t1.jsonl')[0]} of 720 schedules (required GF up to {-nv('divedeco/dd2_1_t1.jsonl')[2]:.3f} above the line; schedules up to {max(r['gap_fixed_m'] for r in imp('impact/impact_dd2_1_t1.jsonl')[0]):.2f} m shallower than the ceiling)")
c("abstract hwOS", f"left its line in {hs} of 719 plans and none after an exact ceiling round-up; its displayed schedules violated in {nv('hwos/hw_own.jsonl', True)[0]}, then {nv('hwos/hw_strict_own.jsonl', True)[0]}")
c("abstract Subsurface", f"Subsurface violated {nv('subsurface/ss_own.jsonl')[0]} at surfacing")
med=[S.median(imp(f'impact/{k}.jsonl')[2]) for k in ('impact_dd2_1_t1','impact_hw_own','impact_ss_own')]+[S.median(imp('impact/impact_o_step1_nat.jsonl')[2])]
c("median range consistent", "repaired most violating schedules" if min(med)==S.median(imp('impact/impact_ss_own.jsonl')[2]) and max(med)==S.median(imp('impact/impact_dd2_1_t1.jsonl')[2]) else "MISMATCH")
oc=open(P("order_check.txt")).read()
ocn = re.search(r'ostc4-fix step 0s: .*without reset (\d+)', oc).group(1)
c("order dependence", f"without the reset, {ocn} rows of the corrected build called once")

TR = open(P("trials", "trials_out.txt")).read()
tri = {m.group(1): (m.group(2), m.group(3), m.group(4)) for m in
       re.finditer(r"^(.+?): DCS (\d+/\d+) .*?g\* = ([\d.]+)\.\.([\d.]+)", TR, re.M)}
def g(key):                                        # certified GF to 3 decimals; both interval ends must agree
    lo, hi = next(v for k, v in tri.items() if key in k)[1:]
    return round(float(lo), 3) if round(float(lo), 3) == round(float(hi), 3) else float("nan")
dcs = lambda key: next(v for k, v in tri.items() if key in k)[0]
first = re.search(r"(\d+/\d+) as first reported", TR).group(1)
c("NEDU", f"({g('deep'):.3f} against {g('shallow'):.3f}) and had more DCS ({dcs('deep')} after case review, initially {first}, against {dcs('shallow')})")
c("NEDU abstract", f"had the lower certified GF (the least constant GF it complies with; {g('deep'):.3f} against {g('shallow'):.3f}) and more DCS ({dcs('deep')} against {dcs('shallow')})")
c("VVal-79", f"The VVal-79 schedule ({dcs('VVal-79')} DCS) has certified GF {g('VVal-79'):.3f}")
dnc = re.search(r"DNC, both schedules: (\d+) treated of (\d+) dives after excluding (\d+)", TR)
c("DNC", f"the two Swedish schedules {g('140/20'):.3f} and {g('+ 3 min'):.3f} ({dnc.group(1)} treated cases in {dnc.group(2)} dives after excluding {dnc.group(3)} dives")
R, rep, ex = imp("impact/impact_o_step1_own.jsonl")
c("impact OSTC4 own", f"on OSTC4's own constants {len(rep)} of {len(R)}, median {S.median(ex):g} s, at most {max(ex)} s, {max(r['gap_fixed_m'] for r in R):.2f} m)")
gmax = {k: max(r['gap_fixed_m'] for r in imp(f'impact/impact_{k}.jsonl')[0]) for k in ('dd2_1_t1', 'o_step1_own', 'hw_own', 'ss_own')}
c("largest gap range", f"ranged from {1000 * min(gmax.values()):.0f} mm to {max(gmax.values()):.2f} m" if min(gmax, key=gmax.get) == 'ss_own' and max(gmax, key=gmax.get) == 'dd2_1_t1' else "MISMATCH")
c("largest gap range, highlight", f"the largest gaps ran from {1000 * min(gmax.values()):.0f} mm to {max(gmax.values()):.1f} m")
_k = lambda r: (r["depth"], r["bt"], tuple(r["gf"]))
_D = {_k(r): r["verdict"] for r in rows("ostc4/of_step1_own.jsonl")}; _A = {_k(r): r["verdict"] for r in rows("ostc4/a605_W0493_F7902.jsonl")}
_dv = sum(_D[x] == "violate" for x in _A); _av = sum(_A[x] == "violate" for x in _A); _both = sum(_D[x] == "violate" and _A[x] == "violate" for x in _A)
c("OSTC4 605 cross", f"On the {len(_A)} profiles with a continuous adopted ascent after correction, {_dv} violated when the displayed stop table was followed at 10 m/min and {_av} along the planner's adopted ascent; {_both} violated on both")
bad_d3 = [l for l in open(P("d3_static_orig.txt")) if l.startswith("BAD")]
words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
c("D3 static", f"{words.get(len(bad_d3), str(len(bad_d3)))} in the 10-s tables differ" if bad_d3 and all("10_seconds" in l for l in bad_d3) else "MISMATCH")

bad = 0
for what, text in checks:
    text = re.sub(r"(?<![\w+])-(?=\d)", "\u2212", text)   # the manuscript writes negative numbers with U+2212
    ok = text in MS
    bad += not ok
    print(("ok  " if ok else "MISS") + f" {what}: {text}")
print(f"{len(checks) - bad}/{len(checks)} checks found in the manuscript")
sys.exit(1 if bad else 0)
