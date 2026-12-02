# Reference planner — notes to reversals.csv

Population (scripts/reversals_export.py, reversal_witness.py): depths 21–60 m in 3 m steps, bottom times 5, 10, 20, 30, 45, 60 min, GF_high 0.70, 0.85, 1.00, GF_low from 0.30 in steps of 0.05 up to GF_high; air, ascent 9 m/min, Baker anchor (GF_low ceiling rounded up to the 3 m grid), exact linear-GF check, no NDL bypass. 3,024 plans and 2,772 adjacent GF_low steps per stop resolution.

| stop resolution | plans | adjacent steps | reversals (longer total stop after raising GF_low) | with shallower anchor | largest increase |
|---|---:|---:|---:|---:|---:|
| 1 min | 3,024 | 2,772 | 85 | 85 | 3 min |
| 0.1 min | 3,024 | 2,772 | 204 | 204 | 1.9 min |

Frequencies: 85/2,772 = 3.1% (1 min) and 204/2,772 = 7.4% (0.1 min) of adjacent steps. They describe this grid and this planning rule, not dive computers in general. All 85 reversals at 1-min resolution are among the 204 at 0.1-min resolution (119 occur only at 0.1 min).

Example (outside this grid): air, 18 m / 50 min after an 18 m/min descent, GF_high 0.70. GF_low 0.30: anchor 9 m, stops 3 m 11 min. GF_low 0.35: anchor 6 m, stops 6 m 2 min, 3 m 10 min. Interpolated GF at 3 m: 0.567 vs 0.525. A shallower anchor lowers the shallow GF iff (H − L₂)/d₂ > (H − L₁)/d₁ (here 0.35/6 > 0.40/9).
