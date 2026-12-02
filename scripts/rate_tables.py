"""Rate condition 2 c v >= k (a + c A0) of the linear-GF endpoint theorem for two
ZHL-16C nitrogen tables: 1b (first half-time 5.0 min, the reference) and the
4-min first compartment (a = 1.2599 bar, b = 0.5050, as in DecoTengu ZH_L16C_GF).
Thresholds in m/min at 0.1 bar/m; maximum start depth meeting it at 9 m/min."""
from fractions import Fraction as F
from mpmath import mp, mpf, log
mp.dps = 30
HT = [5, 8, 12.5, 18.5, 27, 38.3, 54.3, 77, 109, 146, 187, 239, 305, 390, 498, 635]
A = [1.1696, 1.0, .8618, .7562, .62, .5043, .441, .4, .375, .35, .3295, .3065, .2835, .261, .248, .2327]
B = [.5578, .6514, .7222, .7825, .8126, .8434, .8693, .891, .9092, .9222, .9319, .9403, .9477, .9544, .9602, .9653]
tables = {"1b (reference)": (HT, A, B), "4-min first compartment": ([4] + HT[1:], [1.2599] + A[1:], [.5050] + B[1:])}
for name, (ht, a, b) in tables.items():
    rows = []
    for d in (3, 21, 90):
        A0 = 1 + mpf(d) / 10
        v = max((log(2) / mpf(str(h))) * (mpf(str(ai)) + (1 / mpf(str(bi)) - 1) * A0) / (2 * (1 / mpf(str(bi)) - 1)) for h, ai, bi in zip(ht, a, b))
        rows.append(f"{d} m: {mp.nstr(v * 10, 6)} m/min")
    dmax = min(((2 * (1 / mpf(str(bi)) - 1) * mpf("0.9") / (log(2) / mpf(str(h))) - mpf(str(ai))) / (1 / mpf(str(bi)) - 1) - 1) * 10
               for h, ai, bi in zip(ht, a, b))
    print(f"{name}: " + "; ".join(rows) + f"; deepest start meeting the condition at 9 m/min: {mp.nstr(dmax, 6)} m")
