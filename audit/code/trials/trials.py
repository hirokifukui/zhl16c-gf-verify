"""Public man-trial schedules (air) -> certified GF in the reference model. Pressure conversion 33 fsw = 1 atm;
BT = leaving surface to leaving bottom; descent 60 fsw/min, ascent 30 fsw/min unless the report says otherwise.
status: 'confirmed' = schedule read from the report; 'abstract' = from abstract only, travel rates assumed."""
from fractions import Fraction as F
import maxgf as M
MPF = F(101325, 330000)
TRIALS = [
 dict(id="NEDU TR 11-06 shallow (VVal-18)", D=170, BT=30, stops=[(40,9),(30,20),(20,52),(10,93)], n=192, dcs=3, status="confirmed"),
 dict(id="NEDU TR 11-06 deep (BVM(3))", D=170, BT=30, stops=[(70,12),(60,17),(50,15),(40,18),(30,23),(20,17),(10,72)], n=198, dcs=10, status="confirmed", note="10 after case review; 11/198 as first reported"),
 dict(id="NEDU (Andrew & Doolette 2020) VVal-79 132 fsw/20", D=132, BT=20, stops=[(20,9)], n=96, dcs=0, status="confirmed: DHM 50:43, 60/30 fsw/min"),
 dict(id="DNC USN-Rev6 140/20 at 40 msw", D=132, BT=20, stops=[(20,7)], n=20, dcs=1, unit="treated/performed", status="via DHM 50:43; DNC travel rates assumed 60/30"),
 dict(id="DNC USN-Rev6 + 3 min at 3 msw", D=132, BT=20, stops=[(20,7),(10,3)], n=12, dcs=1, unit="treated/performed", status="via DHM 50:43; DNC travel rates assumed 60/30"),
]
def plan(t, desc=60, asc=30):
    D = F(t["D"])*MPF; td = F(t["D"], desc)
    segs = [("move",0,D,td),("stay",D,D,F(t["BT"])-td)]; cur = D
    for d,m in t["stops"]:
        x = F(d)*MPF; segs += [("move",cur,x,(cur-x)/(asc*MPF)),("stop",x,x,F(m))]; cur = x
    segs.append(("move",cur,0,cur/(asc*MPF)))
    return segs, F(t["stops"][0][0])*MPF
for t in TRIALS:
    segs, a = plan(t); g = M.certify(segs)["g"]
    unit = t.get("unit", "cases/dives")
    note = f"; {t['note']}" if "note" in t else ""
    print(f"{t['id']}: DCS {t['dcs']}/{t['n']} ({unit}{note})  g* = {M.fmt_down(g,4)}..{M.fmt_up(g,4)}  [{t['status']}]")
print("DNC, both schedules: 2 treated of 29 dives after excluding 3 censored dives (the schedule of the censored "
      "dives is not reported; per-schedule denominators 20 and 12 include them). Andrew & Doolette 2020 report 2/29.")
