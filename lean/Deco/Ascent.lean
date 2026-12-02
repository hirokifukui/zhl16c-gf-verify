/-
  Deco/Ascent.lean — T7 (Schreiner solves the linear-inspired ODE) and
  T8 (constant-rate segment safety: when endpoint checks are sound).
-/
import Deco.Core

namespace Deco

noncomputable section

/-- Schreiner equation: inspired pressure `pi0 + R t`, initial tissue `p0`. -/
def schreiner (k pi0 R p0 t : ℝ) : ℝ :=
  pi0 + R * (t - 1 / k) - (pi0 - p0 - R / k) * Real.exp (-(k * t))

theorem schreiner_zero (k pi0 R p0 : ℝ) : schreiner k pi0 R p0 0 = p0 := by
  simp only [schreiner, mul_zero, neg_zero, Real.exp_zero]
  ring

/-- With constant inspired pressure, Schreiner reduces to Haldane. -/
theorem schreiner_R0 (k pi0 p0 t : ℝ) : schreiner k pi0 0 p0 t = haldane k t pi0 p0 := by
  unfold schreiner haldane
  ring

/-- T7: Schreiner solves `P' = k (pi0 + R t - P)`. -/
theorem schreiner_hasDerivAt {k : ℝ} (hk : k ≠ 0) (pi0 R p0 t : ℝ) :
    HasDerivAt (fun s => schreiner k pi0 R p0 s)
      (k * (pi0 + R * t - schreiner k pi0 R p0 t)) t := by
  have h1 : HasDerivAt (fun s => -(k * s)) (-k) t := by
    simpa [neg_mul] using (hasDerivAt_id t).const_mul (-k)
  have h2 := h1.exp
  have h3 : HasDerivAt (fun s => R * (s - 1 / k)) R t := by
    simpa using ((hasDerivAt_id t).sub_const (1 / k)).const_mul R
  have h4 := (h3.const_add pi0).sub (h2.const_mul (pi0 - p0 - R / k))
  convert h4 using 1
  unfold schreiner
  field_simp
  ring

/-- Convexity bound: `α + β t + γ e^{-kt}` with `γ ≥ 0` is ≤ 0 on `[0,T]`
    as soon as it is ≤ 0 at both endpoints. -/
theorem affexp_le_zero {α β γ k T t : ℝ} (hγ : 0 ≤ γ) (ht0 : 0 ≤ t) (htT : t ≤ T)
    (h0 : α + β * 0 + γ * Real.exp (-(k * 0)) ≤ 0)
    (h1 : α + β * T + γ * Real.exp (-(k * T)) ≤ 0) :
    α + β * t + γ * Real.exp (-(k * t)) ≤ 0 := by
  simp only [mul_zero, neg_zero, Real.exp_zero, add_zero, mul_one] at h0
  rcases eq_or_lt_of_le (ht0.trans htT) with hT | hT
  · have : t = 0 := by linarith
    subst this
    simpa using h0
  set s := t / T with hs
  have hs0 : 0 ≤ s := div_nonneg ht0 hT.le
  have hs1 : s ≤ 1 := (div_le_one hT).mpr htT
  have hts : t = s * T := by rw [hs]; field_simp
  have hc := convexOn_exp.2 (Set.mem_univ (0 : ℝ)) (Set.mem_univ (-(k * T)))
    (by linarith : (0 : ℝ) ≤ 1 - s) hs0 (by ring)
  simp only [smul_eq_mul, mul_zero, zero_add, Real.exp_zero, mul_one] at hc
  have harg : s * -(k * T) = -(k * t) := by rw [hts]; ring
  rw [harg] at hc
  have hg := mul_le_mul_of_nonneg_left hc hγ
  have hA := mul_nonpos_of_nonneg_of_nonpos (by linarith : (0 : ℝ) ≤ 1 - s) h0
  have hB := mul_nonpos_of_nonneg_of_nonpos hs0 h1
  have hβ : β * t = β * (s * T) := by rw [← hts]
  linarith

/-- Margin of one compartment during a constant-rate segment:
    tolerated ambient minus actual ambient `P0 - v t`. -/
def margin (k pi0 R p0 a b g P0 v t : ℝ) : ℝ :=
  tolGF a b g (schreiner k pi0 R p0 t) - (P0 - v * t)

theorem margin_form {k pi0 R p0 a b g P0 v : ℝ} (hk : k ≠ 0) (hD : g / b + 1 - g ≠ 0)
    (t : ℝ) :
    margin k pi0 R p0 a b g P0 v t =
      ((pi0 - R / k - a * g) / (g / b + 1 - g) - P0)
      + (R / (g / b + 1 - g) + v) * t
      + (-(pi0 - p0 - R / k) / (g / b + 1 - g)) * Real.exp (-(k * t)) := by
  unfold margin tolGF schreiner
  field_simp
  ring

