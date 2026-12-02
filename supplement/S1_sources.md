# Supplementary File S1 — sources, pinned commits and entry points

## Planners audited

| planner | repository and pinned commit | files and entry points driven | licence |
|---|---|---|---|
| dive-deco 6.1.2 | https://github.com/kg32/dive-deco, 7f70ce0feba1b907c8baa18d7f3227c5e57050fe | library planning interface; `recalculate_compartments` in `src/buhlmann/buhlmann_model.rs` (planning-mode exception `!self.is_sim()`) | MIT |
| OSTC4 | GitHub mirror https://github.com/mikeller/ostc4, 28d8ed24c01237fbcbafd3b647a626f53c868211; official repository https://code.heinrichsweikamp.com/public (`ostc4`) | `buehlmann_calc_deco` in `Discovery/Src/buehlmann.c` (first-stop decision lines 150–235); exposure tables in `Common/Src/decom.c` (10-s tables lines 194 and 206) | GPL-3.0-or-later (`decom.c` and headers); `buehlmann.c` carries no file-level notice |
| hwOS | GitHub mirror https://github.com/mikeller/hwos_code, 794b0dcdad4779a13b51d0c1d19f72e5320747e7; official repository https://code.heinrichsweikamp.com/public (`hwos_code`) | deco engine `src/p2_deco.c`: ceiling to whole metres (lines 1416, 1548), stop-table chaining counter (lines 4164, 4213–4218) | GPL-3.0-or-later |
| Subsurface | https://github.com/subsurface/subsurface, 22804ae12bb0789043c19654757fac32bee16cd0 | `plan()` and `trial_ascent` in `core/planner.cpp` (surfacing check line 551); `core/deco.cpp` (initial tissues line 522, ceiling rounding line 566, tolerated-pressure interpolation lines 262–269) | GPL-2.0-only |

The official repositories of OSTC4 and hwOS require a user name and password that the manufacturer publishes (https://hwdiving.com/hwos/). On 2026-12-01 the tip of the official OSTC4 repository held a `Common/Src/decom.c` byte-identical to the mirror commit, and the tip of the official hwOS repository a `src/p2_deco.c` that differs from the mirror commit only in two comment lines; a host build of the official file gave the same 720 schedules byte for byte (`audit/results/official_repository_check.txt`). On 2026-12-02 the Subsurface master branch was still at the pinned commit.

`audit/code/UPSTREAM_PINS.txt` holds the four pins; `audit/run_all.sh` clones each at its pinned commit.

## Own constants used for scoring

| planner | first compartment (N₂) | water vapour (bar) | initial N₂ fraction | depth conversion |
|---|---|---|---|---|
| dive-deco | 4 min, a 1.2599, b 0.5050 | 0.0627 | 0.79 | 10 m = 1 bar, surface 1000 mbar (set by the driver) |
| OSTC4 | 1b (5 min) | 0.0493 | 0.7902 | harness works in bar, surface 1.0 bar |
| hwOS | 4 min, a 1.2599, b 0.5050 | 0.0627 | 0.7902 | hwOS metre = 0.09807 bar; converted by `audit/code/hwos/to_ref.py` |
| Subsurface | 1b (5 min) | 0.0627 | 0.781 | driver sets surface 1000 mbar and salinity 10194 g/10 l (0.1 bar per metre) |

All planners breathe an inspired nitrogen fraction of 0.79 on air. The configuration files in `audit/conformance/configs/` hold the same values.

## Human trials

- D.J. Doolette, W.A. Gerth, K.A. Gault, Redistribution of decompression stop time from shallow to deep stops increases incidence of decompression sickness in air decompression dives, NEDU TR 11-06, Navy Experimental Diving Unit, July 2011: Table 1 (stops of the shallow-stop and deep-stop schedules, 170 fsw, 30 min bottom time, 174 min total stop time), planned travel rates 60/30 fsw/min, DCS 3/192 and 10/198 (11/198 as first reported).
- B.T. Andrew, D.J. Doolette, Manned validation of a US Navy Diving Manual, Revision 7, VVal-79 schedule for short bottom time, deep air decompression diving, Diving Hyperb. Med. 50 (2020) 43–48, https://doi.org/10.28920/dhm50.1.43-48: VVal-79 132 fsw/20 min with 9 min at 20 fsw, 0/96 DCS; the trial at the Swedish Armed Forces Diving and Naval Medicine Center (DNC), 40 msw/20 min with 7 min at 6 msw (20 dives) or 7 min at 6 msw and 3 min at 3 msw (12 dives), one treated case after each, 3 dives censored by oxygen breathing, 2/29 overall. DNC travel rates are not reported and are taken as 60/30 fsw/min.
- Schedules, conventions and the certified GF of each are in `audit/code/trials/trials.py` and `audit/results/trials/trials_out.txt`.

## Commercial computers (Section 4.2, S6)

- M.D.J. Sayer, E. Azzopardi, A. Sieber, Decompression management by 43 models of dive computer: single square-wave exposures to between 15 and 50 metres' depth, Diving Hyperb. Med. 44 (2014) 193–201, Table 3 (mean no-stop times), transcribed in `scripts/sayer_rescore.py`.
- Manufacturers' documents with published NDL series:
  - Shearwater Peregrine TX manual 16004-RevC: https://www.divegearexpress.com/amfile/file/download/file/228/product/9754/
  - Suunto Ocean algorithm settings: https://www.suunto.com/Support/Product-support/suunto_ocean/suunto_ocean/scuba-diving/algorithm-settings/
  - Suunto EON Core User Guide: https://ns.suunto.com/Manuals/EONCore/Userguides/Suunto_EONCore_UserGuide_EN.pdf
  - Mares Sirius manual (FW 1.01.00): https://www.agama-diving.cz/upload/n%C3%A1vody/18637-Manuale%20computer%20SIRIUS-CEC.pdf
  - Huawei: https://consumer.huawei.com/en/support/content/en-us15945733
  - TUSA IQ-1201 manual 12-5355-r01; TUSA IQ-650 manual 12-2917-r03, p. 30 (PZ+ table "taking into account a descent rate of 60 feet (18 meters) per minute"; same sea-level metric NDLs as the IQ-1201 manual)
  - TUSA IQ-1204 Japanese manual: https://tusa.net/download/support/manual/instruments/ins_iq1204_2.pdf
  - Oceanic Pro Plus 2 manual 12-2328 r05, p. 46: https://www.oceanicworldwide.com/media/wysiwyg/manuals/Europe/pro_plus_2_operating_manual_eng_-_12-2328-r05.pdf (also r07, p. 18). DSAT; metric NDLs 9–57 m; descent and ascent rates 18 m/min.

Further sources read for the reference planner and its reconstructions are in `supplement/reference_planner/reconstruction_sources.md`.
