/-
  Deco/LHPlan.lean — whole-plan characterisation of compliance with a
  GF_low/GF_high pair (L, H) for a fixed anchor.

  Each ascent or stop segment carries endpoint weights `u0 ≤ u1` in [0,1]
  (fixed by the anchor and the depths, not by L and H). The GF moves linearly
  in time from `(1-u0) L + u0 H` to `(1-u1) L + u1 H` (constant if u0 = u1).
  If every segment with u0 < u1 satisfies the ascent-rate condition in every
  compartment, the plan complies at (L, H), 0 ≤ L ≤ H, at every instant iff
  every compartment satisfies ρ ≤ (1-u) L + u H at both endpoints of every
  segment (`wplanSafe_iff_wplanEnd`). The right-hand side is a finite
  conjunction of linear inequalities in (L, H): an intersection of half-planes.
  Descents are not covered (paper barrier argument in the manuscript).
-/
import Deco.MaxGF

namespace Deco

noncomputable section

/-- GF at endpoint weight `u` for the setting (L, H). -/
def gfAt (L H u : ℝ) : ℝ := (1 - u) * L + u * H

/-- A segment with endpoint weights of the GF interpolation. -/
structure WSeg where
  s : Seg
  u0 : ℝ
  u1 : ℝ

/-- Slope in time of the GF on a weighted segment. -/
def WSeg.slope (w : WSeg) (L H : ℝ) : ℝ := (w.u1 - w.u0) * (H - L) / w.s.T

variable (c : Comp)

def wsegSafe (L H : ℝ) (w : WSeg) (P : Fin 16 → ℝ) : Prop :=
  ∀ t ∈ Set.Icc (0 : ℝ) w.s.T, ∀ i,
    tolGF (c.a i) (c.b i) (gfAt L H w.u0 + w.slope L H * t)
      (schreiner (c.k i) w.s.pi0 w.s.R (P i) t) ≤ w.s.P0 - w.s.v * t

def wsegEnd (L H : ℝ) (w : WSeg) (P : Fin 16 → ℝ) : Prop :=
  ∀ i,
    rho (c.a i) (c.b i) (schreiner (c.k i) w.s.pi0 w.s.R (P i) 0) (w.s.P0 - w.s.v * 0)
        ≤ gfAt L H w.u0 ∧
    rho (c.a i) (c.b i) (schreiner (c.k i) w.s.pi0 w.s.R (P i) w.s.T) (w.s.P0 - w.s.v * w.s.T)
        ≤ gfAt L H w.u1

def wplanSafe (L H : ℝ) : List WSeg → (Fin 16 → ℝ) → Prop
  | [], _ => True
  | w :: rest, P => wsegSafe c L H w P ∧ wplanSafe L H rest (step c w.s P)

def wplanEnd (L H : ℝ) : List WSeg → (Fin 16 → ℝ) → Prop
  | [], _ => True
  | w :: rest, P => wsegEnd c L H w P ∧ wplanEnd L H rest (step c w.s P)

/-- Admissible weighted segment: physical ascent or stop, weights ordered in
    [0,1], and either a constant GF or the rate condition in every compartment. -/
def WSeg.Good (w : WSeg) : Prop :=
  w.s.Asc ∧ 0 ≤ w.u0 ∧ w.u0 ≤ w.u1 ∧ w.u1 ≤ 1 ∧
  (w.u0 = w.u1 ∨ (0 < w.s.T ∧
    ∀ i, c.k i * (c.a i + (1 / c.b i - 1) * w.s.P0) ≤ 2 * (1 / c.b i - 1) * w.s.v))

lemma gfAt_nonneg {L H u : ℝ} (hL : 0 ≤ L) (hLH : L ≤ H) (hu0 : 0 ≤ u) (hu1 : u ≤ 1) :
    0 ≤ gfAt L H u := by
  unfold gfAt; nlinarith [mul_nonneg (sub_nonneg.mpr hu1) hL, mul_nonneg hu0 (hL.trans hLH)]

/-- One compartment of a weighted segment. -/
theorem wseg_comp_iff {k a b f v pi0 p0 P0 T L H u0 u1 : ℝ} (hk : 0 < k) (ha : 0 < a)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hf0 : 0 ≤ f) (hf1 : f ≤ 1) (hv : 0 ≤ v) (hT : 0 ≤ T)
    (hAT : 0 ≤ P0 - v * T) (hL : 0 ≤ L) (hLH : L ≤ H) (hu0 : 0 ≤ u0) (hu01 : u0 ≤ u1)
    (hu1 : u1 ≤ 1)
    (hcase : u0 = u1 ∨ (0 < T ∧ k * (a + (1 / b - 1) * P0) ≤ 2 * (1 / b - 1) * v)) :
    (∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF a b (gfAt L H u0 + (u1 - u0) * (H - L) / T * t)
        (schreiner k pi0 (-(f * v)) p0 t) ≤ P0 - v * t) ↔
    (rho a b (schreiner k pi0 (-(f * v)) p0 0) (P0 - v * 0) ≤ gfAt L H u0 ∧
     rho a b (schreiner k pi0 (-(f * v)) p0 T) (P0 - v * T) ≤ gfAt L H u1) := by
  have hg0 : 0 ≤ gfAt L H u0 := gfAt_nonneg hL hLH hu0 (hu01.trans hu1)
  rcases hcase with h | ⟨hTpos, hrate⟩
  · subst h
    have key := physical_segment_iff_rho hk ha hb0 hb1 hg0 hf0 hf1 hv hT hAT
      (pi0 := pi0) (p0 := p0)
    simp only [margin, sub_nonpos] at key
    simp only [sub_self, zero_mul, zero_div, add_zero]
    exact key
  · set c0 := pi0 - (-(f * v)) / k with hc0
    set c2 := -(pi0 - p0 - (-(f * v)) / k) with hc2
    have hform : ∀ t, schreiner k pi0 (-(f * v)) p0 t
        = c0 + -(f * v) * t + c2 * Real.exp (-(k * t)) := by
      intro t; simp only [schreiner, hc0, hc2]; ring
    have hgs : 0 ≤ (u1 - u0) * (H - L) / T :=
      div_nonneg (mul_nonneg (by linarith) (by linarith)) hTpos.le
    have hend : gfAt L H u0 + (u1 - u0) * (H - L) / T * T = gfAt L H u1 := by
      unfold gfAt; field_simp; ring
    have key := linear_gf_segment_iff_rho hk ha hb0 hb1 hf1 hv hg0 hgs hrate hT hAT
      (c0 := c0) (c2 := c2)
    rw [hend] at key
    simp only [hform]
    simpa only [mul_zero, add_zero] using key

