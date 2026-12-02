"""A sampled log need not determine the verdict (S3 item 13, Figure S2).

Start from the executed DecoTengu 0.14.1 schedule (ZH_L16C_GF, nominal 40/85, 50 m/25 min; native_runs_out.json),
replayed as a piecewise-linear depth path with 10 m/min moves. Sample its depth every 10 s (the fixed log interval
of, e.g., the Suunto EON Core). Keep the path unchanged up to t = 5900 s and change only the unobserved depth at
t = 5905 s inside the last sample interval. All variants have identical exact samples at t = 0, 10, ..., 5910 s,
the same gas, the same initial state and the same anchor; every sloped piece meets the rate condition.
Each variant is scored with the reference model (certified GF; least GF_high at GF_low 0.40; verdict at 40/85).
Also: the same second dive scored from surface equilibrium and from the tissue state left by a first dive.
Run: python3 log_sampling.py   (writes log_sampling.json and log_sampling_out.md)"""
import json
from fractions import Fraction as F
from hashlib import sha256
import maxgf as M

rec = next(r for r in json.load(open("native_runs_out.json"))
           if r["src"] == "DecoTengu 0.14.1 ZH_L16C_GF" and r["setting"] == "40/85" and r["profile"] == "50m/25")
anchor = rec["anchor"]
knots = [(F(0), F(0)), (F(150), F(50)), (F(1650), F(50))]
for dest, hold in [*rec["stops"], [0, 0]]:
    t, d = knots[-1]
    arrive = t + 6 * (d - F(dest))          # 10 m/min = 6 s per metre
    knots.append((arrive, F(dest)))
    if hold:
        knots.append((arrive + 60 * F(hold), F(dest)))
assert knots[-1] == (F(5910), F(0))


def lerp(kn, t):
    for (t0, d0), (t1, d1) in zip(kn, kn[1:]):
        if t0 <= t <= t1:
            return d0 + (d1 - d0) * (t - t0) / (t1 - t0)
    raise ValueError(t)


def segs(kn):
    return [("stay" if a == b else "move", a, b, (t1 - t0) / 60) for (t0, a), (t1, b) in zip(kn, kn[1:])]


grid = [F(t) for t in range(0, 5911, 10)]
base = [lerp(knots, t) for t in grid]
checksum = sha256("".join(f"{t}\t{d}\n" for t, d in zip(grid, base)).encode()).hexdigest()
L, H = F(2, 5), F(17, 20)
variants = []
lines = ["# log_sampling.py output", "",
         f"Source: DecoTengu 0.14.1 ZH_L16C_GF, 40/85, 50 m/25 min; anchor {anchor} m; {len(grid)} samples every 10 s; "
         f"sample checksum {checksum[:16]}…", "",
         "| depth at t = 5905 s (unobserved) | last two rates (m/min) | samples identical | rate condition | g* | least GF_high at 0.40 | verdict at 40/85 |",
         "|---|---|---|---|---|---|---|"]
for label, d5 in (("A", F(5, 6)), ("B", F(2, 3)), ("C", F(1))):
    kn = knots[:-1] + [(F(5900), F(5, 3)), (F(5905), d5), knots[-1]]
    same = [lerp(kn, t) for t in grid] == base
    sg = segs(kn)
    c = M.certify(sg)
    h = M.h_min(sg, L, anchor)
    v = M.complies(sg, L, H, anchor)["verdict"]
    rates = [(F(5, 3) - d5) * 12, d5 * 12]
    variants.append({"label": label, "depth_at_5905s_m": str(d5), "rates_m_per_min": [str(r) for r in rates],
                     "samples_identical": same, "rate_ok": h["rate_ok"],
                     "g_star": [M.fmt_down(c["g"], 12), M.fmt_up(c["g"], 12)],
                     "H_min_L040": [M.fmt_down(h["H"], 12), M.fmt_up(h["H"], 12)], "verdict_40_85": v,
                     "knots_last": [[str(t), str(d)] for t, d in kn[-4:]]})
    lines.append(f"| {label}: {d5} m | {float(rates[0]):g} + {float(rates[1]):g} | {same} | {h['rate_ok']} | "
                 f"[{M.fmt_down(c['g'], 12)}, {M.fmt_up(c['g'], 12)}] | [{M.fmt_down(h['H'], 12)}, {M.fmt_up(h['H'], 12)}] | {v} |")
