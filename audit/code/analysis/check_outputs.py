"""Check that every expected output of run_all.sh exists and covers the expected profiles exactly once.
usage: python3 check_outputs.py WORKDIR   (prints one line per check; exit 1 if any check fails)

Checks: the schedule files (one row per expected profile, no driver errors); every score file named in run_all.sh
(one row per profile of its input, no scoring errors); every impact file (one row per violating, complete schedule
of the score file it was computed from, and no other)."""
import json, os, sys
W = sys.argv[1]
key = lambda t: (float(t[0]), float(t[1]), int(t[2]), int(t[3]))
rkey = lambda r: (r["depth"], r["bt"], *r["gf"])
grid = [key(l.split()) for l in open(os.path.join(W, "grid_in.txt"))]
sub605 = [key(l.split("|")[0].split()) for l in open(os.path.join(W, "adopted605.txt"))]
G, S6 = set(grid), set(sub605)
bad = 0
if len(G) != 720 or len(S6) != 605:
    print(f"BAD grid {len(G)} profiles, adopted605 {len(S6)} profiles"); sys.exit(1)

SCHED = {"dd2_single.txt": G, "dd2_1.txt": G, "dd3_single.txt": G, "dd3_1.txt": G, "o_single.txt": G,
         "o_step10.txt": G, "of_single.txt": G, "of_step10.txt": G, "o_step1.txt": G, "of_step1.txt": G, "harness605.txt": S6, "adopted605.txt": S6,
         "hw_out.txt": G, "hw_ref.txt": G, "hw_internal_ref.txt": G, "hw_strict.txt": G, "hw_strict_ref.txt": G,
         "hw_internal_strict_ref.txt": G, "ss.txt": G, "ss_final.txt": G, "ss_init790.txt": G}
# score file -> profile set (every score file written by step 4 of run_all.sh)
SCORES = {f"{k}_{m}": G for k in ("dd2_single", "dd2_1", "dd3_single", "dd3_1") for m in ("stop", "nat", "t1")}
SCORES.update({f"{k}_nat": G for k in ("o_single", "of_single", "o_step10", "of_step10", "o_step1", "of_step1",
                                        "o_single_r0perm", "of_single_r0perm")})
SCORES.update({f"{k}_own": G for k in ("o_single", "of_single", "o_step10", "of_step10", "o_step1", "of_step1")})
SCORES.update({"of_single_W0493": G, "o_single_W0493": G, "h605_W0493": S6, "a605_W0493": S6,
               "a605_W0493_F7902": S6})
SCORES.update({k: G for k in ("hw_nat", "hw_own", "hw_stop", "hw_strict_own", "hw_internal_own",
                              "hw_internal_strict_own", "hw_int_fill_own", "hw_int_fill_lin_own",
                              "ss_nat", "ss_own", "ss_stop", "ss_final_own", "ss_init790_own")})
IMPACT = ("dd2_1_t1", "dd2_single_t1", "o_single_nat", "o_step1_nat", "o_step1_own", "hw_own", "ss_own", "a605_W0493_F7902")


def report(ok, text):
    global bad
    print(("ok  " if ok else "BAD ") + text)
    bad += not ok


def check(name, keys, want):
    report(len(keys) == len(set(keys)) and set(keys) == want,
           f"{name}: {len(keys)} rows, {len(set(keys))} distinct, expected {len(want)}")


for f, want in SCHED.items():
    p = os.path.join(W, f)
    if not os.path.exists(p): report(False, f"{f}: missing"); continue
    ks = [key(l.split("|")[0].split()) for l in open(p) if l.strip()]
    check(f, ks, want)
    report(not any(" ERR" in l for l in open(p)), f"{f}: no driver error rows")

flagged = {key(l.split("|")[0].split()) for l in open(os.path.join(W, "hw_ref.txt"))
           if len(l.split("|")[0].split()) > 5 and int(l.split("|")[0].split()[5], 16) & 0x80}
scores = {}
for name, want in SCORES.items():
    p = os.path.join(W, "out", name + ".jsonl")
    if not os.path.exists(p): report(False, f"out/{name}.jsonl: missing"); continue
    R = [json.loads(l) for l in open(p)]
    scores[name] = R
    check(f"out/{name}.jsonl", [rkey(r) for r in R], want)
    report(not any("error" in r for r in R), f"out/{name}.jsonl: no scoring errors")
extra = sorted(f for f in os.listdir(os.path.join(W, "out"))
               if f.endswith(".jsonl") and not f.startswith("impact_") and f[:-6] not in SCORES)
report(not extra, f"out/: no unlisted score files {extra if extra else ''}".rstrip())

for name in IMPACT:
    p = os.path.join(W, "out", f"impact_{name}.jsonl")
    if not os.path.exists(p): report(False, f"out/impact_{name}.jsonl: missing"); continue
    if name not in scores: report(False, f"out/impact_{name}.jsonl: its score file is missing"); continue
    skip = flagged if name.startswith("hw_") else set()       # hwOS plans flagged incomplete are not sized
    want = [rkey(r) for r in scores[name] if r.get("verdict") == "violate" and rkey(r) not in skip]
    got = [rkey(json.loads(l)) for l in open(p)]
    report(len(got) == len(set(got)) and set(got) == set(want),
           f"out/impact_{name}.jsonl: {len(got)} rows for {len(want)} violating complete schedules")
sys.exit(1 if bad else 0)
