/-
  Deco/Trimix.lean — sound segment check for N2+He mixtures.
  (1) Replacing the He fraction by a lower bound is conservative
      (a_He ≥ a_N2, b_He ≤ b_N2 for every ZHL-16C compartment).
  (2) Each exponential term has an affine upper bound on a sub-interval
      (chord if convex, tangent if concave); the resulting affine bound is
      decided by its two endpoints.
-/
import Deco.Plan

namespace Deco

noncomputable section

/-- Monotonicity of the tolerated pressure in (a, b): larger `a`, smaller `b`
    is more conservative, provided the numerator at the conservative pair is ≥ 0. -/
theorem tolGF_mono_ab {a1 a2 b1 b2 g p : ℝ} (ha : a1 ≤ a2) (hb : b2 ≤ b1)
    (hb2 : 0 < b2) (hb1 : b1 ≤ 1) (hg : 0 ≤ g) (hnum : 0 ≤ p - a1 * g) :
    tolGF a2 b2 g p ≤ tolGF a1 b1 g p := by
  have hD2 := denom_pos hb2 (hb.trans hb1) hg
  have hD1 := denom_pos (hb2.trans_le hb) hb1 hg
  have hDD : g / b1 + 1 - g ≤ g / b2 + 1 - g := by
    have : g / b1 ≤ g / b2 := div_le_div_of_nonneg_left hg hb2 hb
    linarith
  unfold tolGF
  calc (p - a2 * g) / (g / b2 + 1 - g)
      ≤ (p - a1 * g) / (g / b2 + 1 - g) :=
        div_le_div_of_nonneg_right (by nlinarith) hD2.le
    _ ≤ (p - a1 * g) / (g / b1 + 1 - g) :=
        div_le_div_of_nonneg_left hnum hD1 hDD

/-- A compartment with negative numerator imposes no ceiling. -/
theorem tolGF_neg {a b g p : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g)
    (hnum : p - a * g < 0) : tolGF a b g p < 0 := by
  unfold tolGF
  exact div_neg_of_neg_of_pos hnum (denom_pos hb0 hb1 hg)

/-- Mixed coefficients as functions of the He fraction `r`. -/
def amix (aN aH r : ℝ) : ℝ := aN + (aH - aN) * r
def bmix (bN bH r : ℝ) : ℝ := bN + (bH - bN) * r

/-- The pressure-weighted average equals `amix` at `r = PH / (PN + PH)`. -/
theorem amix_weighted {aN aH PN PH : ℝ} (hP : PN + PH ≠ 0) :
    (aN * PN + aH * PH) / (PN + PH) = amix aN aH (PH / (PN + PH)) := by
  unfold amix
  field_simp
  ring

/-- Conservative replacement of the He fraction by a lower bound `r0 ≤ r`.
    Margin version: the bound being ≤ 0 implies the exact margin is ≤ 0. -/
theorem mix_conservative {aN aH bN bH g p amb r0 r : ℝ}
    (haNH : aN ≤ aH) (hbNH : bH ≤ bN) (hbH : 0 < bH) (hbN1 : bN ≤ 1)
    (hr0 : 0 ≤ r0) (hr : r0 ≤ r) (hr1 : r ≤ 1) (hg : 0 ≤ g) (hamb : 0 ≤ amb)
    (hbound : tolGF (amix aN aH r0) (bmix bN bH r0) g p - amb ≤ 0) :
    tolGF (amix aN aH r) (bmix bN bH r) g p - amb ≤ 0 := by
  have ha : amix aN aH r0 ≤ amix aN aH r := by
    unfold amix; nlinarith [mul_le_mul_of_nonneg_left hr (sub_nonneg.mpr haNH)]
  have hb : bmix bN bH r ≤ bmix bN bH r0 := by
    unfold bmix; nlinarith [mul_le_mul_of_nonpos_left hr (sub_nonpos.mpr hbNH)]
  have hbr : 0 < bmix bN bH r := by
    unfold bmix; nlinarith [mul_le_mul_of_nonpos_left hr1 (sub_nonpos.mpr hbNH)]
  have hbr0 : bmix bN bH r0 ≤ 1 := by
    unfold bmix; nlinarith [mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr hbNH) hr0]
  rcases le_or_gt 0 (p - amix aN aH r0 * g) with hnum | hnum
  · have := tolGF_mono_ab ha hb hbr hbr0 hg hnum
    linarith
  · have hnum' : p - amix aN aH r * g < 0 := by nlinarith [mul_le_mul_of_nonneg_right ha hg]
    have := tolGF_neg hbr (hb.trans hbr0) hg hnum'
    linarith

