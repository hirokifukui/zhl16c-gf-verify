"""Six public implementations as parameter vectors; same dives; divergence.
DecoTengu ZH_L16C_GF uses compartment 1 = 4.0 min (variant C-1, decotengu/model.py);
Subsurface anchor is max(GF_low ceiling, surface + 1 bar) (core/deco.cpp, gf_low_position_min);
the Baker row keeps Baker's stop rules with C-1b coefficients and is named accordingly
(gfdeco.f itself is ZH-L16B/GF; native runs are in native_runs.py)."""
from dataclasses import replace
from engine import Params, Model
IMPL = {
 "Baker-type (C-1b)": Params(variant="C-1b", pw=0.0567, anchor="baker_round", check="dest",  bar_per_m=0.1,      v_up=10),
 "Subsurface":     Params(variant="C-1b", pw=0.0627, anchor="unrounded_floor", anchor_floor_bar=1.0, check="exact", bar_per_m=0.101043, v_up=9),
 "OSTC4":          Params(variant="C-1b", pw=0.0493, anchor="first_stop",  check="dest",  bar_per_m=0.1,      v_up=10, stop_res=1/6),
 "hwOS":           Params(variant="C-1",  pw=0.0627, anchor="first_stop",  check="exact", bar_per_m=0.09807,  v_up=10),
 "DecoTengu(16C)": Params(variant="C-1",  pw=0.0627, anchor="first_stop",  check="dest",  bar_per_m=0.09985,  v_up=10),
 "dive-deco":      Params(variant="C-1",  pw=0.0627, anchor="unrounded",   check="start", bar_per_m=0.1,      v_up=10, stop_res=0.1),
}
GFS = [(0.30, 0.70), (0.40, 0.85), (0.50, 0.80)]
PROF = [("30m/25", [(30, 25)]), ("40m/20", [(40, 20)]), ("45m/30", [(45, 30)]), ("50m/25", [(50, 25)]), ("multilevel 30/40→21/15", [(30, 40), (21, 15)])]
if __name__ == "__main__":
  for gl, gh in GFS:
      print(f"\n=== GF {int(gl*100)}/{int(gh*100)} === total stop time (min), first stop (m), self-consistency check")
      print(f"{'implementation':16s}" + "".join(f"{n:>20s}" for n, _ in PROF) + "   NDL18/30")
      for name, p in IMPL.items():
          m = Model(replace(p, gf_lo=gl, gf_hi=gh)); cells = []
          for n, pr in PROF:
              r = m.plan(pr)
              cells.append(f"{r['total_stop']:6.1f} f{(r['first'] or 0):4.1f} {'✓' if m.verify(r) else '✗'}")
          nd = (m.ndl(18), m.ndl(30))
          print(f"{name:16s}" + "".join(f"{c:>20s}" for c in cells) + f"   {nd}")
