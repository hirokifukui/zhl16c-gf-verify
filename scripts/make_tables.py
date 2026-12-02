"""Generate the computed cells of the commercial-computer tables (published NDL series and
chamber no-stop times) from the scripts' own outputs, so that the tables and S6 share one source.
Inputs: ndl_intervals_out.md (constant-GF sets of NDL entries), sayer_summary.json (chamber data).
Output: tables_generated.md (GF column of the NDL table and chamber rows of S6).
Rounding: nearest 0.001 (NDL sets) and 0.01 (chamber rows); exact enclosures are in S6.
Run: python3 make_tables.py"""
import json, re
from decimal import Decimal, ROUND_HALF_UP

txt = open("ndl_intervals_out.md").read()


def sets(series, conv):
    m = re.search(r"## " + re.escape(series) + r" — convention: " + conv + r" \(descent 18, ascent 9 m/min\)\n(.*?)\n\n", txt, re.S)
    rows = {}
    for line in m.group(1).splitlines():
        p = [c.strip() for c in line.strip("|").split("|")]
        if p[0].isdigit():
            rows[int(p[0])] = (p[2], p[3])
    return rows


def near(x, nd):
    q = Decimal(1).scaleb(-nd)
    return str(Decimal(x).quantize(q, rounding=ROUND_HALF_UP))


out = ["# Generated cells (make_tables.py)", "", "## NDL table: constant-GF sets at 12 m and 18 m (time at depth), nearest 0.001", ""]
for label, series in (("Pelagic Z+", "PZ+"), ("IQ-1204 SF0", "IQ-1204 SF0"), ("DSAT", "DSAT"), ("Suunto RGBM P0", "Suunto RGBM P0")):
    r = sets(series, "dwell")
    cell = " · ".join(f"{near(r[d][0], 3)}–{near(r[d][1], 3)}" for d in (12, 18))
    out.append(f"- {label}: {cell}")
S = json.load(open("sayer_summary.json"))
P = S["scenarios"]["primary"]
out += ["", "## Chamber rows (primary scoring), nearest 0.01", "",
        "| Nominal depth (msw) | Models with data | Equivalent GF: minimum | median | maximum | Models above GF 1.0 |",
        "|---:|---:|---:|---:|---:|---:|"]
for d, st in P["depth_stats"].items():
    out.append(f"| {d} | {st['n']} | {near(repr(st['min']), 2)} | {near(repr(st['median']), 2)} | {near(repr(st['max']), 2)} | {st['above_1']} |")
I = S["scenarios"]["instantaneous descent"]
ct, cti = P["continuous_tolerance_min_median_max"], I["continuous_tolerance_min_median_max"]
out += ["", "## Note numbers",
        f"- continuous tolerance (primary): {near(repr(ct[0][1]), 2)}–{near(repr(ct[2][1]), 2)} min, median {near(repr(ct[1][1]), 2)}",
        f"- continuous tolerance (instantaneous descent): {near(repr(cti[0][1]), 2)}–{near(repr(cti[2][1]), 2)} min",
        f"- instantaneous descent, 50 msw range: {near(repr(I['depth_stats']['50']['min']), 2)}–{near(repr(I['depth_stats']['50']['max']), 2)}",
        f"- paired 15/50 m, ±1 min: {P['paired']['1']['paired_15_50_disjoint']}/43; ±2 min: {P['paired']['2']['paired_15_50_disjoint']}/43",
        f"- increasing at every step: {P['monotone_all_steps']}/43; E50 > E15: {P['E50_above_E15']}/43"]
open("tables_generated.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
