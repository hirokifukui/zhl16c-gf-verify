"""Certified GF and (GF_low, GF_high) compliance in the reference model.

Mathematics (Lean):
  * certGF_eq_planRho, planSafe_certGF (Deco/MaxGF.lean): for ascents and stops on
    a fixed gas, g* = max(0, max over segment endpoints and compartments of rho),
    rho = (P - A) / (a + c A), c = 1/b - 1, and g* itself complies;
  * wplanSafe_iff_wplanEnd (Deco/LHPlan.lean): with a fixed anchor, endpoint weights
    u0 <= u1 in [0,1], 0 <= L <= H, and the rate condition 2 c v >= k (a + c A0) on
    every piece whose GF varies, the plan complies at (L, H) at every instant iff
    (1-u) L + u H >= rho at every endpoint of every piece, for every compartment.
  * descents and stops with tissue at or below ambient: Lean theorem rise_safe_anyGF.

Reference protocol (fixed for the paper): ZHL-16C 1b nitrogen coefficients,
inert fraction 0.79, water vapour 0.0627 bar, surface 1.0 bar, 10 m = 1 bar,
surface equilibrium before the dive.

Numerics:
  * every quantity stays an mpmath interval (outward rounding) until the final
    comparison; nothing is converted to binary64 before a decision;
  * inputs (depths, durations, anchors, L, H) are taken as the exact rational value
    of the number given (a binary64 depth is its exact binary value; a decimal
    string or Fraction is exact);
  * decisions are three-valued: "comply", "violate", "undetermined"; when the
    enclosure straddles the boundary the precision is raised once, then
    "undetermined" is returned;
  * linear-GF pieces are checked against the rate condition; where it fails, an
    interval interior check (quadratic + exponential bound with bisection) is run;
    it returns comply / violate / undetermined;
  * floats printed by `fmt_up`/`fmt_down` are rounded outward.

Public functions
  certify(segs)                      -> dict: g* enclosure, witnesses, zero-floor flag
  complies(segs, L, H, anchor)       -> dict: verdict and reasons
  h_min(segs, L, anchor)             -> dict: least compliant GF_high enclosure or infeasible
  h_min_bracket(segs, L, anchor)     -> dict: certified bracket, also without the rate condition
  validate(segs)                     -> raises ValueError outside the theorems' domain
A plan is a list of segments (kind, d0, d1, T): kind in {"move","stay","stop"},
depths in m, T in min, as produced by engine.Model.plan.
Anchor convention (same as engine.Model.plan): anchor None means GF_high on the
whole plan; otherwise GF_low at and below the anchor and on the bottom/descent,
linear in depth from GF_low at the anchor to GF_high at the surface."""
from fractions import Fraction
import math
from mpmath import iv, mp, mpf

DPS = 40
iv.dps = DPS

T_1B = "5 8 12.5 18.5 27 38.3 54.3 77 109 146 187 239 305 390 498 635"
A_1B = "1.1696 1 .8618 .7562 .62 .5043 .441 .4 .375 .35 .3295 .3065 .2835 .261 .248 .2327"
B_C = ".5578 .6514 .7222 .7825 .8126 .8434 .8693 .891 .9092 .9222 .9319 .9403 .9477 .9544 .9602 .9653"


def exact(x):
    """Exact rational value of an input number (binary64 -> its exact binary value)."""
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x)
    if isinstance(x, str):
        return Fraction(x)
    return Fraction(x)          # float: exact binary value


def q(x):
    x = exact(x) if not isinstance(x, str) else Fraction(x)
    return iv.mpf(x.numerator) / x.denominator


class _Consts:
    def __init__(self):
        self.build()

    def build(self):
        self.A = [q(x) for x in A_1B.split()]
        self.B = [q(x) for x in B_C.split()]
        self.C = [1 / b - 1 for b in self.B]
        self.K = [iv.ln(2) / q(h) for h in T_1B.split()]
        self.F, self.W = q("0.79"), q("0.0627")
        self.SURF = q(getattr(self, "surf_x", 1))
        self.G = q(getattr(self, "g_x", Fraction(1, 10)))


K = _Consts()


def set_precision(dps):
    iv.dps = dps
    K.build()


def set_pressure(surface="1", bar_per_m=Fraction(1, 10)):
    """Depth-to-pressure map and surface equilibrium (sensitivity analyses only;
    the reference protocol is surface 1.0 bar, 0.1 bar/m)."""
    K.surf_x, K.g_x = exact(surface), exact(bar_per_m)
    K.build()


