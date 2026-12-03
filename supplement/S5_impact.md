# Supplementary File S5 — size of each violation

Code: `audit/code/reference/impact.py`; summary: `audit/code/analysis/imp_summary.py` → `audit/results/impact_summary.txt`; per-schedule results: `audit/results/impact/impact_<series>.jsonl`.

## Definitions

- **Evidence point.** Among the piece ends that `maxgf.complies` checks (pieces split at the GF_low anchor), the one with the least slack; when the verdict rests on a certified point inside a segment, that point (a point where the violation is certified, not necessarily the point of least slack). Its depth, time, compartment and slack are stored as `evidence`.
- **Ceiling distance.** A floating-point estimate (verdicts themselves are decided in interval arithmetic). At the evidence point, the depth by which the diver is shallower than the ceiling the planner's own GF line allows. `gap_fixed_m` holds the GF at its value at the evidence point; `gap_line_m` lets the GF move along the line as the depth changes (solved on the concave-quadratic and linear regions of the tolerated-pressure function). `gap_fixed_path_max_m` is the largest fixed-GF distance over the piece ends and the evidence point.
- **Extra stop time.** Starting from the first stop at or below the evidence point, the stops are taken in time order and each is lengthened by the whole number of seconds found by bisection over 0–3600 s that makes the schedule pass up to the next stop; the lengthened schedule is then scored again by `maxgf.complies`. This greedy procedure gives a sufficient extension, not a proved minimum.
- **Outcomes.** `repaired` (the final check passes), `final_check_failed`, `before_first_stop` (the evidence point lies on the direct ascent, so no stop can be lengthened), `no_repair_at_stop` (3600 s at a stop is not enough). Only `repaired` schedules enter the extra-time statistics.
- **Share of stop time.** Extra time divided by the schedule's own total stop time.
- **What extra time measures.** It is the time a schedule that violates needs at its own stops to comply; it is not the change in stop time that a comparison build produces (for OSTC4 the two differ in 270 of 281 repaired schedules with 1-s updates, and in 269 of 281 with a single call).

## Results

| series | violations | repaired | before first stop | extra s, median / max | largest share of own stop time | gap_fixed max (m) | gap_line max (m) | path max beyond evidence point |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| dive-deco, bottom every 1 s (`dd2_1_t1`) | 372 | 310 | 62 | 103 / 1698 | 0.140 | 2.298 | 2.298 | 50 |
| dive-deco, bottom once (`dd2_single_t1`) | 24 | 15 | 9 | 13 / 79 | 0.004 | 0.602 | 1.014 | 0 |
| OSTC4, tissues and planner every 1 s (`o_step1_nat`) | 283 | 281 | 2 | 41 / 80 | 0.053 | 0.333 | 0.385 | 0 |
| OSTC4, tissues and planner every 1 s, own constants (`o_step1_own`) | 407 | 396 | 11 | 58 / 278 | 0.124 | 0.429 | 0.496 | 3 |
| OSTC4, planner called once (`o_single_nat`) | 283 | 281 | 2 | 41 / 80 | 0.046 | 0.333 | 0.385 | 0 |
| OSTC4 + D3, adopted path, own constants (`a605_W0493_F7902`) | 15 | 11 | 4 | 1 / 2 | 0.000 | 0.235 | 0.235 | 0 |
| hwOS, displayed schedule (`hw_own`) | 90 | 90 | 0 | 57.5 / 309 | 0.013 | 0.037 | 0.039 | 0 |
| Subsurface, plan samples (`ss_own`) | 64 | 64 | 0 | 5 / 41 | 0.002 | 0.004 | 0.004 | 0 |

No series had a `final_check_failed` or `no_repair_at_stop` outcome. The largest dive-deco extra time (1698 s) is 5% of that schedule's own stop time; the largest share in any schedule is 14%.
