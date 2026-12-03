"""Tables 1-5 of the paper (Markdown) from the committed outputs.
usage: python3 make_tables.py AUDIT_RESULTS_DIR > tables.md"""
import json, os, re, statistics as S, sys

RES = sys.argv[1]
P = lambda *a: os.path.join(RES, *a)


def rows(f):
    return [json.loads(l) for l in open(P(f))]


INCOMPLETE = set()
for l in open(P("hwos", "hw_ref.txt")):
    h = l.split("|")[0].split()
    if len(h) > 5 and int(h[5], 16) & 0x80:
        INCOMPLETE.add((float(h[0]), float(h[1]), (int(h[2]), int(h[3]))))


def scored(f, hw=False):
    R = rows(f)
    if hw: R = [r for r in R if (r["depth"], r["bt"], tuple(r["gf"])) not in INCOMPLETE]
    v = [r for r in R if r["verdict"] == "violate"]
    return len(R), len(v), min(r["worst_slack_lo"] for r in R)


out = []
w = out.append

w("**Table 1.** Planners audited. All were built from the pinned commit on a host computer; constants are the planner's own.\n")
w("| planner | commit | language | entry point driven | first compartment | water vapour (bar) | initial N₂ fraction | anchor rule | GF evaluated at |")
w("|---|---|---|---|---|---|---|---|---|")
w("| dive-deco 6.1.2 | 7f70ce0 | Rust | library `plan` (bottom logged once or every 1 s) | 4 min (a 1.2599, b 0.5050) | 0.0627 | 0.79 | first depth where the ceiling becomes positive; never reset | current depth, truncated to a whole percent; GF_high when not in deco |")
w("| OSTC4 | 28d8ed2 (mirror) | C | `buehlmann_calc_deco` (tissues and planner every 1 s during the bottom; called once or every 10 s as sensitivity) | 5 min (1b) | 0.0493 | 0.7902 | first stop of the plan | depth of the next stop (stop loop); GF_high within 0.5 m of the surface |")
w("| hwOS | 794b0dc (mirror) | C | deco engine `p2_deco.c`, invoked twice per second as in dive mode | 4 min (a 1.2599, b 0.5050) | 0.0627 | 0.7902 | raised whenever a deeper stop is found | current depth in whole metres; GF_high within the no-stop limit |")
w("| Subsurface | 22804ae | C++ | `plan()` in `core/planner.cpp` | 5 min (1b) | 0.0627 | 0.781 | deepest ceiling during the dive | current depth; tolerated pressure interpolated between anchor and surface |")
w("")

w("**Table 2.** Violations of each planner against its own GF line on the 720-profile grid. Scored rows use the reference equations with the stated constants and the planner's own anchor; certain verdicts under interval arithmetic. Worst margin: least lower bound of GF line minus required GF.\n")
w("| planner | path scored | model condition | rows | violate | worst margin | comparison build | violate after |")
w("|---|---|---|---:|---:|---:|---|---:|")
spec = [("dive-deco", "driver output, bottom logged once", "own constants", "divedeco/dd2_single_t1.jsonl", "D1: sloped GF for every compartment", "divedeco/dd3_single_t1.jsonl", False),
        ("dive-deco", "driver output, bottom logged every 1 s", "own constants", "divedeco/dd2_1_t1.jsonl", "D1", "divedeco/dd3_1_t1.jsonl", False),
        ("OSTC4", "stop table, tissues and planner every 1 s", "reference coefficients", "ostc4/o_step1_nat.jsonl", "D3: four 10-s table entries", "ostc4/of_step1_nat.jsonl", False),
        ("OSTC4", "stop table, tissues and planner every 1 s", "own constants", "ostc4/o_step1_own.jsonl", "D3", "ostc4/of_step1_own.jsonl", False),
        ("OSTC4 (sensitivity)", "stop table, planner called once", "reference coefficients", "ostc4/o_single_nat.jsonl", "D3", "ostc4/of_single_nat.jsonl", False),
        ("OSTC4 (sensitivity)", "stop table, planner called once", "own constants", "ostc4/o_single_own.jsonl", "D3", "ostc4/of_single_own.jsonl", False),
        ("OSTC4 (sensitivity)", "stop table, tissues and planner every 10 s", "reference coefficients", "ostc4/o_step10_nat.jsonl", "D3", "ostc4/of_step10_nat.jsonl", False),
        ("OSTC4 (sensitivity)", "stop table, tissues and planner every 10 s", "own constants", "ostc4/o_step10_own.jsonl", "D3", "ostc4/of_step10_own.jsonl", False),
        ("hwOS", "displayed schedule", "own constants", "hwos/hw_own.jsonl", "exact round-up of the ceiling", "hwos/hw_strict_own.jsonl", True),
        ("hwOS", "internal path", "own constants", "hwos/hw_internal_own.jsonl", "exact round-up of the ceiling", "hwos/hw_internal_strict_own.jsonl", True),
        ("Subsurface", "plan samples", "own constants", "subsurface/ss_own.jsonl", "unrounded final surfacing check", "subsurface/ss_final_own.jsonl", False)]
