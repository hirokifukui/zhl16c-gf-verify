/-
  Deco/Descent.lean — descents and level stops below the ambient line.

  If the tissue starts at or below ambient pressure, the inspired pressure stays
  at or below ambient pressure, inspired pressure does not fall (R ≥ 0) and ambient
  pressure does not fall (w ≥ 0), then the tissue stays at or below ambient
  pressure throughout (`schreiner_le_ambient`). Consequently such a segment
  complies at every instant under ANY non-negative gradient-factor schedule,
  constant or time-varying (`rise_safe_anyGF`), and it ends at or below ambient
  (`rise_end_le`), so consecutive descents and stops chain. From surface
  equilibrium this covers the descent phase of every plan, with fixed or
  interpolated GF.
-/
import Deco.LHPlan

namespace Deco

noncomputable section

/-- Tissue stays at or below the (rising) ambient line `P0 + w t`. -/
theorem schreiner_le_ambient {k pi0 R p0 P0 w T : ℝ} (hk : 0 < k) (hR : 0 ≤ R)
    (hw : 0 ≤ w) (hp0 : p0 ≤ P0) (hpi0 : pi0 ≤ P0) (hpiT : pi0 + R * T ≤ P0 + w * T) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, schreiner k pi0 R p0 t ≤ P0 + w * t := by
  intro t ⟨ht0, htT⟩
  -- inspired ≤ ambient at time t (linear in t between the two endpoint inequalities)
  have hgap : 0 ≤ P0 + w * t - pi0 - R * t := by
    rcases eq_or_lt_of_le (ht0.trans htT) with hT0 | hTpos
    · have : t = 0 := le_antisymm (hT0 ▸ htT) ht0
      subst this; linarith
    · have h1 : 0 ≤ (P0 - pi0) * (T - t) := mul_nonneg (by linarith) (by linarith)
      have h2 : 0 ≤ (P0 + w * T - pi0 - R * T) * t := mul_nonneg (by linarith) ht0
      have key : (P0 + w * t - pi0 - R * t) * T = (P0 - pi0) * (T - t)
          + (P0 + w * T - pi0 - R * T) * t := by ring
      by_contra hneg
      replace hneg := lt_of_not_ge hneg
      have : (P0 + w * t - pi0 - R * t) * T < 0 := mul_neg_of_neg_of_pos hneg hTpos
      linarith
  set α := P0 - pi0 + R / k with hα
  set β := w - R with hβ
  set γ := pi0 - p0 - R / k with hγ
  have hRk : 0 ≤ R / k := div_nonneg hR hk.le
  have hab : 0 ≤ α + β * t := by simp only [hα, hβ]; nlinarith
  have hE : 1 + k * t ≤ Real.exp (k * t) := by
    have := Real.add_one_le_exp (k * t); linarith
  have hEpos : 0 < Real.exp (k * t) := Real.exp_pos _
  have hprod : Real.exp (-(k * t)) * Real.exp (k * t) = 1 := by
    rw [← Real.exp_add]; simp
  -- D(t) = α + β t + γ e^{-kt}
  have hD : P0 + w * t - schreiner k pi0 R p0 t = α + β * t + γ * Real.exp (-(k * t)) := by
    simp only [schreiner, hα, hβ, hγ]; field_simp; ring
  -- e^{kt} D(t) ≥ (1 + k t)(α + β t) + γ ≥ α + γ = P0 - p0 ≥ 0
  have hlin : 0 ≤ β + k * α + k * β * t := by
    have : β + k * α + k * β * t = w + k * (P0 + w * t - pi0 - R * t) := by
      simp only [hα, hβ]; field_simp; ring
    rw [this]; exact add_nonneg hw (mul_nonneg hk.le hgap)
  have hmain : 0 ≤ Real.exp (k * t) * (α + β * t + γ * Real.exp (-(k * t))) := by
    have e1 : Real.exp (k * t) * (α + β * t + γ * Real.exp (-(k * t)))
        = Real.exp (k * t) * (α + β * t) + γ := by
      rw [mul_add, mul_comm (Real.exp (k * t)) (γ * _), mul_assoc, mul_comm (Real.exp _) _, hprod]
      ring
    rw [e1]
    have e2 : (1 + k * t) * (α + β * t) ≤ Real.exp (k * t) * (α + β * t) :=
      mul_le_mul_of_nonneg_right hE hab
    have e3 : α + γ = P0 - p0 := by simp only [hα, hγ]; ring
    nlinarith [mul_nonneg ht0 hlin]
  have : 0 ≤ α + β * t + γ * Real.exp (-(k * t)) :=
    nonneg_of_mul_nonneg_right hmain hEpos
  linarith

/-- If tissue pressure is at or below a non-negative ambient pressure, the
    tolerated ambient pressure is at or below ambient for every GF `g ≥ 0`. -/
theorem tolGF_le_of_le_ambient {a b g p A : ℝ} (ha : 0 ≤ a) (hb0 : 0 < b) (hb1 : b ≤ 1)
    (hg : 0 ≤ g) (hA : 0 ≤ A) (hp : p ≤ A) : tolGF a b g p ≤ A := by
  unfold tolGF
  have hD := denom_pos hb0 hb1 hg
  rw [div_le_iff₀ hD, denom_eq]
  have hc := c_nonneg hb0 hb1
  nlinarith [mul_nonneg hg ha, mul_nonneg hA (mul_nonneg hg hc)]

/-- A descent or level stop (ambient `P0 + w t`, w ≥ 0; inspired `pi0 + R t`,
    R ≥ 0, never above ambient) started from tissue at or below ambient complies
    at every instant with any non-negative GF schedule `gf`, in every compartment. -/
theorem rise_safe_anyGF (c : Comp) (hc : c.WF) {pi0 R P0 w T : ℝ} {P : Fin 16 → ℝ}
    {gf : ℝ → ℝ} (hgf : ∀ t ∈ Set.Icc (0 : ℝ) T, 0 ≤ gf t) (hR : 0 ≤ R) (hw : 0 ≤ w)
    (hP0 : 0 ≤ P0) (hP : ∀ i, P i ≤ P0) (hpi0 : pi0 ≤ P0)
    (hpiT : pi0 + R * T ≤ P0 + w * T) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, ∀ i,
      tolGF (c.a i) (c.b i) (gf t) (schreiner (c.k i) pi0 R (P i) t) ≤ P0 + w * t := by
  intro t ht i
  exact tolGF_le_of_le_ambient (hc.a_nn i) (hc.b_pos i) (hc.b_le i) (hgf t ht)
    (by nlinarith [ht.1]) (schreiner_le_ambient (hc.k_pos i) hR hw (hP i) hpi0 hpiT t ht)

/-- Such a segment ends with every tissue at or below ambient, so descents and
    stops chain. -/
theorem rise_end_le (c : Comp) (hc : c.WF) {pi0 R P0 w T : ℝ} {P : Fin 16 → ℝ}
    (hT : 0 ≤ T) (hR : 0 ≤ R) (hw : 0 ≤ w) (hP : ∀ i, P i ≤ P0) (hpi0 : pi0 ≤ P0)
    (hpiT : pi0 + R * T ≤ P0 + w * T) :
    ∀ i, schreiner (c.k i) pi0 R (P i) T ≤ P0 + w * T := fun i =>
  schreiner_le_ambient (hc.k_pos i) hR hw (hP i) hpi0 hpiT T ⟨hT, le_rfl⟩

end

end Deco
