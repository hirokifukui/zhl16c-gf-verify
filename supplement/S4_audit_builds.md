# Supplementary File S4 — drivers, observation builds and comparison builds

Every planner is built from its pinned commit (S1) by `audit/run_all.sh`. A *driver* feeds the 720 grid lines to the planner's own entry point and prints one schedule per line in the format of S7. An *observation build* adds logging only; its standard output is compared byte for byte with the unmodified build (`cmp` in `run_all.sh`). A *comparison build* makes one change and nothing else (for hwOS the same conversion at its two occurrences). Comparison builds are reported as what the audit measured, not as patches proposed to the maintainers.

## dive-deco 6.1.2 (`audit/code/divedeco/`)

| build | change | purpose |
|---|---|---|
| `divedeco_driver2` | `patch_instr_getter.diff`: a read-only getter for the GF_low anchor | driver; anchor printed as field 5 |
| `divedeco_driver3` | `patch_D1_fix_plus_getter.diff`: the getter, plus the planning-mode exception in `recalculate_compartments` removed | comparison D1 |

The driver records the bottom either once or every 1 s (`dd2_single`, `dd2_1`); `dd3_*` are the same with D1.

## OSTC4 28d8ed2 (`audit/code/ostc4/`)

The harness (`harness.c`, `stub.c`, `stub_headers/`) compiles `buehlmann.c` and `decom.c` unchanged on the host, rebuilds the ascent from the stop table at 10 m/min, and, during the bottom, updates the tissues and calls the planner every 1 s (`STEP_S=1`, primary condition: the firmware updates its tissues once a second in dive mode, which uses the 1-s exposure table) or every 10 s (`STEP_S=10`, sensitivity: this brings the 10-s table into bottom uptake, which the firmware does not do), or calls the planner once at the end of the bottom (sensitivity). With the corrected table the 1-s and single-call stop tables are identical in all 720 profiles; with the original table they differ in 8 profiles and give the same violation counts. The stop tables are scored on the common reference coefficients and on OSTC4's own constants (water vapour 0.0493 bar, initial nitrogen 0.7902); the ascent the planner itself adopted is scored on its own constants. The zero-initialised global `gGF_low_depth_bar` is reset at every grid line (`RESET_CASE=1`, default); `RESET_CASE=0` reproduces the order dependence (`results/order_check.txt`).

| build | change | purpose |
|---|---|---|
| `patch_D3_decom_10s_table.diff` | the 10-s exposure tables in `decom.c` recomputed from the 1-s constants (4 of 352 coefficients changed by more than 1e-4; afterwards the largest difference is 2.97e-12, `results/d3_static_*.txt`) | comparison D3 |
| `patch_observe_adopted_path.diff` | prints the ascent the planner itself adopted | observation; 605 continuous rows |
| `patch_observe_first_stop_ceiling.diff` | prints the ceiling after the rolled-back 3 m trial ascent and on arrival at the first stop | observation; Fig. 3 |

## hwOS 794b0dc (`audit/code/hwos/`)

`make_host.py` copies `src/p2_deco.c` and changes only the bank-layout declarations that the PIC compiler needs (`host_shim.diff`), giving `p2_deco_host.c`. From the same copy it writes:

| file | change | purpose |
|---|---|---|
| `p2_deco_obs.c` | logs the planner's internal path | observation |
| `p2_deco_state.c` | logs the planner's own tissues, GF and margin on arrival at each stop (R lines) and at the end of each exposure (E lines) | observation; own state |
| `p2_deco_strict.c` | ceiling rounded up to whole metres exactly, instead of the rounding at lines 1416 and 1548 | comparison |
| `p2_deco_obs_strict.c`, `p2_deco_state_strict.c` | the two observations on the comparison build | observation |

`hw_driver.c` and `hw_driver_obs.c` print the displayed schedule and the status word masked with `DECO_WARNING_INCOMPLETE` (0x80). `to_ref.py` converts hwOS metres (0.09807 bar) to reference metres; `obs_to_ref.py` converts the internal path; `state_summary.py` summarises the own-state lines.

## Subsurface 22804ae (`audit/code/subsurface/`)

`driver.cpp` calls `plan()` headlessly on an unmodified copy of `core/` (`NOTES.md` lists the files compiled and the shims, none of which is called). `SS_OBS=1` adds the surface gradient factor of the plan's final state to standard error.

| build | change | purpose |
|---|---|---|
| `patch_compare_final_surfacing_unrounded.diff` | in `trial_ascent`, the last step compares `tolerance_limit` with the surface pressure without rounding | comparison |
| `patch_compare_initial_n2_790.diff` | initial tissue N₂ fraction 0.790 instead of 0.781 | comparison |

Without `WITH_SUBSURFACE=1`, `run_all.sh` reuses the saved Subsurface schedules in `audit/results/subsurface/` and says so in its log; with it, the three builds are rebuilt and the original is compared with the saved file.

## Outputs

`audit/results/audit_table.txt` (Table 2 of the paper) is written by `audit/code/analysis/audit_table.py`, which stops if any required series is missing. `audit/results/check_outputs.txt` lists the 55 expected outputs and their checks.
