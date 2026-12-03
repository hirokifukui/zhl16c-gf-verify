# Supplementary File S2 — Lean 4 development

16 files imported by `Deco.lean`; 110 declarations audited in `Audit.lean`. Every audited declaration depends only on `propext`, `Classical.choice` and `Quot.sound` (log at the end). Declarations are listed per file with the first sentence of their documentation comment.

Audit result: all 110 declarations listed in `Audit.lean` were printed once each and use exactly these three axioms; none uses `sorryAx`.

## What is proved, what is computed

| Manuscript claim | Status | Where |
|---|---|---|
| Fixed GF: endpoints decide a constant-rate ascent or stop, any initial state (2.2) | Lean | `physical_segment_safe` |
| Linear GF: endpoints decide under 2cv ≥ k(a + cA₀) (2.2) | Lean | `linear_gf_endpoint_safe` |
| Reference 1b table meets the rate condition for v ≥ 0.9 bar/min, A₀ ≤ 10 bar (2.2) | Lean | `zhl16c_linear_gf_endpoint`, `rate_ok` |
| Certified GF = finite endpoint maximum, attained (2.2) | Lean | `certGF_eq_planRho`, `planSafe_certGF` |
| Fixed anchor, every segment on which GF varies meeting the rate condition: plan complies at (L, H) iff the endpoint inequalities hold (2.2) | Lean | `wplanSafe_iff_wplanEnd` |
| Descents and stops below ambient comply under any non-negative GF; they chain (2.2) | Lean | `rise_safe_anyGF`, `rise_end_le` |
| A move decided from the departure state complies throughout when inspired pressure at departure does not exceed destination ambient (S3 item 14) | Lean | `departure_move_safe`, `departure_move_safe_all` |
| Premises of the departure rule in DecoTengu's runs; every continuation of the last log interval (S3 items 13–14) | interval arithmetic and DecoTengu's own model | S3 items 13–14 |
| Least H for given L, infeasibility when a u = 0 endpoint needs more than L | elementary consequence of the line above | S3 |
| Counterexample: both endpoints comply, interior violates; least GF_high outside the rate condition; curved boundary (2.2) | interval arithmetic | S3 items 1–2 |
| Every verdict (comply, violate) and certified GF scored for schedules, tables and figures | interval arithmetic in `maxgf.py` (same formulas as the Lean definitions; outward rounding) | S3, S4 |
| Size of a violation: extra stop time and ceiling distances (Table 3, S5) | floating-point estimates in `impact.py`; the repaired schedule's verdict is again decided in interval arithmetic | S5 |

The Lean statements concern real numbers. `maxgf.py` evaluates the same Schreiner solution, required GF ρ and endpoint weights with outward-rounded intervals, and decides a verdict only when the whole enclosure lies on one side; it is checked by `test_maxgf.py` (S3), not proved.

## Key definitions and statements

`Plan.lean`

```lean
structure Seg where
  pi0 : ℝ
  R : ℝ
  P0 : ℝ
  v : ℝ
  T : ℝ
```

`Plan.lean`

```lean
def step (s : Seg) (P : Fin 16 → ℝ) : Fin 16 → ℝ :=
  fun i => schreiner (c.k i) s.pi0 s.R (P i) s.T
```

`Plan.lean`

```lean
def planSafe (g : ℝ) : List Seg → (Fin 16 → ℝ) → Prop
```

`LHPlan.lean`

```lean
structure WSeg where
  s : Seg
  u0 : ℝ
  u1 : ℝ
```

`LHPlan.lean`

```lean
def wsegSafe (L H : ℝ) (w : WSeg) (P : Fin 16 → ℝ) : Prop :=
  ∀ t ∈ Set.Icc (0 : ℝ) w.s.T, ∀ i,
    tolGF (c.a i) (c.b i) (gfAt L H w.u0 + w.slope L H * t)
      (schreiner (c.k i) w.s.pi0 w.s.R (P i) t) ≤ w.s.P0 - w.s.v * t
```

`LHPlan.lean`

