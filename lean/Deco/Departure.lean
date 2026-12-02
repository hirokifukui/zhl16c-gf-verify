/-
  Deco/Departure.lean — moves permitted from the departure state.

  Many planners allow the next ascent when the tissue state at departure,
  evaluated at the destination depth and the destination GF, meets the
  ceiling. The arrival-endpoint theorems (Ascent, LinearGF) do not cover this
  rule by themselves. Here: on one constant-rate ascent with fixed gas and GF
  affine and non-decreasing in time, the rule is sound whenever the inspired
  inert-gas pressure at departure does not exceed ambient pressure at the
  destination. No lower bound on the ascent rate is needed.
-/
import Deco.Descent

namespace Deco

noncomputable section

/-- The GF ceiling as a bound on tissue pressure. -/
theorem tolGF_le_iff_bound {a b g p A : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) :
    tolGF a b g p ≤ A ↔ p ≤ A + g * (a + (1 / b - 1) * A) := by
  unfold tolGF
  rw [div_le_iff₀ (denom_pos hb0 hb1 hg), denom_eq]
  constructor <;> intro h <;> nlinarith

/-- With falling inspired pressure (`R ≤ 0`), tissue never exceeds a level `B`
    that bounds both the initial tissue and the initial inspired pressure. -/
theorem schreiner_le_of_falling {k pi0 R p0 t B : ℝ} (hk : 0 < k) (hR : R ≤ 0)
    (ht : 0 ≤ t) (hp0 : p0 ≤ B) (hpi : pi0 ≤ B) : schreiner k pi0 R p0 t ≤ B := by
  set e := Real.exp (-(k * t)) with he
  have he0 : 0 < e := Real.exp_pos _
  have he1 : e ≤ 1 := by
    rw [he, Real.exp_le_one_iff]; nlinarith
  -- 1 - e ≤ k t, so the drift term R (t - (1 - e)/k) is non-positive
  have hlin : 1 - e ≤ k * t := by
    have := Real.add_one_le_exp (-(k * t)); rw [← he] at this; linarith
  have hdrift : R * (k * t - (1 - e)) ≤ 0 := mul_nonpos_of_nonpos_of_nonneg hR (by linarith)
  have hform : schreiner k pi0 R p0 t * k
      = (pi0 * (1 - e) + p0 * e) * k + R * (k * t - (1 - e)) := by
    unfold schreiner; rw [← he]; field_simp; ring
  have hmix : pi0 * (1 - e) + p0 * e ≤ B := by nlinarith
  have : schreiner k pi0 R p0 t * k ≤ B * k := by nlinarith
  exact le_of_mul_le_mul_right this hk

/-- The allowed tissue pressure along the move is concave in time: on `[0, T]`
    it lies above the chord through its values at departure and arrival. -/
theorem bound_above_chord {a c A0 v g0 s T t : ℝ} (hc : 0 ≤ c) (hv : 0 ≤ v) (hs : 0 ≤ s)
    (ht0 : 0 ≤ t) (htT : t ≤ T) :
    (T - t) * (A0 + g0 * (a + c * A0))
        + t * ((A0 - v * T) + (g0 + s * T) * (a + c * (A0 - v * T)))
      ≤ T * ((A0 - v * t) + (g0 + s * t) * (a + c * (A0 - v * t))) := by
  have h : 0 ≤ c * s * v * t * (T - t) * T :=
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg hc hs) hv) ht0)
      (by linarith)) (by linarith)
  nlinarith [h]

/-- Departure-state rule, one compartment. Ambient falls linearly from `A0` by
    `v` per minute for `T` minutes; GF rises linearly from `g0` by `s` per minute;
    inspired pressure starts at `pi0` and falls (`R ≤ 0`). If the tissue at
    departure complies at departure (`hdep`), passes the check at the destination
    (`hdest`), and `pi0` does not exceed destination ambient (`hpi`), the
    compartment complies at every instant of the move. -/
