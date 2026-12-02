/-
  Deco/Endpoint.lean — when endpoint checks certify the continuous ceiling.

  (A) Fixed GF, physical constant-rate ascent: the inspired inert pressure
      follows ambient, R = -f v (0 ≤ f ≤ 1). Then the margin's linear
      coefficient is v(1 - f/D) ≥ 0 and the two endpoints decide the whole
      segment, with no condition on the initial tissue pressure.
  (B) Linear GF: after clearing the denominator the margin is
      H(t) = q0 + q1 t + q2 t² + C e^{-kt}. If q2 ≥ 0 and 2 q2 + k q1 ≥ 0,
      then F(t) = e^{kt} H(t) has derivative e^{kt} L(t) with L
      non-decreasing, so F is decreasing-then-increasing and the endpoints
      decide. For the physical ascent this condition reads
      gs (2 c v - k (a + c A0)) + k v (1 + c g0 - f) ≥ 0,
      implied by the ascent-rate condition 2 c v ≥ k (a + c A0).
-/
import Deco.Certified

namespace Deco

noncomputable section

/-! ### (A) Fixed GF -/

lemma denom_ge_one {b g : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) :
    1 ≤ g / b + 1 - g := by
  rw [denom_eq]; nlinarith [mul_nonneg hg (c_nonneg hb0 hb1)]

/-- The linear coefficient of the margin is non-negative on a physical ascent. -/
theorem beta_phys_nonneg {b g f v : ℝ} (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g)
    (_hf0 : 0 ≤ f) (hf1 : f ≤ 1) (hv : 0 ≤ v) :
    0 ≤ (-(f * v)) / (g / b + 1 - g) + v := by
  have hD := denom_ge_one hb0 hb1 hg
  have hDp : 0 < g / b + 1 - g := by linarith
  have : (-(f * v)) / (g / b + 1 - g) = -(f * v / (g / b + 1 - g)) := by ring
  rw [this]
  have hfv : f * v / (g / b + 1 - g) ≤ v := by
    rw [div_le_iff₀ hDp]; nlinarith [mul_le_mul_of_nonneg_right hf1 hv]
  linarith