```lean
def wsegEnd (L H : ℝ) (w : WSeg) (P : Fin 16 → ℝ) : Prop :=
  ∀ i,
    rho (c.a i) (c.b i) (schreiner (c.k i) w.s.pi0 w.s.R (P i) 0) (w.s.P0 - w.s.v * 0)
        ≤ gfAt L H w.u0 ∧
    rho (c.a i) (c.b i) (schreiner (c.k i) w.s.pi0 w.s.R (P i) w.s.T) (w.s.P0 - w.s.v * w.s.T)
        ≤ gfAt L H w.u1
```

`LHPlan.lean`

```lean
def wplanSafe (L H : ℝ) : List WSeg → (Fin 16 → ℝ) → Prop
```

`LHPlan.lean`

```lean
def wplanEnd (L H : ℝ) : List WSeg → (Fin 16 → ℝ) → Prop
```

`LHPlan.lean`

```lean
def WSeg.Good (w : WSeg) : Prop :=
  w.s.Asc ∧ 0 ≤ w.u0 ∧ w.u0 ≤ w.u1 ∧ w.u1 ≤ 1 ∧
  (w.u0 = w.u1 ∨ (0 < w.s.T ∧
    ∀ i, c.k i * (c.a i + (1 / c.b i - 1) * w.s.P0) ≤ 2 * (1 / c.b i - 1) * w.s.v))
```

`LHPlan.lean`

```lean
def gfAt (L H u : ℝ) : ℝ := (1 - u) * L + u * H
```

`MaxGF.lean`

```lean
def rho (a b p A : ℝ) : ℝ := (p - A) / (a + (1 / b - 1) * A)
```

`Core.lean`

```lean
def tolGF (a b g p : ℝ) : ℝ := (p - a * g) / (g / b + 1 - g)
```

`Ascent.lean`

```lean
def schreiner (k pi0 R p0 t : ℝ) : ℝ :=
  pi0 + R * (t - 1 / k) - (pi0 - p0 - R / k) * Real.exp (-(k * t))
```

`Endpoint.lean`

```lean
theorem physical_segment_safe {k pi0 f v p0 a b g P0 T : ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) (hf0 : 0 ≤ f) (hf1 : f ≤ 1) (hv : 0 ≤ v)
    (h0 : margin k pi0 (-(f * v)) p0 a b g P0 v 0 ≤ 0)
    (h1 : margin k pi0 (-(f * v)) p0 a b g P0 v T ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 (-(f * v)) p0 a b g P0 v t ≤ 0
```

`Endpoint.lean`

```lean
theorem linear_gf_endpoint_safe {k a b f v A0 g0 gs c0 c2 T : ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hf1 : f ≤ 1) (hv : 0 ≤ v) (hg0 : 0 ≤ g0) (hgs : 0 ≤ gs)
    (hrate : k * (a + (1 / b - 1) * A0) ≤ 2 * (1 / b - 1) * v)
    (h0 : tolGF a b (g0 + gs * 0) (c0 + -(f * v) * 0 + c2 * Real.exp (-(k * 0))) ≤ A0 - v * 0)
    (hT : tolGF a b (g0 + gs * T) (c0 + -(f * v) * T + c2 * Real.exp (-(k * T))) ≤ A0 - v * T)
    (hT0 : 0 ≤ T) :
    ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF a b (g0 + gs * t) (c0 + -(f * v) * t + c2 * Real.exp (-(k * t))) ≤ A0 - v * t
```

`Rates.lean`

```lean
theorem zhl16c_linear_gf_endpoint (i : Fin 16) {f v A0 g0 gs c0 c2 T : ℝ}
    (hf1 : f ≤ 1) (hv : 0.9 ≤ v) (hA : A0 ≤ 10) (hg0 : 0 ≤ g0) (hgs : 0 ≤ gs) (hT0 : 0 ≤ T)
    (h0 : tolGF (aN2 i) (bN2 i) (g0 + gs * 0)
            (c0 + -(f * v) * 0 + c2 * Real.exp (-(kN2 i * 0))) ≤ A0 - v * 0)
    (hT : tolGF (aN2 i) (bN2 i) (g0 + gs * T)
            (c0 + -(f * v) * T + c2 * Real.exp (-(kN2 i * T))) ≤ A0 - v * T) :
    ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF (aN2 i) (bN2 i) (g0 + gs * t)
        (c0 + -(f * v) * t + c2 * Real.exp (-(kN2 i * t))) ≤ A0 - v * t
```

