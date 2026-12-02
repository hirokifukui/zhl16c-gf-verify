/-
  Deco/MaxGF.lean — the certified GF of a plan is a finite maximum.

  For a compartment with tissue pressure `p` at ambient pressure `A`, the
  *required GF* is  ρ = (p - A) / (a + c A),  c = 1/b - 1.  Compliance at GF
  `g ≥ 0` is `ρ ≤ g` (`tolGF_le_iff_rho`). On a physical constant-rate ascent
  or a stop (inspired pressure follows ambient, R = -f v), the fixed-GF
  endpoint theorem `physical_segment_safe` turns segment compliance into two
  endpoint inequalities (`physical_segment_iff_rho`). Over a whole plan of such
  segments, compliance at `g` is equivalent to `planRho ≤ g`, where `planRho`
  is the maximum of 0 and all endpoint required GFs (`planSafe_iff_planRho`).
  Hence the certified GF *equals* this finite maximum and is attained
  (`certGF_eq_planRho`, `planSafe_certGF`): no bisection is needed and the
  maximising compartment and endpoint are witnesses.

  For linearly interpolated GF under the ascent-rate condition, segment
  compliance is equivalent to the two endpoint inequalities
  `ρ(0) ≤ g0`, `ρ(T) ≤ g0 + gs T` (`linear_gf_segment_iff_rho`). Writing each
  endpoint GF as `(1-u) L + u H` makes the set of compliant settings (L, H) an
  intersection of finitely many half-planes.
-/
import Deco.Rates

namespace Deco

noncomputable section

/-- Required gradient factor of one compartment. -/
def rho (a b p A : ℝ) : ℝ := (p - A) / (a + (1 / b - 1) * A)

lemma rho_den_pos {a b A : ℝ} (ha : 0 < a) (hb0 : 0 < b) (hb1 : b ≤ 1) (hA : 0 ≤ A) :
    0 < a + (1 / b - 1) * A := by
  have := c_nonneg hb0 hb1; nlinarith [mul_nonneg this hA]

/-- Compliance at a non-negative GF is `ρ ≤ g`. -/
theorem tolGF_le_iff_rho {a b g p A : ℝ} (ha : 0 < a) (hb0 : 0 < b) (hb1 : b ≤ 1)
    (hg : 0 ≤ g) (hA : 0 ≤ A) : tolGF a b g p ≤ A ↔ rho a b p A ≤ g := by
  rw [tolGF_le_iff hb0 hb1 hg, rho, div_le_iff₀ (rho_den_pos ha hb0 hb1 hA), denom_eq]
  constructor <;> intro h <;> nlinarith

/-- Fixed GF, physical constant-rate segment (ascent or stop): compliance on the
    whole segment is equivalent to `ρ ≤ g` at its two endpoints. -/
theorem physical_segment_iff_rho {k pi0 f v p0 a b g P0 T : ℝ} (hk : 0 < k) (ha : 0 < a)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) (hf0 : 0 ≤ f) (hf1 : f ≤ 1) (hv : 0 ≤ v)
    (hT : 0 ≤ T) (hAT : 0 ≤ P0 - v * T) :
    (∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 (-(f * v)) p0 a b g P0 v t ≤ 0) ↔
      (rho a b (schreiner k pi0 (-(f * v)) p0 0) (P0 - v * 0) ≤ g ∧
       rho a b (schreiner k pi0 (-(f * v)) p0 T) (P0 - v * T) ≤ g) := by
  have hA : ∀ t ∈ Set.Icc (0 : ℝ) T, 0 ≤ P0 - v * t := fun t ht => by
    nlinarith [mul_le_mul_of_nonneg_left ht.2 hv]
  have key : ∀ t ∈ Set.Icc (0 : ℝ) T,
      margin k pi0 (-(f * v)) p0 a b g P0 v t ≤ 0 ↔
        rho a b (schreiner k pi0 (-(f * v)) p0 t) (P0 - v * t) ≤ g := by
    intro t ht
    unfold margin
    rw [sub_nonpos]
    exact tolGF_le_iff_rho ha hb0 hb1 hg (hA t ht)
  have h0 : (0 : ℝ) ∈ Set.Icc (0 : ℝ) T := ⟨le_rfl, hT⟩
  have h1 : T ∈ Set.Icc (0 : ℝ) T := ⟨hT, le_rfl⟩
  constructor
  · intro h; exact ⟨(key 0 h0).mp (h 0 h0), (key T h1).mp (h T h1)⟩
  · rintro ⟨r0, r1⟩
    exact physical_segment_safe hk hb0 hb1 hg hf0 hf1 hv ((key 0 h0).mpr r0) ((key T h1).mpr r1)