/-- (A) Fixed-GF physical segment: endpoint checks are sound and complete. -/
theorem physical_segment_safe {k pi0 f v p0 a b g P0 T : ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hg : 0 ≤ g) (hf0 : 0 ≤ f) (hf1 : f ≤ 1) (hv : 0 ≤ v)
    (h0 : margin k pi0 (-(f * v)) p0 a b g P0 v 0 ≤ 0)
    (h1 : margin k pi0 (-(f * v)) p0 a b g P0 v T ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, margin k pi0 (-(f * v)) p0 a b g P0 v t ≤ 0 := by
  intro t ⟨ht0, htT⟩
  have hD := denom_pos hb0 hb1 hg
  rw [margin_form hk.ne' hD.ne'] at h0 h1 ⊢
  have hβ := beta_phys_nonneg hb0 hb1 hg hf0 hf1 hv
  rcases le_or_gt 0 (-(pi0 - p0 - -(f * v) / k) / (g / b + 1 - g)) with hγ | hγ
  · exact affexp_le_zero hγ ht0 htT h0 h1
  · apply affexp_le_zero_concave hγ.le htT _ h1
    have := Real.exp_pos (-(k * T))
    have : 0 ≤ -(k * (-(pi0 - p0 - -(f * v) / k) / (g / b + 1 - g)) * Real.exp (-(k * T))) := by
      have := mul_neg_of_neg_of_pos (mul_neg_of_pos_of_neg hk hγ) (Real.exp_pos (-(k * T)))
      linarith
    linarith

/-! ### (B) Linear GF under a rate condition -/

/-- Generic: quadratic-plus-exponential with `q2 ≥ 0` and `2 q2 + k q1 ≥ 0`. -/
theorem quadexp_endpoint {q0 q1 q2 C k T : ℝ} (hk : 0 < k) (hq2 : 0 ≤ q2)
    (hrate : 0 ≤ 2 * q2 + k * q1)
    (h0 : q0 + q1 * 0 + q2 * 0 ^ 2 + C * Real.exp (-(k * 0)) ≤ 0)
    (hT : q0 + q1 * T + q2 * T ^ 2 + C * Real.exp (-(k * T)) ≤ 0) :
    ∀ t ∈ Set.Icc (0 : ℝ) T, q0 + q1 * t + q2 * t ^ 2 + C * Real.exp (-(k * t)) ≤ 0 := by
  -- F t = Q t * e^{kt} + C,   F' = L t * e^{kt},   L t = k q2 t² + (2 q2 + k q1) t + (q1 + k q0)
  set F : ℝ → ℝ := fun t => (q0 + q1 * t + q2 * t ^ 2) * Real.exp (k * t) + C with hF
  set L : ℝ → ℝ := fun t => k * q2 * t ^ 2 + (2 * q2 + k * q1) * t + (q1 + k * q0) with hL
  have hderiv : ∀ x, HasDerivAt F (L x * Real.exp (k * x)) x := by
    intro x
    have hQ : HasDerivAt (fun t => q0 + q1 * t + q2 * t ^ 2) (q1 + q2 * (2 * x)) x := by
      have h1 := ((hasDerivAt_id x).const_mul q1).const_add q0
      have h2 := (hasDerivAt_pow 2 x).const_mul q2
      convert h1.add h2 using 1; simp
    have hE : HasDerivAt (fun t => Real.exp (k * t)) (Real.exp (k * x) * k) x := by
      have := ((hasDerivAt_id x).const_mul k).exp
      simpa [id, mul_comm] using this
    have := (hQ.mul hE).add_const C
    convert this using 1
    simp only [hL]; ring
  have hmonoL : ∀ s t, 0 ≤ s → s ≤ t → L s ≤ L t := by
    intro s t hs hst
    simp only [hL]
    have : L t - L s = (t - s) * (k * q2 * (t + s) + (2 * q2 + k * q1)) := by simp only [hL]; ring
    nlinarith [mul_nonneg (sub_nonneg.mpr hst)
      (add_nonneg (mul_nonneg (mul_nonneg hk.le hq2) (by linarith : (0:ℝ) ≤ t + s)) hrate)]
  -- endpoint values of F are ≤ 0
  have hFH : ∀ t, F t = (q0 + q1 * t + q2 * t ^ 2 + C * Real.exp (-(k * t))) * Real.exp (k * t) := by
    intro t
    have e : Real.exp (-(k * t)) * Real.exp (k * t) = 1 := by
      rw [← Real.exp_add]; simp
    simp only [hF]
    linear_combination (-C) * e
  have hF0 : F 0 ≤ 0 := by rw [hFH]; exact mul_nonpos_of_nonpos_of_nonneg h0 (Real.exp_pos _).le
  have hFT : F T ≤ 0 := by rw [hFH]; exact mul_nonpos_of_nonpos_of_nonneg hT (Real.exp_pos _).le
  intro t ⟨ht0, htT⟩
  have hFt : F t ≤ 0 := by
    have hcont : Continuous F := by
      simp only [hF]; fun_prop
    rcases le_total (L t) 0 with hLt | hLt
    · -- F is antitone on [0, t]
      have hanti : AntitoneOn F (Set.Icc 0 t) := by
        apply antitoneOn_of_hasDerivWithinAt_nonpos (convex_Icc 0 t) hcont.continuousOn
        · intro x _; exact (hderiv x).hasDerivWithinAt
        · intro x hx
          rw [interior_Icc] at hx
          exact mul_nonpos_of_nonpos_of_nonneg ((hmonoL x t hx.1.le hx.2.le).trans hLt)
            (Real.exp_pos _).le
      exact (hanti ⟨le_rfl, ht0⟩ ⟨ht0, le_rfl⟩ ht0).trans hF0
    · -- F is monotone on [t, T]
      have hmono : MonotoneOn F (Set.Icc t T) := by
        apply monotoneOn_of_hasDerivWithinAt_nonneg (convex_Icc t T) hcont.continuousOn
        · intro x _; exact (hderiv x).hasDerivWithinAt
        · intro x hx
          rw [interior_Icc] at hx
          exact mul_nonneg (hLt.trans (hmonoL t x ht0 hx.1.le)) (Real.exp_pos _).le
      exact (hmono ⟨le_rfl, htT⟩ ⟨htT, le_rfl⟩ htT).trans hFT
  have hpos := Real.exp_pos (k * t)
  rw [hFH] at hFt
  by_contra hcon
  push Not at hcon
  have := mul_pos hcon hpos
  linarith

/-- (B) Physical ascent with linear GF: the endpoint-sufficiency condition in
    terms of the model quantities. -/
theorem rate_condition_implies {k a b f v A0 g0 gs : ℝ} (hk : 0 < k) (hb0 : 0 < b) (hb1 : b ≤ 1)
    (hf1 : f ≤ 1) (hv : 0 ≤ v) (hg0 : 0 ≤ g0) (hgs : 0 ≤ gs)
    (hrate : k * (a + (1 / b - 1) * A0) ≤ 2 * (1 / b - 1) * v) :
    0 ≤ 2 * ((1 / b - 1) * gs * v)
        + k * (-(f * v) - a * gs + (1 + (1 / b - 1) * g0) * v - (1 / b - 1) * gs * A0) := by
  have hc := c_nonneg hb0 hb1
  have e : 2 * ((1 / b - 1) * gs * v)
        + k * (-(f * v) - a * gs + (1 + (1 / b - 1) * g0) * v - (1 / b - 1) * gs * A0)
      = gs * (2 * (1 / b - 1) * v - k * (a + (1 / b - 1) * A0))
        + k * v * (1 + (1 / b - 1) * g0 - f) := by ring
  rw [e]
  have h1 : 0 ≤ gs * (2 * (1 / b - 1) * v - k * (a + (1 / b - 1) * A0)) :=
    mul_nonneg hgs (by linarith)
  have h2 : 0 ≤ k * v * (1 + (1 / b - 1) * g0 - f) :=
    mul_nonneg (mul_nonneg hk.le hv) (by nlinarith [mul_nonneg hc hg0])
  linarith

/-- (B) End-to-end, one compartment: tissue `c0 + (-f v) t + c2 e^{-kt}`, GF
    `g0 + gs t`, ambient `A0 - v t`. Under the ascent-rate condition, the
    tolerated pressure stays below ambient on `[0,T]` as soon as it does at the
    two endpoints. -/
theorem linear_gf_endpoint_safe {k a b f v A0 g0 gs c0 c2 T : ℝ} (hk : 0 < k)
    (hb0 : 0 < b) (hb1 : b ≤ 1) (hf1 : f ≤ 1) (hv : 0 ≤ v) (hg0 : 0 ≤ g0) (hgs : 0 ≤ gs)
    (hrate : k * (a + (1 / b - 1) * A0) ≤ 2 * (1 / b - 1) * v)
    (h0 : tolGF a b (g0 + gs * 0) (c0 + -(f * v) * 0 + c2 * Real.exp (-(k * 0))) ≤ A0 - v * 0)
    (hT : tolGF a b (g0 + gs * T) (c0 + -(f * v) * T + c2 * Real.exp (-(k * T))) ≤ A0 - v * T)
    (hT0 : 0 ≤ T) :
    ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF a b (g0 + gs * t) (c0 + -(f * v) * t + c2 * Real.exp (-(k * t))) ≤ A0 - v * t := by
  have hg : ∀ t, 0 ≤ t → 0 ≤ g0 + gs * t := fun t ht => by nlinarith [mul_nonneg hgs ht]
  rw [tolGF_le_iff hb0 hb1 (hg 0 le_rfl), cleared_margin_form hb0.ne'] at h0
  rw [tolGF_le_iff hb0 hb1 (hg T hT0), cleared_margin_form hb0.ne'] at hT
  have key := quadexp_endpoint hk (q2_nonneg hb0 hb1 hgs hv)
    (rate_condition_implies hk hb0 hb1 hf1 hv hg0 hgs hrate) h0 hT
  intro t ht
  rw [tolGF_le_iff hb0 hb1 (hg t ht.1), cleared_margin_form hb0.ne']
  exact key t ht

end

end Deco
