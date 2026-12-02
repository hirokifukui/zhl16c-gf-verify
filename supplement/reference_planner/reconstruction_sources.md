# Reference planner — sources, versions and reconstruction map

## Device documents (S6)
- Shearwater Peregrine TX manual 16004-RevC: https://www.divegearexpress.com/amfile/file/download/file/228/product/9754/
- Suunto Ocean algorithm settings: https://www.suunto.com/Support/Product-support/suunto_ocean/suunto_ocean/scuba-diving/algorithm-settings/
- Suunto EON Core User Guide: https://ns.suunto.com/Manuals/EONCore/Userguides/Suunto_EONCore_UserGuide_EN.pdf
- Mares Sirius manual (FW 1.01.00): https://www.agama-diving.cz/upload/n%C3%A1vody/18637-Manuale%20computer%20SIRIUS-CEC.pdf
- Huawei: https://consumer.huawei.com/en/support/content/en-us15945733
- TUSA IQ-1201 manual 12-5355-r01; TUSA IQ-650 manual 12-2917-r03, p. 30 (PZ+ table "taking into account a descent rate of 60 feet (18 meters) per minute"; same sea-level metric NDLs as the IQ-1201 manual)
- TUSA IQ-1204 Japanese manual: https://tusa.net/download/support/manual/instruments/ins_iq1204_2.pdf
- Oceanic Pro Plus 2 manual 12-2328 r05, p. 46: https://www.oceanicworldwide.com/media/wysiwyg/manuals/Europe/pro_plus_2_operating_manual_eng_-_12-2328-r05.pdf (also r07, p. 18). DSAT; metric NDLs 9–57 m; descent and ascent rates 18 m/min.

## Open-source implementations
- Subsurface: https://github.com/subsurface/subsurface/blob/master/core/deco.cpp , core/planner.cpp
- OSTC4 (mirror): https://github.com/mikeller/ostc4/blob/master/Discovery/Src/buehlmann.c , Common/Src/decom.c
- hwOS (mirror): https://github.com/mikeller/hwos_code/blob/master/src/p2_deco.c
- DecoTengu 0.14.1 (gfdeco.f distributed with it): https://pypi.org/project/decotengu/
- dive-deco: https://github.com/KG32/dive-deco/blob/main/src/buhlmann/buhlmann_model.rs

## Versions read
- Subsurface: commit 67d978f87b954a52e4709483013b8c76edd62345 (HEAD on 2026-11-25); core/planner.cpp, core/deco.cpp.
- OSTC4 mirror: commit a895af24f59a529af45d970597e2fa57d85c6432; Discovery/Src/buehlmann.c, Common/Src/decom.c.
- hwOS mirror: commit 794b0dcdad4779a13b51d0c1d19f72e5320747e7; src/p2_deco.c.
- dive-deco: commit 7f70ce0feba1b907c8baa18d7f3227c5e57050fe; src/buhlmann/buhlmann_model.rs. NDL-rule example from the README of crate version 6.1.2.
- DecoTengu 0.14.1: sdist decotengu-0.14.1.tar.gz, SHA-256 1c59b41c0f753e1d769542d2f8228907c779171f1f668dc5c4001db873ac6f0b (gfdeco.f distributed with it). Usage example: https://wrobell.dcmod.org/decotengu/usage.html (ZH-L16B-GF 30/85, 35 m/40 min: 18/1, 15/1, 12/4, 9/6, 6/10, 3/22 = 44 min; ZH-L16C-GF: 52 min, 18 m 1 min first, 3 m 26 min last).
- The six implementations were reconstructed in one parametric planner (scripts/engine.py, impls.py). Two originals were also executed (scripts/native_runs.py): DecoTengu 0.14.1 through its public API, and doc/gfdeco.f (SHA-256 5387bef0845efb1c204b4455f104ac351be0536bc09a2ed3a6781fb6babd3c73) compiled unmodified with gfortran 13 (-std=legacy).
- Salm, A. (SubMarineConsulting) & Rozenblat, M. (TAU), TR 2026_04, "Comparison of one Gradient Factor setting in three dive computers", 06/2026 (ResearchGate 405495870). Slide 7 ("Synopsis: stop times for 42 m / 27 min @ air, GF High = GF Low = 0.8"), runs 6–8: iX3M 2 (RATIO iX3M 2 Deep, firmware 5.2.9.2) ascent rate 10.5 m/min, stops 12/3, 9/6, 6/8, 3/19, TTS 40 min; Perdix (Shearwater Perdix AI, firmware 102/BT13) 14 m/min, 12/1, 9/5, 6/10, 3/24, TTS 43 min; G2 TEK (Scubapro/Uwatec G2 TEK, SW 1.0) 7 m/min, 12/2, 9/9, 6/16, 3/26, TTS 59 min. Settings (slide 4): fresh water, air 21/79, ZH-L16C "where possible", planner of each computer. The source reports stop tables, ascent rates and TTS only; the GF values in the paper are this study's rescoring of paths replayed at constant mean rates (with displayed depths read at 10 m = 1 bar, and as a variant at fresh-water 0.0980665 bar/m).