/-- One weighted segment, all 16 compartments. -/
theorem wsegSafe_iff_wsegEnd (hc : c.WF) (ha : ∀ i, 0 < c.a i) {L H : ℝ} (hL : 0 ≤ L)
    (hLH : L ≤ H) {w : WSeg} (hw : w.Good c) (P : Fin 16 → ℝ) :
    wsegSafe c L H w P ↔ wsegEnd c L H w P := by
  obtain ⟨⟨f, hf0, hf1, hR, hv, hT, hAT⟩, hu0, hu01, hu1, hcase⟩ := hw
  unfold wsegSafe wsegEnd WSeg.slope
  rw [hR]
  constructor
  · intro h i
    have hci : w.u0 = w.u1 ∨ (0 < w.s.T ∧
        c.k i * (c.a i + (1 / c.b i - 1) * w.s.P0) ≤ 2 * (1 / c.b i - 1) * w.s.v) := by
      rcases hcase with h' | ⟨h1, h2⟩
      · exact Or.inl h'
      · exact Or.inr ⟨h1, h2 i⟩
    exact (wseg_comp_iff (hc.k_pos i) (ha i) (hc.b_pos i) (hc.b_le i) hf0 hf1 hv hT hAT
      hL hLH hu0 hu01 hu1 hci (pi0 := w.s.pi0) (p0 := P i)).mp (fun t ht => h t ht i)
  · intro h t ht i
    have hci : w.u0 = w.u1 ∨ (0 < w.s.T ∧
        c.k i * (c.a i + (1 / c.b i - 1) * w.s.P0) ≤ 2 * (1 / c.b i - 1) * w.s.v) := by
      rcases hcase with h' | ⟨h1, h2⟩
      · exact Or.inl h'
      · exact Or.inr ⟨h1, h2 i⟩
    exact (wseg_comp_iff (hc.k_pos i) (ha i) (hc.b_pos i) (hc.b_le i) hf0 hf1 hv hT hAT
      hL hLH hu0 hu01 hu1 hci (pi0 := w.s.pi0) (p0 := P i)).mpr (h i) t ht

/-- Whole plan, fixed anchor: compliance at (L, H), 0 ≤ L ≤ H, at every instant
    is equivalent to the finite family of endpoint inequalities
    ρ ≤ (1-u) L + u H over all segments and compartments. -/
theorem wplanSafe_iff_wplanEnd (hc : c.WF) (ha : ∀ i, 0 < c.a i) {L H : ℝ} (hL : 0 ≤ L)
    (hLH : L ≤ H) :
    ∀ (plan : List WSeg), (∀ w ∈ plan, w.Good c) →
      ∀ P, wplanSafe c L H plan P ↔ wplanEnd c L H plan P
  | [], _, _ => Iff.rfl
  | w :: rest, hw, P => by
    simp only [wplanSafe, wplanEnd]
    rw [wsegSafe_iff_wsegEnd c hc ha hL hLH (hw w (List.mem_cons_self ..)) P,
      wplanSafe_iff_wplanEnd hc ha hL hLH rest
        (fun w' hw' => hw w' (List.mem_cons_of_mem _ hw'))]

/-- Raising GF_low with GF_high fixed relaxes every endpoint inequality
    (its weight 1 - u is non-negative). -/
theorem wplanEnd_mono_L {L L' H : ℝ} (hLL : L ≤ L') :
    ∀ (plan : List WSeg), (∀ w ∈ plan, w.Good c) →
      ∀ P, wplanEnd c L H plan P → wplanEnd c L' H plan P
  | [], _, _, _ => trivial
  | w :: rest, hw, P, ⟨h0, hrest⟩ => by
    obtain ⟨_, hu0, hu01, hu1, _⟩ := hw w (List.mem_cons_self ..)
    refine ⟨fun i => ?_, wplanEnd_mono_L hLL rest
      (fun w' hw' => hw w' (List.mem_cons_of_mem _ hw')) _ hrest⟩
    obtain ⟨a0, a1⟩ := h0 i
    constructor
    · refine a0.trans ?_; unfold gfAt; nlinarith
    · refine a1.trans ?_; unfold gfAt; nlinarith

end

end Deco
