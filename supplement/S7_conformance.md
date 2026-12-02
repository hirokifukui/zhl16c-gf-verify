# Supplementary File S7 — conformance test for maintainers

Directory: `audit/conformance/`. The full driver format is in `DRIVER_FORMAT.md`; a GitHub Actions example is in `ci-example.yml`.

## Use

    python3 ../code/reference/grid.py > grid_in.txt          # the 720 profiles
    ./your_driver < grid_in.txt > schedules.txt               # one line per profile, format below
    python3 conform.py schedules.txt configs/<impl>.json [--expect grid|any|KEYFILE] --jobs 4 --out result/

Each driver line is

    depth bt gfl gfh anchor_m [status] | A d0 d1 t; S d d t; ... ;

with `A` an ascent and `S` a stop, segments contiguous from the bottom depth to 0 m, depths in reference metres unless the config sets `BAR_PER_M`. A non-zero `status` is the planner's own report of an incomplete schedule (hwOS: `char_O_deco_warnings & 0x80`). A schedule line needs `anchor_m`; a failing planner prints `depth bt gfl gfh | ERR message;`.

The config (`configs/*.json`) gives the implementation's own constants: compartment 1, water vapour, inspired and initial inert fractions, surface pressure, depth conversion, and whether the anchor is read from the driver (`native`: a positive `anchor_m` is used whether or not the schedule has stops) or taken as the deepest stop (`stop`). Unknown keys and other values are rejected. Model variables in the calling environment are ignored. `--expect` names the set of profiles the file must hold, each exactly once.

## Exit status

| exit | meaning |
|---:|---|
| 0 | every expected profile is present once, readable, complete, and complies with its own GF line at every instant |
| 1 | at least one schedule certainly violates its GF line |
| 2 | not a pass for another reason: missing, duplicate or unexpected profiles, unreadable lines (including a missing `anchor_m`), `ERR`, a planner warning, an undetermined verdict, an empty file, or an invalid config or expected-set file |

Outputs: `rows.jsonl` (status of every line and every missing profile), `scores.jsonl` (verdicts), `impact.jsonl` (ceiling distance and extra stop time for each violation, as in S5), `summary.json` (extremes over complete schedules only). Each run first removes the outputs of an earlier run in the same `--out` directory.

## Self-test

`python3 selftest.py` runs inputs that must not pass, the cases that must, and checks of the summary and of reruns (`audit/results/conformance_selftest.txt`):

| input | expected exit | result |
|---|---:|---|
| empty file | 2 | ok |
| lines without separator only | 2 | ok |
| driver error only | 2 | ok |
| header without ascent | 2 | ok |
| unknown tag | 2 | ok |
| stop with different ends | 2 | ok |
| schedule not reaching the surface | 2 | ok |
| one row against the full grid | 2 | ok |
| compliant row twice | 2 | ok |
| planner warning (incomplete schedule) | 2 | ok |
| row outside the expected set | 2 | ok |
| compliant row, expected set = that row | 0 | ok |
| compliant rows, expect any | 0 | ok |
| violating row | 1 | ok |
| violating row among missing ones | 1 | ok |
| anchor_m missing | 2 | ok |
| same row with its anchor_m | 1 | ok |
| seven fields before '|' | 2 | ok |
| anchor convention misspelt in the config | 2 | ok |
| unknown config key | 2 | ok |
| expected-set file with a short line | 2 | ok |
| explicit anchor, no stop, interior violation | 1 | ok |
| parent environment sets T1/W | 0 | ok |
| model used: ZHL-16C 1b N2, W 0.0627 | — | ok |
| three rows, --jobs 1 | 1 | ok |
| three rows, --jobs 2 | 1 | ok |
| scores.jsonl identical for --jobs 1 and 2 | — | ok |
| planner warning with a broken path | 2 | ok |
| status of that line: invalid | — | ok |
| complete row plus a warning row | 2 | ok |
| complete row alone | 0 | ok |
| worst_slack ignores the warning row: 0.35942268737045413 = 0.35942268737045413 | — | ok |
| failed rerun in the same --out: exits 0, 2; files left [] | — | ok |