## Entry points read

| Implementation | Files and functions |
|---|---|
| Baker gfdeco.f | doc/gfdeco.f of the DecoTengu 0.14.1 sdist: main program (anchor and GF slope, lines 440–473), PROJECTED_ASCENT (1233–1275), stop loop (1348–1406), DATA AN2/BN2 (2067–2076); output header "Model: ZH-L16B/GF" (618) |
| Subsurface | core/deco.cpp (tissue tolerance and GF interpolation, lines 238–269, 559–603; gf_low_position_min = 1.0 bar, lines 49, 58, 529), core/planner.cpp |
| OSTC4 | Discovery/Src/buehlmann.c, Common/Src/decom.c |
| hwOS | src/p2_deco.c |
| DecoTengu | decotengu/model.py (ZH_L16C_GF: N₂ compartment 1 half-time 4.0 min, a = 1.2599, b = 0.5050), decotengu/engine.py (Engine.calculate) |
| dive-deco | src/buhlmann/buhlmann_model.rs |

## Settings used to generate schedules versus settings used to score them

Every schedule is scored in one reference model (ZHL-16C 1b, N₂ 0.79, vapour 0.0627 bar, surface 1.0 bar, 10 m = 1 bar, surface equilibrium). The generators use their own settings: in the parametric planner (scripts/engine.py) surface pressure 1.01325 bar, initial N₂ fraction 0.7902 (as in DecoTengu), and per implementation the coefficient table, vapour pressure and depth conversion in `scripts/impls.py`; DecoTengu 0.14.1 and gfdeco.f use their own internal values (gfdeco.f: 10 msw surface, N₂ 0.79, ZH-L16B a-values). The sensitivity analysis (`sensitivity.txt`) keeps the earlier generator protocol (surface 1.01325 bar) because it compares settings within one generator. Verdicts under other scoring pressure maps (surface 1.01325 bar and/or 0.09985 bar·m⁻¹) are reported in `reconstructions.md`.

## Rule-by-rule map: documented rule → parametric reconstruction → executed output

"Reproduced" means the planner implements the documented rule; "simplified" names the difference. Executed outputs exist only for DecoTengu and gfdeco.f.

