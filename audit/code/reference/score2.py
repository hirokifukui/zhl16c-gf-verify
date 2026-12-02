"""Score driver schedules in the reference model, with explicit evaluation conditions.

stdin : driver lines 'depth bt gfl gfh [anchor_m] | A d0 d1 t; S d d t; ...' (minutes)
stdout: JSON lines, one per input line.

Environment (all optional; defaults give the reference protocol 1b / W 0.0627 / 0.79 / surface 1.0):
  ANCHOR   = native | stop            anchor rule of driverline.py (default native): the driver's positive
                                      anchor_m, else the deepest stop; or always the deepest stop
  W        = water vapour, bar        (e.g. 0.0493 for the OSTC4 value)
  FINSP    = inert fraction breathed  (default 0.79)
  FINIT    = inert fraction of the initial surface-equilibrium tissue (default = FINSP)
  SURF, BAR_PER_M = surface pressure (bar) and depth-to-pressure factor (default 1.0 and 0.1)
  T1       = 'half,a,b' replaces the nitrogen coefficients of compartment 1 (e.g. '4,1.2599,0.5050')
  COND     = free text copied to every row as 'cond' (source commit, patches, update step, ...)

Every row carries the model condition actually used ('model'), the interval endpoints of g*
rounded outward (g_lo = largest binary64 <= lower end, g_hi = smallest binary64 >= upper end),
and h_min with its status and rate-condition flag."""
import json, os, sys
from fractions import Fraction as F
import maxgf as M
import driverline as D
from mpmath import iv

MODE = D.anchor_mode()
W = os.environ.get("W", "0.0627")
FINSP = os.environ.get("FINSP", "0.79")
FINIT = os.environ.get("FINIT", FINSP)
T1 = os.environ.get("T1", "")
COND = os.environ.get("COND", "")

_build = M._Consts.build


def _build_variant(self):
    _build(self)
    self.W = M.q(W)
    self.F = M.q(FINSP)
    if T1:
        h, a, b = T1.split(",")
        self.A[0] = M.q(a); self.B[0] = M.q(b); self.C[0] = 1 / self.B[0] - 1
        self.K[0] = iv.ln(2) / M.q(h)


M._Consts.build = _build_variant
M.K.build()
M.equilibrium = lambda: [M.q(FINIT) * (M.K.SURF - M.K.W)] * 16
if os.environ.get("BAR_PER_M") or os.environ.get("SURF"):
    M.set_pressure(os.environ.get("SURF", "1"), M.exact(os.environ.get("BAR_PER_M", "0.1")))

MODEL = dict(coeffs="ZHL-16C 1b N2" + (f", compartment 1 = {T1}" if T1 else ""),
             W=W, f_inspired=FINSP, f_initial=FINIT, surface_bar=os.environ.get("SURF", "1.0"),
             bar_per_m=os.environ.get("BAR_PER_M", "0.1"), anchor=MODE)
for line in sys.stdin:
    if "|" not in line:
        continue
    h, segs, anchor, native, err = D.parse(line, MODE)
    d, bt, gl, gh = h[:4]
    rec = dict(depth=float(d), bt=float(bt), gf=[int(gl), int(gh)], cond=COND, model=MODEL)
    if err:
        rec["error"] = err; print(json.dumps(rec)); continue
    try:
        c = M.certify(segs)
        v = M.complies(segs, F(int(gl), 100), F(int(gh), 100), anchor)
        h = M.h_min(segs, F(int(gl), 100), anchor) if anchor is not None else None
        rec.update(
            g_lo=M.down_float(c["g"]), g_hi=M.up_float(c["g"]),
            verdict=v["verdict"], reason=v.get("reason"),
            anchor=float(anchor) if anchor is not None else None,
            anchor_driver=float(native) if native is not None else None,
            anchor_source=("driver" if (MODE == "native" and anchor is not None and anchor == native)
                           else ("deepest_stop" if anchor is not None else "none")),
            hmin=None if h is None else dict(
                status=h["status"], rate_ok=h["rate_ok"],
                lo=M.down_float(h["H"]) if h.get("H") is not None else None,
                hi=M.up_float(h["H"]) if h.get("H") is not None else None),
            stops=len([s for s in segs if s[0] == "stop"]),
            worst_slack_lo=M.down_float(v["worst"][0]), worst_seg=v["worst"][1],
            worst_depth=v["worst"][2], worst_comp=v["worst"][3])
    except ValueError as e:
        rec["error"] = "invalid plan: " + str(e)
    print(json.dumps(rec))
