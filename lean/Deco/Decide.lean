/-
  Deco/Decide.lean — exact (sound and complete) safety check for one
  constant-rate segment, and GF interpolation via a conservative reduction.
-/
import Deco.Ascent

namespace Deco

noncomputable section

/-- Shape of every compartment margin on a segment (see `margin_form`). -/
def hfun (α β γ k t : ℝ) : ℝ := α + β * t + γ * Real.exp (-(k * t))

/-- Its derivative. -/
def hder (β γ k t : ℝ) : ℝ := β - k * γ * Real.exp (-(k * t))

/-- Interior critical point (meaningful in the concave case). -/
def tstar (β γ k : ℝ) : ℝ := Real.log (k * γ / β) / k

/-- Tangent-line bound for the concave case, at any point `c`. -/
theorem hfun_tangent {α β γ k : ℝ} (hγ : γ ≤ 0) (c t : ℝ) :
    hfun α β γ k t ≤ hfun α β γ k c + (t - c) * hder β γ k c := by
  unfold hfun hder
  have hx := Real.add_one_le_exp (-(k * t) - -(k * c))
  have hE := Real.exp_pos (-(k * c))
  have key : Real.exp (-(k * c)) * (-(k * t) - -(k * c) + 1) ≤ Real.exp (-(k * t)) := by
    have h := mul_le_mul_of_nonneg_left hx hE.le
    rw [← Real.exp_add, show -(k * c) + (-(k * t) - -(k * c)) = -(k * t) by ring] at h
    exact h
  have hg := mul_le_mul_of_nonpos_left key hγ
  nlinarith [hg]

lemma exp_tstar {β γ k : ℝ} (hk : 0 < k) (hr : 0 < k * γ / β) :
    Real.exp (-(k * tstar β γ k)) = β / (k * γ) := by
  unfold tstar
  have : -(k * (Real.log (k * γ / β) / k)) = -Real.log (k * γ / β) := by
    field_simp
  rw [this, Real.exp_neg, Real.exp_log hr, inv_div]

lemma beta_neg {β γ k T : ℝ} (hk : 0 < k) (hγ : γ < 0) (hdT : hder β γ k T < 0) :
    β < 0 := by
  unfold hder at hdT
  have := mul_neg_of_neg_of_pos (mul_neg_of_pos_of_neg hk hγ) (Real.exp_pos (-(k * T)))
  linarith

theorem hder_tstar {β γ k T : ℝ} (hk : 0 < k) (hγ : γ < 0) (hdT : hder β γ k T < 0) :
    hder β γ k (tstar β γ k) = 0 := by
  have hkg : k * γ < 0 := mul_neg_of_pos_of_neg hk hγ
  have hβ := beta_neg hk hγ hdT
  have hr : 0 < k * γ / β := div_pos_of_neg_of_neg hkg hβ
  unfold hder
  rw [exp_tstar hk hr]
  have hγ0 : γ ≠ 0 := hγ.ne
  have hk0 : k ≠ 0 := hk.ne'
  field_simp
  ring

theorem tstar_mem {β γ k T : ℝ} (hk : 0 < k) (hγ : γ < 0)
    (hd0 : 0 < hder β γ k 0) (hdT : hder β γ k T < 0) :
    tstar β γ k ∈ Set.Icc (0 : ℝ) T := by
  have hkg : k * γ < 0 := mul_neg_of_pos_of_neg hk hγ
  have hβ := beta_neg hk hγ hdT
  have hr : 0 < k * γ / β := div_pos_of_neg_of_neg hkg hβ
  have he := exp_tstar hk hr
  unfold hder at hd0 hdT
  simp only [mul_zero, neg_zero, Real.exp_zero, mul_one] at hd0
  -- lower end: β/(kγ) < 1
  have hlt1 : β / (k * γ) < 1 := (div_lt_one_of_neg hkg).mpr (by linarith)
  have hpos : -(k * tstar β γ k) < 0 := by
    have : Real.exp (-(k * tstar β γ k)) < Real.exp 0 := by rw [he, Real.exp_zero]; exact hlt1
    exact Real.exp_lt_exp.mp this
  -- upper end: e^{-kT} < β/(kγ)
  have hgtE : Real.exp (-(k * T)) < β / (k * γ) :=
    (lt_div_iff_of_neg hkg).mpr (by linarith)
  have hup : -(k * T) < -(k * tstar β γ k) := by
    rw [← he] at hgtE
    exact Real.exp_lt_exp.mp hgtE
  constructor
  · nlinarith
  · nlinarith

