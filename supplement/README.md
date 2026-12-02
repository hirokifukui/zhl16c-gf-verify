# Supplementary material — README

## Contents

| File | Content |
|---|---|
| S1_sources.md | planners, pinned commits, official repositories, licences, entry points, own constants; human trials; commercial-computer sources |
| S2_lean.md | Lean declarations, clean build and axiom audit |
| S3_certificates.md | certificates, scorer tests and the script behind each reference-planner result |
| S4_audit_builds.md | drivers, observation builds and comparison builds of the audit |
| S5_impact.md | definitions of extra stop time and ceiling distance; results per series |
| S6_ndl_sets.md | constant-GF sets of published NDL tables; rescored chamber no-stop times |
| S7_conformance.md | conformance test: driver format, exit status, self-test |
| figures/ | Figures S1–S4 (reference planner) and the scripts that draw them |
| reference_planner/ | reconstruction outputs, executed originals, sources, sensitivity analysis and reversal grid behind `scripts/` (see its README) |

The audit itself (S4, S5, S7 and the outputs behind Tables 1–3 and Figures 2–3 of the paper) is rebuilt by `audit/run_all.sh`; see `audit/README.md`. The paper's figures, tables and number check are rebuilt from `audit/results/` by the scripts in `paper/` (`paper/README.md`).

## Environment for `scripts/`

- Python 3.12 or 3.13, mpmath 1.4.1 (interval arithmetic); numpy and matplotlib for the figures only.
- gfortran (tested with GNU Fortran 13.3) to compile Baker's gfdeco.f unmodified with `gfortran -std=legacy`.
- DecoTengu 0.14.1 source distribution (PyPI, SHA-256 1c59b41c0f753e1d769542d2f8228907c779171f1f668dc5c4001db873ac6f0b) for the executed DecoTengu runs and the control.
- Lean 4 and mathlib at the versions pinned in `lean/lean-toolchain` and `lean/lake-manifest.json`.

## Commands

The archive root contains `audit/`, `scripts/`, `paper/`, `figures/`, `lean/`, `lean_logs/` and `supplement/`. Run the block below from the archive root; it changes into `scripts/`, where the scripts read and write their intermediate files. `DT` is the unpacked DecoTengu 0.14.1 directory; `GFDECO_F` is `$DT/doc/gfdeco.f` (Fortran source); `./gfdeco` is the executable compiled from it. Scripts that print their results are redirected to the committed output files.

```sh
cd scripts
python3 test_maxgf.py > test_maxgf_out.txt              # 59 tests, all pass
python3 certify_linear_gf_counterexample.py            # S3 item 1
python3 slow_region.py; python3 slow_curvature.py      # S3 item 2, Figure S1b
python3 rate_tables.py > rate_tables_out.txt            # S3 item 3
python3 impl_maxgf.py; python3 pressure_maps_90.py > pressure_maps_90_out.md   # reference_planner/reconstructions.md
gfortran -std=legacy -o gfdeco "$GFDECO_F"
PYTHONPATH="$DT" python3 native_runs.py "$DT" ./gfdeco # reference_planner/reconstructions.md
PYTHONPATH="$DT" python3 native_variants.py "$GFDECO_F" native_variants_out   # reference_planner/reconstructions.md
PYTHONPATH="$DT" python3 extra_checks.py                 # reference_planner/reconstructions.md
python3 ndl_intervals.py                               # S6
python3 sayer_rescore.py; python3 sayer_rescore.py --instant   # S6, per model
python3 sayer_summary.py                               # S6
PYTHONPATH="$DT" python3 known_gf_control.py           # S6 control
python3 sayer_rate_ranges.py                           # S6, continuous rate ranges
python3 sayer_depth_range.py                           # S6, target depth ±0.1 m (about 2 min)
python3 uemis_depth_witness.py                         # S6, UEMIS SDA witness
PYTHONPATH="$DT" python3 departure_check.py            # S3 item 14
python3 log_sampling.py                                # S3 item 13, Figure S2
python3 make_tables.py                                 # computed cells of the S6 tables
python3 sensitivity.py > sensitivity_out.txt            # reference_planner/sensitivity.txt
python3 reversal_witness.py > reversal_witness_out.txt; python3 reversals_export.py ../supplement/reference_planner/reversals.csv
python3 external_schedules.py; python3 attribution.py  # reference_planner/reconstructions.md
PYTHONPATH="$DT" python3 fig_data.py                   # writes fig_data.json
cd ../supplement/figures
python3 make_figs.py ../../scripts/fig_data.json .     # Figures S1, S3, S4
python3 make_figS2.py ../../scripts/log_sampling.json . # Figure S2
cd ../../lean
run_logs=$(mktemp -d)
lake exe cache get                                     # Mathlib build files for the pinned revision
lake build > "$run_logs/build.log" 2>&1                # builds the Deco library
lake env lean Audit.lean > "$run_logs/audit.log" 2>&1  # axiom audit (separate step)
cd ../scripts
python3 make_s2.py ../lean "$run_logs/build.log" "$run_logs/audit.log" "$run_logs/S2_lean.md"   # S2 from this build; exits 1 unless the build completed and all 110 declarations use only the three standard axioms
# python3 make_s2.py ../lean ../lean_logs/clean_build.log ../lean_logs/clean_audit.log ../supplement/S2_lean.md   # S2 as archived, from the author's logs
```

| Result | Script (in `scripts/` unless stated) | Output |
|---|---|---|
| Scorer tests | test_maxgf.py | test_maxgf_out.txt |
| Counterexample, Figure S1, rate threshold | certify_linear_gf_counterexample.py, slow_region.py, slow_curvature.py, rate_tables.py | S3 |
| Reconstructions, executed originals, move-permission and pressure checks | impl_maxgf.py, pressure_maps_90.py, native_runs.py, native_variants.py, extra_checks.py | reference_planner/reconstructions.md |
| NDL sets, chamber data, control | ndl_intervals.py, sayer_rescore.py, sayer_summary.py, sayer_rate_ranges.py, sayer_depth_range.py, uemis_depth_witness.py, known_gf_control.py, make_tables.py | S6, Figure S3 |
| Moves decided at departure | departure_check.py; `lean/Deco/Departure.lean` | S3 item 14, S2 |
| Sampled log, initial state | log_sampling.py | S3 item 13, Figure S2 |
| Reversals | reversal_witness.py, reversals_export.py | reference_planner/reversals.csv |
| External schedules, one-factor swaps | external_schedules.py, attribution.py | reference_planner/reconstructions.md |
| Lean build and audit | `lean/`: lake build; lake env lean Audit.lean; make_s2.py | S2, `lean_logs/` |

`scripts/maxgf.py` (certified scorer) and `scripts/exactgf.py` (exact rational helpers) are imported by the scripts above; `scripts/engine.py` and `scripts/impls.py` are the parametric planner and its six reconstructions.