def amb(d):
    return K.SURF + K.G * q(d)


def insp(d):
    return K.F * (amb(d) - K.W)


def equilibrium():
    return [K.F * (K.SURF - K.W)] * 16


def propagate(P, d0, d1, T):
    T = q(T)
    if T == 0:
        return P
    R = (insp(d1) - insp(d0)) / T
    pi0 = insp(d0)
    return [pi0 + R * (T - 1 / k) + (p - pi0 + R / k) * iv.exp(-k * T) for p, k in zip(P, K.K)]


def rhos(P, d):
    A_ = amb(d)
    return [(p - A_) / (a + c * A_) for p, a, c in zip(P, K.A, K.C)]


# ---------------------------------------------------------------- outward floats
def to_frac(x, side="lo"):
    """exact rational value of an interval endpoint (no rounding to mp.prec).
    x: iv interval (side picks the end), degenerate interval, or mpf."""
    from mpmath.libmp import to_rational
    if isinstance(x, (Fraction, int)):
        return Fraction(x)
    if hasattr(x, "_mpi_"):
        raw = x._mpi_[0] if side == "lo" else x._mpi_[1]
    else:
        raw = x._mpf_
    p, qq = to_rational(raw)
    return Fraction(p, qq)


def fmt_up(x, nd):
    """decimal string with nd digits, rounded up from the upper end of x."""
    n = math.ceil(to_frac(x, "hi") * 10 ** nd)
    return _dec(n, nd)


def fmt_down(x, nd):
    """decimal string with nd digits, rounded down from the lower end of x."""
    n = math.floor(to_frac(x, "lo") * 10 ** nd)
    return _dec(n, nd)


def _dec(n, nd):
    sgn = "-" if n < 0 else ""
    n = abs(n); s = str(n).rjust(nd + 1, "0")
    return f"{sgn}{s[:-nd]}.{s[-nd:]}" if nd else f"{sgn}{s}"


def fmt_near(x, nd):
    """nearest rounding at nd digits when both ends of the enclosure agree, else 'lo..hi'."""
    r = lambda v: math.floor(v * 10 ** nd + Fraction(1, 2))
    lo, hi = r(to_frac(x, "lo")), r(to_frac(x, "hi"))
    if lo == hi:
        return _dec(lo, nd)
    return f"{fmt_down(x, nd)}..{fmt_up(x, nd)}"


def up_float(x):
    """smallest binary64 >= upper end of x."""
    v = to_frac(x, "hi")
    f = float(v)
    while Fraction(f) < v:
        f = math.nextafter(f, math.inf)
    return f


def down_float(x):
    """largest binary64 <= lower end of x."""
    v = to_frac(x, "lo")
    f = float(v)
    while Fraction(f) > v:
        f = math.nextafter(f, -math.inf)
    return f


# ---------------------------------------------------------------- certified GF
KINDS = ("move", "stay", "stop")


def validate(segs):
    """Reject plans outside the domain of the theorems. Every public function calls this.
    kind must be "move", "stay" or "stop"; durations and depths are non-negative;
    a stay or stop keeps its depth; each segment starts at the depth where the previous
    one ended (the first may start at depth: an instantaneous descent from surface
    equilibrium, used by the sensitivity scripts). A move may take zero time.
    The plan must be a list or tuple: an iterator or generator would be consumed here and the
    scorer would then see an empty plan."""
    if not isinstance(segs, (list, tuple)):
        raise ValueError(f"plan must be a list or tuple of segments, not {type(segs).__name__}")
    prev = None
    for j, seg in enumerate(segs, 1):
        if len(seg) != 4:
            raise ValueError(f"segment {j} is not (kind, d0, d1, T)")
        kind, d0, d1, T = seg
        if kind not in KINDS:
            raise ValueError(f"segment {j} has unknown kind {kind!r}")
        d0x, d1x, Tx = exact(d0), exact(d1), exact(T)
        if Tx < 0:
            raise ValueError(f"segment {j} has negative duration {T}")
        if d0x < 0 or d1x < 0:
            raise ValueError(f"segment {j} has negative depth")
        if kind != "move" and d0x != d1x:
            raise ValueError(f"segment {j} is a {kind} but changes depth {d0} -> {d1}")
        if prev is not None and d0x != prev:
            raise ValueError(f"segment {j} starts at {d0} m, previous segment ended at {float(prev):g} m")
        prev = d1x


