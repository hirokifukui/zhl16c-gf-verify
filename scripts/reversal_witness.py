"""(1) The independent reversal witness (18 m / 50 min, GF_low 0.30 vs 0.35,
GF_high 0.70) re-run in our engine; (2) the population behind reversals.csv:
plans, adjacent 0.05 comparisons, reversals, and the 1-min / 0.1-min pairing."""
import itertools, collections, csv
from engine import Params, Model

# (1) witness: anchor = GF_low ceiling rounded up to the 3 m grid; 1-min stops;
# exact linear-GF check; descent 18 m/min; no NDL bypass (ndl_rule gf_lo).
base = Params(p_surf=1.0, v_down=18, v_up=9, gf_hi=0.70, anchor="first_stop", check="exact",
              ndl_rule="gf_lo", stop_res=1.0)
for gl in (0.30, 0.35):
    m = Model(Params(**{**base.__dict__, "gf_lo": gl}))
    r = m.plan([(18, 50)])
    print(f"witness GF_low {gl}: anchor {r['first']} m, stops {r['stops']}, total {r['total_stop']}, verify {m.verify(r)}")

# (2) population of reversals.csv
gfs = [x/100 for x in range(30, 101, 5)]
for res in (1.0, 0.1):
    c = collections.Counter(); keys = set()
    for D, BT, gh in itertools.product(range(21, 61, 3), [5, 10, 20, 30, 45, 60], [0.7, 0.85, 1.0]):
        prev = None
        for gl in gfs:
            if gl > gh: break
            m = Model(Params(gf_lo=gl, gf_hi=gh, v_up=9, check="exact", ndl_rule="gf_lo", stop_res=res))
            r = m.plan([(D, BT)]); c["plans"] += 1
            if not r["ok"]: c["failed"] += 1; continue
            if prev is not None:
                c["pairs"] += 1
                if r["total_stop"] > prev[1] + 1e-9:
                    c["reversals"] += 1; keys.add((D, BT, gh, prev[0], gl))
                    c["anchor_shallower"] += r["first"] < prev[2]
            prev = (gl, r["total_stop"], r["first"])
    print(f"stop_res {res}: {dict(c)}")
    if res == 1.0: k1 = keys
    else: k01 = keys
print("reversal pairs at both resolutions:", len(k1 & k01), "| 1-min only:", len(k1 - k01), "| 0.1-min only:", len(k01 - k1))