| Implementation | Documented rule | Reconstruction (engine.py / impls.py) | Status | Executed |
|---|---|---|---|---|
| Baker gfdeco.f | ZH-L16B a-values | C-1b a-values (row named "Baker-type (C-1b)") | changed on purpose | yes: all 15 stop lists differ; at 40/85, 9.8–59.6 min; also run with only the a-values set to C-1b (`reconstructions.md`) |
| | anchor: GF_low ceiling rounded with ANINT(c/step + 0.5), then deepened by PROJECTED_ASCENT | ANINT rounding at start of ascent; no projected-ascent step | simplified | anchor equal in 15/15 plans |
| | stop ends at the next whole-minute run time; leave when the ceiling computed from the tissue state after waiting (at departure) is at or above the next stop at the next stop's GF; PROJECTED_ASCENT is used only for the first stop | fixed 1-min stop increments from the current time; move checked at the destination, with the next stop's GF and travel included | simplified (departure rule as sensitivity, `reconstructions.md`) | |
| | vapour 0.567 msw; initial N₂ 0.79 | 0.0567 bar; initial N₂ 0.7902 | reproduced / differs | |
| Subsurface | anchor: running maximum of the GF_low ceiling, initialised at surface + 1 bar | max(GF_low ceiling at start of ascent, 1 bar / 0.101043 bar·m⁻¹) | reproduced (ceiling falls during the ascent) | no |
| | GF linear in pressure between anchor and surface | linear in depth (same at constant bar per metre) | reproduced | |
| | ceiling simulated in 2-s steps | exact continuous linear-GF check | simplified | |
| OSTC4 | deepest rounded first stop, frozen within 1.5 m of the stop | GF_low ceiling rounded up to the 3 m grid at start of ascent | simplified | no |
| | 10-s stop resolution; GF of the next stop | 1/6-min stops; destination GF | reproduced | |
| hwOS | deepest stop so far (monotone) | GF_low ceiling rounded up at start of ascent | simplified | no |
| | ceiling checked every 1 m | exact continuous linear-GF check | simplified | |
| | compartment 1 = 4.0 min; 0.09807 bar·m⁻¹ | C-1; 0.09807 | reproduced | |
| DecoTengu | ZH_L16C_GF compartment 1 = 4.0 min | C-1 | reproduced | yes: all 12 square-profile stop lists differ (official 1–4 min longer) |
| | first stop fixed as anchor; GF interpolated by stop number | first stop as anchor; GF linear in depth (same on a 3 m grid) | reproduced | official anchor differs in 3 of 12 |
| | first-stop search and stop timing (decotengu engine); `_can_ascend` compares the ceiling from the current tissue state (at departure) with the destination pressure | grid search with destination GF; move checked at the destination | simplified (departure rule as sensitivity: 4 of 12 stop lists then coincide, `reconstructions.md`) | |
| dive-deco | anchor: unrounded GF_low ceiling at the moment a stop is first required, fixed for the dive | unrounded GF_low ceiling at start of ascent | simplified | no |
| | GF at the current depth | GF at the start of each move | simplified | |
| | 0.1-min stop resolution | 0.1 min | reproduced | |


## Further sources

| Source | Used for |
|---|---|
| Sayer MDJ, Azzopardi E, Sieber A, Diving Hyperb Med 2014;44(4):193–201, Table 3 | mean no-stop dive durations of 43 models at 15–50 msw (chamber, simultaneous compression, default settings, seawater mode; computers immersed in fresh water) |
| Suunto D9 user's guide (Suunto Oy 11/2005, Table 9.1; current English edition, Table 10.1; https://ns.suunto.com/Manuals/D9/Userguides/Suunto_D9_userguide_EN.pdf) and Cobra2 user's guide (Table 9.1; https://ns.suunto.com/Manuals/Cobra2/Userguides/Cobra2_users_guide_EN.pdf) | Suunto RGBM NDLs, P0/A0, 9–45 m |
| Suunto EON Core user guide 4.0, Logbook (https://www.suunto.com/en-us/Support/Product-support/suunto_eon_core/suunto_eon_core/features/logbook/) | fixed 10-s log samples (S3 item 13) |
| Aqua Lung i300C owner's manual, Doc. 12-7874 | Pelagic Z+ NDL table (identical sea-level values to the TUSA manuals) |
| Suunto Zoop Novo user guide, section 5.2.2 | manufacturer statement of design conformity with EN 13319 |
| Ordinance on Safety and Health of Work under High Pressure, Articles 18 and 27 | for diving work, Article 18(1)(i) applies with "0.08 MPa" read as "10 m": ascent at most 10 m/min; Article 18(1)(ii): stops so that no half-time compartment exceeds its permitted partial pressure |
| MHLW Notification No. 457 (2014), Article 3 and Appended Table | legal basis of the Japanese occupational requirement; initial N₂ partial pressure 74.5207 kPa for the first exposure; residual loading when work resumes within 14 h of the last decompression; Pa = 100 kPa |
| MHLW Kihatsu 0109 No. 2 (2015) | Pa = 94.33 kPa preferred in actual calculations (100 kPa minus water-vapour pressure); dive computers acceptable if computed decompression stop times satisfy the legal provisions |
| Directive (EU) 2024/2853, Articles 2, 4, 9 and 10 (Article 2(1) as corrected, OJ L 2026/90364) | applies to products placed on the market or put into service after 8 December 2026; software as product; court-ordered disclosure subject to necessity, proportionality and confidentiality; rebuttable presumption of defectiveness on non-disclosure |
| CMAS Technical Committee, Ref. 25-022/CMAS/TC (12 August 2025) | EN 13319 and CE marking do not cover decompression software; same-model computers can differ; calculation choices should be documented |
| DecoTengu 0.14.1, decotengu/engine.py, `Engine._ndl_ascent` | no-stop check: ascent to the surface with GF_high, ceiling checked on arrival (S6) |