def vertices(segs):
    """(vertex index, exact time, depth, tissue state) for every vertex."""
    validate(segs)
    P = equilibrium(); t = Fraction(0)
    out = [(0, t, 0.0, P)]
    for j, (kind, d0, d1, T) in enumerate(segs, 1):
        P = propagate(P, d0, d1, T); t += exact(T)
        out.append((j, t, d1, P))
    return out


def certify(segs):
    """g* enclosure [lo, hi] (lo = max(0, max lower ends), hi = max(0, max upper ends)),
    candidate witnesses that cannot be separated from the maximum, and zero-floor status.
    Valid as g* for plans whose ascents and stops are physical (fixed gas); descents
    are covered by the Lean theorem rise_safe_anyGF."""
    cands = []
    for j, t, d, P in vertices(segs):
        for i, r in enumerate(rhos(P, d)):
            cands.append((r, j, t, d, i + 1))
    lo = max(max(r.a for r, *_ in cands), mpf(0))
    hi = max(max(r.b for r, *_ in cands), mpf(0))
    g = iv.mpf([lo, hi])
    if max(r.b for r, *_ in cands) < 0:
        return dict(g=iv.mpf(0), zero_floor="active", witnesses=[], unique=False,
                    note="every endpoint required GF is negative: g* = 0 is the zero floor, attained by no compartment")
    # candidates whose upper end reaches the global lower end are not separated from the max
    wit = [dict(vertex=j, time_min=float(t), time_exact=t, depth_m=d, compartment=i, rho=r)
           for r, j, t, d, i in cands if r.b >= lo]
    zf = "inactive" if lo > 0 else "undetermined"
    return dict(g=g, zero_floor=zf, witnesses=wit, unique=len(wit) == 1,
                note="" if len(wit) == 1 else f"{len(wit)} candidates not separated at {iv.dps} digits")


def max_gf(segs):
    """Backward-compatible wrapper: (lo_down_float, hi_up_float, witness or None).
    The floats are rounded outward from the interval enclosure."""
    c = certify(segs)
    if c["zero_floor"] == "active":
        return 0.0, 0.0, None
    w = c["witnesses"][0] if c["unique"] else (c["witnesses"][0] | dict(tied=len(c["witnesses"])))
    w = {k: v for k, v in w.items() if k not in ("rho", "time_exact")}
    return down_float(c["g"]), up_float(c["g"]), w


# ---------------------------------------------------------------- (L, H) constraints
def weight(depth, anchor):
    """exact endpoint weight u in [0,1]: GF = (1-u) L + u H.
    anchor None -> 1 (GF_high everywhere, as engine.Model.plan)."""
    if anchor is None:
        return Fraction(1)
    a, d = exact(anchor), exact(depth)
    if a <= 0 or d >= a:
        return Fraction(0)
    return 1 - d / a


def pieces(segs, anchor):
    """Split the plan into pieces with exact endpoint weights.
    Each piece: dict(kind, d0, d1, T, u0, u1, P0 (tissue at start), vertex index of end).
    Before the first ascending move every endpoint has u = 0 (GF_low) when an anchor
    is set; after it, u follows depth. A descent after the ascent has started is
    flagged (not covered by the theorems)."""
    validate(segs)
    out = []; started = False; flags = []
    P = equilibrium()
    a = None if anchor is None else exact(anchor)
    for j, (kind, d0, d1, T) in enumerate(segs, 1):
        d0, d1 = exact(d0), exact(d1)          # compare exact values, never input spellings
        asc = kind == "move" and d1 < d0
        if kind == "move" and d1 > d0 and started:
            flags.append(f"descent after ascent at segment {j}")
        if asc:
            started = True
        if a is None:
            u = lambda d: Fraction(1)
        elif started:
            u = lambda d: weight(d, a)
        else:
            u = lambda d: Fraction(0)
        cuts = [(exact(d0), Fraction(0))]
        if asc and a is not None and exact(d1) < a < exact(d0):
            cuts.append((a, exact(T) * (exact(d0) - a) / (exact(d0) - exact(d1))))
        cuts.append((exact(d1), exact(T)))
        for (da, ta), (db, tb) in zip(cuts, cuts[1:]):
            out.append(dict(kind=kind, d0=da, d1=db, T=tb - ta, u0=u(da), u1=u(db), P0=P, seg=j,
                            asc=asc))
            P = propagate(P, da, db, tb - ta)
    return out, flags


