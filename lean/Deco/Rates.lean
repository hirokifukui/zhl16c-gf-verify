/-
  Deco/Rates.lean — the ascent-rate condition of Endpoint.lean holds for all
  16 ZHL-16C (1b) nitrogen compartments whenever the segment starts at an
  ambient pressure ≤ 10 bar and ambient pressure falls at ≥ 0.9 bar/min
  (9 m/min with 10 m = 1 bar).
-/
import Deco.Endpoint

namespace Deco.ZHL16C

open Real

/-- Numerical core: with log 2 < 0.6931471808 the inequality holds at 10 bar, 0.9 bar/min. -/
theorem rate_core : ∀ i : Fin 16,
    0.6931471808 * (aN2 i + (1 / bN2 i - 1) * 10) ≤ 2 * (1 / bN2 i - 1) * 0.9 * tN2 i := by
  intro i; fin_cases i <;> norm_num [aN2, bN2, tN2]

theorem rate_ok_10bar (i : Fin 16) :
    kN2 i * (aN2 i + (1 / bN2 i - 1) * 10) ≤ 2 * (1 / bN2 i - 1) * 0.9 := by
  have hlog := Real.log_two_lt_d9
  have hlog0 := Real.log_pos (by norm_num : (1 : ℝ) < 2)
  have ht := tN2_pos i
  have hpos : 0 ≤ aN2 i + (1 / bN2 i - 1) * 10 := by
    have := c_nonneg (bN2_pos i) (bN2_le_one i); nlinarith [aN2_nn i]
  unfold kN2
  rw [div_mul_eq_mul_div, div_le_iff₀ ht]
  have := rate_core i
  nlinarith [mul_le_mul_of_nonneg_right hlog.le hpos]

/-- The rate condition for any start pressure `A0 ≤ 10` bar and any rate `v ≥ 0.9` bar/min. -/
theorem rate_ok (i : Fin 16) {A0 v : ℝ} (hA : A0 ≤ 10) (hv : 0.9 ≤ v) :
    kN2 i * (aN2 i + (1 / bN2 i - 1) * A0) ≤ 2 * (1 / bN2 i - 1) * v := by
  have hc := c_nonneg (bN2_pos i) (bN2_le_one i)
  have hk := kN2_pos i
  have h10 := rate_ok_10bar i
  have h1 : kN2 i * (aN2 i + (1 / bN2 i - 1) * A0) ≤ kN2 i * (aN2 i + (1 / bN2 i - 1) * 10) :=
    mul_le_mul_of_nonneg_left (by nlinarith [mul_le_mul_of_nonneg_left hA hc]) hk.le
  have h2 : 2 * (1 / bN2 i - 1) * 0.9 ≤ 2 * (1 / bN2 i - 1) * v := by nlinarith
  linarith

/-- Corollary: for air/nitrox ascents of ZHL-16C (1b) at ≥ 9 m/min from ≤ 90 m,
    linear-GF ceiling compliance on each segment is decided by its endpoints,
    compartment by compartment. -/
theorem zhl16c_linear_gf_endpoint (i : Fin 16) {f v A0 g0 gs c0 c2 T : ℝ}
    (hf1 : f ≤ 1) (hv : 0.9 ≤ v) (hA : A0 ≤ 10) (hg0 : 0 ≤ g0) (hgs : 0 ≤ gs) (hT0 : 0 ≤ T)
    (h0 : tolGF (aN2 i) (bN2 i) (g0 + gs * 0)
            (c0 + -(f * v) * 0 + c2 * Real.exp (-(kN2 i * 0))) ≤ A0 - v * 0)
    (hT : tolGF (aN2 i) (bN2 i) (g0 + gs * T)
            (c0 + -(f * v) * T + c2 * Real.exp (-(kN2 i * T))) ≤ A0 - v * T) :
    ∀ t ∈ Set.Icc (0 : ℝ) T,
      tolGF (aN2 i) (bN2 i) (g0 + gs * t)
        (c0 + -(f * v) * t + c2 * Real.exp (-(kN2 i * t))) ≤ A0 - v * t :=
  linear_gf_endpoint_safe (kN2_pos i) (bN2_pos i) (bN2_le_one i) hf1
    (by linarith) hg0 hgs (rate_ok i hA hv) h0 hT hT0

end Deco.ZHL16C
