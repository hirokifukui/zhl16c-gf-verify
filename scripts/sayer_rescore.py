"""Equivalent GF of the no-stop times measured by Sayer, Azzopardi and Sieber (2014)
for 43 dive-computer models compressed simultaneously in one chamber
(Diving Hyperb Med 44(4):193-201, Table 3: mean maximum no-decompression dive
durations, n = 1-3, at nominal 15, 20, 30, 40 and 50 msw; default settings, sea water).

Reference protocol as in maxgf.py. A measured time t is a dive duration (from the start
of compression); the plan is: descent at 18 m/min (the fast regime of the study,
16.7-20 m/min), stay until t, direct ascent at 9 m/min. The equivalent GF at depth d is
E_d(t) = certified GF of that plan. E_d is non-decreasing in t.

Per model:
  - E_d(t) at each tested depth;
  - the smallest tolerance e (minutes, 0.25-min steps) such that one constant GF lies in
    [E_d(t_d - e), E_d(t_d + e)] at every tested depth (certified non-empty intersection);
  - whether that holds at e = 1 min.
Sensitivity: instantaneous descent (stay t at depth)."""
import sys
from fractions import Fraction as F
from maxgf import certify, fmt_near

DEPTHS = (15, 20, 30, 40, 50)
N = None
DATA = [  # Table 3 of Sayer et al. (2014); None = blank cell
 ("DCIEM (table)", 75.0, 35.0, 15.0, 8.0, 6.0),
 ("Buhlmann/SAA (table)", 75.0, 35.0, 17.0, 10.0, 5.0),
 ("UEMIS SDA", 70.0, 33.3, 15.7, 11.5, 8.7),
 ("Apeks Quantum", 60.7, 35.3, 16.0, 11.0, 10.0),
 ("Tusa DC Sapience", 60.0, N, N, 11.0, 10.0),
 ("Tusa DC Hunter", 65.0, 37.0, 17.0, 11.3, 10.0),
 ("Scubapro Xtender", 65.3, 37.0, 17.0, 11.3, 10.0),
 ("Cressi Archimede 2", 64.3, 38.0, 17.0, 11.0, 10.3),
 ("Cressi Edy II", 64.7, 38.0, 17.0, 11.3, 10.3),
 ("Apeks Pulse", 65.0, 38.0, 17.0, 11.0, 10.7),
 ("Mares Nemo Excel", 65.3, 37.0, 17.3, 12.3, 10.0),
 ("Oceanic Veo 250", 65.0, 35.0, 19.0, 12.5, 9.7),
 ("Mares Nemo", 66.7, 37.3, 17.3, 12.3, 10.0),
 ("Mares Nemo Wide", 66.3, 37.7, 17.3, 12.3, 10.0),
 ("Mares Puck wrist", 66.3, 37.7, 17.3, 12.3, 10.0),
 ("Mares Puck Air", 65.7, 37.3, 17.7, 12.3, 10.0),
 ("Mares Nemo Air", 66.7, 37.5, 17.3, 12.3, 10.0),
 ("Mares Icon HD", 64.0, 41.0, 17.5, 12.0, 10.0),
 ("Uwatec Smart Com", 66.0, 38.0, 17.3, 12.7, 10.7),
 ("Uwatec Aladin Prime", 67.3, 38.0, 17.0, 12.7, 10.7),
 ("Uwatec Aladin Tec 2 G", 67.3, 38.0, 17.3, 12.7, 10.7),
 ("Uwatec Galileo Sol", 67.3, 38.3, 17.3, 12.7, 10.7),
 ("Uwatec Galileo Terra", 67.3, 38.3, 17.3, 12.7, 10.7),
 ("Uwatec Galileo Luna", 67.7, 38.7, 17.3, 12.7, 10.7),
 ("Uwatec Smart Tec", 67.3, 38.3, 17.7, 12.7, 10.7),
 ("Beuchat Voyager", 69.3, 42.0, 18.3, 11.7, 10.0),
 ("Suunto Vyper Air", 70.3, 40.7, 19.3, 12.0, 10.0),
 ("Suunto Spyder", 72.0, 41.7, 19.0, 11.7, 10.0),
 ("Suunto Cobra 3", 70.0, 41.0, 19.3, 12.0, 10.0),
 ("Suunto Vyper", 70.0, 41.0, 19.3, 12.0, 10.0),
 ("Suunto Cobra 2", 69.3, 41.0, 19.7, 12.0, 10.0),
 ("Suunto Vyper 2", 70.3, 41.0, 19.7, 12.0, 10.0),
 ("Suunto Stinger", 72.3, 41.3, 19.0, 12.0, 10.0),
 ("Suunto Vytec DS black", 69.7, 41.0, 20.0, 12.0, 10.0),
 ("Suunto D4", 70.0, 41.0, 20.0, 12.0, 10.0),
 ("Suunto Vytec silver", 70.0, 41.0, 20.0, 12.0, 10.0),
 ("Suunto D9", 70.3, 41.0, 20.0, 12.0, 10.0),
 ("Suunto D6", 70.3, 41.0, 20.0, 12.0, 10.0),
 ("Uwatec Aladin One", 68.0, N, N, N, 11.0),
 ("Seemann XP 5", 84.3, 44.0, 20.3, 12.3, 10.7),
 ("Oceanic VT 3", 82.3, 46.3, 21.5, 12.0, 11.0),
 ("Oceanic Pro Plus 2", 80.3, 46.7, 21.7, 14.0, 10.7),
 ("Mares Nemo Sport", 65.0, 38.3, 19.0, 15.3, 15.3),
 ("Oceanic Datamask HUD", 82.7, 46.5, 22.0, 13.7, 11.3),
 ("Oceanic Atom 2", 83.7, 46.7, 21.7, 13.7, 11.3),
]
DESC, ASC = 18, 9
INSTANT = "--instant" in sys.argv

