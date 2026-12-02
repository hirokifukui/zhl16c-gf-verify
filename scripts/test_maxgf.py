"""Regression tests for maxgf.py.
Run: python3 test_maxgf.py  (prints PASS/FAIL per case, exit code 1 on any failure)."""
import sys
from fractions import Fraction
F = Fraction
from mpmath import mpf
import maxgf as M
from fractions import Fraction as _Fr
D142 = _Fr(71, 5)   # 14.2 m = 2.42 bar, exact decimal input (not the binary64 value of 14.2)

ok = True
def check(name, cond, info=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info else ""))
    ok &= bool(cond)

# 1. binary64 boundary (rate-qualified synthetic plan)
B = [("move", 0.0, 18.0, 1), ("stay", 18.0, 18.0, 20), ("move", 18.0, 0.0, 2)]
c = M.certify(B)
g_old = 0.5495183518965974          # nearest binary64 to the certified value
check("boundary: nearest binary64 lies below the true lower end", Fraction(g_old) < M.to_frac(c["g"], "lo"))
up = M.up_float(c["g"])
check("boundary: outward upper float >= true upper end", Fraction(up) >= M.to_frac(c["g"], "hi"), repr(up))
check("boundary: complies at L=H=outward upper float",
      M.complies(B, up, up, None)["verdict"] == "comply")
check("boundary: violates at L=H=nearest binary64",
      M.complies(B, g_old, g_old, None)["verdict"] == "violate")
check("boundary: unique witness", c["unique"], str(c["witnesses"][0]["compartment"]))
ok_rate = all(M.rate_ok(p)[0] for p in M.pieces(B, 6.0)[0] if p["asc"])
check("boundary: rate condition holds on the ascent", ok_rate)

# 2. slow counterexample: endpoints comply at 20/90 with anchor 6 m, interior violates
S = [("move", 0, D142, 60), ("stay", D142, D142, 10080), ("move", D142, 6, 755), ("move", 6, 0, 800)]
r = M.complies(S, Fraction("0.2"), Fraction("0.9"), 6)
check("counterexample: verdict violate (interior)", r["verdict"] == "violate" and r["reason"] == "interior",
      r["verdict"] + "; " + "; ".join(r["notes"]))
cs = M.certify(S)
check("counterexample: g* = 0.8965777262 (c16, surfacing)",
      M.fmt_near(cs["g"], 10) == "0.8965777262" and cs["witnesses"][0]["compartment"] == 16)

# 3. no anchor: GF_high on the whole plan, as engine.Model.plan (descent 20 m/min, ascent 9 m/min)
N = [("move", 0.0, 15.0, Fraction(15, 20)), ("stay", 15.0, 15.0, 20), ("move", 15.0, 0.0, Fraction(15, 9))]
cn = M.certify(N)
check("no anchor: g* = 0.4353522591", M.fmt_near(cn["g"], 10) == "0.4353522591")
check("no anchor: complies with 40/85", M.complies(N, "0.40", "0.85", None)["verdict"] == "comply")
h = M.h_min(N, "0.40", None)
check("no anchor: Hmin = g* (> L)", h["status"] == "ok" and M.fmt_near(h["H"], 10) == "0.4353522591")
h2 = M.h_min(N, "0.50", None)
check("no anchor: Hmin = L when L > g*", M.fmt_near(h2["H"], 10) == "0.5000000000")

# 4. domain 0 <= L <= H
try:
    M.complies(N, "0.5", "0.4", None); check("L > H rejected", False)
except ValueError:
    check("L > H rejected", True)
try:
    M.complies(N, "-0.1", "0.4", None); check("L < 0 rejected", False)
except ValueError:
    check("L < 0 rejected", True)

# 5. zero floor: every endpoint rho negative
Z = [("stay", 0.0, 0.0, 30)]
cz = M.certify(Z)
check("zero floor: g* = 0, no witness, flagged", cz["zero_floor"] == "active" and cz["witnesses"] == [], cz["note"])

# 6. outward formatting
check("fmt_up never below the value", Fraction(M.fmt_up(c["g"], 6)) >= M.to_frac(c["g"], "hi"))
check("fmt_down never above the value", Fraction(M.fmt_down(c["g"], 6)) <= M.to_frac(c["g"], "lo"))

