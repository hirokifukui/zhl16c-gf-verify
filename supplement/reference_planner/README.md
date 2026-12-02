# Reference planner — supporting files

These files support `scripts/`: the parametric reference planner, its six reconstructions of published GF planners, the executed original programs (DecoTengu 0.14.1 and Baker's `gfdeco.f`) and the reversal analysis. They are the evidence behind S3 and S6 and behind the scorer that the audit uses; the audit of the four pinned planners is in `audit/`.

| File | Content | Written by |
|---|---|---|
| reconstruction_sources.md | sources and versions read, entry points, settings used to generate versus to score, rule-by-rule map from documented rule to reconstruction to executed output | by hand |
| reconstructions.md | reconstruction outputs, executed originals, pressure-map variants, one-factor swaps, external schedules, move-permission and pressure-conversion checks | `scripts/impl_maxgf.py`, `pressure_maps_90.py`, `native_runs.py`, `native_variants.py`, `external_schedules.py`, `attribution.py`, `extra_checks.py` (outputs collected) |
| sensitivity.txt | one-parameter sensitivity analysis of the reference planner | `scripts/sensitivity.py` |
| reversals.csv, reversals_notes.md | grid of GF_low steps that lengthen total stop time, and the reversal witness | `scripts/reversals_export.py`, `scripts/reversal_witness.py` |

The commands are in `supplement/README.md`.