def rate_ok(piece):
    """rate condition 2 c v >= k (a + c A0) for all 16 compartments (interval check);
    returns (True|False|None, list of failing compartments)."""
    if piece["T"] == 0 or piece["d0"] == piece["d1"]:
        return True, []
    v = (amb(piece["d0"]) - amb(piece["d1"])) / q(piece["T"])     # bar/min
    A0 = amb(piece["d0"])
    bad, unk = [], []
    for i in range(16):
        lhs = 2 * K.C[i] * v - K.K[i] * (K.A[i] + K.C[i] * A0)
        if lhs.a >= 0:
            continue
        (bad if lhs.b < 0 else unk).append(i + 1)
    if bad:
        return False, bad
    if unk:
        return None, unk
    return True, []


def _quad_max(q0, q1, q2, t0, t1):
    f = lambda t: q0 + q1 * t + q2 * t * t
    m = iv.mpf([max(f(t0).a, f(t1).a), max(f(t0).b, f(t1).b)])
    if q2.b < 0 or q2.a < 0:
        # vertex inside: bound q0 + q1 t + q2 t^2 over [t0, t1] by interval evaluation
        tt = iv.mpf([t0.a, t1.b])
        e = q0 + q1 * tt + q2 * tt * tt
        m = iv.mpf([m.a, max(m.b, e.b)])
    return m


_VIOL = []      # time (from piece start) at which the last interior violation was certified


def _interior(qs, c2, k, t0, t1, depth, maxdepth):
    """N(t) = q0 + q1 t + q2 t^2 + c2 e^{-kt} <= 0 on [t0, t1]? (intervals)."""
    q0, q1, q2 = qs
    N = lambda t: q0 + q1 * t + q2 * t * t + c2 * iv.exp(-k * t)
    n0, n1 = N(t0), N(t1)
    if n0.a > 0 or n1.a > 0:
        _VIOL.append(t0 if n0.a > 0 else t1)
        return "violate"
    e0, e1 = iv.exp(-k * t0), iv.exp(-k * t1)
    if c2.a >= 0:            # convex term: chord bound
        s = (e1 - e0) / (t1 - t0)
        ub = _quad_max(q0 + c2 * (e0 - s * t0), q1 + c2 * s, q2, t0, t1).b
    elif c2.b <= 0:          # concave term: tangent at either end, tighter of the two
        ubs = []
        for m_, em in ((t0, e0), (t1, e1)):
            ubs.append(_quad_max(q0 + c2 * em * (1 + k * m_), q1 - c2 * em * k, q2, t0, t1).b)
        ub = min(ubs)
    else:
        tt = iv.mpf([t0.a, t1.b]); ub = N(tt).b
    if ub <= 0 and n0.b <= 0 and n1.b <= 0:
        return "comply"
    if depth >= maxdepth:
        return "undetermined"
    tm = (t0 + t1) / 2
    tm = iv.mpf(tm.a)
    if N(tm).a > 0:
        _VIOL.append(tm)
        return "violate"
    r1 = _interior(qs, c2, k, t0, tm, depth + 1, maxdepth)
    if r1 != "comply":
        return r1
    return _interior(qs, c2, k, tm, t1, depth + 1, maxdepth)


def interior_check(piece, g0, g1, maxdepth=40):
    """Rigorous check of one constant-rate piece with GF linear in time from g0 to g1
    (intervals), all 16 compartments. Returns (verdict, compartment or None)."""
    T = q(piece["T"])
    if piece["T"] == 0:
        return "comply", None
    R = (insp(piece["d1"]) - insp(piece["d0"])) / T
    vb = (amb(piece["d0"]) - amb(piece["d1"])) / T
    gs = (g1 - g0) / T
    A0 = amb(piece["d0"]); pi0 = insp(piece["d0"])
    res, who = "comply", None
    for i in range(16):
        k, a, c = K.K[i], K.A[i], K.C[i]
        c0 = pi0 - R / k; c1 = R; c2 = piece["P0"][i] - pi0 + R / k
        qq0 = c0 - a * g0 - (1 + c * g0) * A0
        qq1 = c1 - a * gs + (1 + c * g0) * vb - c * gs * A0
        qq2 = c * gs * vb
        _VIOL.clear()
        r = _interior((qq0, qq1, qq2), c2, k, iv.mpf(0), T, 0, maxdepth)
        if r == "violate":
            return "violate", i + 1
        if r == "undetermined":
            res, who = "undetermined", i + 1
    return res, who