# 7. slow region (800-min example, L = 0.20, anchor 6 m): rigorous interior verdicts
for Hs, want in (("0.90", "violate"), ("0.90802", "violate"), ("0.90803", "comply"),
                 ("0.90802770563098", "violate"), ("0.90802770563100", "comply")):
    rr = M.complies(S, "0.20", Hs, 6)
    check(f"slow region: H={Hs} -> {want}", rr["verdict"] == want, rr["verdict"])
rr = M.complies(S, "0.20", "0.90802770563098", 6)
tv = rr["interior"]["t_piece"]
check("slow region: just below Hmin the certified violation is compartment 16 near 306.1 min",
      rr["interior"]["compartment"] == 16 and 306 < float(tv.a) and float(tv.b) < 306.2, M.fmt_near(tv, 4))
hb = M.h_min_bracket(S, "0.20", 6)
check("slow region: Hmin bracket inside (0.90802770563098, 0.90802770563100)",
      Fraction("0.90802770563098") <= hb["lo"] and hb["hi"] <= Fraction("0.90802770563100"),
      f"{float(hb['lo'])}..{float(hb['hi'])}")
check("slow region: endpoint-only value 0.8965777262 is only a lower bound (rate condition fails)",
      M.fmt_near(hb["endpoint"]["H"], 10) == "0.8965777262" and hb["endpoint"]["rate_ok"] is False)

# 8. 40-digit exit: outward strings survive a CSV/JSON round trip without changing the verdict
import json, io, csv as _csv
true_lo = Fraction("0.549518351896597462412282")
s_up, s_dn = M.fmt_up(c["g"], 24), M.fmt_down(c["g"], 24)
buf = io.StringIO(); _csv.writer(buf).writerow([s_dn, s_up]); back = next(_csv.reader(io.StringIO(buf.getvalue())))
j = json.loads(json.dumps({"lo": s_dn, "hi": s_up}))
check("exit: 24-digit outward bounds bracket the value", Fraction(back[0]) <= true_lo <= Fraction(back[1]), f"{s_dn}..{s_up}")
check("exit: reloaded upper bound complies, reloaded lower bound violates",
      M.complies(B, j["hi"], j["hi"], None)["verdict"] == "comply"
      and M.complies(B, j["lo"], j["lo"], None)["verdict"] == "violate")

# 9. domain and ambiguous boundaries
hz = M.h_min(S, "0.19", 6)
check("u = 0 endpoint needs more than L: infeasible", hz["status"] == "infeasible", str(hz["active"]))
M.set_precision(12)
try:
    gap = M.to_frac(c["g"], "hi") + Fraction(1, 10**30)
    ru = M._complies_once(B, gap, gap, None)["verdict"]
finally:
    M.set_precision(40)
check("precision limit: a boundary closer than the working precision is undetermined", ru == "undetermined", ru)
M.set_precision(3)
try:
    ct = M.certify(B)
finally:
    M.set_precision(40)
check("unseparated witnesses are reported, not guessed", (not ct["unique"]) == (len(ct["witnesses"]) > 1)
      and (ct["unique"] or "not separated" in ct["note"]), ct["note"] or "unique")

# 10. pressure map is restored after a sensitivity run
M.set_pressure("1.01325", "0.09985"); M.set_pressure("1", Fraction(1, 10))
check("pressure map restored", M.fmt_near(M.certify(N)["g"], 10) == "0.4353522591")