for name, path, cond, f, change, g, hw in spec:
    n, v, ws = scored(f, hw); n2, v2, _ = scored(g, hw)
    w(f"| {name} | {path} | {cond} | {n} | {v} | {ws:.4f} | {change} | {v2} |")
n, v, ws = scored("ostc4/a605_W0493_F7902.jsonl")
w(f"| OSTC4 + D3 | ascent adopted by the planner (continuous paths) | own constants | {n} | {v} | {ws:.4f} | — | — |")
w("")
w("Planner's own state (no reference scoring):\n")
for f in ("hw_state.txt", "hw_state_strict.txt", "ss_internal.txt", "ss_internal_final.txt", "ss_internal_init790.txt"):
    w("- " + open(P(f)).read().strip())
w("")

w("**Table 3.** Size of the violations. Repaired: the greedily extended schedule passes the full compliance check. Ceiling distances at the least-margin point, tissue state fixed there: GF frozen at its value there, or following the GF line with depth.\n")
w("| series | violations | repaired | not repairable by extending existing stops | extra stop time, median / max (s) | max share of stop time | ceiling distance, GF frozen (m) | ceiling distance, GF line (m) |")
w("|---|---:|---:|---:|---|---:|---:|---:|")
for lab, f in (("dive-deco, bottom logged every 1 s", "impact/impact_dd2_1_t1.jsonl"), ("dive-deco, bottom logged once", "impact/impact_dd2_single_t1.jsonl"),
               ("OSTC4, tissues and planner every 1 s, reference coefficients", "impact/impact_o_step1_nat.jsonl"), ("OSTC4, tissues and planner every 1 s, own constants", "impact/impact_o_step1_own.jsonl"), ("OSTC4 + D3, adopted ascent", "impact/impact_a605_W0493_F7902.jsonl"),
               ("hwOS, displayed (complete plans)", "impact/impact_hw_own.jsonl"), ("Subsurface", "impact/impact_ss_own.jsonl")):
    R = rows(f); rep = [r for r in R if r["outcome"] == "repaired"]
    ex = [r["extra_s"] for r in rep]; frac = [r["extra_s"] / 60 / r["tst_min"] for r in rep if r["tst_min"] > 0]
    nr = len(R) - len(rep)
    w(f"| {lab} | {len(R)} | {len(rep)} | {nr} | {S.median(ex):g} / {max(ex)} | {(f"{100 * max(frac):.1f}" if 100 * max(frac) >= 0.1 else f"{100 * max(frac):.3f}")}% | "
      f"{max(r['gap_fixed_m'] for r in R):.3f} | {max(r['gap_line_m'] for r in R if r['gap_line_m'] is not None):.3f} |")
w("")

V = {k: scored(f"ostc4/{k}.jsonl")[1] for k in ("o_step1_nat", "of_step1_nat", "o_step1_own", "of_step1_own", "o_step10_nat", "of_step10_nat")}
w("**Table 4.** Nine aspects raised by the audit, by the kind of evidence behind each.\n")
w("| aspect | planner | evidence |")
w("|---|---|---|")
for a, p, e in (("coefficient table", "OSTC4 (D3)", f"defect confirmed by a single change: four entries disagree with the table's formula; with tissues updated every second as in the firmware, the correction leaves {V['of_step1_nat']} of {V['o_step1_nat']} violations on the reference coefficients ({V['of_step1_own']} of {V['o_step1_own']} on OSTC4's own constants); with 10-s tissue updates, which the firmware does not use, {V['of_step10_nat']} and {V['o_step10_nat']}"),
                ("constants", "all", "convention: first compartment, water vapour, initial nitrogen; reported as sensitivities"),
                ("partial recomputation", "dive-deco (D1)", "defect confirmed by a single change: only the leading compartment receives the sloped GF in planning mode"),
                ("anchor", "dive-deco, hwOS, Subsurface", "convention: depends on logging granularity, ratchets with deeper stops, or follows the deepest ceiling"),
                ("clock and path", "hwOS", "observation: the planner moves between stops without advancing time; the displayed schedule ascends at 10 m/min"),
                ("rolled-back state", "OSTC4", "observation inside the planner: the first stop is chosen from a discarded trial state and not checked on arrival"),
                ("rounding", "hwOS, Subsurface", "defect confirmed by a single change: lenient conversion of the ceiling at surfacing"),
                ("interpolation", "Subsurface", "convention: tolerated tissue pressure interpolated linearly; conservative, equal at both ends"),
                ("truncation", "hwOS", "limit of representation: chained 99-min stop entries exhaust a plan-wide counter; the planner warns")):
    w(f"| {a} | {p} | {e} |")
w("")

w("**Table 5.** Human trials: standardised air schedules, DCS outcomes and certified GF in the reference model (33 fsw = 1 atm).\n")
w("| schedule | DCS | certified GF |")
w("|---|---|---:|")
for l in open(P("trials", "trials_out.txt")):
    m = re.match(r"(.+?): DCS (\S+) \((.+?)\)\s+g\* = ([\d.]+)\.\.([\d.]+)", l)
    if m:
        name, d, unit, lo, hi = m.groups()
        w(f"| {name} | {d} ({unit}) | {lo}–{hi} |")
w("")
print("\n".join(out))
