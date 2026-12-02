"""Published external schedules rescored in the reference model (supplement/reference_planner/reconstructions.md).
The published stop tables are replayed as pressure paths under stated conventions;
the GF values are this study's rescoring, not values reported by the sources."""
from fractions import Fraction
from maxgf import certify, fmt_near


def sched(bottom, bt, stops, up, down=None, include_descent=False):
    segs = []
    if down:
        td = Fraction(bottom) / Fraction(down)
        segs.append(("move", 0.0, bottom, td))
        hold = Fraction(bt) - td if include_descent else Fraction(bt)
    else:
        segs.append(("move", 0.0, bottom, Fraction(1, 10**9))); hold = Fraction(bt)
    segs.append(("stay", bottom, bottom, hold))
    d = bottom
    for sd, st in stops + [(0, 0)]:
        segs.append(("move", d, sd, Fraction(str(d - sd)) / Fraction(str(up))))
        if st: segs.append(("stop", sd, sd, Fraction(str(st))))
        d = sd
    return segs


def w(c):
    x = c["witnesses"][0]
    return f"{x['depth_m']:g} m, c{x['compartment']}" + ("" if c["unique"] else " (tie)")


L = ["# external_schedules.py output", "",
     "| source | schedule | replay convention | g* | witness | verdict at 80/80 (TR rows) |", "|---|---|---|---:|---|---|"]
vd = lambda c: "comply" if c["g"].b <= 0.8 else ("violate" if c["g"].a > 0.8 else "undetermined")
ext = [("DecoTengu 0.14.1 usage example (ZH-L16B-GF 30/85)", 35, 40, [(18,1),(15,1),(12,4),(9,6),(6,10),(3,22)], 10, 20, True),
       ("DecoTengu 0.14.1 usage example (ZH-L16C-GF 30/85)", 35, 40, [(18,1),(15,1),(12,4),(9,6),(6,14),(3,26)], 10, 20, True)]
for name, bd, bt, st, up, down, inc in ext:
    c = certify(sched(bd, bt, st, up, down, inc))
    L.append(f"| {name} | {bd} m/{bt} min, stops {st} | descent {down} m/min included in {bt} min; ascent {up} m/min | {fmt_near(c['g'], 4)} | {w(c)} | - |")
sr = [("G2 TEK", [2, 9, 16, 26], 7), ("Perdix", [1, 5, 10, 24], 14), ("iX3M 2", [3, 6, 8, 19], 10.5)]
for name, times, rate in sr:
    st = list(zip([12, 9, 6, 3], times))
    for label, down, inc in (("instantaneous descent, 27 min at depth", None, False),
                             ("18 m/min descent, then 27 min at depth", 18, False),
                             ("18 m/min descent included in 27 min", 18, True)):
        c = certify(sched(42, 27, st, rate, down, inc))
        L.append(f"| Salm & Rozenblat TR 2026_04 slide 7, {name} planner (80/80) | 42 m/27 min air, stops {st} | {label}; constant ascent at the reported mean rate {rate} m/min | {fmt_near(c['g'], 4)} | {w(c)} | {vd(c)} |")
# the planners were set to fresh water (TR 2026_04, slide 4): displayed depths converted at 0.0980665 bar/m
k = Fraction("0.0980665") / Fraction("0.1")
for name, times, rate in sr:
    st = [(float(Fraction(dd) * k), t) for dd, t in zip([12, 9, 6, 3], times)]
    for label, down, inc in (("instantaneous descent, 27 min at depth", None, False),
                             ("18 m/min descent, then 27 min at depth", 18, False),
                             ("18 m/min descent included in 27 min", 18, True)):
        c = certify(sched(float(42 * k), 27, st, rate * float(k), down * float(k) if down else None, inc))
        L.append(f"| Salm & Rozenblat TR 2026_04 slide 7, {name} planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | {label}; displayed depths × 0.0980665 bar/m | {fmt_near(c['g'], 4)} | {w(c)} | {vd(c)} |")
L += ["", "Published values (sources): stop depths and minutes, and mean ascent rates (Salm & Rozenblat). "
      "Not published: the pressure path between stops and the descent convention; the GF values above are this study's rescoring. The report states that the three computers were set to fresh water (TR 2026_04, slide 4); how displayed depth maps to pressure is this study's assumption: the main rows read the displayed depths at 10 m = 1 bar, the fresh-water rows at 0.0980665 bar/m."]
t = "\n".join(L); print(t); open("external_schedules_out.md", "w").write(t + "\n")
