# Audit of four open-source decompression planners

Each planner is cloned at a pinned commit (`code/UPSTREAM_PINS.txt`), built on a host computer and run on the same grid: air, depths 18–60 m in 3 m steps, bottom times 10–60 min, GF 30/70, 40/85, 50/80, 20/85, 35/75 and 100/100 (720 profiles; `code/reference/grid.py`). Every schedule is scored in the reference model with interval arithmetic (`code/reference/score2.py`, using `maxgf.py`); every scored row records the model condition, the anchor and the condition label it was scored under.

| planner | pinned commit | how it is run | licence of the upstream code |
|---|---|---|---|
| dive-deco 6.1.2 | `kg32/dive-deco` 7f70ce0 | Rust driver against the library (`code/divedeco/`) | MIT |
| OSTC4 | `mikeller/ostc4` 28d8ed2 (mirror of the official Mercurial repository) | C harness around `buehlmann.c` and `decom.c` (`code/ostc4/`) | GPL-3.0-or-later |
| hwOS | `mikeller/hwos_code` 794b0dc (mirror of the official Mercurial repository) | `src/p2_deco.c` compiled for the host, driven as in dive mode (`code/hwos/`) | GPL-3.0-or-later |
| Subsurface | `subsurface/subsurface` 22804ae | the unmodified `core/` planner `plan()` with stubs for UI and I/O (`code/subsurface/`) | GPL-2.0-only |

The official repositories of OSTC4 and hwOS are at https://code.heinrichsweikamp.com/public (user and password published at https://hwdiving.com/hwos/). On 2026-12-01 their tips held the same `Common/Src/decom.c` (byte-identical) and the same `src/p2_deco.c` code (two comment lines differ; the host build gives the same 720 schedules); see `results/official_repository_check.txt`.

## Run

    bash run_all.sh /absolute/path/to/workdir       # JOBS=N sets the scoring parallelism

About 70 minutes on two cores. `WITH_SUBSURFACE=1` rebuilds Subsurface (three builds: original, final surfacing without the 1-mbar rounding, initial N₂ 0.790); otherwise the saved Subsurface schedules and observation logs in `results/subsurface/` are reused, and `run_all.log` says which was done. The script stops on the first failure: a changed bundled output where one must be unchanged, a failed background job, a missing or incomplete output (`check_outputs.txt`), or a failed conformance self-test. Finally it copies the outputs into `workdir/results/` in the layout of `results/` and writes `assemble_results.txt`, which states for every committed file whether the rebuilt one is identical (the log differs by machine paths; `official_repository_check.txt` is a separate record, not produced by the script).

## What it produces (committed copies in `results/`)

| file | content |
|---|---|
| `audit_table.txt` | scored violations per planner, path and model condition, with denominators; and the planner's own internal state (hwOS tissues and GF at every plan event, Subsurface `plan()` state at the surface, OSTC4 first-stop ceilings) |
| `impact_summary.txt`, `impact/` | for each violation: the evidence point, ceiling distances (GF frozen there; GF following the GF line; largest over the piece ends and the evidence point) and the extra stop time found by a greedy repair that passes the final compliance check |
| `order_check.txt` | outputs under a fixed permutation of the grid (independent profiles must not depend on order) |
| `ostc_first_stop_ceiling.txt` | OSTC4: ceiling after the rolled-back 3 m trial ascent and on arrival at the adopted first stop |
| `hw_state*.txt`, `ss_internal*.txt` | summaries of the hwOS and Subsurface observation logs |
| `aggregate.txt`, `d2.txt`, `d3_static_*.txt`, `firststop_dd2_1.txt`, `replay_summary.txt`, `ostc_probe.txt` | dive-deco anchor and GF analyses, the OSTC4 coefficient-table check and the reconstruction of the path the OSTC4 planner adopted |
| `trials/` | certified GF of the published man-trial schedules (`code/trials/`) |
| `check_outputs.txt`, `conformance_selftest.txt` | the end-of-run checks |
| `divedeco/`, `ostc4/`, `hwos/`, `subsurface/` | driver outputs and per-row scores |

## Observation and comparison builds

Observation builds add logging only. For OSTC4 and hwOS, `run_all.sh` checks that their schedules are byte-identical to the unobserved ones; with `WITH_SUBSURFACE=1` it checks the observed Subsurface schedules against the saved ones. Comparison builds change one thing to show cause and effect on the fixed grid; they are not proposed fixes.

| planner | observation | comparison |
|---|---|---|
| dive-deco | getter for the GF anchor (`patch_instr_getter.diff`) | D1: gradient GF applied to every compartment (`patch_D1_fix_plus_getter.diff`) |
| OSTC4 | adopted ascent (`patch_observe_adopted_path.diff`), first-stop ceilings (`patch_observe_first_stop_ceiling.diff`) | D3: four entries of the 10-s exposure tables (N₂ and He, compartments 5 and 14) set to the values of the tables' formula (`patch_D3_decom_10s_table.diff`) |
| hwOS | plan events and margins of the planner's own tissues (`make_host.py` → `p2_deco_obs.c`, `p2_deco_state.c`) | exact round-up of the ceiling in the two whole-metre conversions (`p2_deco_strict.c` and its observed variants) |
| Subsurface | `SS_OBS=1`: surface GF of the state `plan()` returns | `patch_compare_final_surfacing_unrounded.diff`, `patch_compare_initial_n2_790.diff` |

The OSTC4 harness restores the zero-initialised global `gGF_low_depth_bar` at the start of every profile, so each profile is an independent dive (`RESET_CASE=0` keeps the order-dependent behaviour; `order_check.txt` records both).

## Conformance test for any planner

`conformance/conform.py SCHEDULES CONFIG.json [--expect grid|any|KEYFILE]` checks a planner's schedules against its own GF line. The driver format, configuration and exit status (0 pass, 1 certain violation, 2 not a pass for another reason) are in `conformance/DRIVER_FORMAT.md`; `conformance/configs/` holds the four audited planners' constants; `conformance/selftest.py` lists the inputs that must not pass; `conformance/ci-example.yml` is a CI job.

## Scope

Results are for the pinned commits run on a host computer. They make no claim about released firmware builds, devices or graphical programs.
