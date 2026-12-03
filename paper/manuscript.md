# Do dive planners keep their own gradient factors? An audit of four open-source decompression codes with Lean-proved endpoint theorems

Hiroki Fukui^1,2^

^1^ Research Institute of Criminal Psychiatry / Sex Offender Medical Center, Tokyo, Japan  
^2^ Department of Neuropsychiatry, Kyoto University, Kyoto, Japan

**Corresponding author:** Hiroki Fukui, fukui@somec.org (ORCID 0009-0008-7122-522X)

## Highlights
- Four open-source dive planners were scored against their own gradient-factor lines.
- Endpoint theorems proved in Lean let interval checks certify whole ascents.
- All four planners left their own GF line; the largest gaps ran from 4 mm to 2.3 m.
- One code change each removed the violations of dive-deco and Subsurface.
- A Navy deep-stop schedule had a lower certified GF but more DCS.

---

## Abstract

**Background and Objective:** Planners implementing the Bühlmann ZHL-16C model with gradient factors (GF) are rarely tested against their own settings, and no standard says how. We asked whether open-source planners keep their configured GF line and, where not, which code is responsible.

**Methods:** We proved in Lean 4 when endpoint ceiling checks certify a whole constant-rate ascent, and built an interval-arithmetic scorer on these theorems. Four planners (dive-deco, OSTC4, hwOS, Subsurface), built at pinned commits, each planned 720 air profiles (18–60 m, 10–60 min, six GF pairs); the schedule shown to the diver was scored against the planner's own GF line and constants. Observation builds logged internal state; comparison builds made one change each. Violations were sized as extra stop time and ceiling distance; certified GF was compared with decompression sickness (DCS) in published US and Swedish naval trials.

**Results:** dive-deco violated 372 of 720 schedules (required GF up to 0.101 above the line; schedules up to 2.30 m shallower than the ceiling); recomputing all compartments removed every violation. Subsurface violated 64 at surfacing through a 1-mbar rounding, removed by an unrounded final check. hwOS's own state left its line in 178 of 719 plans and none after an exact ceiling round-up; its displayed schedules violated in 90, then 57. In OSTC4, four 10-s exposure-table entries are mistyped; with tissues updated every second as in the firmware, 283 of 720 schedules violated on reference coefficients and 2 after correcting them; on OSTC4's own constants 407 and 225 did on the rebuilt stop tables, but only 15 of 605 along the ascent the corrected planner adopted. Extending existing stops repaired most violating schedules (median 5–103 s per planner); 62 dive-deco schedules violated before or at their first stop. In a US Navy trial pair with equal stop time, the deep-stop schedule had the lower certified GF (the least constant GF it complies with; 0.762 against 0.943) and more DCS (10/198 against 3/192).

**Conclusions:** The largest violation of each planner ranged from 4 mm to 2.30 m. A single code change removed those of dive-deco and Subsurface, all but two of OSTC4's on reference coefficients, and those in hwOS's own state. A certified GF measures compliance with a model, not DCS risk.

**Keywords:** decompression; dive computers; gradient factors; Bühlmann; software audit; formal verification; interval arithmetic; conformance testing

---

## 1. Introduction

Most recreational and technical divers delegate decompression to a dive computer or a planning program. Their safety record rests mainly on operational experience rather than validation against human outcomes [1, 2]. The European standard for depth gauges, EN 13319, excludes decompression information from its scope [3], and we know of no standard that specifies the decompression calculation. Comparative studies have found total decompression times for the same profile varying by up to a factor of two between computers, as summarised by Fraedrich [4].

Many products state that they implement the Bühlmann ZHL-16C model [5, 6] with Baker's gradient factors [7]: a pair (GF_low, GF_high) defines a line from GF_low at an anchor depth to GF_high at the surface, and the diver may not rise above the ceiling that this line allows. The family name leaves open the coefficient table, the water-vapour pressure, the initial tissue state, how the anchor is set, where the GF is evaluated, and how the ceiling is checked between stops. A user who sets 30/70 has no way to know whether the schedule shown keeps 30/70 under the program's own choices.

