/-
  Deco/Coeffs.lean — ZHL-16C coefficient tables (compartment 1b, 5.0 min),
  as used by Subsurface, OSTC4 and the Wikipedia ZH-L16C table (all agree).
  Checks the side conditions used by Plan.lean and Trimix.lean.
-/
import Deco.Trimix

namespace Deco.ZHL16C

def aN2 : Fin 16 → ℝ := ![1.1696, 1.0, 0.8618, 0.7562, 0.62, 0.5043, 0.441, 0.4,
  0.375, 0.35, 0.3295, 0.3065, 0.2835, 0.261, 0.248, 0.2327]
def bN2 : Fin 16 → ℝ := ![0.5578, 0.6514, 0.7222, 0.7825, 0.8126, 0.8434, 0.8693, 0.8910,
  0.9092, 0.9222, 0.9319, 0.9403, 0.9477, 0.9544, 0.9602, 0.9653]
def aHe : Fin 16 → ℝ := ![1.6189, 1.383, 1.1919, 1.0458, 0.922, 0.8205, 0.7305, 0.6502,
  0.595, 0.5545, 0.5333, 0.5189, 0.5181, 0.5176, 0.5172, 0.5119]
def bHe : Fin 16 → ℝ := ![0.4770, 0.5747, 0.6527, 0.7223, 0.7582, 0.7957, 0.8279, 0.8553,
  0.8757, 0.8903, 0.8997, 0.9073, 0.9122, 0.9171, 0.9217, 0.9267]
/-- half-times in minutes -/
def tN2 : Fin 16 → ℝ := ![5.0, 8.0, 12.5, 18.5, 27.0, 38.3, 54.3, 77.0,
  109.0, 146.0, 187.0, 239.0, 305.0, 390.0, 498.0, 635.0]
def tHe : Fin 16 → ℝ := ![1.88, 3.02, 4.72, 6.99, 10.21, 14.48, 20.53, 29.11,
  41.20, 55.19, 70.69, 90.34, 115.29, 147.42, 188.24, 240.03]

noncomputable def kN2 (i : Fin 16) : ℝ := Real.log 2 / tN2 i
noncomputable def kHe (i : Fin 16) : ℝ := Real.log 2 / tHe i

theorem aN2_le_aHe : ∀ i, aN2 i ≤ aHe i := by
  intro i; fin_cases i <;> norm_num [aN2, aHe]
theorem bHe_le_bN2 : ∀ i, bHe i ≤ bN2 i := by
  intro i; fin_cases i <;> norm_num [bN2, bHe]
theorem bN2_pos : ∀ i, 0 < bN2 i := by
  intro i; fin_cases i <;> norm_num [bN2]
theorem bHe_pos : ∀ i, 0 < bHe i := by
  intro i; fin_cases i <;> norm_num [bHe]
theorem bN2_le_one : ∀ i, bN2 i ≤ 1 := by
  intro i; fin_cases i <;> norm_num [bN2]
theorem bHe_le_one : ∀ i, bHe i ≤ 1 := by
  intro i; fin_cases i <;> norm_num [bHe]
theorem aN2_nn : ∀ i, 0 ≤ aN2 i := by
  intro i; fin_cases i <;> norm_num [aN2]
theorem aHe_nn : ∀ i, 0 ≤ aHe i := by
  intro i; fin_cases i <;> norm_num [aHe]
theorem tN2_pos : ∀ i, 0 < tN2 i := by
  intro i; fin_cases i <;> norm_num [tN2]
theorem tHe_pos : ∀ i, 0 < tHe i := by
  intro i; fin_cases i <;> norm_num [tHe]

theorem kN2_pos (i : Fin 16) : 0 < kN2 i :=
  div_pos (Real.log_pos (by norm_num)) (tN2_pos i)
theorem kHe_pos (i : Fin 16) : 0 < kHe i :=
  div_pos (Real.log_pos (by norm_num)) (tHe_pos i)

/-- The ZHL-16C nitrogen model, packaged for Plan.lean. -/
noncomputable def compN2 : Comp := ⟨kN2, aN2, bN2⟩
noncomputable def compHe : Comp := ⟨kHe, aHe, bHe⟩

theorem compN2_WF : compN2.WF := ⟨kN2_pos, bN2_pos, bN2_le_one, aN2_nn⟩
theorem compHe_WF : compHe.WF := ⟨kHe_pos, bHe_pos, bHe_le_one, aHe_nn⟩

end Deco.ZHL16C