assert all(x["samples_identical"] and x["rate_ok"] for x in variants)
assert {x["verdict_40_85"] for x in variants} == {"comply", "violate"}

# Every continuation of the last interval: fix the path up to t = 5900 s (depth 5/3 m) and the surfacing at
# 5910 s; let depth be absolutely continuous with ascent speed in [8, 12] m/min almost everywhere.
# (1) Such a depth satisfies B(t) <= depth(t) <= C(t) (B: 12 then 8 m/min, C: 8 then 12 m/min, variants B, C).
# (2) Tissue pressure is non-decreasing in the inspired history (positive Schreiner/Haldane weights), so at
#     surfacing every compartment lies between its values on B and C.
# (3) On the last interval N_i = P_i - A - g(a_i + c_i A) is increasing for every compartment and every H in
#     [0.849, 0.851] (certified below), so the last interval binds only at surfacing, where u = 1 and the
#     requirement is the surface rho; the prefix binds below 0.849 (certified below).
# Hence H_min(0.40) of every admissible continuation lies in [H_min(B), H_min(C)], and every value in between is
# attained (convex combinations of B and C are admissible; H_min depends continuously on the path).
prefix = knots[:-1] + [(F(5900), F(5, 3))]
hp = M.h_min(segs(prefix), L, anchor)
cp = M.certify(segs(prefix))
assert hp["rate_ok"] and M.to_frac(hp["H"], "hi") < F(849, 1000)
P59 = M.vertices(segs(prefix))[-1][3]
Aan = M.amb(anchor)
Av = M.iv.mpf([M.amb(0).a, M.amb(F(5, 3)).b])
piv = M.iv.mpf([M.insp(0).a, M.insp(F(5, 3)).b])
Hv = M.iv.mpf([M.q("0.849").a, M.q("0.851").b])
vv = M.iv.mpf([M.q("0.8").a, M.q("1.2").b])          # pressure fall rate, bar/min (8-12 m/min)
Li = M.q(L)
minNp = minNf = None
for i in range(16):
    Pv = M.iv.mpf([min(P59[i].a, piv.a), max(P59[i].b, piv.b)])
    k, a, c = M.K.K[i], M.K.A[i], M.K.C[i]
    # split ambient into 64 pieces to limit interval dependency
    for j in range(64):
        Aj = M.iv.mpf([(Av.a + (Av.b - Av.a) * j / 64), (Av.a + (Av.b - Av.a) * (j + 1) / 64)])
        g = Hv - (Hv - Li) * (Aj - 1) / (Aan - 1)
        Np = k * (piv - Pv) + vv * (1 + c * g - (Hv - Li) * (a + c * Aj) / (Aan - 1))
        Nf = k * (piv - Pv) + vv * (1 + c * Hv)
        minNp = Np.a if minNp is None else min(minNp, Np.a)
        minNf = Nf.a if minNf is None else min(minNf, Nf.a)
assert minNp > 0 and minNf > 0
VB = next(x for x in variants if x["label"] == "B"); VC = next(x for x in variants if x["label"] == "C")
assert F(VB["H_min_L040"][1]) < F("0.85") < F(VC["H_min_L040"][0]) and F("0.84998") < F(VB["H_min_L040"][0]) and F(VC["H_min_L040"][1]) < F("0.85004")
envelope = {"prefix_H_min_L040_upper": M.fmt_up(hp["H"], 6), "prefix_g_star_upper": M.fmt_up(cp["g"], 6),
            "min_dN_dt_pair_bar_per_min": M.fmt_down(M.iv.mpf(minNp), 6), "min_dN_dt_fixed_bar_per_min": M.fmt_down(M.iv.mpf(minNf), 6),
            "H_min_range": [VB["H_min_L040"], VC["H_min_L040"]]}