**Prior work.** Fraedrich [4] compared four commercial algorithms with US Navy human trials. Sayer et al. [8] compressed 43 computer models to five simulated depths and found their no-stop times more conservative than standard tables shallower than 30 msw and less conservative deeper. Cialoni et al. [9] computed the maximum GF reached in recorded dives; De Ridder et al. [10] found that lower GF settings give deeper first stops and more supersaturation of slower compartments, so that more conservative settings are not necessarily safer. Bajaj et al. [11] verified a diving controller, and Marsh [12] analyses decompression schedules geometrically. We found no study that runs real decompression code against its own configured GF line with certified verdicts and traces each failure to a line of code.

This paper asks that question for four open-source planners. Each is built at a pinned commit, with only the host adaptations and read-only accessors documented in S4, run on a fixed grid of profiles, and scored against its own GF line and constants with a scorer whose decisive steps are proved in Lean. Where a schedule fails, we observe the planner's internal state and make one change to test the cause. We contribute:

1. **A certified scorer.** Endpoint theorems that say when checks at the ends of constant-rate segments certify the whole ascent, a scorer built on them, and a conformance test any planner can run.
2. **An audit with causes.** Violations in all four planners; in dive-deco and Subsurface a single code change removed them, in hwOS it removed them from the planner's own state, in OSTC4 correcting a table defect removed all but two on reference coefficients, and a first-stop mechanism was observed inside the planner.
3. **Size and meaning.** The extra stop time and ceiling distance each violation implies, and a human-trial pair in which the schedule with the lower certified GF had more DCS, consistent with compliance with a model not measuring DCS risk.

---

## 2. Methods

### 2.1. Model and reference protocol

For compartment *i* with half-time τᵢ, tissue inert-gas pressure *P* follows dP/dt = kᵢ(π − P), kᵢ = ln 2/τᵢ, where π is the inspired inert-gas pressure; for a constant-rate change of ambient pressure the solution is the Schreiner equation [13]. With Bühlmann coefficients *a*, *b* and c = 1/b − 1, the **required GF** of a compartment at ambient pressure *A* is ρ = (P − A)/(a + cA). A schedule complies at gradient factor *g* if ρ ≤ g for every compartment at every instant; for a pair (L, H) with anchor depth d_a, g = (1 − u)L + uH with u = 0 at and below the anchor (and during descent and bottom time) and u rising linearly in depth to 1 at the surface; the GF is evaluated at the current depth. This continuous line, reconstructed from each planner's settings and the anchor it reports, is what we call the planner's own GF line; where no positive anchor is reported, the deepest stop is used, and with no stop the line is GF_high throughout. dive-deco evaluates its GF at the current depth, truncated to a whole percent; OSTC4, in its stop loop, at the depth of the next stop; hwOS at the current depth in whole metres (Table 1). For hwOS and Subsurface the verdicts are also checked against the planner's own internal state, and for OSTC4 against the ascent it adopted (Sections 3.3–3.5).

**Reference protocol.** ZHL-16C nitrogen coefficients with compartment 1b (5 min) [5, 6], inert fraction 0.79, water-vapour pressure 0.0627 bar, surface pressure 1.0 bar, 10 m = 1 bar, tissues at surface equilibrium before the dive. The audit scores each planner against its own constants where they differ (Section 2.3), and every scored row records the condition used.

### 2.2. Endpoint theorems and the certified scorer

We proved in Lean 4 [14] with Mathlib [15] (110 audited declarations in 16 files, using only the standard axioms propext, Classical.choice and Quot.sound) when compliance at the two ends of a constant-rate ascent on a fixed gas implies compliance throughout.

- **Fixed GF.** The ceiling excess of each compartment, tolerated ambient pressure minus ambient pressure, has the form α + βt + γe^−kt^ with β ≥ 0; if it is non-positive at both ends of a segment it is non-positive throughout, for any initial tissue state (`physical_segment_safe`). The **certified GF** of a schedule, the least constant GF it complies with, is therefore the maximum of zero and of ρ over segment endpoints and compartments, and the schedule complies at that value (`certGF_eq_planRho`, `planSafe_certGF`). Descents with tissue at or below ambient pressure add nothing (`rise_safe_anyGF`).
- **Interpolated GF.** With 0 ≤ GF_low ≤ GF_high and GF linear along the segment, endpoint checks suffice when 2cv ≥ k(a + cA₀), where *v* is the rate of fall of ambient pressure and A₀ the starting ambient pressure (`linear_gf_endpoint_safe`); for the 1b table this holds at 9 m/min or faster from any depth up to 90 m. For a fixed anchor, a plan whose GF-varying segments meet this condition complies at (L, H) at every instant if and only if it complies at every segment endpoint, the anchor crossing included (`wplanSafe_iff_wplanEnd`). The condition cannot be dropped: a certified counterexample complies at both ends and violates inside.