/-- T8 (sound case): if the tissue at segment start satisfies `p0 ≥ pi0 - R/k`
    (for ascent `R = -f v < 0`, i.e. `p0 ≥ pi0 + f v / k`), then checking the
    margin at the two endpoints of the segment suffices. -/
theorem segment_safe {k pi0 R p0 a b g P0 v T : ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) (hoff : pi0 - R / k ≤ p0)
    (h0 : margin k pi0 R p0 a b g P0 v 0 ≤ 0)
    (h1 : margin k pi0 R p0 a b g P0 v T ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 R p0 a b g P0 v t ≤ 0 := by
  intro t ⟨ht0, htT⟩
  have hD := denom_pos hb0 hb1 hg
  rw [margin_form hk.ne' hD.ne'] at h0 h1 ⊢
  exact affexp_le_zero (div_nonneg (by linarith) hD.le) ht0 htT h0 h1

/-- Concave case: `γ ≤ 0` and the margin is non-decreasing at `T`
    (`β - k γ e^{-kT} ≥ 0`); then the endpoint `T` dominates `[.., T]`. -/
theorem affexp_le_zero_concave {α β γ k T t : ℝ} (hγ : γ ≤ 0) (htT : t ≤ T)
    (hd : 0 ≤ β - k * γ * Real.exp (-(k * T)))
    (h1 : α + β * T + γ * Real.exp (-(k * T)) ≤ 0) :
    α + β * t + γ * Real.exp (-(k * t)) ≤ 0 := by
  have hx := Real.add_one_le_exp (-(k * t) - -(k * T))
  have hE := Real.exp_pos (-(k * T))
  have key : Real.exp (-(k * T)) * (-(k * t) - -(k * T) + 1) ≤ Real.exp (-(k * t)) := by
    have h := mul_le_mul_of_nonneg_left hx hE.le
    rw [← Real.exp_add, show -(k * T) + (-(k * t) - -(k * T)) = -(k * t) by ring] at h
    exact h
  have hg := mul_le_mul_of_nonpos_left key hγ
  have hp := mul_nonneg (sub_nonneg.mpr htT) hd
  nlinarith [hg, hp, h1]

/-- T8 (mixed, per compartment): each compartment is either off-gassing enough
    (convex margin) or its margin is non-decreasing at the segment end.
    Then the two endpoint checks are sound. -/
theorem segment_safe_mixed {k pi0 R p0 a b g P0 v T : ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g)
    (hcase : pi0 - R / k ≤ p0 ∨
      (p0 ≤ pi0 - R / k ∧
        0 ≤ (R / (g / b + 1 - g) + v)
            - k * (-(pi0 - p0 - R / k) / (g / b + 1 - g)) * Real.exp (-(k * T))))
    (h0 : margin k pi0 R p0 a b g P0 v 0 ≤ 0)
    (h1 : margin k pi0 R p0 a b g P0 v T ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 R p0 a b g P0 v t ≤ 0 := by
  intro t ⟨ht0, htT⟩
  rcases hcase with hoff | ⟨hon, hd⟩
  · exact segment_safe hk hb0 hb1 hg hoff h0 h1 t ⟨ht0, htT⟩
  · have hD := denom_pos hb0 hb1 hg
    rw [margin_form hk.ne' hD.ne'] at h1 ⊢
    exact affexp_le_zero_concave (div_nonpos_of_nonpos_of_nonneg (by linarith) hD.le)
      htT hd h1

/-- T8 lifted to all 16 compartments. -/
theorem segment_safe_all {k pi0 R p0 a b : Fin 16 → ℝ} {g P0 v T : ℝ}
    (hk : ∀ i, 0 < k i) (hb0 : ∀ i, 0 < b i) (hb1 : ∀ i, b i ≤ 1) (hg : 0 ≤ g)
    (hoff : ∀ i, pi0 i - R i / k i ≤ p0 i)
    (h0 : ∀ i, margin (k i) (pi0 i) (R i) (p0 i) (a i) (b i) g P0 v 0 ≤ 0)
    (h1 : ∀ i, margin (k i) (pi0 i) (R i) (p0 i) (a i) (b i) g P0 v T ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, ∀ i,
      margin (k i) (pi0 i) (R i) (p0 i) (a i) (b i) g P0 v t ≤ 0 :=
  fun t ht i => segment_safe (hk i) (hb0 i) (hb1 i) hg (hoff i) (h0 i) (h1 i) t ht

end

end Deco
