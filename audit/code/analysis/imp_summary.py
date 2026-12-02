"""Summary of impact.py output. A schedule counts as repaired only when the greedy candidate passed the final
compliance check (outcome 'repaired'); extra time is reported for those only, with its share of the schedule's own
stop time. Ceiling distances are at the least-slack piece end: gap_fixed (GF frozen there) and gap_line (GF follows
the GF line with depth); gap_fixed_path_max is the largest fixed-GF distance anywhere on the path."""
import json, statistics as S, sys

print("| series | violations | repaired (final check) | final check failed | before first stop | no repair at a stop | "
      "extra s median / max (repaired) | extra / stop time max | gap_fixed max m | gap_line max m | path max > evidence point |")
print("|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|")
for f in sys.argv[1:]:
    R = [json.loads(l) for l in open(f)]
    rep = [r for r in R if r["outcome"] == "repaired"]
    n = lambda o: sum(r["outcome"] == o for r in R)
    ex = [r["extra_s"] for r in rep]
    frac = [r["extra_s"] / 60 / r["tst_min"] for r in rep if r["tst_min"] > 0]
    gl = [r["gap_line_m"] for r in R if r["gap_line_m"] is not None]
    pm = sum(r["gap_fixed_path_max_m"] > r["gap_fixed_m"] + 1e-12 for r in R)
    name = f.rsplit("impact_", 1)[-1].removesuffix(".jsonl")
    cells = [name, len(R), len(rep), n("final_check_failed"), n("before_first_stop"), n("no_repair_at_stop"),
             f"{S.median(ex)} / {max(ex)}" if ex else "-", f"{max(frac):.3f}" if frac else "-",
             f"{max(r['gap_fixed_m'] for r in R):.6f}" if R else "-", f"{max(gl):.6f}" if gl else "-", pm]
    print("| " + " | ".join(str(c) for c in cells) + " |")