The scorer splits each schedule at the anchor, propagates the sixteen tissue states exactly, and evaluates every endpoint in 40-digit interval arithmetic [16] (mpmath [17]) with outward rounding. Verdicts are *comply*, *violate* or *undetermined*; where a GF-varying piece fails the rate condition, the interior is checked rigorously. The theorems are proved in Lean; the scorer that applies them is Python code, tested against 59 regression cases rather than proved (S3). A *violate* verdict is certain for the path scored. In the audit every *comply* verdict was reached at segment endpoints with the rate condition met; no piece needed the interior check.

### 2.3. Planners, grid and drivers

We selected four open-source implementations of ZHL-16C with gradient factors, one each from a library, two dive-computer firmwares and a dive-log program, at pinned commits (Table 1): dive-deco 6.1.2, a Rust library (commit 7f70ce0) [18]; the OSTC4 dive-computer firmware (28d8ed2) and the hwOS firmware of the OSTC 2/3/plus series (794b0dc), both from heinrichs weikamp, taken from GitHub mirrors of the official repositories [19, 20]; and the planner of the Subsurface dive log (22804ae) [21]. On the audit date the official repositories held the same OSTC4 `decom.c` byte for byte and the same hwOS `p2_deco.c` code, and a host build of the official hwOS file produced the same 720 schedules.

Each planner was built on a host computer and driven as its own program uses it: dive-deco through its library interface; OSTC4 through `buehlmann_calc_deco`, with tissues updated and the planner called every second during the bottom, as the firmware updates tissues once a second in dive mode; the hwOS engine invoked twice per second as in dive mode, with plans restarted on completion; and Subsurface's unmodified `plan()` with stubs for its user interface. A driver prints, for every profile, the schedule the diver is shown and the anchor depth the planner uses. We score that schedule followed at the configured ascent rate; where the planner's own path or state differs, it is scored or observed as well. The grid comprises air dives to 18–60 m in 3 m steps, bottom times of 10–60 min (from leaving the surface), and GF pairs 30/70, 40/85, 50/80, 20/85, 35/75 and 100/100: 720 profiles, descent 18 m/min, ascent 10 m/min, last stop 3 m. Each profile is an independent dive.

**Own constants.** dive-deco and hwOS use a 4-min first compartment (a 1.2599, b 0.5050); OSTC4 uses water-vapour pressure 0.0493 bar and an initial nitrogen fraction of 0.7902; hwOS 0.7902; Subsurface 0.781 (inspired 0.79 in all). hwOS works in metres of 0.09807 bar, which we convert. Each schedule is scored with the planner's own coefficients, initial state and anchor; OSTC4's stop table is also scored on the common reference coefficients.

### 2.4. Observation and comparison builds

An **observation build** adds logging only; for OSTC4 and hwOS the schedules must be byte-identical to those of the plain build. We logged the ascent the OSTC4 planner adopted and its ceiling before and after its first-stop decision, the margin of hwOS's own sixteen simulated tissues with its own coefficients and GF rule at every plan event (on arrival at a depth and at the end of each exposure), and the surface GF of the tissue state that Subsurface's `plan()` returns.

A **comparison build** makes one change to test a cause on the fixed grid; it is not a proposed fix. The changes were: in dive-deco, applying the sloped GF to every compartment in planning mode; in OSTC4, setting four entries of the 10-s exposure tables to the values of the tables' own formula; in hwOS, an exact round-up in the two conversions of the ceiling to whole metres; in Subsurface, comparing the unrounded tolerated pressure with surface pressure on the last step to the surface, and, separately, starting the tissues at 0.790.