lines += ["", "Every continuation of the last 10 s (ascent speed 8-12 m/min a.e., path fixed up to 5900 s):",
          f"- prefix: least GF_high at 0.40 < {envelope['prefix_H_min_L040_upper']}, g* < {envelope['prefix_g_star_upper']}",
          f"- last interval: dN/dt > {envelope['min_dN_dt_pair_bar_per_min']} bar/min (pair, H in [0.849, 0.851]) and "
          f"> {envelope['min_dN_dt_fixed_bar_per_min']} bar/min (constant GF) in every compartment: the last interval binds at surfacing",
          f"- least GF_high at 0.40 over all continuations: from [{VB['H_min_L040'][0]}, {VB['H_min_L040'][1]}] (B) "
          f"to [{VC['H_min_L040'][0]}, {VC['H_min_L040'][1]}] (C), every value attained",
          "- verdict at GF_high 0.84998: violates for every continuation; 0.85: either; 0.85004: complies for every continuation"]

# initial tissue state: same 18 m/41 min dive from surface equilibrium and after a first dive + 60 min at the surface
def square(dwell):
    return [("move", 0, 18, F(1)), ("stay", 18, 18, F(dwell)), ("move", 18, 0, F(2))]


def endpoints_max(path, P0):
    P = P0; best = None
    for kind, d0, d1, T in path:
        P = M.propagate(P, d0, d1, T)
        for i, r in enumerate(M.rhos(P, d1)):
            if best is None or r.a > best[0].a:
                best = (r, d1, i + 1)
    return best, P


first, P1 = endpoints_max(square(35), M.equilibrium())
Psi = M.propagate(P1, 0, 0, 60)
assert max(p.b for p in Psi) <= M.amb(0).a       # descent premise: tissue at or below ambient pressure
fresh, _ = endpoints_max(square(41), M.equilibrium())
rep, _ = endpoints_max(square(41), Psi)
assert fresh[0].b < M.q("0.85").a < M.q("0.85").b < rep[0].a
init = {"first_dive_g_star": [M.fmt_down(first[0], 12), M.fmt_up(first[0], 12)],
        "second_dive_from_equilibrium": [M.fmt_down(fresh[0], 12), M.fmt_up(fresh[0], 12), fresh[2]],
        "second_dive_after_first": [M.fmt_down(rep[0], 12), M.fmt_up(rep[0], 12), rep[2]]}
lines += ["", "Initial tissue state (air, 18 m/min down, 9 m/min up): 18 m/41 min",
          f"- from surface equilibrium: g* in [{init['second_dive_from_equilibrium'][0]}, {init['second_dive_from_equilibrium'][1]}] "
          f"(compartment {fresh[2]}): complies at constant GF 0.85",
          f"- after 18 m/35 min (g* [{init['first_dive_g_star'][0]}, {init['first_dive_g_star'][1]}]) and 60 min at the surface: "
          f"g* in [{init['second_dive_after_first'][0]}, {init['second_dive_after_first'][1]}] (compartment {rep[2]}): violates 0.85"]
json.dump({"source": "DecoTengu 0.14.1 ZH_L16C_GF 40/85 50m/25 (native_runs_out.json)", "anchor_m": anchor,
           "sample_interval_s": 10, "samples": len(grid), "sample_checksum_sha256": checksum,
           "knots_time_s_depth_m": [[str(t), str(d)] for t, d in knots], "variants": variants,
           "initial_state_example": init, "last_interval_envelope": envelope}, open("log_sampling.json", "w"), indent=1)
open("log_sampling_out.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