def last_violation_time():
    return _VIOL[-1] if _VIOL else None


def _check_LH(L, H):
    L, H = exact(L), exact(H)
    if L < 0 or H < L:
        raise ValueError(f"(L, H) = ({L}, {H}) outside the domain 0 <= L <= H")
    return L, H


def _complies_once(segs, L, H, anchor):
    Lf, Hf = _check_LH(L, H)
    Li, Hi = q(Lf), q(Hf)
    pcs, flags = pieces(segs, anchor)
    status = "comply"; reasons = list(flags); worst = None
    # endpoint constraints (start of plan + end of every piece)
    P = equilibrium()
    ends = [(dict(d1=Fraction(0), u1=weight(0, anchor) if anchor is None else Fraction(0), seg=0), P)]
    for p in pcs:
        Pn = propagate(p["P0"], p["d0"], p["d1"], p["T"])
        ends.append((p, Pn))
    for p, Pn in ends:
        u = q(p["u1"])
        g = (1 - u) * Li + u * Hi
        for i, r in enumerate(rhos(Pn, p["d1"])):
            s = g - r
            if worst is None or s.a < worst[0].a:
                worst = (s, p["seg"], float(p["d1"]), i + 1)
            if s.b < 0:
                status = "violate"
            elif s.a < 0 and status == "comply":
                status = "undetermined"
    if status == "violate":
        return dict(verdict="violate", reason="endpoint", worst=worst, notes=reasons)
    # rate condition on pieces whose GF varies
    for p in pcs:
        if p["asc"] and p["u0"] != p["u1"] and Hf != Lf:
            ok, bad = rate_ok(p)
            if ok is True:
                continue
            g0 = (1 - q(p["u0"])) * Li + q(p["u0"]) * Hi
            g1 = (1 - q(p["u1"])) * Li + q(p["u1"]) * Hi
            v, comp = interior_check(p, g0, g1)
            tv = last_violation_time() if v == "violate" else None
            reasons.append(f"rate condition fails on segment {p['seg']} "
                           f"({float(p['d0']):g}->{float(p['d1']):g} m) for compartments {bad}; "
                           f"interior check: {v}" + (f" (compartment {comp})" if comp else "")
                           + (f" at {fmt_near(tv, 6)} min into the piece" if tv is not None else ""))
            if v == "violate":
                return dict(verdict="violate", reason="interior", worst=worst, notes=reasons,
                            interior=dict(seg=p["seg"], compartment=comp, t_piece=tv))
            if v == "undetermined" and status == "comply":
                status = "undetermined"
    return dict(verdict=status, reason="endpoint+rate" if status == "comply" else "boundary",
                worst=worst, notes=reasons)


def complies(segs, L, H, anchor):
    """Three-valued compliance of a plan with (L, H) for a fixed anchor."""
    r = _complies_once(segs, L, H, anchor)
    if r["verdict"] == "undetermined":
        old = iv.dps
        set_precision(2 * old)
        try:
            r = _complies_once(segs, L, H, anchor)
            r["notes"].append(f"re-evaluated at {iv.dps} digits")
        finally:
            set_precision(old)
    return r


def h_min(segs, L, anchor):
    """Least compliant GF_high at GF_low = L for a fixed anchor.
    Returns dict(status, H (interval) or None, active constraint(s), rate status).
    status: 'ok' | 'infeasible' (a GF_low-weighted endpoint needs more than L) |
            'undetermined'. When the rate condition fails on a sloped piece the
    endpoint value is only a lower bound and 'rate_ok' is False."""
    Lf = exact(L)
    if Lf < 0:
        raise ValueError("L < 0")
    Li = q(Lf)
    pcs, flags = pieces(segs, anchor)
    P = equilibrium()
    ends = [(dict(d1=Fraction(0), u1=Fraction(1) if anchor is None else Fraction(0), seg=0), P)]
    for p in pcs:
        ends.append((p, propagate(p["P0"], p["d0"], p["d1"], p["T"])))
    lo, hi = Li.a, Li.b
    act = []; status = "ok"
    cons = []
    for p, Pn in ends:
        u = p["u1"]
        for i, r in enumerate(rhos(Pn, p["d1"])):
            if u == 0:
                s = Li - r
                if s.b < 0:
                    return dict(status="infeasible", H=None,
                                active=[dict(seg=p["seg"], depth_m=float(p["d1"]), compartment=i + 1)],
                                rate_ok=None, notes=flags)
                if s.a < 0:
                    status = "undetermined"
                continue
            need = (r - (1 - q(u)) * Li) / q(u)
            cons.append((need, p["seg"], float(p["d1"]), i + 1))
    lo = max([lo] + [c[0].a for c in cons]); hi = max([hi] + [c[0].b for c in cons])
    act = [dict(seg=s, depth_m=d, compartment=i) for n, s, d, i in cons if n.b >= lo]
    if Li.b >= lo:       # the domain bound H >= L binds, alone or together with endpoints
        act = act + [dict(note="H = L (domain bound H >= L binds)")]
    rate = True
    for p in pcs:
        if p["asc"] and p["u0"] != p["u1"]:
            ok, _ = rate_ok(p)
            if ok is not True:
                rate = False
    return dict(status=status, H=iv.mpf([lo, hi]), active=act, rate_ok=rate, notes=flags)