### 2.5. Size of a violation

For each violating schedule, the **evidence point** is the segment endpoint (or certified interior point) with the least margin. We report two ceiling distances there, with the tissue state fixed: with the GF frozen at its value at that point, and with the GF following the GF line as a function of depth. **Extra stop time** is found greedily: walking the existing stops in order, each is extended by a whole number of seconds found by bisection over 0–3600 s after which every endpoint up to the end of the next stop complies, and the whole extended schedule must then pass the full compliance check. Only schedules that pass are counted as repaired; the result is an achievable total for this procedure, an upper bound on the least total at the existing stop depths. A violation before or on arrival at the first stop cannot be repaired by extending existing stops and is counted separately.

### 2.6. Conformance test

The scorer is packaged as a test that a planner's developers can run in continuous integration. A driver prints schedules in a fixed format with the planner's anchor and, optionally, a completion status (an omitted status counts as complete); a configuration file gives the planner's constants. The test checks the format and the coverage of the expected profile set before scoring, rejects any reported incompleteness, and exits with 0 only when every expected profile is present once, readable and compliant; a certain violation gives 1 and any other failure (missing, duplicate or unreadable rows, planner errors or warnings, undetermined verdicts) gives 2.

### 2.7. Human outcomes

We computed the certified GF of air schedules tested in US and Swedish naval trials with reported DCS outcomes: the paired shallow-stop and deep-stop schedules of NEDU TR 11-06 (170 fsw, 30 min bottom time, 174 min total stop time in both) [22], the VVal-79 schedule tested by Andrew and Doolette (132 fsw, 20 min) [23], and the two schedules of a trial at the Swedish Armed Forces Diving and Naval Medicine Center reported there [23]. Schedules were standardised: surface equilibrium, the reported target travel rates (60/30 fsw/min where none was reported), not the rates measured in individual dives, 33 fsw = 1 atm. This is a retrospective secondary analysis whose comparisons were fixed after the outcomes and certified GFs had been seen; its main finding is the within-trial NEDU pair. Published no-stop times of closed-source computers were converted in the same way into the set of constant GFs that reproduce them (S6).

### 2.8. Use of AI tools in the research

Large language models assisted with code, proofs and analyses under the author's direction (Claude, Anthropic; ChatGPT, OpenAI, for independent review). Points raised in review were reproduced and re-implemented before use, and all theorems were checked by Lean.

---

## 3. Results

### 3.1. Overview

Table 2 lists the violations of each planner against its own GF line, with the path scored and the denominator. All four planners produced schedules that leave their GF line; all violations are certain under interval arithmetic. In dive-deco the violations sit at the anchor and the first stops; in OSTC4 most often at the 3–9 m stops; in hwOS and Subsurface, as displayed, at surfacing.

### 3.2. dive-deco: the planner recomputes only the leading compartment

In planning mode, dive-deco applies the sloped GF only to the leading compartment, chosen from M-values at GF_high. A compartment that would lead under GF_low is missed. With its own coefficients and anchor, 24 of 720 schedules violated when the bottom was logged once and 372 when it was logged every second (worst margin −0.101). Removing the planning-mode exception gave 0 violations in both conditions.

The anchor depends on the logging granularity: dive-deco fixes it the first time the ceiling becomes positive and never resets it. With one-second logging the anchor changed in 533 of 720 profiles (median 6.9 m against 17.2 m with a single record) and the schedule in 476. After the change both logging conditions comply, so the anchor rule does not by itself break the GF line; it makes the line depend on how the dive was recorded. dive-deco's 4-min first compartment explains the remaining 34 violations seen when the corrected schedules are scored with the 1b table.

### 3.3. OSTC4: four mistyped coefficients and a rolled-back first stop

