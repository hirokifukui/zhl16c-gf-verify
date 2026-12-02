/-
  Deco/Core.lean — Bühlmann ZHL-16C + GF, real-valued core (T1–T6).
-/
import Mathlib

namespace Deco

noncomputable section

/-- Haldane update with constant inspired pressure `pi`, rate `k`, duration `t`. -/
def haldane (k t pi p0 : ℝ) : ℝ := pi + (p0 - pi) * Real.exp (-(k * t))

lemma exp_le_one_of {k t : ℝ} (hk : 0 ≤ k) (ht : 0 ≤ t) : Real.exp (-(k * t)) ≤ 1 :=
  Real.exp_le_one_iff.mpr (by nlinarith [mul_nonneg hk ht])

/-- T1: monotone in the initial tissue pressure. -/
theorem haldane_mono_p0 (k t pi : ℝ) {p q : ℝ} (h : p ≤ q) :
    haldane k t pi p ≤ haldane k t pi q := by
  unfold haldane
  nlinarith [Real.exp_pos (-(k * t))]

/-- T2: monotone in the inspired pressure. -/
theorem haldane_mono_pi {k t : ℝ} (hk : 0 ≤ k) (ht : 0 ≤ t) (p0 : ℝ) {pi qi : ℝ}
    (h : pi ≤ qi) : haldane k t pi p0 ≤ haldane k t qi p0 := by
  unfold haldane
  nlinarith [exp_le_one_of hk ht]

/-- T3 (on-gassing): the update stays between `p0` and `pi`. -/
theorem haldane_between_up {k t : ℝ} (hk : 0 ≤ k) (ht : 0 ≤ t) {pi p0 : ℝ}
    (h : p0 ≤ pi) : p0 ≤ haldane k t pi p0 ∧ haldane k t pi p0 ≤ pi := by
  unfold haldane
  have e1 := exp_le_one_of hk ht
  have e0 := Real.exp_pos (-(k * t))
  constructor <;> nlinarith

/-- T3 (off-gassing). -/
theorem haldane_between_down {k t : ℝ} (hk : 0 ≤ k) (ht : 0 ≤ t) {pi p0 : ℝ}
    (h : pi ≤ p0) : pi ≤ haldane k t pi p0 ∧ haldane k t pi p0 ≤ p0 := by
  unfold haldane
  have e1 := exp_le_one_of hk ht
  have e0 := Real.exp_pos (-(k * t))
  constructor <;> nlinarith

/-- Tolerated ambient pressure under gradient factor `g`. -/
def tolGF (a b g p : ℝ) : ℝ := (p - a * g) / (g / b + 1 - g)

/-- T4: at `g = 1` this is Bühlmann's `(p - a) * b`. -/
theorem tolGF_one (a b p : ℝ) (hb : b ≠ 0) : tolGF a b 1 p = (p - a) * b := by
  unfold tolGF
  field_simp
  ring

lemma denom_eq (b g : ℝ) : g / b + 1 - g = 1 + g * (1 / b - 1) := by ring

lemma c_nonneg {b : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) : 0 ≤ 1 / b - 1 :=
  sub_nonneg.mpr (one_le_one_div hb0 hb1)

lemma denom_pos {b g : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) :
    0 < g / b + 1 - g := by
  rw [denom_eq]
  nlinarith [mul_nonneg hg (c_nonneg hb0 hb1)]

/-- T5: a smaller gradient factor gives a deeper (higher-pressure) ceiling.
    Key identity: (p - a g1)(1 + g2 c) - (p - a g2)(1 + g1 c) = (g2 - g1)(p c + a). -/
theorem tolGF_antitone_g {a b p g1 g2 : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1)
    (ha : 0 ≤ a) (hp : 0 ≤ p) (hg1 : 0 ≤ g1) (h12 : g1 ≤ g2) :
    tolGF a b g2 p ≤ tolGF a b g1 p := by
  unfold tolGF
  have hD1 := denom_pos hb0 hb1 hg1
  have hD2 := denom_pos hb0 hb1 (hg1.trans h12)
  rw [div_le_div_iff₀ hD2 hD1, denom_eq, denom_eq]
  have hc := c_nonneg hb0 hb1
  nlinarith [mul_nonneg (sub_nonneg.mpr h12) (add_nonneg (mul_nonneg hp hc) ha)]

/-- T6a: monotone in tissue pressure. -/
theorem tolGF_mono_p {a b g p q : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g)
    (h : p ≤ q) : tolGF a b g p ≤ tolGF a b g q := by
  unfold tolGF
  exact div_le_div_of_nonneg_right (by linarith) (denom_pos hb0 hb1 hg).le

/-- Ceiling over 16 compartments (as ambient pressure). -/
def ceiling (a b : Fin 16 → ℝ) (g : ℝ) (P : Fin 16 → ℝ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty (fun i => tolGF (a i) (b i) g (P i))

/-- T6b: the ceiling is monotone in the tissue state. -/
theorem ceiling_mono {a b : Fin 16 → ℝ} {g : ℝ} (hb0 : ∀ i, 0 < b i) (hb1 : ∀ i, b i ≤ 1)
    (hg : 0 ≤ g) {P Q : Fin 16 → ℝ} (h : ∀ i, P i ≤ Q i) :
    ceiling a b g P ≤ ceiling a b g Q := by
  unfold ceiling
  apply Finset.sup'_le
  intro i hi
  exact (tolGF_mono_p (hb0 i) (hb1 i) hg (h i)).trans
    (Finset.le_sup' (fun j => tolGF (a j) (b j) g (Q j)) hi)

/-- T5 lifted: smaller GF ⇒ deeper ceiling, for all compartments at once. -/
theorem ceiling_antitone_g {a b : Fin 16 → ℝ} (hb0 : ∀ i, 0 < b i) (hb1 : ∀ i, b i ≤ 1)
    (ha : ∀ i, 0 ≤ a i) {P : Fin 16 → ℝ} (hP : ∀ i, 0 ≤ P i) {g1 g2 : ℝ}
    (hg1 : 0 ≤ g1) (h12 : g1 ≤ g2) :
    ceiling a b g2 P ≤ ceiling a b g1 P := by
  unfold ceiling
  apply Finset.sup'_le
  intro i hi
  exact (tolGF_antitone_g (hb0 i) (hb1 i) (ha i) (hP i) hg1 h12).trans
    (Finset.le_sup' (fun j => tolGF (a j) (b j) g1 (P j)) hi)

end

end Deco