`MaxGF.lean`

```lean
theorem certGF_eq_planRho (hc : c.WF) (ha : ∀ i, 0 < c.a i) {plan : List Seg}
    (hs : ∀ s ∈ plan, s.Asc) (P : Fin 16 → ℝ) : certGF c plan P = planRho c plan P
```

`MaxGF.lean`

```lean
theorem planSafe_certGF (hc : c.WF) (ha : ∀ i, 0 < c.a i) {plan : List Seg}
    (hs : ∀ s ∈ plan, s.Asc) (P : Fin 16 → ℝ) : planSafe c (certGF c plan P) plan P
```

`LHPlan.lean`

```lean
theorem wplanSafe_iff_wplanEnd (hc : c.WF) (ha : ∀ i, 0 < c.a i) {L H : ℝ} (hL : 0 ≤ L)
    (hLH : L ≤ H) :
    ∀ (plan : List WSeg), (∀ w ∈ plan, w.Good c) →
      ∀ P, wplanSafe c L H plan P ↔ wplanEnd c L H plan P
```

`Descent.lean`

```lean
theorem rise_safe_anyGF (c : Comp) (hc : c.WF) {pi0 R P0 w T : ℝ} {P : Fin 16 → ℝ}
    {gf : ℝ → ℝ} (hgf : ∀ t ∈ Set.Icc (0 : ℝ) T, 0 ≤ gf t) (hR : 0 ≤ R) (hw : 0 ≤ w)
    (hP0 : 0 ≤ P0) (hP : ∀ i, P i ≤ P0) (hpi0 : pi0 ≤ P0)
    (hpiT : pi0 + R * T ≤ P0 + w * T) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, ∀ i,
      tolGF (c.a i) (c.b i) (gf t) (schreiner (c.k i) pi0 R (P i) t) ≤ P0 + w * t
```

`Descent.lean`

```lean
theorem rise_end_le (c : Comp) (hc : c.WF) {pi0 R P0 w T : ℝ} {P : Fin 16 → ℝ}
    (hT : 0 ≤ T) (hR : 0 ≤ R) (hw : 0 ≤ w) (hP : ∀ i, P i ≤ P0) (hpi0 : pi0 ≤ P0)
    (hpiT : pi0 + R * T ≤ P0 + w * T) :
    ∀ i, schreiner (c.k i) pi0 R (P i) T ≤ P0 + w * T
```

## Core.lean

- `haldane` (def) — Haldane update with constant inspired pressure `pi`, rate `k`, duration `t`.
- `exp_le_one_of`
- `haldane_mono_p0` — T1:
- `haldane_mono_pi` — T2:
- `haldane_between_up` — T3 (on-gassing):
- `haldane_between_down` — T3 (off-gassing).
- `tolGF` (def) — Tolerated ambient pressure under gradient factor `g`.
- `tolGF_one` — T4:
- `denom_eq`
- `c_nonneg`
- `denom_pos`
- `tolGF_antitone_g` — T5:
- `tolGF_mono_p` — T6a:
- `ceiling` (def) — Ceiling over 16 compartments (as ambient pressure).
- `ceiling_mono` — T6b:
- `ceiling_antitone_g` — T5 lifted:

## Ascent.lean

- `schreiner` (def) — Schreiner equation:
- `schreiner_zero`
- `schreiner_R0` — With constant inspired pressure, Schreiner reduces to Haldane.
- `schreiner_hasDerivAt` — T7:
- `affexp_le_zero` — Convexity bound:
- `margin` (def) — Margin of one compartment during a constant-rate segment:
- `margin_form`
- `segment_safe` — T8 (sound case):
- `affexp_le_zero_concave` — Concave case:
- `segment_safe_mixed` — T8 (mixed, per compartment):
- `segment_safe_all` — T8 lifted to all 16 compartments.