_c = {}
def tmin(d):
    """Shortest physical dive duration at depth d: the descent (zero bottom time)."""
    return F(0) if INSTANT else F(d, DESC)


def E(d, t):
    """Certified GF of the plan of duration t at depth d; None if t < tmin(d) (no such plan).
    A bottom time of zero is a valid plan."""
    t = F(t).limit_denominator(1000)
    key = (d, t)
    if key not in _c:
        if t < tmin(d):
            segs = None
        elif INSTANT:   # tissues at surface equilibrium on arrival at depth (limit of fast descents)
            segs = [("stay", d, d, t), ("move", d, 0.0, F(d, ASC))]
        else:
            tdesc = F(d, DESC)
            segs = [("move", 0.0, d, tdesc), ("stay", d, d, t - tdesc), ("move", d, 0.0, F(d, ASC))]
        _c[key] = certify(segs)["g"] if segs else None
    return _c[key]


def common(rows, e):
    """One constant GF in [E_d(t_d - e), E_d(t_d + e)] at every depth, with each time window
    intersected with the physical durations [tmin(d), inf). An empty window gives "no"."""
    lo_in, hi_in, lo_out, hi_out = 0, 9, 0, 9
    for d, t in rows:
        t = F(t).limit_denominator(1000)
        if t + e < tmin(d):
            return "no", None
        a, b = E(d, max(t - e, tmin(d))), E(d, t + e)
        lo_in, lo_out = max(lo_in, a.b), max(lo_out, a.a)
        hi_in, hi_out = min(hi_in, b.a), min(hi_out, b.b)
    # closed sets [E(t-e), E(t+e)]: non-empty iff max lower <= min upper (a single touching point counts)
    if lo_in <= hi_in:
        return "yes", (lo_in, hi_in)
    if lo_out > hi_out:
        return "no", None
    return "undetermined", None


def tol(rows):
    e = F(0)
    while e <= 30:
        r, iv_ = common(rows, e)
        if r == "yes":
            return e, iv_
        if r == "undetermined":
            return e, "undetermined"
        e += F(1, 4)
    return None, None


if __name__ == "__main__":
    out = [f"# Sayer et al. (2014) Table 3 rescored — descent {'instantaneous' if INSTANT else '18 m/min'}, ascent 9 m/min", "",
           "| model | E15 | E20 | E30 | E40 | E50 | spread | one GF within ±1 min | smallest tolerance (min) | GF range at that tolerance |",
           "|---|---:|---:|---:|---:|---:|---:|---|---:|---|"]
    summ = []
    for name, *ts in DATA:
        rows = [(d, t) for d, t in zip(DEPTHS, ts) if t is not None]
        es = {d: E(d, t) for d, t in rows}
        cells = [fmt_near(es[d], 3) if d in es and es[d] is not None else "" for d in DEPTHS]
        mids = [float(es[d].mid) for d in es]
        r1, _ = common(rows, F(1))
        e, rg = tol(rows)
        rgs = rg if isinstance(rg, str) or rg is None else f"{float(rg[0]):.3f}–{float(rg[1]):.3f}"
        out.append(f"| {name} | " + " | ".join(cells) + f" | {max(mids) - min(mids):.3f} | {r1} | {float(e):g} | {rgs} |")
        summ.append((name, es, r1, e))
    comp = [s for s in summ if "(table)" not in s[0]]
    out += ["", f"Computers: {len(comp)}. Reproduced by one constant GF within ±1 min at all tested depths: "
            f"{sum(s[2] == 'yes' for s in comp)}; not: {sum(s[2] == 'no' for s in comp)}; undetermined: {sum(s[2] == 'undetermined' for s in comp)}."]
    for d in DEPTHS:
        v = [float(s[1][d].mid) for s in comp if d in s[1] and s[1][d] is not None]
        v.sort()
        out.append(f"{d} msw: equivalent GF across {len(v)} computers {v[0]:.3f}–{v[-1]:.3f} (median {v[len(v)//2]:.3f})")
    txt = "\n".join(out)
    open("sayer_rescore_out" + ("_instant" if INSTANT else "") + ".md", "w").write(txt + "\n")
    print(txt)
