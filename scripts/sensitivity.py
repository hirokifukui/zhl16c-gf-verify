"""One-at-a-time sensitivity of NDL and total stop time to each Params field."""
from dataclasses import replace
from engine import Params, Model
base = Params(gf_lo=0.40, gf_hi=0.85, check="dest")
variants = [
    ("base (C-1b, pw .0627, GF40/85, dest, 9 m/min, last 3 m, 10m=1bar)", {}),
    ("variant C-1 (4.0 min)", dict(variant="C-1")),
    ("b45 approx", dict(b45="approx")),
    ("pw 0.0493", dict(pw=0.0493)),
    ("pw 0.0567", dict(pw=0.0567)),
    ("salt 0.10052 bar/m", dict(bar_per_m=0.10052)),
    ("fresh 0.09807 bar/m", dict(bar_per_m=0.09807)),
    ("last stop 6 m", dict(last_stop=6.0)),
    ("ascent 10 m/min", dict(v_up=10.0)),
    ("ascent 18 m/min", dict(v_up=18.0)),
    ("check interp (sound)", dict(check="interp")),
    ("check start (sound, conservative)", dict(check="start")),
    ("ndl_rule gf_lo", dict(ndl_rule="gf_lo")),
    ("anchor fixed 9 m", dict(anchor="fixed:9")),
    ("GF 30/70", dict(gf_lo=0.30, gf_hi=0.70)),
    ("GF 45/95", dict(gf_lo=0.45, gf_hi=0.95)),
]
deco = [[(30, 25)], [(40, 20)], [(45, 30)], [(30, 40), (21, 15)]]
print(f"{'setting':60s} NDL18 NDL24 NDL30 NDL40 | stop 30/25 40/20 45/30 multi | verify")
for name, kw in variants:
    p = replace(base, **kw); m = Model(p)
    ndl = [m.ndl(d) for d in (18, 24, 30, 40)]
    res = [m.plan(pr) for pr in deco]
    st = [int(r["total_stop"]) if r["ok"] else -1 for r in res]
    ver = all(m.verify(r) for r in res if r["ok"])
    print(f"{name:60s} {ndl[0]:5d} {ndl[1]:5d} {ndl[2]:5d} {ndl[3]:5d} | {st[0]:9d} {st[1]:5d} {st[2]:5d} {st[3]:5d} | {ver}")
