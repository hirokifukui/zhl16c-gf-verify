/-
  Deco/TrimixSeg.lean — glue: a lower bound on the He fraction over a segment
  from bounds on the two tissue pressures, and the resulting segment theorem:
  if the conservative (fixed-fraction) margin is ≤ 0 on [0,T], so is the
  exact mixed margin.
-/
import Deco.Coeffs

namespace Deco

noncomputable section

theorem frac_lower {pn ph pnhi phlo : ℝ} (hphlo : 0 ≤ phlo) (h1 : phlo ≤ ph)
    (h2 : pn ≤ pnhi) (hpn : 0 ≤ pn) (hden : 0 < pnhi + phlo) :
    phlo / (pnhi + phlo) ≤ ph / (pn + ph) := by
  have hph : 0 ≤ ph := hphlo.trans h1
  rcases eq_or_lt_of_le (add_nonneg hpn hph) with h0 | hpos
  · -- pn + ph = 0 forces ph = 0, hence phlo = 0
    have hph0 : ph = 0 := by linarith
    have : phlo = 0 := by linarith
    rw [this, zero_div]
    exact div_nonneg hph (by linarith)
  · rw [div_le_div_iff₀ hden hpos]
    nlinarith [mul_le_mul h1 h2 hpn hph]

theorem frac_le_one {pn ph : ℝ} (hpn : 0 ≤ pn) (hph : 0 ≤ ph) : ph / (pn + ph) ≤ 1 := by
  rcases eq_or_lt_of_le (add_nonneg hpn hph) with h0 | hpos
  · rw [← h0, div_zero]; norm_num
  · rw [div_le_one hpos]; linarith

theorem frac_nonneg {pn ph : ℝ} (hpn : 0 ≤ pn) (hph : 0 ≤ ph) : 0 ≤ ph / (pn + ph) :=
  div_nonneg hph (add_nonneg hpn hph)

/-- Exact mixed tolerated pressure, written with the He fraction. -/
def tolMix (aN aH bN bH g pn ph : ℝ) : ℝ :=
  tolGF (amix aN aH (ph / (pn + ph))) (bmix bN bH (ph / (pn + ph))) g (pn + ph)

/-- Trimix segment theorem (pointwise form, to be combined with `twoexp_safe`):
    with `pn(t) ≤ pnhi`, `phlo ≤ ph(t)` on the segment, the conservative margin
    at the fixed fraction `r0 = phlo/(pnhi+phlo)` dominates the exact margin. -/
theorem trimix_segment_safe {aN aH bN bH g pnhi phlo T : ℝ} {pn ph amb : ℝ → ℝ}
    (haNH : aN ≤ aH) (hbNH : bH ≤ bN) (hbH : 0 < bH) (hbN1 : bN ≤ 1) (hg : 0 ≤ g)
    (hphlo : 0 ≤ phlo) (hden : 0 < pnhi + phlo)
    (hpn : ∀ t ∈ Set.Icc (0 : ℝ) T, 0 ≤ pn t ∧ pn t ≤ pnhi)
    (hph : ∀ t ∈ Set.Icc (0 : ℝ) T, phlo ≤ ph t)
    (hamb : ∀ t ∈ Set.Icc (0 : ℝ) T, 0 ≤ amb t)
    (hcons : ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF (amix aN aH (phlo / (pnhi + phlo))) (bmix bN bH (phlo / (pnhi + phlo))) g
        (pn t + ph t) - amb t ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, tolMix aN aH bN bH g (pn t) (ph t) - amb t ≤ 0 := by
  intro t ht
  obtain ⟨hpn0, hpnhi⟩ := hpn t ht
  have hph0 : 0 ≤ ph t := hphlo.trans (hph t ht)
  unfold tolMix
  exact mix_conservative haNH hbNH hbH hbN1 (div_nonneg hphlo hden.le)
    (frac_lower hphlo (hph t ht) hpnhi hpn0 hden) (frac_le_one hpn0 hph0) hg (hamb t ht)
    (hcons t ht)

/-- Instantiated for ZHL-16C, compartment `i`. -/
theorem trimix_segment_safe_zhl (i : Fin 16) {g pnhi phlo T : ℝ} {pn ph amb : ℝ → ℝ}
    (hg : 0 ≤ g) (hphlo : 0 ≤ phlo) (hden : 0 < pnhi + phlo)
    (hpn : ∀ t ∈ Set.Icc (0 : ℝ) T, 0 ≤ pn t ∧ pn t ≤ pnhi)
    (hph : ∀ t ∈ Set.Icc (0 : ℝ) T, phlo ≤ ph t)
    (hamb : ∀ t ∈ Set.Icc (0 : ℝ) T, 0 ≤ amb t)
    (hcons : ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF (amix (ZHL16C.aN2 i) (ZHL16C.aHe i) (phlo / (pnhi + phlo)))
            (bmix (ZHL16C.bN2 i) (ZHL16C.bHe i) (phlo / (pnhi + phlo))) g
        (pn t + ph t) - amb t ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolMix (ZHL16C.aN2 i) (ZHL16C.aHe i) (ZHL16C.bN2 i) (ZHL16C.bHe i) g (pn t) (ph t)
        - amb t ≤ 0 :=
  trimix_segment_safe (ZHL16C.aN2_le_aHe i) (ZHL16C.bHe_le_bN2 i) (ZHL16C.bHe_pos i)
    (ZHL16C.bN2_le_one i) hg hphlo hden hpn hph hamb hcons

end

end Deco
