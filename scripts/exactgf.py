"""Exact-endpoint, sound check of a constant-rate move under a GF that varies
linearly in time along the move (linear in depth).  For compartment i:
  margin <= 0  <=>  N(t) = P(t) - a g(t) - D(t) Pamb(t) <= 0,  D(t) = g(t)(1/b - 1) + 1 > 0
with P(t) = c0 + c1 t + c2 e^{-kt}, g(t) = g0 + g1 t, Pamb(t) = A0 - v t:
  N(t) = q0 + q1 t + q2 t^2 + c2 e^{-kt}.
Upper bound on [t0,t1]: chord (c2 >= 0) or tangent at the better endpoint
(c2 < 0); the quadratic bound's maximum is exact. Adaptive bisection.
Returns True (certified safe), False (certified unsafe at a sample point),
None (undecided at depth limit)."""
import math

def quad_max(q0, q1, q2, t0, t1):
    f = lambda t: q0 + q1 * t + q2 * t * t
    m = max(f(t0), f(t1))
    if q2 < 0:
        tv = -q1 / (2 * q2)
        if t0 < tv < t1: m = max(m, f(tv))
    return m

def piece_ok(q, c2, k, t0, t1, depth=0, maxdepth=30):
    q0, q1, q2 = q
    N = lambda t: q0 + q1 * t + q2 * t * t + c2 * math.exp(-k * t)
    if N(t0) > 0 or N(t1) > 0: return False
    e0, e1 = math.exp(-k * t0), math.exp(-k * t1)
    if c2 >= 0:      # chord: e^{-kt} <= e0 + (e1-e0)(t-t0)/(t1-t0)
        s = (e1 - e0) / (t1 - t0)
        ub = quad_max(q0 + c2 * (e0 - s * t0), q1 + c2 * s, q2, t0, t1)
    else:            # tangent at either endpoint: e^{-kt} >= e_m (1 - k (t - m)); take the tighter
        ubs = []
        for m_, em in ((t0, e0), (t1, e1)):
            ubs.append(quad_max(q0 + c2 * em * (1 + k * m_), q1 - c2 * em * k, q2, t0, t1))
        ub = min(ubs)
    if ub <= 0: return True
    if depth >= maxdepth: return None
    tm = (t0 + t1) / 2
    if N(tm) > 0: return False
    a = piece_ok(q, c2, k, t0, tm, depth + 1, maxdepth)
    if a is not True: return a
    return piece_ok(q, c2, k, tm, t1, depth + 1, maxdepth)

def move_ok_linear_gf(m, P, d0, d1, g0, g1):
    """m: engine.Model; g0 = GF at d0, g1 = GF at d1 (GF linear along the move)."""
    p = m.p; T = (d0 - d1) / p.v_up
    R = (m.insp(d1) - m.insp(d0)) / T; vb = (p.amb(d0) - p.amb(d1)) / T
    gs = (g1 - g0) / T; A0 = p.amb(d0); res = True
    for i in range(16):
        k, a, b = m.K[i], m.A[i], m.B[i]; pi0 = m.insp(d0)
        c0 = pi0 - R / k; c1 = R; c2 = P[i] - pi0 + R / k
        cb = 1 / b - 1
        # D(t) = 1 + cb (g0 + gs t); Pamb(t) = A0 - vb t
        # N = c0 + c1 t - a (g0 + gs t) - (1 + cb g0 + cb gs t)(A0 - vb t) + c2 e^{-kt}
        q0 = c0 - a * g0 - (1 + cb * g0) * A0
        q1 = c1 - a * gs + (1 + cb * g0) * vb - cb * gs * A0
        q2 = cb * gs * vb
        r = piece_ok((q0, q1, q2), c2, k, 0.0, T)
        if r is False: return False
        if r is None: res = None
    return res