# 11. input spellings: the same physical plan gives the same verdict
Sx = [("move", 0, F("14.2"), 60), ("stay", F("14.2"), F("14.2"), 10080), ("move", F("14.2"), 6, 755), ("move", 6, 0, 800)]
Ss = [(k, str(a), str(b), str(T)) for k, a, b, T in Sx]
r1 = M.complies(Sx, "0.20", "0.90", 6)["verdict"]; r2 = M.complies(Ss, "0.20", "0.90", "+6.0")["verdict"]
check("spelling invariance, 800-min plan (rational vs decimal strings, anchor '+6.0')", r1 == r2 == "violate", f"{r1}/{r2}")
P20 = [("move", 0, 20, 1), ("stay", 20, 20, 60), ("move", 20, 9, 1), ("stay", 9, 9, 60), ("move", 9, 0, 1)]
P20s = [(k, str(a), str(b), str(T)) for k, a, b, T in P20]
r1 = M.complies(P20, "0.20", "0.90", 20)["verdict"]; r2 = M.complies(P20s, "0.20", "0.90", "20")["verdict"]
check("spelling invariance, 20-m plan (integers vs str())", r1 == r2, f"{r1}/{r2}")
# 12. bracket returns a valid upper end (H = L floor case) that re-scores as comply
FL = [("move", 0, 3, 1), ("stay", 3, 3, 1), ("move", 3, 0, 800)]
hb = M.h_min_bracket(FL, "0.20", 3)
rv = M.complies(FL, "0.20", hb["hi"], 3)["verdict"]
check("floor case: returned upper end >= L and complies", hb["hi"] >= Fraction(1, 5) and rv == "comply", f"{hb['hi']} {rv}")
# 13. requested tolerance is met when status is ok
hb = M.h_min_bracket(S, "0.20", 6, tol=Fraction(1, 10**21))
check("bracket meets a 1e-21 tolerance when status is ok", hb["status"] != "ok" or hb["hi"] - hb["lo"] <= Fraction(1, 10**21),
      f"{hb['status']} width {float(hb['hi'] - hb['lo']):.2e}")

# 14. tolerance is also honoured on the fast branch (rate condition met; endpoint enclosure only)
R20 = [("move", 0, 20, Fraction(20, 18)), ("stay", 20, 20, 30), ("move", 20, 0, Fraction(20, 9))]
hb = M.h_min_bracket(R20, "0.30", 6, tol=Fraction(1, 10**75))
w = hb["hi"] - hb["lo"] if hb["hi"] is not None else None
check("fast branch: status ok implies width <= 1e-75 (else undetermined)",
      hb["endpoint"]["rate_ok"] and (hb["status"] != "ok" or w <= Fraction(1, 10**75)),
      f"{hb['status']} width {float(w):.2e}")
check("fast branch: returned upper end never violates at default precision", M.complies(R20, "0.30", hb["hi"], 6)["verdict"] in ("comply", "undetermined"))
check("fast branch: working precision restored", M.iv.dps == 40)
M.set_precision(hb["dps"])
check("fast branch: upper end complies when replayed at the returned precision",
      M.complies(R20, "0.30", hb["hi"], 6)["verdict"] == "comply", f"dps {hb['dps']}")
M.set_precision(40)
# 15. printed decimal enclosures contain the value (outward rounding)
x = M.certify(B)["g"]
check("outward print: fmt_down <= lower end and fmt_up >= upper end",
      Fraction(M.fmt_down(x, 12)) <= M.to_frac(x, "lo") and Fraction(M.fmt_up(x, 12)) >= M.to_frac(x, "hi"))
# 16. closed sets: a single touching point counts as a common GF (Sayer tolerance search)
import sayer_rescore as SR
SR._c.clear()
_E = SR.E
vals = {(15, 59): "0.75", (15, 61): "0.875", (50, 9): "0.875", (50, 11): "1.0"}  # exact binary values
SR.E = lambda d, t: M.iv.mpf(vals[(d, t)])
r = SR.common([(15, 60), (50, 10)], 1)
vals[(15, 61)] = "0.8125"
r2 = SR.common([(15, 60), (50, 10)], 1)
SR.E = _E
check("closed sets: one-point contact is non-empty, a gap is empty", r[0] == "yes" and r2[0] == "no", f"{r[0]}/{r2[0]}")
# 18. negative durations are rejected
try:
    M.certify([("move", 0, 20, Fraction(20, 18)), ("stay", 20, 20, -1)]); neg_ok = False
except ValueError:
    neg_ok = True