/-- The exact segment check. -/
def segOK (α β γ k T : ℝ) : Prop :=
  hfun α β γ k 0 ≤ 0 ∧ hfun α β γ k T ≤ 0 ∧
    (γ < 0 → 0 < hder β γ k 0 → hder β γ k T < 0 → hfun α β γ k (tstar β γ k) ≤ 0)

/-- Sound and complete: the finite check holds iff the margin is ≤ 0 on all of `[0,T]`. -/
theorem segOK_iff {α β γ k T : ℝ} (hk : 0 < k) (hT : 0 ≤ T) :
    segOK α β γ k T ↔ ∀ t ∈ Set.Icc (0 : ℝ) T, hfun α β γ k t ≤ 0 := by
  constructor
  · rintro ⟨h0, h1, hc⟩ t ⟨ht0, htT⟩
    rcases le_or_gt 0 γ with hγ | hγ
    · exact affexp_le_zero hγ ht0 htT h0 h1
    · rcases le_or_gt 0 (hder β γ k T) with hdT | hdT
      · exact affexp_le_zero_concave hγ.le htT hdT h1
      · rcases le_or_gt (hder β γ k 0) 0 with hd0 | hd0
        · have := hfun_tangent (α := α) (β := β) (k := k) hγ.le 0 t
          nlinarith [mul_nonpos_of_nonneg_of_nonpos (by linarith : (0:ℝ) ≤ t - 0) hd0]
        · have := hfun_tangent (α := α) (β := β) (k := k) hγ.le (tstar β γ k) t
          rw [hder_tstar hk hγ hdT, mul_zero, add_zero] at this
          exact this.trans (hc hγ hd0 hdT)
  · intro H
    exact ⟨H 0 ⟨le_rfl, hT⟩, H T ⟨hT, le_rfl⟩,
      fun hγ hd0 hdT => H _ (tstar_mem hk hγ hd0 hdT)⟩

/-- The exact check applied to a compartment margin. -/
theorem margin_safe_iff {k pi0 R p0 a b g P0 v T : ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) (hT : 0 ≤ T) :
    (∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 R p0 a b g P0 v t ≤ 0) ↔
      segOK ((pi0 - R / k - a * g) / (g / b + 1 - g) - P0)
            (R / (g / b + 1 - g) + v)
            (-(pi0 - p0 - R / k) / (g / b + 1 - g)) k T := by
  have hD := (denom_pos hb0 hb1 hg).ne'
  rw [segOK_iff hk hT]
  simp only [margin_form hk.ne' hD, hfun]

/-- Margin when the GF is interpolated linearly in time along the segment. -/
def marginInterp (k pi0 R p0 a b g0 g1 P0 v t : ℝ) : ℝ :=
  tolGF a b (g0 + g1 * t) (schreiner k pi0 R p0 t) - (P0 - v * t)

/-- GF interpolation (ascent: GF non-decreasing): the fixed-GF check at the
    segment-start value `g0` is a sound, conservative test. -/
theorem interp_safe_of_fixed {k pi0 R p0 a b g0 g1 P0 v T : ℝ}
    (hb0 : 0 < b) (hb1 : b ≤ 1) (ha : 0 ≤ a) (hg0 : 0 ≤ g0) (hg1 : 0 ≤ g1)
    (hP : ∀ t ∈ Set.Icc (0 : ℝ) T, 0 ≤ schreiner k pi0 R p0 t)
    (hfix : ∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 R p0 a b g0 P0 v t ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, marginInterp k pi0 R p0 a b g0 g1 P0 v t ≤ 0 := by
  intro t ht
  have hgt : g0 ≤ g0 + g1 * t := by nlinarith [mul_nonneg hg1 ht.1]
  have := tolGF_antitone_g hb0 hb1 ha (hP t ht) hg0 hgt
  have hf := hfix t ht
  unfold marginInterp
  unfold margin at hf
  linarith

end

end Deco