## Decide.lean

- `hfun` (def) — Shape of every compartment margin on a segment (see `margin_form`).
- `hder` (def) — Its derivative.
- `tstar` (def) — Interior critical point (meaningful in the concave case).
- `hfun_tangent` — Tangent-line bound for the concave case, at any point `c`.
- `exp_tstar`
- `beta_neg`
- `hder_tstar`
- `tstar_mem`
- `segOK` (def) — The exact segment check.
- `segOK_iff` — Sound and complete:
- `margin_safe_iff` — The exact check applied to a compartment margin.
- `marginInterp` (def) — Margin when the GF is interpolated linearly in time along the segment.
- `interp_safe_of_fixed` — GF interpolation (ascent:

## Positivity.lean

- `schreiner_nonneg`
- `interp_safe` — GF interpolation, unconditional form:
- `marginG` (def) — GF schedule of any shape (e.g.
- `gf_schedule_safe`

## Plan.lean

- `Seg` (structure) — One segment:
- `Comp` (structure) — Model constants for 16 compartments.
- `step` (def)
- `segSafe` (def)
- `segCheck` (def) — Finite check for one segment:
- `planSafe` (def)
- `planCheck` (def)
- `Comp.WF` (structure) — Well-formed model constants.
- `segCheck_iff`
- `planCheck_iff` — T9a:
- `Seg.Phys` (def) — Physical sign conditions on a segment.
- `step_nonneg`
- `segSafe_mono_g`
- `planSafe_mono_g` — T9b:

## Trimix.lean

- `tolGF_mono_ab` — Monotonicity of the tolerated pressure in (a, b):
- `tolGF_neg` — A compartment with negative numerator imposes no ceiling.
- `amix` (def) — Mixed coefficients as functions of the He fraction `r`.
- `bmix` (def)
- `amix_weighted` — The pressure-weighted average equals `amix` at `r = PH / (PN + PH)`.
- `mix_conservative` — Conservative replacement of the He fraction by a lower bound `r0 ≤ r`.
- `exp_chord` — Chord bound for a convex exponential term on `[t0, t1]`.
- `exp_tangent_neg` — Tangent bound for a concave exponential term (`c ≤ 0`), valid for all `t`.
- `affine_le_zero` — An affine function ≤ 0 at both ends of an interval is ≤ 0 on it.
- `twoexp_safe` — Two-exponential margin:
- `chord_affine` — The chord is an affine bound (for `c ≥ 0`).
- `tangent_affine` — The tangent is an affine bound (for `c ≤ 0`).

## Coeffs.lean

- `aN2` (def)
- `bN2` (def)
- `aHe` (def)
- `bHe` (def)
- `tN2` (def) — half-times in minutes
- `tHe` (def)
- `kN2` (def)
- `kHe` (def)
- `aN2_le_aHe`
- `bHe_le_bN2`
- `bN2_pos`
- `bHe_pos`
- `bN2_le_one`
- `bHe_le_one`
- `aN2_nn`
- `aHe_nn`
- `tN2_pos`
- `tHe_pos`
- `kN2_pos`
- `kHe_pos`
- `compN2` (def) — The ZHL-16C nitrogen model, packaged for Plan.lean.
- `compHe` (def)
- `compN2_WF`
- `compHe_WF`

## TrimixSeg.lean

- `frac_lower`
- `frac_le_one`
- `frac_nonneg`
- `tolMix` (def) — Exact mixed tolerated pressure, written with the He fraction.
- `trimix_segment_safe` — Trimix segment theorem (pointwise form, to be combined with `twoexp_safe`):
- `trimix_segment_safe_zhl` — Instantiated for ZHL-16C, compartment `i`.

## LinearGF.lean

- `tolGF_le_iff` — Clearing the denominator.
- `convex_quad_le_zero` — A convex quadratic that is ≤ 0 at both ends of an interval is ≤ 0 on it.
- `quadexp_safe` — Quadratic-plus-exponential:
- `cleared_margin_form` — The cleared margin of one compartment on an ascent with linear GF has the quadratic-plus-exponential form, with an explicit, non-negative `q2`.
- `q2_nonneg`
- `linear_gf_segment_safe` — End-to-end, one compartment:

## Certified.lean

- `safeGFs` (def) — Gradient factors (≥ 0) under which `plan` is safe from tissue state `P`.
- `safeGFs_upward`
- `certGF` (def) — The certified GF.
- `certGF_nonneg`
- `safe_above_certGF` — Every GF strictly above the certified GF certifies the plan (provided some GF certifies it at all).
- `unsafe_below_certGF` — And no GF strictly below it does.

## Endpoint.lean

- `denom_ge_one`
- `beta_phys_nonneg` — The linear coefficient of the margin is non-negative on a physical ascent.
- `physical_segment_safe` — (A) Fixed-GF physical segment:
- `quadexp_endpoint` — Generic:
- `rate_condition_implies` — (B) Physical ascent with linear GF:
- `linear_gf_endpoint_safe` — (B) End-to-end, one compartment:

## Rates.lean

- `rate_core` — Numerical core:
- `rate_ok_10bar`
- `rate_ok` — The rate condition for any start pressure `A0 ≤ 10` bar and any rate `v ≥ 0.9` bar/min.
- `zhl16c_linear_gf_endpoint` — Corollary:

## MaxGF.lean

- `rho` (def) — Required gradient factor of one compartment.
- `rho_den_pos`
- `tolGF_le_iff_rho` — Compliance at a non-negative GF is `ρ ≤ g`.
- `physical_segment_iff_rho` — Fixed GF, physical constant-rate segment (ascent or stop):
- `Seg.Asc` (def) — A physical segment:
- `segRho` (def) — Largest endpoint required GF of one segment over all 16 compartments.
- `planRho` (def) — Maximum of 0 and every endpoint required GF along the plan.
- `planRho_nonneg`
- `segSafe_iff_segRho`
- `planSafe_iff_planRho` — A plan of physical segments complies at GF `g ≥ 0` iff `planRho ≤ g`.
- `certGF_eq_planRho` — The certified GF is the finite maximum `planRho`.
- `planSafe_certGF` — The certified GF itself certifies the plan (the minimum is attained).
- `linear_gf_segment_iff_rho` — Linear GF under the ascent-rate condition:

## LHPlan.lean

- `gfAt` (def) — GF at endpoint weight `u` for the setting (L, H).
- `WSeg` (structure) — A segment with endpoint weights of the GF interpolation.
- `WSeg.slope` (def) — Slope in time of the GF on a weighted segment.
- `wsegSafe` (def)
- `wsegEnd` (def)
- `wplanSafe` (def)
- `wplanEnd` (def)
- `WSeg.Good` (def) — Admissible weighted segment:
- `gfAt_nonneg`
- `wseg_comp_iff` — One compartment of a weighted segment.
- `wsegSafe_iff_wsegEnd` — One weighted segment, all 16 compartments.
- `wplanSafe_iff_wplanEnd` — Whole plan, fixed anchor:
- `wplanEnd_mono_L` — Raising GF_low with GF_high fixed relaxes every endpoint inequality (its weight 1 - u is non-negative).

## Descent.lean

- `schreiner_le_ambient` — Tissue stays at or below the (rising) ambient line `P0 + w t`.
- `tolGF_le_of_le_ambient` — If tissue pressure is at or below a non-negative ambient pressure, the tolerated ambient pressure is at or below ambient for every GF `g ≥ 0`.
- `rise_safe_anyGF` — A descent or level stop (ambient `P0 + w t`, w ≥ 0; inspired `pi0 + R t`, R ≥ 0, never above ambient) started from tissue at or below ambient complies at every instant with any non-negative GF schedule `gf`, in every compartment.
- `rise_end_le` — Such a segment ends with every tissue at or below ambient, so descents and stops chain.

## Departure.lean

- `tolGF_le_iff_bound` — The GF ceiling as a bound on tissue pressure: tolerated ambient ≤ A iff P ≤ A + g(a + (1/b − 1)A).
- `schreiner_le_of_falling` — With falling inspired pressure, tissue never exceeds a level that bounds both the initial tissue and the initial inspired pressure.
- `bound_above_chord` — The allowed tissue pressure along the move is concave in time and lies above its chord.
- `departure_move_safe` — Departure-state rule, one compartment: complies at departure, passes the destination check with the departure tissue, inspired pressure at departure not above destination ambient ⇒ complies at every instant of the move.
- `departure_move_safe_all` — The same for all sixteen compartments.

## Build, versions, hashes and axiom audit

Clean build of the `Deco` package: its build directory `.lake/build` removed, Mathlib build files for the pinned revision taken from the Mathlib cache (`lake exe cache get`), then `lake build` and, as a separate step, `lake env lean Audit.lean`.

```
Build completed successfully (8510 jobs).
BUILD_RC=0
'Deco.haldane_mono_p0' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.haldane_mono_pi' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.haldane_between_up' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.haldane_between_down' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_antitone_g' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_mono_p' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ceiling_mono' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ceiling_antitone_g' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.schreiner_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.schreiner_R0' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.schreiner_hasDerivAt' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.affexp_le_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.affexp_le_zero_concave' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.margin_form' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.segment_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.segment_safe_mixed' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.segment_safe_all' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.hfun_tangent' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.hder_tstar' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tstar_mem' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.segOK_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.margin_safe_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.interp_safe_of_fixed' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.schreiner_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.interp_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.gf_schedule_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.segCheck_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.planCheck_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.step_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.segSafe_mono_g' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.planSafe_mono_g' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_mono_ab' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_neg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.amix_weighted' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.mix_conservative' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.exp_chord' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.exp_tangent_neg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.affine_le_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.twoexp_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.chord_affine' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tangent_affine' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.aN2_le_aHe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.bHe_le_bN2' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.compN2_WF' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.compHe_WF' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.frac_lower' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.frac_le_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.trimix_segment_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.trimix_segment_safe_zhl' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_le_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.convex_quad_le_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.quadexp_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.cleared_margin_form' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.q2_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.linear_gf_segment_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.safeGFs_upward' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.certGF_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.safe_above_certGF' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.unsafe_below_certGF' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.denom_ge_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.beta_phys_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.physical_segment_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.quadexp_endpoint' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.rate_condition_implies' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.linear_gf_endpoint_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.rate_core' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.rate_ok_10bar' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.rate_ok' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.zhl16c_linear_gf_endpoint' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.exp_le_one_of' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.denom_eq' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.c_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.denom_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.exp_tstar' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.beta_neg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.bN2_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.bHe_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.bN2_le_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.bHe_le_one' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.aN2_nn' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.aHe_nn' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.tN2_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.tHe_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.kN2_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.ZHL16C.kHe_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.frac_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.rho_den_pos' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_le_iff_rho' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.physical_segment_iff_rho' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.planRho_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.segSafe_iff_segRho' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.planSafe_iff_planRho' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.certGF_eq_planRho' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.planSafe_certGF' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.linear_gf_segment_iff_rho' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.gfAt_nonneg' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.wseg_comp_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.wsegSafe_iff_wsegEnd' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.wplanSafe_iff_wplanEnd' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.wplanEnd_mono_L' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.schreiner_le_ambient' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_le_of_le_ambient' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.rise_safe_anyGF' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.rise_end_le' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.tolGF_le_iff_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.schreiner_le_of_falling' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.bound_above_chord' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.departure_move_safe' depends on axioms: [propext, Classical.choice, Quot.sound]
'Deco.departure_move_safe_all' depends on axioms: [propext, Classical.choice, Quot.sound]
AUDIT_RC=0
```