check("negative segment duration rejected", neg_ok)
# 19. every public function rejects the same invalid plans
BAD = {
    "negative duration": [("move", 0, 10, Fraction(10, 18)), ("stay", 10, 10, -1), ("move", 10, 0, Fraction(10, 9))],
    "stay that changes depth": S[:3] + [("stay", 6, 0, 800)],
    "stop that changes depth": S[:3] + [("stop", 6, 0, 800)],
    "unknown kind": S[:3] + [("bogus", 6, 0, 800)],
    "discontinuous plan": [("move", 0, 20, Fraction(20, 18)), ("stay", 18, 18, 10), ("move", 18, 0, 2)],
}
calls = {"certify": lambda p: M.certify(p), "complies": lambda p: M.complies(p, "0.2", "0.9", 6),
         "h_min": lambda p: M.h_min(p, "0.2", 6), "h_min_bracket": lambda p: M.h_min_bracket(p, "0.2", 6)}
for bname, plan in BAD.items():
    rej = []
    for fname, f in calls.items():
        try:
            f(plan); rej.append(False)
        except ValueError:
            rej.append(True)
    check(f"invalid plan rejected by all four public functions: {bname}", all(rej), str(rej))
check("instantaneous descent and zero bottom time remain valid",
      M.complies([("stay", 20, 20, 0), ("move", 20, 0, Fraction(20, 9))], "0.4", "0.85", None)["verdict"] == "comply")
# 20. h_min_bracket reports the precision of its upper end on both branches; the upper end complies
for Lb in ("0.20", "0.95"):            # rate condition fails: bisection branch
    hb = M.h_min_bracket(S, Lb, 6)
    v = M.complies(S, Lb, hb["hi"], 6)["verdict"] if hb.get("dps") else None
    check(f"bisection branch at L={Lb}: status ok, dps returned, upper end complies",
          hb["status"] == "ok" and hb.get("dps") == M.iv.dps and v == "comply", f"{hb['status']}/{hb.get('dps')}/{v}")
hb = M.h_min_bracket(N, "0.40", None, tol=Fraction(1, 10**60))   # rate qualified, needs more digits
old = M.iv.dps; M.set_precision(hb["dps"])
try:
    v = M.complies(N, "0.40", hb["hi"], None)["verdict"]
finally:
    M.set_precision(old)
check("rate-qualified branch: higher precision reported and the upper end complies at it",
      hb["status"] == "ok" and hb["dps"] > old and v == "comply", f"{hb['dps']}/{v}")
# 21. Sayer per-model windows are intersected with physical durations
SR._c.clear()
check("Sayer window: 15 m 2 min with 50 m 3 min at ±1 min has no common GF",
      SR.common([(15, 2), (50, 3)], 1)[0] == "no")
check("Sayer window: zero bottom time is a valid plan", SR.E(50, Fraction(50, 18)) is not None)
check("Sayer window: a window entirely before arrival is empty", SR.common([(50, 1)], 1)[0] == "no")
# 17. a stated lower bound is rounded down (second differences, S3)
import slow_region as SRG
sd = Fraction("0.00087106860196")
check("second-difference bound rounded down to 4 significant digits",
      SRG.sci_down(sd, 4) == "8.710e-04" and Fraction("8.710e-4") <= sd, SRG.sci_down(sd, 4))

# 22. tie at L = H = g*: an endpoint and the domain bound H >= L bind together
gt = M.certify(R20)
Lt = M.to_frac(gt["g"], "hi")
ht = M.h_min(R20, Lt, 6)
notes = [a.get("note", "") for a in ht["active"]]
ends = [a for a in ht["active"] if "compartment" in a]
check("tie: least H equals L, reported with the binding endpoint and the domain bound",
      ht["status"] == "ok" and ends and any("domain bound" in n for n in notes), str(ht["active"]))
# 23. one-shot iterables are rejected by every public function (they would be consumed by validation)
for oname, mk in (("iterator", lambda: iter(S)), ("generator", lambda: (x for x in S))):
    rej = []
    for fname, f in calls.items():
        try:
            f(mk()); rej.append(False)
        except ValueError:
            rej.append(True)
    check(f"one-shot {oname} rejected by all four public functions", all(rej), str(rej))
check("the same plan as a tuple gives the list verdict",
      M.complies(tuple(S), "0.2", "0.9", 6)["verdict"] == M.complies(S, "0.2", "0.9", 6)["verdict"] == "violate")
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