Of 352 precomputed exposure coefficients (22 tables × 16 compartments) in `decom.c`, four in the 10-s tables differ from 1 − 2^(−10 s/τ) for the file's own half-times by more than 10⁻⁴ (relative errors +9.98% and −11.63% for nitrogen compartments 5 and 14, +11.20% and −6.38% for helium); after correction all 352 decimal literals agree within 3×10⁻¹². The firmware updates tissues every second, which uses the 1-s table; the planner uses the 10-s table for the time spent at stops. With tissues updated and the planner called every second during the bottom, 283 of 720 stop tables, followed at 10 m/min, violated on the common reference coefficients (worst margin −0.032) and 2 after the correction, which lengthened total stop time in 332 schedules; on OSTC4's own constants, 407 and 225. Calling the planner once at the end of the bottom gave the same counts, and with the table corrected the same schedule in all 720 profiles. Of the 225, 204 violate on arrival at a stop above the first, and 208 comply along the ascent the planner itself adopted, which takes 9.5 m/min over part of the way. Updating tissues in 10-s steps during the bottom, which the firmware does not do, brings the defective entries into bottom uptake as well; then the counts were 2 and 2 on the common coefficients and 182 and 225 on OSTC4's own. Separately, the planner keeps the anchor of its previous plan in a global variable; our harness resets it for each dive; without the reset, 7 rows of the corrected build called once change with the order of the profiles.

On the 605 profiles with a continuous adopted ascent after correction, 220 violated when the displayed stop table was followed at 10 m/min and 15 along the planner's adopted ascent; 12 violated on both. Along the adopted ascent (605 continuous paths), 4 schedules violated with the reference water-vapour pressure replaced by OSTC4's 0.0493 bar, and 15 with OSTC4's initial state as well; 13 of these are within −0.002. The two larger ones coincide with how the first stop is chosen, observed inside the planner. The planner ascends in 3 m trials; when the required stop lies deeper than the trial position, it restores the tissues but retains the stop computed in the trial state, and it ascends to that stop without checking the ceiling on arrival. The ceiling was 8.994 m after the trial and 9.235 m on arrival at the 9 m stop (30 m/25 min, 40/85), and 2.967 m and 3.123 m at the 3 m stop (45 m/15 min, 100/100).

### 3.4. hwOS: a lenient round-up at surfacing

hwOS converts the ceiling to whole metres as `(unsigned char)(ceiling * BAR_TO_METER + 0.99)` in its stop search and its surfacing check (`p2_deco.c`, lines 1416 and 1548), so a ceiling below about 1 cm counts as 0 m. Observed at every plan event with its own tissues, coefficients and GF rule, the planner left its GF line in 178 of 719 complete schedules (worst −0.0028); in 98 of them only at the moment of arrival at a shallower depth, before the next exposure. With an exact round-up at the two places and nothing else changed, none remained (least margin +0.0000097). Scoring the planner's internal path, with a continuous descent prepended, gave 179 and 0.

The schedule hwOS displays differs from its internal path. Between stops the planner tries the next stop without advancing time and moves up if it passes; the displayed schedule then ascends at 10 m/min (hwOS metres). The two paths gave different verdicts in 119 schedules, and restoring the skipped time (6 s per metre) to the internal path reduced the difference to 10. Scored as displayed, 90 of 719 schedules exceeded GF_high at surfacing (worst −0.0101); with the exact round-up, 57 (34 resolved, 56 remained, 1 new). One plan (60 m/60 min, 30/70) was cut short: the counter of chained 99-minute stop entries is reset only when the table is cleared, so after one chaining at 6 m and one at 3 m, the third attempt at 3 m raised the planner's incomplete-calculation warning and the schedule ended unfinished.

### 3.5. Subsurface: the last millibar

Subsurface's ceiling function rounds the tolerated pressure difference to whole millibars (`lrint(pressure_delta × 1000)`, `core/deco.cpp`), so on the last step to the surface a ceiling below 0.5 mbar (about 5 mm) counts as zero. Scored as samples of its final plan, 64 of 720 schedules exceeded GF_high at surfacing (worst margin −0.0012, ceiling distance at most 4.1 mm); the tissue state that `plan()` itself returned at the surface exceeded GF_high in 70 (64 in both, 6 only internally; largest excess 0.0012). Comparing the unrounded tolerated pressure with surface pressure on the last step only changed 70 schedules and removed every violation in both views.