theorem departure_move_safe {a b k pi0 R p0 A0 v g0 s T : ℝ}
    (ha : 0 ≤ a) (hb0 : 0 < b) (hb1 : b ≤ 1) (hk : 0 < k) (hR : R ≤ 0)
    (hv : 0 ≤ v) (hs : 0 ≤ s) (hg0 : 0 ≤ g0) (hT : 0 ≤ T) (hA1 : 0 ≤ A0 - v * T)
    (hdep : tolGF a b g0 p0 ≤ A0)
    (hdest : tolGF a b (g0 + s * T) p0 ≤ A0 - v * T)
    (hpi : pi0 ≤ A0 - v * T) :
    ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF a b (g0 + s * t) (schreiner k pi0 R p0 t) ≤ A0 - v * t := by
  intro t ⟨ht0, htT⟩
  set c := 1 / b - 1 with hcdef
  have hc : 0 ≤ c := c_nonneg hb0 hb1
  have hgt : 0 ≤ g0 + s * t := by nlinarith
  have hgT : 0 ≤ g0 + s * T := by nlinarith
  set B0 := A0 + g0 * (a + c * A0) with hB0
  set B1 := (A0 - v * T) + (g0 + s * T) * (a + c * (A0 - v * T)) with hB1
  set Bt := (A0 - v * t) + (g0 + s * t) * (a + c * (A0 - v * t)) with hBt
  have hp0B0 : p0 ≤ B0 := (tolGF_le_iff_bound hb0 hb1 hg0).1 hdep
  have hp0B1 : p0 ≤ B1 := (tolGF_le_iff_bound hb0 hb1 hgT).1 hdest
  have hA0 : A0 - v * T ≤ A0 := by nlinarith
  have hB0A : A0 - v * T ≤ B0 := by
    have : 0 ≤ g0 * (a + c * A0) := mul_nonneg hg0 (by nlinarith)
    linarith
  have hB1A : A0 - v * T ≤ B1 := by
    have : 0 ≤ (g0 + s * T) * (a + c * (A0 - v * T)) := mul_nonneg hgT (by nlinarith)
    linarith
  set m := min B0 B1 with hm
  have hpm : p0 ≤ m := le_min hp0B0 hp0B1
  have hpim : pi0 ≤ m := le_min (hpi.trans hB0A) (hpi.trans hB1A)
  have hP : schreiner k pi0 R p0 t ≤ m := schreiner_le_of_falling hk hR ht0 hpm hpim
  have hmBt : m ≤ Bt := by
    rcases eq_or_lt_of_le hT with hT0 | hTpos
    · have ht : t = 0 := le_antisymm (hT0 ▸ htT) ht0
      subst ht
      simp only [mul_zero, sub_zero, add_zero] at hBt
      rw [hBt]; exact min_le_left _ _
    · have hch := bound_above_chord (a := a) (A0 := A0) (g0 := g0) hc hv hs ht0 htT
      have h1 : (T - t) * m ≤ (T - t) * B0 :=
        mul_le_mul_of_nonneg_left (min_le_left _ _) (by linarith)
      have h2 : t * m ≤ t * B1 := mul_le_mul_of_nonneg_left (min_le_right _ _) ht0
      have : T * m ≤ T * Bt := by nlinarith
      exact le_of_mul_le_mul_left this hTpos
  exact (tolGF_le_iff_bound hb0 hb1 hgt).2 (hP.trans hmBt)

/-- All sixteen compartments: a move permitted from the departure state by the
    destination check complies at every instant, under the conditions above. -/
theorem departure_move_safe_all (c : Comp) (hc : c.WF) {pi0 R A0 v g0 s T : ℝ}
    {P : Fin 16 → ℝ} (hR : R ≤ 0) (hv : 0 ≤ v) (hs : 0 ≤ s) (hg0 : 0 ≤ g0) (hT : 0 ≤ T)
    (hA1 : 0 ≤ A0 - v * T)
    (hdep : ∀ i, tolGF (c.a i) (c.b i) g0 (P i) ≤ A0)
    (hdest : ∀ i, tolGF (c.a i) (c.b i) (g0 + s * T) (P i) ≤ A0 - v * T)
    (hpi : pi0 ≤ A0 - v * T) :
    ∀ i, ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF (c.a i) (c.b i) (g0 + s * t) (schreiner (c.k i) pi0 R (P i) t) ≤ A0 - v * t :=
  fun i => departure_move_safe (hc.a_nn i) (hc.b_pos i) (hc.b_le i) (hc.k_pos i) hR hv hs hg0
    hT hA1 (hdep i) (hdest i) hpi

end

end Deco