/-- Chord bound for a convex exponential term on `[t0, t1]`. -/
theorem exp_chord {k t0 t1 t : ℝ} (h01 : t0 < t1) (ht0 : t0 ≤ t) (ht1 : t ≤ t1) :
    Real.exp (-(k * t)) ≤ Real.exp (-(k * t0)) +
      (Real.exp (-(k * t1)) - Real.exp (-(k * t0))) * ((t - t0) / (t1 - t0)) := by
  set s := (t - t0) / (t1 - t0) with hs
  have hpos : 0 < t1 - t0 := by linarith
  have hs0 : 0 ≤ s := div_nonneg (by linarith) hpos.le
  have hs1 : s ≤ 1 := (div_le_one hpos).mpr (by linarith)
  have hc := convexOn_exp.2 (Set.mem_univ (-(k * t0))) (Set.mem_univ (-(k * t1)))
    (by linarith : (0 : ℝ) ≤ 1 - s) hs0 (by ring)
  simp only [smul_eq_mul] at hc
  have harg : (1 - s) * -(k * t0) + s * -(k * t1) = -(k * t) := by
    rw [hs]; field_simp; ring
  rw [harg] at hc
  linarith

/-- Tangent bound for a concave exponential term (`c ≤ 0`), valid for all `t`. -/
theorem exp_tangent_neg {c k m t : ℝ} (hc : c ≤ 0) :
    c * Real.exp (-(k * t)) ≤ c * (Real.exp (-(k * m)) * (1 - k * (t - m))) := by
  have hx := Real.add_one_le_exp (-(k * t) - -(k * m))
  have hE := Real.exp_pos (-(k * m))
  have key : Real.exp (-(k * m)) * (1 - k * (t - m)) ≤ Real.exp (-(k * t)) := by
    have h := mul_le_mul_of_nonneg_left hx hE.le
    rw [← Real.exp_add, show -(k * m) + (-(k * t) - -(k * m)) = -(k * t) by ring] at h
    nlinarith [h]
  exact mul_le_mul_of_nonpos_left key hc

/-- An affine function ≤ 0 at both ends of an interval is ≤ 0 on it. -/
theorem affine_le_zero {p q t0 t1 t : ℝ} (ht0 : t0 ≤ t) (ht1 : t ≤ t1)
    (h0 : p + q * t0 ≤ 0) (h1 : p + q * t1 ≤ 0) : p + q * t ≤ 0 := by
  rcases le_total 0 q with hq | hq
  · nlinarith [mul_le_mul_of_nonneg_left ht1 hq]
  · nlinarith [mul_le_mul_of_nonpos_left ht0 hq]

/-- Two-exponential margin: given affine upper bounds for both exponential
    terms on `[t0,t1]`, the endpoint check of the summed affine bound is sound. -/
theorem twoexp_safe {α β c1 k1 c2 k2 p1 q1 p2 q2 t0 t1 : ℝ}
    (hb1 : ∀ t ∈ Set.Icc t0 t1, c1 * Real.exp (-(k1 * t)) ≤ p1 + q1 * t)
    (hb2 : ∀ t ∈ Set.Icc t0 t1, c2 * Real.exp (-(k2 * t)) ≤ p2 + q2 * t)
    (h0 : (α + p1 + p2) + (β + q1 + q2) * t0 ≤ 0)
    (h1 : (α + p1 + p2) + (β + q1 + q2) * t1 ≤ 0) :
    ∀ t ∈ Set.Icc t0 t1,
      α + β * t + c1 * Real.exp (-(k1 * t)) + c2 * Real.exp (-(k2 * t)) ≤ 0 := by
  intro t ht
  have := affine_le_zero ht.1 ht.2 h0 h1
  have e1 := hb1 t ht
  have e2 := hb2 t ht
  nlinarith

/-- The chord is an affine bound (for `c ≥ 0`). -/
theorem chord_affine {c k t0 t1 : ℝ} (hc : 0 ≤ c) (h01 : t0 < t1) :
    ∀ t ∈ Set.Icc t0 t1, c * Real.exp (-(k * t)) ≤
      (c * Real.exp (-(k * t0)) - c * (Real.exp (-(k * t1)) - Real.exp (-(k * t0))) * t0 / (t1 - t0))
      + (c * (Real.exp (-(k * t1)) - Real.exp (-(k * t0))) / (t1 - t0)) * t := by
  intro t ht
  have h := mul_le_mul_of_nonneg_left (exp_chord (k := k) h01 ht.1 ht.2) hc
  have hpos : t1 - t0 ≠ 0 := by linarith
  have : c * (Real.exp (-(k * t0)) +
      (Real.exp (-(k * t1)) - Real.exp (-(k * t0))) * ((t - t0) / (t1 - t0))) =
      (c * Real.exp (-(k * t0)) - c * (Real.exp (-(k * t1)) - Real.exp (-(k * t0))) * t0 / (t1 - t0))
      + (c * (Real.exp (-(k * t1)) - Real.exp (-(k * t0))) / (t1 - t0)) * t := by
    field_simp; ring
  linarith

/-- The tangent is an affine bound (for `c ≤ 0`). -/
theorem tangent_affine {c k m : ℝ} (hc : c ≤ 0) (t0 t1 : ℝ) :
    ∀ t ∈ Set.Icc t0 t1, c * Real.exp (-(k * t)) ≤
      (c * Real.exp (-(k * m)) * (1 + k * m)) + (-(c * Real.exp (-(k * m)) * k)) * t := by
  intro t _
  have h := exp_tangent_neg (k := k) (m := m) (t := t) hc
  nlinarith [h]

end

end Deco