variable (c : Comp)

/-- A physical segment: inspired pressure follows ambient (`R = -f v`), the
    ambient pressure does not rise (`v ≥ 0`: ascent or stop) and stays ≥ 0. -/
def Seg.Asc (s : Seg) : Prop :=
  ∃ f, 0 ≤ f ∧ f ≤ 1 ∧ s.R = -(f * s.v) ∧ 0 ≤ s.v ∧ 0 ≤ s.T ∧ 0 ≤ s.P0 - s.v * s.T

/-- Largest endpoint required GF of one segment over all 16 compartments. -/
def segRho (s : Seg) (P : Fin 16 → ℝ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty (fun i =>
    max (rho (c.a i) (c.b i) (schreiner (c.k i) s.pi0 s.R (P i) 0) (s.P0 - s.v * 0))
        (rho (c.a i) (c.b i) (schreiner (c.k i) s.pi0 s.R (P i) s.T) (s.P0 - s.v * s.T)))

/-- Maximum of 0 and every endpoint required GF along the plan. -/
def planRho : List Seg → (Fin 16 → ℝ) → ℝ
  | [], _ => 0
  | s :: rest, P => max (segRho c s P) (planRho rest (step c s P))

theorem planRho_nonneg : ∀ (plan : List Seg) (P : Fin 16 → ℝ), 0 ≤ planRho c plan P
  | [], _ => le_rfl
  | _ :: rest, _ => le_max_of_le_right (planRho_nonneg rest _)

theorem segSafe_iff_segRho (hc : c.WF) (ha : ∀ i, 0 < c.a i) {g : ℝ} (hg : 0 ≤ g)
    {s : Seg} (hs : s.Asc) (P : Fin 16 → ℝ) : segSafe c g s P ↔ segRho c s P ≤ g := by
  obtain ⟨f, hf0, hf1, hR, hv, hT, hAT⟩ := hs
  unfold segSafe segRho
  rw [Finset.sup'_le_iff]
  simp only [Finset.mem_univ, true_implies, max_le_iff]
  constructor
  · intro h i
    have := (physical_segment_iff_rho (hc.k_pos i) (ha i) (hc.b_pos i) (hc.b_le i) hg hf0 hf1
      hv hT hAT (pi0 := s.pi0) (p0 := P i)).mp (by rw [← hR]; exact fun t ht => h t ht i)
    rw [hR]; exact this
  · intro h t ht i
    have := (physical_segment_iff_rho (hc.k_pos i) (ha i) (hc.b_pos i) (hc.b_le i) hg hf0 hf1
      hv hT hAT (pi0 := s.pi0) (p0 := P i)).mpr (by rw [← hR]; exact h i)
    rw [hR]; exact this t ht

/-- A plan of physical segments complies at GF `g ≥ 0` iff `planRho ≤ g`. -/
theorem planSafe_iff_planRho (hc : c.WF) (ha : ∀ i, 0 < c.a i) {g : ℝ} (hg : 0 ≤ g) :
    ∀ (plan : List Seg), (∀ s ∈ plan, s.Asc) →
      ∀ P, planSafe c g plan P ↔ planRho c plan P ≤ g
  | [], _, _ => by simp [planSafe, planRho, hg]
  | s :: rest, hs, P => by
    simp only [planSafe, planRho, max_le_iff]
    rw [segSafe_iff_segRho c hc ha hg (hs s (List.mem_cons_self ..)) P,
      planSafe_iff_planRho hc ha hg rest (fun s' hs' => hs s' (List.mem_cons_of_mem _ hs'))]

/-- The certified GF is the finite maximum `planRho`. -/
theorem certGF_eq_planRho (hc : c.WF) (ha : ∀ i, 0 < c.a i) {plan : List Seg}
    (hs : ∀ s ∈ plan, s.Asc) (P : Fin 16 → ℝ) : certGF c plan P = planRho c plan P := by
  have hset : safeGFs c plan P = Set.Ici (planRho c plan P) := by
    ext g
    simp only [safeGFs, Set.mem_setOf_eq, Set.mem_Ici]
    constructor
    · rintro ⟨hg, h⟩; exact (planSafe_iff_planRho c hc ha hg plan hs P).mp h
    · intro h
      have hg := (planRho_nonneg c plan P).trans h
      exact ⟨hg, (planSafe_iff_planRho c hc ha hg plan hs P).mpr h⟩
  unfold certGF; rw [hset, csInf_Ici]

/-- The certified GF itself certifies the plan (the minimum is attained). -/
theorem planSafe_certGF (hc : c.WF) (ha : ∀ i, 0 < c.a i) {plan : List Seg}
    (hs : ∀ s ∈ plan, s.Asc) (P : Fin 16 → ℝ) : planSafe c (certGF c plan P) plan P := by
  rw [certGF_eq_planRho c hc ha hs P]
  exact (planSafe_iff_planRho c hc ha (planRho_nonneg c plan P) plan hs P).mpr le_rfl

/-- Linear GF under the ascent-rate condition: compliance on the segment is
    equivalent to `ρ ≤ GF` at the two endpoints. With endpoint GFs written as
    `(1-u) L + u H`, the compliant settings form an intersection of half-planes. -/
theorem linear_gf_segment_iff_rho {k a b f v A0 g0 gs c0 c2 T : ℝ} (hk : 0 < k) (ha : 0 < a)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hf1 : f ≤ 1) (hv : 0 ≤ v) (hg0 : 0 ≤ g0) (hgs : 0 ≤ gs)
    (hrate : k * (a + (1 / b - 1) * A0) ≤ 2 * (1 / b - 1) * v) (hT0 : 0 ≤ T)
    (hAT : 0 ≤ A0 - v * T) :
    (∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF a b (g0 + gs * t) (c0 + -(f * v) * t + c2 * Real.exp (-(k * t))) ≤ A0 - v * t) ↔
    (rho a b (c0 + -(f * v) * 0 + c2 * Real.exp (-(k * 0))) (A0 - v * 0) ≤ g0 + gs * 0 ∧
     rho a b (c0 + -(f * v) * T + c2 * Real.exp (-(k * T))) (A0 - v * T) ≤ g0 + gs * T) := by
  have hg : ∀ t, 0 ≤ t → 0 ≤ g0 + gs * t := fun t ht => by nlinarith [mul_nonneg hgs ht]
  have hA0 : 0 ≤ A0 - v * 0 := by nlinarith [mul_nonneg hv hT0]
  constructor
  · intro h
    exact ⟨(tolGF_le_iff_rho ha hb0 hb1 (hg 0 le_rfl) hA0).mp (h 0 ⟨le_rfl, hT0⟩),
      (tolGF_le_iff_rho ha hb0 hb1 (hg T hT0) hAT).mp (h T ⟨hT0, le_rfl⟩)⟩
  · rintro ⟨r0, r1⟩
    exact linear_gf_endpoint_safe hk hb0 hb1 hf1 hv hg0 hgs hrate
      ((tolGF_le_iff_rho ha hb0 hb1 (hg 0 le_rfl) hA0).mpr r0)
      ((tolGF_le_iff_rho ha hb0 hb1 (hg T hT0) hAT).mpr r1) hT0

end

end Deco
