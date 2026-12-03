**Table 1.** Planners audited. All were built from the pinned commit on a host computer; constants are the planner's own.

| planner | commit | language | entry point driven | first compartment | water vapour (bar) | initial N₂ fraction | anchor rule | GF evaluated at |
|---|---|---|---|---|---|---|---|---|
| dive-deco 6.1.2 | 7f70ce0 | Rust | library `plan` (bottom logged once or every 1 s) | 4 min (a 1.2599, b 0.5050) | 0.0627 | 0.79 | first depth where the ceiling becomes positive; never reset | current depth, truncated to a whole percent; GF_high when not in deco |
| OSTC4 | 28d8ed2 (mirror) | C | `buehlmann_calc_deco` (tissues and planner every 1 s during the bottom; called once or every 10 s as sensitivity) | 5 min (1b) | 0.0493 | 0.7902 | first stop of the plan | depth of the next stop (stop loop); GF_high within 0.5 m of the surface |
| hwOS | 794b0dc (mirror) | C | deco engine `p2_deco.c`, invoked twice per second as in dive mode | 4 min (a 1.2599, b 0.5050) | 0.0627 | 0.7902 | raised whenever a deeper stop is found | current depth in whole metres; GF_high within the no-stop limit |
| Subsurface | 22804ae | C++ | `plan()` in `core/planner.cpp` | 5 min (1b) | 0.0627 | 0.781 | deepest ceiling during the dive | current depth; tolerated pressure interpolated between anchor and surface |

**Table 2.** Violations of each planner against its own GF line on the 720-profile grid. Scored rows use the reference equations with the stated constants and the planner's own anchor; certain verdicts under interval arithmetic. Worst margin: least lower bound of GF line minus required GF.

| planner | path scored | model condition | rows | violate | worst margin | comparison build | violate after |
|---|---|---|---:|---:|---:|---|---:|
| dive-deco | driver output, bottom logged once | own constants | 720 | 24 | -0.0264 | D1: sloped GF for every compartment | 0 |
| dive-deco | driver output, bottom logged every 1 s | own constants | 720 | 372 | -0.1007 | D1 | 0 |
| OSTC4 | stop table, tissues and planner every 1 s | reference coefficients | 720 | 283 | -0.0322 | D3: four 10-s table entries | 2 |
| OSTC4 | stop table, tissues and planner every 1 s | own constants | 720 | 407 | -0.0423 | D3 | 225 |
| OSTC4 (sensitivity) | stop table, planner called once | reference coefficients | 720 | 283 | -0.0322 | D3 | 2 |
| OSTC4 (sensitivity) | stop table, planner called once | own constants | 720 | 407 | -0.0423 | D3 | 225 |
| OSTC4 (sensitivity) | stop table, tissues and planner every 10 s | reference coefficients | 720 | 2 | -0.0089 | D3 | 2 |
| OSTC4 (sensitivity) | stop table, tissues and planner every 10 s | own constants | 720 | 182 | -0.0190 | D3 | 225 |
| hwOS | displayed schedule | own constants | 719 | 90 | -0.0101 | exact round-up of the ceiling | 57 |
| hwOS | internal path | own constants | 719 | 179 | -0.0028 | exact round-up of the ceiling | 0 |
| Subsurface | plan samples | own constants | 720 | 64 | -0.0012 | unrounded final surfacing check | 0 |
| OSTC4 + D3 | ascent adopted by the planner (continuous paths) | own constants | 605 | 15 | -0.0142 | — | — |

Planner's own state (no reference scoring):

- hwOS 794b0dc, planner's own tissues and GF at every plan event: lines 719 (excl. 1 flagged 0x80), margin < 0 at some event 178 (arrival only 98), least margin -0.00283455849
- hwOS, ceiling round-up exact, planner's own tissues and GF at every plan event: lines 719 (excl. 1 flagged 0x80), margin < 0 at some event 0 (arrival only 0), least margin 9.65595245e-06
- Subsurface 22804ae, plan() state on reaching the surface: lines 720, surface GF above GF_high 70, largest excess 0.001196748
- Subsurface, final surfacing unrounded, plan() state at the surface: lines 720, surface GF above GF_high 0, largest excess -0.000042308
- Subsurface, planner initial 0.790, plan() state at the surface: lines 720, surface GF above GF_high 56, largest excess 0.001455424

