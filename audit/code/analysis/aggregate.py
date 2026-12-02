import json, collections, sys
def load(f): return [json.loads(l) for l in open(f"out/{f}.jsonl")]
def v(f):
    R = load(f); c = collections.Counter(r.get("verdict", "err") for r in R)
    return c["violate"], c["comply"], c.get("undetermined", 0), c.get("err", 0), R
print("dive-deco violations (stop / native / native+T1 matched)")
for lab, k in (("orig bulk", "dd2_single"), ("orig 1-s", "dd2_1"), ("fix bulk", "dd3_single"), ("fix 1-s", "dd3_1")):
    print(f"  {lab:10s}", v(k + "_stop")[0], v(k + "_nat")[0], v(k + "_t1")[0], "| undet/err", [v(k + s)[2:4] for s in ("_stop", "_nat", "_t1")])
R = v("dd3_1_nat")[4]
bad = [r for r in R if r.get("verdict") == "violate"]
print("  fix 1-s native violators: worst comp", collections.Counter(r["worst_comp"] for r in bad))
T = v("dd3_1_t1")[4]; print("  fix 1-s T1 min slack", min(r["worst_slack_lo"] for r in T))
for k in ("dd2_single", "dd2_1", "dd3_single", "dd3_1"):
    print("  max g*-GF_high", k, max(r["g_hi"] - r["gf"][1] / 100 for r in v(k + "_nat")[4]))
print("OSTC4 violations (native, ref 1b W0.0627)")
for lab, k in (("orig single", "o_single_nat"), ("fix single", "of_single_nat"), ("orig step10", "o_step10_nat"), ("fix step10", "of_step10_nat"), ("fix single W0493", "of_single_W0493"), ("orig single W0493", "o_single_W0493")):
    print(f"  {lab:18s}", v(k)[:4])
# export check: g_lo != g_hi rows
R = v("of_single_W0493")[4]; print("  export: rows with g_lo<g_hi", sum(r["g_lo"] < r["g_hi"] for r in R), "/", len(R))
print("  hmin status", collections.Counter((r["hmin"] or {}).get("status") for r in R), "rate_ok", collections.Counter((r["hmin"] or {}).get("rate_ok") for r in R))