def h_min_bracket(segs, L, anchor, tol=Fraction(1, 10**14), hi=Fraction(3, 2)):
    """Least compliant GF_high when the rate condition may fail: start from the endpoint
    value (a lower bound) and bisect with the rigorous three-valued `complies`.
    Returns dict(status, lo, hi (exact rationals: lo violates or is the endpoint bound,
    hi complies), endpoint=h_min result). On status "ok" the width hi - lo is at most
    tol and hi is a valid input (hi >= L) whose verdict is comply. If tol cannot be met
    (precision limit), status is "undetermined" with the best bracket found."""
    e = h_min(segs, L, anchor)
    if e["status"] != "ok":
        return dict(status=e["status"], lo=None, hi=None, endpoint=e, dps=iv.dps)
    Lx = exact(L)
    lo = max(to_frac(e["H"], "lo"), Lx)        # never below the domain bound H >= L
    if e["rate_ok"]:
        hi_e = max(to_frac(e["H"], "hi"), Lx)
        if hi_e - lo <= tol:
            return dict(status="ok", lo=lo, hi=hi_e, endpoint=e, dps=iv.dps)
        # The endpoint enclosure is wider than tol: recompute at higher precision.
        dps0 = iv.dps
        try:
            dps = dps0
            while hi_e - lo > tol and dps < 4 * dps0 + 400:
                dps = 2 * dps
                set_precision(dps)
                e2 = h_min(segs, L, anchor)
                if e2["status"] != "ok":
                    break
                lo = max(to_frac(e2["H"], "lo"), Lx)
                hi_e = max(to_frac(e2["H"], "hi"), Lx)
        finally:
            set_precision(dps0)
        # dps: working precision at which hi was certified; replaying hi with `complies` at a lower
        # precision may return 'undetermined' (never a wrong verdict).
        if hi_e - lo <= tol:
            return dict(status="ok", lo=lo, hi=hi_e, endpoint=e, dps=dps)
        return dict(status="undetermined", lo=lo, hi=hi_e, endpoint=e, dps=dps,
                    reason="requested width not reached within the precision limit")
    hi = max(exact(hi), Lx)
    v = complies(segs, L, lo, anchor)["verdict"]
    if v == "comply":
        return dict(status="ok", lo=lo, hi=lo, endpoint=e, dps=iv.dps)
    if complies(segs, L, hi, anchor)["verdict"] != "comply":
        return dict(status="undetermined", lo=lo, hi=None, endpoint=e, dps=iv.dps)
    while hi - lo > tol:
        mid = (lo + hi) / 2                     # exact rational midpoint
        r = complies(segs, L, mid, anchor)["verdict"]
        if r == "comply":
            hi = mid
        elif r == "violate":
            lo = mid
        else:
            return dict(status="undetermined", lo=lo, hi=hi, endpoint=e, dps=iv.dps)
    # hi was returned "comply" by `complies` at the working precision iv.dps
    return dict(status="ok", lo=lo, hi=hi, endpoint=e, dps=iv.dps)


if __name__ == "__main__":
    D142 = Fraction(71, 5)   # 14.2 m = 2.42 bar exactly
    segs = [("move", 0, D142, 60), ("stay", D142, D142, 10080), ("move", D142, 6, 755), ("move", 6, 0, 800)]
    c = certify(segs)
    print("counterexample plan g* =", c["g"], c["witnesses"][0]["compartment"], c["zero_floor"])
