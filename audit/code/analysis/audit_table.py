"""Cross-implementation tables.
usage: python3 audit_table.py OUTDIR      (OUTDIR = the scores written by run_all.sh; summaries are read from OUTDIR/..)
Table 1: schedules scored against the GF line in the reference model. Each row says which path was scored, which
model condition was used, and the denominator. Table 2: what the implementation's own state shows.
Every listed series is required: a missing file is an error (exit 1), never a skipped row."""
import json, sys, collections, os

OUT = sys.argv[1]; W = os.path.join(OUT, "..")
OWN_DD = "ref. eqs, cpt 1 = 4 min (own table)"
INCOMPLETE = set()          # hwOS plans flagged DECO_WARNING_INCOMPLETE (0x80) by the engine
for l in open(os.path.join(W, "hw_ref.txt")):
    h = l.split("|")[0].split()
    if len(h) > 5 and int(h[5], 16) & 0x80:
        INCOMPLETE.add((float(h[0]), float(h[1]), (int(h[2]), int(h[3]))))
ROWS = [  # implementation, path scored, model condition, file
    ("dive-deco 6.1.2", "driver output, bottom recorded once", OWN_DD, "dd2_single_t1"),
    ("dive-deco 6.1.2", "driver output, bottom recorded every 1 s", OWN_DD, "dd2_1_t1"),
    ("dive-deco + D1 fix", "driver output, bottom recorded every 1 s", OWN_DD, "dd3_1_t1"),
    ("OSTC4 28d8ed2", "stop table, ascent rebuilt by harness; tissues and planner every 1 s", "common ref. 1b, W 0.0627", "o_step1_nat"),
    ("OSTC4 + D3 fix", "stop table, ascent rebuilt by harness; tissues and planner every 1 s", "common ref. 1b, W 0.0627", "of_step1_nat"),
    ("OSTC4 28d8ed2", "stop table, ascent rebuilt by harness; tissues and planner every 1 s", "own W 0.0493, initial 0.7902", "o_step1_own"),
    ("OSTC4 + D3 fix", "stop table, ascent rebuilt by harness; tissues and planner every 1 s", "own W 0.0493, initial 0.7902", "of_step1_own"),
    ("OSTC4 28d8ed2", "stop table, ascent rebuilt by harness; planner called once", "common ref. 1b, W 0.0627", "o_single_nat"),
    ("OSTC4 + D3 fix", "stop table, ascent rebuilt by harness; planner called once", "common ref. 1b, W 0.0627", "of_single_nat"),
    ("OSTC4 28d8ed2", "stop table, ascent rebuilt by harness; planner every 10 s", "common ref. 1b, W 0.0627", "o_step10_nat"),
    ("OSTC4 + D3 fix", "stop table, ascent rebuilt by harness; planner every 10 s", "common ref. 1b, W 0.0627", "of_step10_nat"),
    ("OSTC4 28d8ed2", "stop table, ascent rebuilt by harness; planner called once", "own W 0.0493, initial 0.7902", "o_single_own"),
    ("OSTC4 + D3 fix", "stop table, ascent rebuilt by harness; planner called once", "own W 0.0493, initial 0.7902", "of_single_own"),
    ("OSTC4 28d8ed2", "stop table, ascent rebuilt by harness; planner every 10 s", "own W 0.0493, initial 0.7902", "o_step10_own"),
    ("OSTC4 + D3 fix", "stop table, ascent rebuilt by harness; planner every 10 s", "own W 0.0493, initial 0.7902", "of_step10_own"),
    ("OSTC4 + D3 fix", "ascent the planner adopted (continuous rows)", "own W 0.0493, initial 0.7902", "a605_W0493_F7902"),
    ("hwOS 794b0dc", "displayed schedule", "own: cpt 1 = 4 min, initial 0.7902", "hw_own"),
    ("hwOS, ceiling round-up exact", "displayed schedule", "own: cpt 1 = 4 min, initial 0.7902", "hw_strict_own"),
    ("hwOS 794b0dc", "planner's internal path, from a continuous descent", "own: cpt 1 = 4 min, initial 0.7902", "hw_internal_own"),
    ("hwOS, ceiling round-up exact", "planner's internal path, from a continuous descent", "own: cpt 1 = 4 min, initial 0.7902", "hw_internal_strict_own"),
    ("Subsurface 22804ae", "plan samples", "own: initial 0.781", "ss_own"),
    ("Subsurface, final surfacing unrounded", "plan samples", "own: initial 0.781", "ss_final_own"),
    ("Subsurface, planner initial 0.790", "plan samples", "initial 0.790", "ss_init790_own"),
    ("Subsurface 22804ae", "plan samples (planner unchanged)", "scorer initial 0.79 only (sensitivity)", "ss_nat"),
]
NOTE = {"a605_W0493_F7902": "605 of 612 rows in the deco branch (7 discontinuous excluded); 108 rows never enter it"}


def load(f):
    p = os.path.join(OUT, f + ".jsonl")
    if not os.path.exists(p):
        sys.exit(f"audit_table: required series {f}.jsonl is missing in {OUT}")
    return [json.loads(l) for l in open(p)]


print("| implementation | path scored | model condition | rows | violate | worst slack | max g* - GF_high | where (depth: count) |")
print("|---|---|---|---:|---:|---:|---:|---|")
for impl, path, cond, f in ROWS:
    R = load(f)
    if any("error" in r for r in R):
        sys.exit(f"audit_table: {f} has scoring errors")
    den = f"{len(R)}"
    if f.startswith("hw"):
        R = [r for r in R if (r["depth"], r["bt"], tuple(r["gf"])) not in INCOMPLETE]
        den = f"{len(R)} (+{len(INCOMPLETE)} flagged 0x80, not scored as complete)"
    if f in NOTE: den += f"; {NOTE[f]}"
    bad = [r for r in R if r.get("verdict") == "violate"]
    und = sum(r.get("verdict") == "undetermined" for r in R)
    where = collections.Counter(r["worst_depth"] for r in bad).most_common(3)
    ws = min(r["worst_slack_lo"] for r in R)
    ex = max(r["g_hi"] - r["gf"][1] / 100 for r in R)
    print(f"| {impl} | {path} | {cond} | {den} | {len(bad)}{f' (+{und} undetermined)' if und else ''} | {ws:.5f} | "
          f"{ex:+.5f} | " + ", ".join(f"{d:g} m: {n}" for d, n in where) + " |")

print()
print("Implementation's own state (no reference scoring):")
for name in ("hw_state.txt", "hw_state_strict.txt", "ss_internal.txt", "ss_internal_final.txt",
             "ss_internal_init790.txt", "ostc_first_stop_ceiling.txt"):
    p = os.path.join(W, name)
    if not os.path.exists(p):
        sys.exit(f"audit_table: required summary {name} is missing in {W}")
    for l in open(p):
        print("  " + l.rstrip())