**Table 3.** Size of the violations. Repaired: the greedily extended schedule passes the full compliance check. Ceiling distances at the least-margin point, tissue state fixed there: GF frozen at its value there, or following the GF line with depth.

| series | violations | repaired | not repairable by extending existing stops | extra stop time, median / max (s) | max share of stop time | ceiling distance, GF frozen (m) | ceiling distance, GF line (m) |
|---|---:|---:|---:|---|---:|---:|---:|
| dive-deco, bottom logged every 1 s | 372 | 310 | 62 | 103 / 1698 | 14.0% | 2.298 | 2.298 |
| dive-deco, bottom logged once | 24 | 15 | 9 | 13 / 79 | 0.4% | 0.602 | 1.014 |
| OSTC4, tissues and planner every 1 s, reference coefficients | 283 | 281 | 2 | 41 / 80 | 5.3% | 0.333 | 0.385 |
| OSTC4, tissues and planner every 1 s, own constants | 407 | 396 | 11 | 58 / 278 | 12.4% | 0.429 | 0.496 |
| OSTC4 + D3, adopted ascent | 15 | 11 | 4 | 1 / 2 | 0.019% | 0.235 | 0.235 |
| hwOS, displayed (complete plans) | 90 | 90 | 0 | 57.5 / 309 | 1.3% | 0.037 | 0.039 |
| Subsurface | 64 | 64 | 0 | 5 / 41 | 0.2% | 0.004 | 0.004 |

**Table 4.** Nine aspects raised by the audit, by the kind of evidence behind each.

| aspect | planner | evidence |
|---|---|---|
| coefficient table | OSTC4 (D3) | defect confirmed by a single change: four entries disagree with the table's formula; with tissues updated every second as in the firmware, the correction leaves 2 of 283 violations on the reference coefficients (225 of 407 on OSTC4's own constants); with 10-s tissue updates, which the firmware does not use, 2 and 2 |
| constants | all | convention: first compartment, water vapour, initial nitrogen; reported as sensitivities |
| partial recomputation | dive-deco (D1) | defect confirmed by a single change: only the leading compartment receives the sloped GF in planning mode |
| anchor | dive-deco, hwOS, Subsurface | convention: depends on logging granularity, ratchets with deeper stops, or follows the deepest ceiling |
| clock and path | hwOS | observation: the planner moves between stops without advancing time; the displayed schedule ascends at 10 m/min |
| rolled-back state | OSTC4 | observation inside the planner: the first stop is chosen from a discarded trial state and not checked on arrival |
| rounding | hwOS, Subsurface | defect confirmed by a single change: lenient conversion of the ceiling at surfacing |
| interpolation | Subsurface | convention: tolerated tissue pressure interpolated linearly; conservative, equal at both ends |
| truncation | hwOS | limit of representation: chained 99-min stop entries exhaust a plan-wide counter; the planner warns |

**Table 5.** Human trials: standardised air schedules, DCS outcomes and certified GF in the reference model (33 fsw = 1 atm).

| schedule | DCS | certified GF |
|---|---|---:|
| NEDU TR 11-06 shallow (VVal-18) | 3/192 (cases/dives) | 0.9426–0.9427 |
| NEDU TR 11-06 deep (BVM(3)) | 10/198 (cases/dives; 10 after case review; 11/198 as first reported) | 0.7621–0.7622 |
| NEDU (Andrew & Doolette 2020) VVal-79 132 fsw/20 | 0/96 (cases/dives) | 0.9956–0.9957 |
| DNC USN-Rev6 140/20 at 40 msw | 1/20 (treated/performed) | 1.0566–1.0567 |
| DNC USN-Rev6 + 3 min at 3 msw | 1/12 (treated/performed) | 0.9542–0.9543 |