Subsurface starts the tissues at a nitrogen fraction of 0.781 while the diver breathes 0.79. Scoring the unchanged schedules from 0.79 instead gives 286 violations, a sensitivity of the scorer; planning from 0.790 changes 493 schedules and gives 49 violations (56 internally). Subsurface's ceiling interpolates the tolerated tissue pressure linearly between the surface and the anchor. Per compartment, the reference tolerated tissue pressure exceeds this line by c(H − L)(P_a − P_s)u(1 − u) ≥ 0 inside the interpolation interval (P_a, P_s the anchor and surface pressures, u the position from the anchor), so this form is conservative and agrees at both ends.

### 3.6. Size of the violations

Table 3 gives the extra stop time and ceiling distance of each violation. For dive-deco with one-second logging, 310 of 372 schedules were repaired by extending existing stops (median 103 s, maximum 1698 s; at most 14% of a schedule's own stop time); 62 violated before or on arrival at their first stop and cannot be repaired that way. The largest ceiling distance was 2.30 m. Bringing OSTC4's violating schedules into compliance (1-s updates, common coefficients) took a median of 41 s and at most 80 s (281 of 283 repaired; 0.33 m with the GF frozen at the evidence point, 0.39 m with the GF following its line; on OSTC4's own constants 396 of 407, median 58 s, at most 278 s, 0.43 m), hwOS at most 309 s (median 57.5 s; 0.04 m) and Subsurface at most 41 s (median 5 s; 4 mm).

### 3.7. Compliance is not risk

The two NEDU schedules share depth, bottom time and 174 min of total stop time and differ in how the stop time is distributed: the shallow-stop schedule is prescribed by the gas-content VVAL18 Thalmann algorithm, the deep-stop schedule is the BVM(3) bubble model's distribution of the same time [22]. The DCS difference is that report's finding; what is added here is each schedule's certified GF and the compartment and moment that bind it. The deep-stop schedule has the lower certified GF (0.762 against 0.943) and had more DCS (10/198 after case review, initially 11/198, against 3/192). The binding points differ: for the shallow-stop schedule, arrival at the first stop in compartment 3; for the deep-stop schedule, surfacing in compartment 9. The VVal-79 schedule (0/96 DCS) has certified GF 0.996, and the two Swedish schedules 1.057 and 0.954 (2 treated cases in 29 dives after excluding 3 dives censored by oxygen breathing, whose schedule was not reported) [23]. A certified GF says how far a schedule stays inside a model's ceiling, not how likely it is to cause DCS.

---

## 4. Discussion

### 4.1. What the audit shows

All four planners leave the GF line they are configured with, by amounts from millimetres to metres. One code change removes the violations of dive-deco and Subsurface on the grid, nearly all of OSTC4's on reference coefficients, and those of hwOS's own simulated state. The errors are of different kinds: a data entry (OSTC4's table), a planning shortcut (dive-deco's single-compartment recomputation), a rounding allowance (hwOS, Subsurface) and a decision taken from a state that is then discarded (OSTC4's first stop). None of them is visible in a single number such as the maximum GF of a log, and two of them lie at points that endpoint checks at stops do not see: the arrival at a shallower depth before the next exposure (hwOS) and the anchor crossing within an ascent (dive-deco).

Some differences are conventions rather than errors: the 4-min first compartment, the initial nitrogen fraction, Subsurface's interpolation of tolerated pressure, and whether the anchor may depend on the logging interval. They change verdicts against a common reference and are reported as such. Table 4 groups the nine aspects the audit raised by the kind of evidence behind each: a defect confirmed by a single change, an observation inside the planner, a convention, or a limit of representation.

### 4.2. A conformance test

A planner's developers can run the test of Section 2.6 on each commit. The test fixes the input set and the meaning of a pass: every expected profile present, complete and compliant, with a certain verdict. The audit shows why each element is needed. Without the expected set, an empty or truncated output would pass; and without the completion flag, hwOS's unfinished plan would be scored as complete.

For closed-source computers only published outputs are available, and they do not suffice. The same scorer converts no-stop times into equivalent GFs: in Sayer et al.'s data [8], no constant GF reproduced any of the 43 models' 15 and 50 msw mean no-stop times, and every model's equivalent GF was higher at 50 than at 15 msw; no constant GF reproduced any of six published no-decompression-limit series (Supplementary S6). A no-stop time does not identify a setting or an implementation. Published schedules for a fixed set of profiles, with the full pressure path and the anchor, would let a third party run the same test on a closed device.

### 4.3. Compliance and risk

The scorer answers whether a schedule keeps a stated model's ceiling. The NEDU pair is consistent with this being a different question from DCS risk: within one trial, the schedule that sits further inside the ceiling by this measure had more DCS. The two quantities are complementary. A planner should keep the model it claims; whether the model is safe is decided by human outcome data, which a certified score cannot replace.

### 4.4. Limitations

- **Scope.** Air, a single gas, single dives at sea level, last stop 3 m.
- **Pinned commits on a host.** Results concern the pinned commits run on a host computer; we make no claim about released firmware builds, devices or graphical programs.
- **A grid, not a sample.** The 720 profiles are a fixed design; counts measure coverage of that design, not the frequency of violations in use.
- **Drivers.** Each driver fixes how the planner is called and how often the bottom is logged; dive-deco's anchor and OSTC4's counts with the uncorrected table depend on this, and the conditions are reported.
- **Comparison builds.** They show cause and effect on the grid and are not proposed fixes.
- **Outcome data.** The human-trial comparison is a retrospective secondary analysis of five published schedules.

The findings were reported to the developers of all four planners before submission.

---

## Tables and figures

- **Table 1.** Planners: version and commit, language, entry point, own constants, anchor rule, depth at which the GF is evaluated.
- **Table 2.** Violations against each planner's own GF line, by path scored, model condition and denominator, with the planner's own internal state.
- **Table 3.** Size of the violations: repaired schedules, extra stop time, ceiling distances.
- **Table 4.** Nine audit aspects and the kind of evidence behind each.
- **Table 5.** Human trials: schedules, DCS outcomes and certified GF.
- **Figure 1.** The audit: driver, scorer, observation and comparison builds, impact and conformance test.
- **Figure 2.** Violations on the grid for each planner, before and after the comparison build.
- **Figure 3.** OSTC4's first-stop decision: ceiling in the rolled-back trial state and on arrival.
- **Figure 4.** Required GF over time for the two NEDU schedules, with the binding compartments.
- **Supplementary.** S1 sources and pinned commits; S2 Lean declarations, clean build and axiom audit; S3 certificates; S4 drivers, observation and comparison builds; S5 impact definitions and per-schedule results; S6 commercial computers and NDL tables; S7 conformance test.

## Acknowledgements and declarations

**Ethical approval:** not applicable (no human or animal participants; published reports and open-source code only).
**Funding:** none.
**Competing interests:** none.
**CRediT:** H. Fukui — conceptualisation, methodology, software, formal analysis, validation, writing.

## Data and code availability

The Lean 4 sources with the clean-build log and axiom audit, the scorer, the drivers, observation and comparison builds of the four planners, the conformance test, and all outputs with a one-command reproduction are available at https://github.com/hirokifukui/zhl16c-gf-verify and archived at https://doi.org/10.5281/zenodo.24771510 (version 1.0.3). The planners themselves are retrieved at the pinned commits and are not redistributed.

## Declaration of generative AI and AI-assisted technologies in the manuscript preparation

During the preparation of this work the author used Claude (Anthropic) to assist with drafting and editing the text, and ChatGPT (OpenAI) for independent review of the manuscript and code. After using these tools, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

## References

[1] P. Denoble, The validation of dive computer decompression safety, Alert Diver (Q3 Summer 2010). https://dan.org/alert-diver/article/the-validation-of-dive-computer-decompression-safety/ (accessed 25 November 2026).

[2] S.L. Blogg, M.A. Lang, A. Møllerløkken (Eds.), Proceedings of the Validation of Dive Computers Workshop, Gdansk, Poland, 24 August 2011, Norwegian Labour Inspection Authority, Trondheim, 2012.

[3] CEN, EN 13319:2000 Diving accessories — Depth gauges and combined depth and time measuring devices — Functional and safety requirements, test methods, 2000.

[4] D. Fraedrich, Validation of algorithms used in commercial off-the-shelf dive computers, Diving Hyperb. Med. 48 (2018) 252–258. https://doi.org/10.28920/dhm48.4.252-258.

[5] A.A. Bühlmann, Decompression — Decompression Sickness, Springer, Berlin, 1984. https://doi.org/10.1007/978-3-662-02409-6.

[6] A.A. Bühlmann, E.B. Völlm, P. Nussberger, Tauchmedizin, 5th ed., Springer, Berlin, 2002.

[7] E.C. Baker, Understanding M-values, Immersed 3(3) (1998).

[8] M.D.J. Sayer, E. Azzopardi, A. Sieber, Decompression management by 43 models of dive computer: single square-wave exposures to between 15 and 50 metres' depth, Diving Hyperb. Med. 44 (2014) 193–201.

[9] D. Cialoni, M. Pieri, C. Balestra, A. Marroni, Dive risk factors, gas bubble formation, and decompression illness in recreational SCUBA diving: analysis of DAN Europe DSL data base, Front. Psychol. 8 (2017) 1587. https://doi.org/10.3389/fpsyg.2017.01587.

[10] S. De Ridder, N. Pattyn, X. Neyt, P. Germonpré, Selecting optimal air diving gradient factors for Belgian military divers: more conservative settings are not necessarily safer, Diving Hyperb. Med. 53 (2023) 251–258. https://doi.org/10.28920/dhm53.3.251-258.

[11] V. Bajaj, K. Elmaaroufi, N. Fulton, A. Platzer, Verifiably safe SCUBA diving using commodity sensors: work-in-progress, in: Proc. International Conference on Embedded Software Companion (EMSOFT 2019), ACM, 2019, pp. 1–2. https://doi.org/10.1145/3349568.3351554.

[12] B. Marsh, The algorithmic geometry of decompression schedules, arXiv:2510.17551v5, 2026.

[13] H.R. Schreiner, P.L. Kelley, A pragmatic view of decompression, in: C.J. Lambertsen (Ed.), Underwater Physiology IV, Academic Press, New York, 1971, pp. 205–219. https://doi.org/10.1016/B978-0-12-434750-2.50030-7.

[14] L. de Moura, S. Ullrich, The Lean 4 theorem prover and programming language, in: Automated Deduction — CADE 28, LNCS 12699, Springer, 2021, pp. 625–635. https://doi.org/10.1007/978-3-030-79876-5_37.

[15] The mathlib Community, The Lean mathematical library, in: Proc. 9th ACM SIGPLAN International Conference on Certified Programs and Proofs (CPP 2020), ACM, 2020, pp. 367–381. https://doi.org/10.1145/3372885.3373824.

[16] R.E. Moore, R.B. Kearfott, M.J. Cloud, Introduction to Interval Analysis, SIAM, Philadelphia, 2009.

[17] F. Johansson et al., mpmath: a Python library for arbitrary-precision floating-point arithmetic. https://mpmath.org.

[18] K. Groblewski, dive-deco (Rust library), version 6.1.2, commit 7f70ce0, https://github.com/KG32/dive-deco (accessed 1 December 2026).

[19] heinrichs weikamp, OSTC4 firmware source, official repository https://code.heinrichsweikamp.com/public (ostc4); GitHub mirror https://github.com/mikeller/ostc4, commit 28d8ed2 (accessed 1 December 2026).

[20] heinrichs weikamp, hwOS firmware source, official repository https://code.heinrichsweikamp.com/public (hwos_code); GitHub mirror https://github.com/mikeller/hwos_code, commit 794b0dc (accessed 1 December 2026).

[21] Subsurface divelog, planner (core/planner.cpp, core/deco.cpp), commit 22804ae, https://github.com/subsurface/subsurface (accessed 1 December 2026).

[22] D.J. Doolette, W.A. Gerth, K.A. Gault, Redistribution of decompression stop time from shallow to deep stops increases incidence of decompression sickness in air decompression dives, NEDU TR 11-06, Navy Experimental Diving Unit, Panama City, FL, July 2011.

[23] B.T. Andrew, D.J. Doolette, Manned validation of a US Navy Diving Manual, Revision 7, VVal-79 schedule for short bottom time, deep air decompression diving, Diving Hyperb. Med. 50 (2020) 43–48. https://doi.org/10.28920/dhm50.1.43-48.
