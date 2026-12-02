# Headless Subsurface planner driver — notes

Source: Subsurface 22804ae12bb0789043c19654757fac32bee16cd0. `src/core/` is a verbatim copy of
`<subsurface clone>/core` (`diff -rq` confirms they are identical). **No Subsurface source file was modified**:
not deco.cpp, not planner.cpp, nothing else.

## Build
`./build.sh` -> `./ss_drv`. Run: `./ss_drv grid_in.txt [-v N1,N2,...] > ss_out.txt`
(`-v` writes plan entries, dc samples and Subsurface's HTML planner notes for the listed grid lines to stderr).

System packages installed with apt (headers only; nothing links against them except Qt5Core/Qt5Gui):
qtbase5-dev, libxml2-dev, libxslt1-dev, libgit2-dev. The libdivecomputer submodule was empty in the clone, so
`third_party/libdc` holds a depth-1 fetch of Subsurface/libdc at the pinned submodule commit dbf9fc7e512d (headers only).
`shim/libdivecomputer/version.h` is made from libdc's `version.h.in` (version numbers are placeholders; they don't affect planning).

## Files compiled (all from src/core, unmodified)
deco planner dive divecomputer gas gas-model event sample pref units divelist divelog equipment errorhelper
subsurface-string eventtype plannernotes trip triptable divesite taxonomy tag membuffer string-format time device
sha1 format po2 gettextfromc filterconstraint fulltext, plus `driver.cpp` and `shims.cpp`.
divelist.cpp is compiled as is, so `dive_table::init_decompression` (tissue initialisation) is the real code. With an
empty dive log it runs `clear_deco(surface)` + `tissue_tolerance_calc`. plannernotes.cpp is real; it produces the
human-readable plan used in validation.txt.

## Shims (shims.cpp)
- Abort-if-called stubs, to satisfy the linker for unrelated UI/IO code. None is called in the 720 runs (any call would abort):
  selection (`amount_selected`, `current_dive`, `select_*`, `getDiveSelection`; the real selection.cpp needs the Qt
  model notifier), `timestampToDateTime`, `dateTimeToTimestamp`, `get_short_dive_date_string`, `emit_reset_signal`,
  `parse_location`, `calculate_string_hash`, `clear_git_id`, `clear_min_datafile_version`, `save_one_dive_to_mb`.
- `get_gas_string`: copied verbatim from qthelper.cpp (qthelper.cpp itself needs QtConcurrent, network and so on).
- `get_current_date` returns "(date)" and `subsurface_canonical_version` returns "22804ae12bb0". These only affect the
  header text of the notes.
- `uiNotification` prints to stderr.

## Settings (driver.cpp `setup_prefs` and the per-dive setup)
- `prefs = default_prefs`, then: `planner_deco_mode = BUEHLMANN`, `units.length = METERS` (metric stop levels, 3 m step).
- GF: `diveplan.gflow/gfhigh` (plan() calls `set_gf` from these). Also copied into `prefs.gflow/gfhigh`.
- Ascent: `ascrate75 = ascrate50 = ascratestops = ascratelast6m = 10000/60` mm/s. Descent: `descrate = 18000/60 = 300` mm/s.
- `last_stop = false`. In Subsurface `true` means a 6 m last stop, so `false` gives a 3 m last stop.
- `safetystop = false`, `problemsolvingtime = 0`, `doo2breaks = false`, `dobailout = false`, `switch_at_req_stop = false`,
  `surface_segment = 0`, `drop_stone_mode = true`, `display_variations = false`. `min_switch_duration` is left at its
  default of 60 s; it has no effect because there are no gas switches.
- Dive: one cylinder, O2 210 permille, He 0, `OC_GAS`, no size or pressure, so gas tracking is inert. `make_planner_dc`
  (model "planned dive"). The dive and dc surface pressure and `diveplan.surface_pressure` are 1000 mbar.
  `dc.salinity = diveplan.salinity = 10194`.
- Plan: as `DivePlannerPointsModel::createTemporaryPlan()`. First the available-gas time=0 entry (air, at MOD 66 m;
  this has no effect). Then drop-stone descent `depth_mm/descrate` s to depth, entered. Then `bt*60 - descent` s at
  depth, entered. `plan(&ds, dp, &d, 0, 60 /*decotimestep, same as GUI*/, cache, is_planner=true, show_disclaimer=false, nullptr)`
  with a fresh cache.
- Output segments come from the final `dc.samples` after the last entered sample (t = bt). Consecutive samples give
  A (depth changes) or S (same depth). Collinear merging is implemented, but no merge was ever triggered. No zero-length
  segments occurred. anchor = `(ds.gf_low_pressure_this_dive - 1.000) * 10`, using the deco_state after plan() returns.

## Unavoidable deviations
1. **Salinity**: Subsurface uses an integer salinity in g/10 l, with mbar per mm = salinity·0.981/1e5. The value 0.1
   cannot be hit exactly. 10194 gives 0.10000314 bar/m; 10193 gives 0.0999933. Since `depth_to_mbar` is lrint-rounded,
   every whole-metre depth in this grid maps to exactly 0.1 bar/m in pressure.
2. **Ascent rate**: prefs are integer mm/s, so 10 m/min is stored as 166 mm/s (9.96 m/min). The planner moves
   166·2 = 332 mm per 2 s base step and clamps at each 3 m stop level. As a result each 3 m between stops takes 20 s
   (10 steps), not 18 s.
3. **Planner quirks, reproduced and not altered**. (a) The first ascent loop starts with stop level = current depth
   (bottom depths are multiples of 3 m). This adds one 2 s step with no movement, so 18 m→0 takes 122 s.
   (b) Stop ends are rounded to whole-minute **runtime** (wait_until with stepsize 60). This is why stop durations
   are not integer minutes.

## Validation
`validation.txt` shows grid lines 212 (30 m/25 min GF40/85), 457 (45/30 GF30/70) and 720 (60/60 GF100/100). For each it
gives the one-line output, the plan entries, the dc samples and Subsurface's own planner table (HTML stripped). They agree
segment by segment; the table rounds times to whole minutes. 0 plan errors in 720 runs.
Run time for all 720 dives: about 0.37 s wall.

## Observation and comparison builds
- `SS_OBS=1 ./ss_drv grid` also writes `OBS depth bt gfl gfh surface_gf` to stderr: `surface_gradient_factor()` of the
  `deco_state` that `plan()` returns, i.e. Subsurface's own tissue state on reaching the surface (its 2-s discrete
  updates). stdout is unchanged. `internal_summary.py` counts the lines whose surface GF exceeds GF_high.
- Comparison builds (not Subsurface's code; used only to show cause and effect on the fixed grid):
  `patch_compare_final_surfacing_unrounded.diff` — in `trial_ascent`, the last step to the surface compares the
  unrounded tolerated pressure with the surface pressure instead of the 1-mbar `lrint` in `deco_allowed_depth`;
  `patch_compare_initial_n2_790.diff` — `clear_deco` starts the tissues at 0.790 instead of `N2_IN_AIR` (0.781).
