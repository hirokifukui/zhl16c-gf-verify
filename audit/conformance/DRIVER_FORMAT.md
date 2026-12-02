# Driver format and how to test an implementation

## 1. Grid
`python3 ../code/reference/grid.py > grid_in.txt` writes 720 lines `depth_m bottom_min gf_low gf_high descent_m_per_min`:
air, depths 18–60 m in 3 m steps, bottom times 10–60 min (from leaving the surface to leaving the bottom),
GF 30/70, 40/85, 50/80, 20/85, 35/75, 100/100, descent 18 m/min.

## 2. What the driver must print
For each grid line, run the planner (surface 1.0 bar unless the config says otherwise, ascent 10 m/min,
last stop 3 m, no gas switches, no safety stop) and print one line:

    depth bt gfl gfh anchor_m [status] | A d0 d1 t; S d d t; ... ;

- The first four fields repeat the grid line. `anchor_m` (required) is the depth (m) the implementation uses as the
  GF_low anchor for this plan (0 or negative if none). With `anchor: native` a positive `anchor_m` is used whether or
  not the schedule has stops; otherwise the deepest stop is the anchor, and a schedule without stops is scored with
  GF_high throughout. A line with fewer than 5 or more than 6 fields before `|` is invalid.
- `status` (optional, hexadecimal) is the planner's own completion word: absent or 0 = complete schedule. Any other
  value means the planner reported that the schedule is incomplete (for hwOS: `char_O_deco_warnings & 0x80`, the
  stop-table chaining limit). Such a line, if otherwise valid, is reported as `warning` and never counts as a pass.
- After `|`, the segments after the bottom, in order: `A d0 d1 t` = ascent from d0 to d1 m in t minutes
  (d1 <= d0), `S d d t` = stop at d m for t minutes (both depths equal). The first segment starts at the bottom
  depth, each segment starts where the previous one ended, and the last ends at 0. No other tags are allowed.
- If the planner fails, print `depth bt gfl gfh | ERR message;` (anchor_m may be omitted). It is reported as
  `driver_error`.
- Print the schedule the diver is shown and would follow. If the implementation's own planner uses a
  different internal clock, a second file with that path can be tested the same way.
- Depths must be in reference metres (pressure = surface + 0.1 bar per metre) unless `BAR_PER_M` is set in the config.

The descent and bottom are rebuilt from the first two fields (descent 18 m/min).

## 3. Config
`configs/*.json` give the model constants of each audited implementation: `T1` (compartment 1 as
`half,a,b` when it differs from ZH-L16C 1b), `W` (water vapour, bar), `FINSP` and `FINIT` (inert fraction
breathed and in the initial surface equilibrium), `SURF`, `BAR_PER_M`, and `anchor` (`native` = use
`anchor_m`; `stop` = use the deepest stop). Only the config sets these: the same names in the calling environment
are ignored. A config may also set `expect` (see below). Unknown keys, an `anchor` other than `native` or `stop`, and
non-numeric constants are rejected (exit 2).

## 4. Run
    python3 conform.py schedules.txt configs/<impl>.json [--expect grid|any|KEYFILE] --jobs 4 --out result/

`--expect` is the set of profiles the file must contain, each exactly once: `grid` (default, the 720 lines of
`grid.py`), a file whose lines start with `depth bt gfl gfh` (for example a subset such as the 605 OSTC4 rows, or a
single profile; every non-empty line must start with such a key), or `any` (whatever the file holds, at least one
line).

Every line is checked in this format first; valid complete schedules are then checked against their own GF line at
every instant (interval arithmetic; the endpoint check is sufficient under the ascent-rate condition, and an
interior check is run where it fails).

| exit | meaning |
|---:|---|
| 0 | every expected profile is present once, readable, complete, and complies |
| 1 | at least one schedule certainly violates its GF line |
| 2 | not a pass for another reason: missing, duplicate or unexpected profiles, unreadable lines, `ERR`, a planner warning, an undetermined verdict, an empty file, or an invalid config or expected-set file |

`rows.jsonl` gives the status of every input line and every missing profile. `impact.jsonl` gives, for each
violation, the ceiling distance at the evidence point (the least-slack piece end, or the certified interior point;
with GF frozen there and with GF following the GF line) and the extra stop time found by the greedy repair, counted
only when the repaired plan passes the final compliance check. `summary.json` takes its extremes and violation depths
from complete schedules only. Every run first removes the outputs of an earlier run in the same `--out` directory.
`selftest.py` runs the inputs that must not pass (empty file, `ERR` only, a header without ascent, unknown tags, a stop
that changes depth, a schedule that ends below the surface, one row against the full grid, duplicates, a planner
warning, an unexpected row, a missing `anchor_m`, too many header fields, a misspelt or unknown config key, a short
line in the expected-set file, a warning line with a broken path), a no-stop schedule with an explicit anchor that
violates only inside a segment, and checks that the summary ignores warning lines, that a failed rerun leaves no
earlier outputs, and that the result does not depend on `--jobs` or on the calling environment.

## 5. CI
See `ci-example.yml` for a GitHub Actions job that builds the driver, runs the grid and fails unless the exit status is 0.
