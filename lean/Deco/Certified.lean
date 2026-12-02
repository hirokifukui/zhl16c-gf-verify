/-
  Deco/Certified.lean — the certified GF of a fixed plan.
  The set of gradient factors under which a fixed plan is safe is upward
  closed (planSafe_mono_g); its infimum is the plan's certified GF, and every
  GF strictly above it certifies the plan. This is what makes a bisection
  on the gradient factor well defined.
-/
import Deco.LinearGF

namespace Deco

noncomputable section

variable (c : Comp)

/-- Gradient factors (≥ 0) under which `plan` is safe from tissue state `P`. -/
def safeGFs (plan : List Seg) (P : Fin 16 → ℝ) : Set ℝ :=
  {g | 0 ≤ g ∧ planSafe c g plan P}

theorem safeGFs_upward (hc : c.WF) {plan : List Seg} (hs : ∀ s ∈ plan, s.Phys)
    {P : Fin 16 → ℝ} (hP : ∀ i, 0 ≤ P i) {g1 g2 : ℝ}
    (h1 : g1 ∈ safeGFs c plan P) (h12 : g1 ≤ g2) : g2 ∈ safeGFs c plan P :=
  ⟨h1.1.trans h12, planSafe_mono_g c hc h1.1 h12 plan hs P hP h1.2⟩

/-- The certified GF. -/
def certGF (plan : List Seg) (P : Fin 16 → ℝ) : ℝ := sInf (safeGFs c plan P)

theorem certGF_nonneg (plan : List Seg) (P : Fin 16 → ℝ) : 0 ≤ certGF c plan P := by
  unfold certGF
  rcases Set.eq_empty_or_nonempty (safeGFs c plan P) with h | h
  · rw [h, Real.sInf_empty]
  · exact le_csInf h (fun g hg => hg.1)

/-- Every GF strictly above the certified GF certifies the plan
    (provided some GF certifies it at all). -/
theorem safe_above_certGF (hc : c.WF) {plan : List Seg} (hs : ∀ s ∈ plan, s.Phys)
    {P : Fin 16 → ℝ} (hP : ∀ i, 0 ≤ P i) (hne : (safeGFs c plan P).Nonempty)
    {g : ℝ} (hg : certGF c plan P < g) : planSafe c g plan P := by
  obtain ⟨g1, hg1, hlt⟩ := exists_lt_of_csInf_lt hne hg
  exact (safeGFs_upward c hc hs hP hg1 hlt.le).2

/-- And no GF strictly below it does. -/
theorem unsafe_below_certGF {plan : List Seg} {P : Fin 16 → ℝ} {g : ℝ}
    (hg0 : 0 ≤ g) (hg : g < certGF c plan P) : ¬ planSafe c g plan P := by
  intro h
  have : certGF c plan P ≤ g := csInf_le ⟨0, fun x hx => hx.1⟩ ⟨hg0, h⟩
  linarith

end

end Deco
