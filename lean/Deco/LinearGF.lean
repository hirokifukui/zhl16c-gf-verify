/-
  Deco/LinearGF.lean — exact-endpoint, sound check of an ascent segment whose
  GF varies linearly in time (linear in depth). Clearing the positive
  denominator turns the margin into  q0 + q1 t + q2 t² + c e^{-kt}  with
  q2 = (1/b - 1)·gs·v ≥ 0 on an ascent, so the quadratic part is convex.
  Python counterpart: scripts/exactgf.py.
-/
import Deco.TrimixSeg
import Deco.Plan

namespace Deco

noncomputable section

/-- Clearing the denominator. -/
theorem tolGF_le_iff {a b g p A : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) :
    tolGF a b g p ≤ A ↔ p - a * g - (g / b + 1 - g) * A ≤ 0 := by
  have hD := denom_pos hb0 hb1 hg
  unfold tolGF
  rw [div_le_iff₀ hD]
  constructor <;> intro h <;> nlinarith

/-- A convex quadratic that is ≤ 0 at both ends of an interval is ≤ 0 on it. -/
theorem convex_quad_le_zero {q0 q1 q2 t0 t1 t : ℝ} (hq2 : 0 ≤ q2)
    (ht0 : t0 ≤ t) (ht1 : t ≤ t1)
    (h0 : q0 + q1 * t0 + q2 * t0 ^ 2 ≤ 0) (h1 : q0 + q1 * t1 + q2 * t1 ^ 2 ≤ 0) :
    q0 + q1 * t + q2 * t ^ 2 ≤ 0 := by
  rcases eq_or_lt_of_le (ht0.trans ht1) with h | h
  · have : t = t0 := by linarith
    subst this; exact h0
  -- q(t) ≤ chord value; chord ≤ 0
  have hpos : 0 < t1 - t0 := by linarith
  have hprod : 0 ≤ q2 * ((t - t0) * (t1 - t)) := mul_nonneg hq2 (mul_nonneg (by linarith) (by linarith))
  have hs0 : 0 ≤ (t - t0) / (t1 - t0) := div_nonneg (by linarith) hpos.le
  have hs1 : (t - t0) / (t1 - t0) ≤ 1 := (div_le_one hpos).mpr (by linarith)
  have hA := mul_nonpos_of_nonneg_of_nonpos (by linarith : (0:ℝ) ≤ 1 - (t - t0) / (t1 - t0)) h0
  have hB := mul_nonpos_of_nonneg_of_nonpos hs0 h1
  have key : q0 + q1 * t + q2 * t ^ 2 + q2 * ((t - t0) * (t1 - t)) =
      (1 - (t - t0) / (t1 - t0)) * (q0 + q1 * t0 + q2 * t0 ^ 2) +
      (t - t0) / (t1 - t0) * (q0 + q1 * t1 + q2 * t1 ^ 2) := by
    field_simp; ring
  linarith

/-- Quadratic-plus-exponential: with an affine upper bound for the exponential
    term on `[t0,t1]` and a convex quadratic part, the endpoint check of the
    bound is sound. -/
theorem quadexp_safe {q0 q1 q2 c k p q t0 t1 : ℝ} (hq2 : 0 ≤ q2)
    (hb : ∀ t ∈ Set.Icc t0 t1, c * Real.exp (-(k * t)) ≤ p + q * t)
    (h0 : (q0 + p) + (q1 + q) * t0 + q2 * t0 ^ 2 ≤ 0)
    (h1 : (q0 + p) + (q1 + q) * t1 + q2 * t1 ^ 2 ≤ 0) :
    ∀ t ∈ Set.Icc t0 t1, q0 + q1 * t + q2 * t ^ 2 + c * Real.exp (-(k * t)) ≤ 0 := by
  intro t ht
  have := convex_quad_le_zero hq2 ht.1 ht.2 h0 h1
  have := hb t ht
  nlinarith

/-- The cleared margin of one compartment on an ascent with linear GF has the
    quadratic-plus-exponential form, with an explicit, non-negative `q2`. -/
theorem cleared_margin_form {b c0 c1 c2 k a g0 gs A0 v t : ℝ} (hb : b ≠ 0) :
    (c0 + c1 * t + c2 * Real.exp (-(k * t))) - a * (g0 + gs * t)
      - ((g0 + gs * t) / b + 1 - (g0 + gs * t)) * (A0 - v * t)
    = (c0 - a * g0 - (1 + (1 / b - 1) * g0) * A0)
      + (c1 - a * gs + (1 + (1 / b - 1) * g0) * v - (1 / b - 1) * gs * A0) * t
      + ((1 / b - 1) * gs * v) * t ^ 2
      + c2 * Real.exp (-(k * t)) := by
  field_simp
  ring

theorem q2_nonneg {b gs v : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) (hgs : 0 ≤ gs) (hv : 0 ≤ v) :
    0 ≤ (1 / b - 1) * gs * v :=
  mul_nonneg (mul_nonneg (c_nonneg hb0 hb1) hgs) hv

/-- End-to-end, one compartment: tissue `P(t) = c0 + c1 t + c2 e^{-kt}`,
    GF `g0 + gs t` (non-decreasing on an ascent), ambient `A0 - v t`.
    If the affine-bounded, cleared margin passes the two endpoint checks,
    the tolerated pressure stays at or below ambient throughout `[t0,t1]`. -/
theorem linear_gf_segment_safe {a b c0 c1 c2 k g0 gs A0 v p q t0 t1 : ℝ}
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hgs : 0 ≤ gs) (hv : 0 ≤ v)
    (hg : ∀ t ∈ Set.Icc t0 t1, 0 ≤ g0 + gs * t)
    (hbound : ∀ t ∈ Set.Icc t0 t1, c2 * Real.exp (-(k * t)) ≤ p + q * t)
    (h0 : ((c0 - a * g0 - (1 + (1 / b - 1) * g0) * A0) + p)
          + ((c1 - a * gs + (1 + (1 / b - 1) * g0) * v - (1 / b - 1) * gs * A0) + q) * t0
          + ((1 / b - 1) * gs * v) * t0 ^ 2 ≤ 0)
    (h1 : ((c0 - a * g0 - (1 + (1 / b - 1) * g0) * A0) + p)
          + ((c1 - a * gs + (1 + (1 / b - 1) * g0) * v - (1 / b - 1) * gs * A0) + q) * t1
          + ((1 / b - 1) * gs * v) * t1 ^ 2 ≤ 0) :
    ∀ t ∈ Set.Icc t0 t1,
      tolGF a b (g0 + gs * t) (c0 + c1 * t + c2 * Real.exp (-(k * t))) ≤ A0 - v * t := by
  intro t ht
  rw [tolGF_le_iff hb0 hb1 (hg t ht), cleared_margin_form hb0.ne']
  exact quadexp_safe (q2_nonneg hb0 hb1 hgs hv) hbound h0 h1 t ht

end

end Deco
