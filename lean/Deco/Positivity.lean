/-
  Deco/Positivity.lean — tissue pressure stays non-negative under the
  Schreiner update; discharges the `hP` hypothesis of `interp_safe_of_fixed`.
-/
import Deco.Decide

namespace Deco

noncomputable section

theorem schreiner_nonneg {k pi0 R p0 t : ℝ} (hk : 0 < k) (ht : 0 ≤ t)
    (hp0 : 0 ≤ p0) (hpi0 : 0 ≤ pi0) (hpit : 0 ≤ pi0 + R * t) :
    0 ≤ schreiner k pi0 R p0 t := by
  set E := Real.exp (-(k * t)) with hE
  have hE0 : 0 < E := Real.exp_pos _
  have hE1 : E ≤ 1 := exp_le_one_of hk.le ht
  have hlin : 1 - k * t ≤ E := by
    have := Real.add_one_le_exp (-(k * t)); rw [← hE] at this; linarith
  have hprod : (1 + k * t) * E ≤ 1 := by
    have h1 := Real.add_one_le_exp (k * t)
    have h2 := mul_le_mul_of_nonneg_right h1 hE0.le
    rw [hE, ← Real.exp_add, show k * t + -(k * t) = 0 by ring, Real.exp_zero] at h2
    linarith
  have key : k * schreiner k pi0 R p0 t
      = k * p0 * E + k * pi0 * (1 - E) + k * R * t - R * (1 - E) := by
    unfold schreiner
    rw [← hE]
    field_simp
    ring
  have hkS : 0 ≤ k * schreiner k pi0 R p0 t := by
    rw [key]
    have a1 : 0 ≤ k * p0 * E := mul_nonneg (mul_nonneg hk.le hp0) hE0.le
    rcases le_total R 0 with hR | hR
    · have a2 : 0 ≤ k * (pi0 + R * t) * (1 - E) :=
        mul_nonneg (mul_nonneg hk.le hpit) (by linarith)
      have a3 : 0 ≤ R * ((1 + k * t) * E - 1) :=
        mul_nonneg_of_nonpos_of_nonpos hR (by linarith)
      nlinarith [a1, a2, a3]
    · have a2 : 0 ≤ k * pi0 * (1 - E) := mul_nonneg (mul_nonneg hk.le hpi0) (by linarith)
      have a3 : 0 ≤ R * (k * t - (1 - E)) := mul_nonneg hR (by linarith)
      nlinarith [a1, a2, a3]
  by_contra h
  push Not at h
  nlinarith [mul_neg_of_pos_of_neg hk h]

/-- GF interpolation, unconditional form: only physical sign conditions remain. -/
theorem interp_safe {k pi0 R p0 a b g0 g1 P0 v T : ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (ha : 0 ≤ a) (hg0 : 0 ≤ g0) (hg1 : 0 ≤ g1)
    (hp0 : 0 ≤ p0) (hpi0 : 0 ≤ pi0) (hpiT : 0 ≤ pi0 + R * T)
    (hfix : ∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 R p0 a b g0 P0 v t ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, marginInterp k pi0 R p0 a b g0 g1 P0 v t ≤ 0 := by
  apply interp_safe_of_fixed hb0 hb1 ha hg0 hg1 _ hfix
  intro t ⟨ht0, htT⟩
  apply schreiner_nonneg hk ht0 hp0 hpi0
  rcases le_total 0 R with hR | hR
  · nlinarith [mul_nonneg hR ht0]
  · nlinarith [mul_le_mul_of_nonpos_left htT hR]

/-- GF schedule of any shape (e.g. GF_low clamped below the first stop, then
    linear to GF_high), as long as it never drops below its segment-start value. -/
def marginG (k pi0 R p0 a b P0 v : ℝ) (gf : ℝ → ℝ) (t : ℝ) : ℝ :=
  tolGF a b (gf t) (schreiner k pi0 R p0 t) - (P0 - v * t)

theorem gf_schedule_safe {k pi0 R p0 a b P0 v T : ℝ} {gf : ℝ → ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (ha : 0 ≤ a)
    (hg0 : 0 ≤ gf 0) (hmono : ∀ t ∈ Set.Icc (0 : ℝ) T, gf 0 ≤ gf t)
    (hp0 : 0 ≤ p0) (hpi0 : 0 ≤ pi0) (hpiT : 0 ≤ pi0 + R * T)
    (hfix : ∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 R p0 a b (gf 0) P0 v t ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, marginG k pi0 R p0 a b P0 v gf t ≤ 0 := by
  intro t ht
  have hP : 0 ≤ schreiner k pi0 R p0 t := by
    apply schreiner_nonneg hk ht.1 hp0 hpi0
    rcases le_total 0 R with hR | hR
    · nlinarith [mul_nonneg hR ht.1]
    · nlinarith [mul_le_mul_of_nonpos_left ht.2 hR]
  have := tolGF_antitone_g hb0 hb1 ha hP hg0 (hmono t ht)
  have hf := hfix t ht
  unfold marginG
  unfold margin at hf
  linarith

end

end Deco
