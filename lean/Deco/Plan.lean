/-
  Deco/Plan.lean — T9: whole plans. A plan is a list of constant-rate
  segments (a stop is a segment with v = 0, R = 0). Safety of the plan is
  safety on every segment from the tissue state reached so far; the finite
  per-segment check `segOK` decides it exactly.
-/
import Deco.Positivity

namespace Deco

noncomputable section

/-- One segment: inspired pressure `pi0 + R t`, ambient `P0 - v t`, duration `T`. -/
structure Seg where
  pi0 : ℝ
  R : ℝ
  P0 : ℝ
  v : ℝ
  T : ℝ

/-- Model constants for 16 compartments. -/
structure Comp where
  k : Fin 16 → ℝ
  a : Fin 16 → ℝ
  b : Fin 16 → ℝ

variable (c : Comp)

def step (s : Seg) (P : Fin 16 → ℝ) : Fin 16 → ℝ :=
  fun i => schreiner (c.k i) s.pi0 s.R (P i) s.T

def segSafe (g : ℝ) (s : Seg) (P : Fin 16 → ℝ) : Prop :=
  ∀ t ∈ Set.Icc (0 : ℝ) s.T, ∀ i,
    margin (c.k i) s.pi0 s.R (P i) (c.a i) (c.b i) g s.P0 s.v t ≤ 0

/-- Finite check for one segment: `segOK` for each compartment. -/
def segCheck (g : ℝ) (s : Seg) (P : Fin 16 → ℝ) : Prop :=
  ∀ i, segOK ((s.pi0 - s.R / c.k i - c.a i * g) / (g / c.b i + 1 - g) - s.P0)
             (s.R / (g / c.b i + 1 - g) + s.v)
             (-(s.pi0 - P i - s.R / c.k i) / (g / c.b i + 1 - g)) (c.k i) s.T

def planSafe (g : ℝ) : List Seg → (Fin 16 → ℝ) → Prop
  | [], _ => True
  | s :: rest, P => segSafe c g s P ∧ planSafe g rest (step c s P)

def planCheck (g : ℝ) : List Seg → (Fin 16 → ℝ) → Prop
  | [], _ => True
  | s :: rest, P => segCheck c g s P ∧ planCheck g rest (step c s P)

/-- Well-formed model constants. -/
structure Comp.WF : Prop where
  k_pos : ∀ i, 0 < c.k i
  b_pos : ∀ i, 0 < c.b i
  b_le : ∀ i, c.b i ≤ 1
  a_nn : ∀ i, 0 ≤ c.a i

theorem segCheck_iff {g : ℝ} (hc : c.WF) (hg : 0 ≤ g) {s : Seg} (hT : 0 ≤ s.T)
    (P : Fin 16 → ℝ) : segCheck c g s P ↔ segSafe c g s P := by
  unfold segCheck segSafe
  constructor
  · intro h t ht i
    exact (margin_safe_iff (hc.k_pos i) (hc.b_pos i) (hc.b_le i) hg hT).mpr (h i) t ht
  · intro h i
    exact (margin_safe_iff (hc.k_pos i) (hc.b_pos i) (hc.b_le i) hg hT).mp
      (fun t ht => h t ht i)

/-- T9a: the finite plan check is sound and complete for the continuous plan. -/
theorem planCheck_iff {g : ℝ} (hc : c.WF) (hg : 0 ≤ g) :
    ∀ (plan : List Seg), (∀ s ∈ plan, 0 ≤ s.T) →
      ∀ P, planCheck c g plan P ↔ planSafe c g plan P
  | [], _, _ => Iff.rfl
  | s :: rest, hT, P => by
    simp only [planCheck, planSafe]
    rw [segCheck_iff c hc hg (hT s (List.mem_cons_self ..)) P,
        planCheck_iff hc hg rest (fun s' hs' => hT s' (List.mem_cons_of_mem _ hs'))]

/-- Physical sign conditions on a segment. -/
def Seg.Phys (s : Seg) : Prop := 0 ≤ s.T ∧ 0 ≤ s.pi0 ∧ 0 ≤ s.pi0 + s.R * s.T

theorem step_nonneg (hc : c.WF) {s : Seg} (hs : s.Phys) {P : Fin 16 → ℝ}
    (hP : ∀ i, 0 ≤ P i) : ∀ i, 0 ≤ step c s P i := by
  intro i
  obtain ⟨hT, hpi0, hpiT⟩ := hs
  exact schreiner_nonneg (hc.k_pos i) hT (hP i) hpi0 hpiT

theorem segSafe_mono_g (hc : c.WF) {g1 g2 : ℝ} (hg1 : 0 ≤ g1) (h12 : g1 ≤ g2)
    {s : Seg} (hs : s.Phys) {P : Fin 16 → ℝ} (hP : ∀ i, 0 ≤ P i)
    (h : segSafe c g1 s P) : segSafe c g2 s P := by
  intro t ht i
  obtain ⟨hT, hpi0, hpiT⟩ := hs
  have hPt : 0 ≤ schreiner (c.k i) s.pi0 s.R (P i) t := by
    apply schreiner_nonneg (hc.k_pos i) ht.1 (hP i) hpi0
    rcases le_total 0 s.R with hR | hR
    · nlinarith [mul_nonneg hR ht.1]
    · nlinarith [mul_le_mul_of_nonpos_left ht.2 hR]
  have hmono := tolGF_antitone_g (hc.b_pos i) (hc.b_le i) (hc.a_nn i) hPt hg1 h12
  have h1 := h t ht i
  unfold margin at h1 ⊢
  linarith

/-- T9b: a fixed plan certified at a more conservative GF stays certified
    at any less conservative GF. -/
theorem planSafe_mono_g (hc : c.WF) {g1 g2 : ℝ} (hg1 : 0 ≤ g1) (h12 : g1 ≤ g2) :
    ∀ (plan : List Seg), (∀ s ∈ plan, s.Phys) →
      ∀ P, (∀ i, 0 ≤ P i) → planSafe c g1 plan P → planSafe c g2 plan P
  | [], _, _, _, _ => trivial
  | s :: rest, hs, P, hP, ⟨h0, hrest⟩ => by
    have hs0 := hs s (List.mem_cons_self ..)
    exact ⟨segSafe_mono_g c hc hg1 h12 hs0 hP h0,
      planSafe_mono_g hc hg1 h12 rest (fun s' hs' => hs s' (List.mem_cons_of_mem _ hs'))
        _ (step_nonneg c hc hs0 hP) hrest⟩

end

end Deco
