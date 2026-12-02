"""Curvature of the least compliant GF_high on the 800-min example (anchor 6 m).

With t measured from the start of the last ascent (T = 800 min), compartment 16's
constraint is H >= L + (T/t)(rho(t) - L). Where an interior time binds, the contact
satisfies l(t) = L with l(t) = rho(t) - t rho'(t), and l'(t) = -t rho''(t).
This script (i) encloses rho'' on the last segment to show rho'' < 0 there, so l is
strictly increasing and the contact time is unique; (ii) solves l(t) = 0.20 exactly
by interval bisection and evaluates H_min''(0.20) = -T/(t^3 rho''(t)) on that
enclosure; (iii) evaluates l(T) = rho(T) - T rho'(T), the GF_low at which the binding
time reaches surfacing (above it H_min = g*, until GF_low = g*; beyond, H_min = GF_low)."""
from mpmath import iv
import maxgf as M
from fractions import Fraction as _Fr
D142 = _Fr(71, 5)   # 14.2 m = 2.42 bar, exact decimal input (not the binary64 value of 14.2)
S = [("move", 0, D142, 60), ("stay", D142, D142, 10080), ("move", D142, 6, 755), ("move", 6, 0, 800)]
V = M.vertices(S); P6 = V[3][3]
i = 15; k, a, c = M.K.K[i], M.K.A[i], M.K.C[i]
T = M.q(800); A0 = M.amb(6); v = (M.amb(6) - M.amb(0)) / T
pi0 = M.insp(6); R = (M.insp(0) - M.insp(6)) / T
c0 = pi0 - R / k; c2 = P6[i] - pi0 + R / k
def parts(t):
    A = A0 - v * t
    P = c0 + R * t + c2 * iv.exp(-k * t)
    P1 = R - k * c2 * iv.exp(-k * t); P2 = k * k * c2 * iv.exp(-k * t)
    N, N1, N2 = P - A, P1 + v, P2
    D, D1 = a + c * A, -c * v
    rho = N / D
    r1 = N1 / D - N * D1 / D**2
    r2 = N2 / D - 2 * N1 * D1 / D**2 + 2 * N * D1**2 / D**3
    return rho, r1, r2
iv.dps = 40
M.set_precision(40)
out = ["# slow_curvature.py output (all enclosures rounded outward)", ""]
# (i) rho'' < 0 on the binding part of the last segment, in 50 sub-intervals from 250 min to T
neg = True; worst = None
for j in range(50):
    a_, b_ = M.q(250) + (T - M.q(250)) * j / 50, M.q(250) + (T - M.q(250)) * (j + 1) / 50
    r2 = parts(iv.mpf([a_.a, b_.b]))[2]
    neg &= r2.b < 0
    worst = r2.b if worst is None else max(worst, r2.b)
out.append(f"rho'' < 0 on [250, 800] min (50 sub-intervals): {neg}; largest upper end < {M.fmt_up(worst * 10**8, 5)}e-8")
# (i') the whole last ascent, [0, 800] min in 800 one-minute pieces: rho'' < 0 for compartment 16, and
# compartment 16's required GF exceeds every other compartment's (so its envelope is the global boundary;
# the earlier segments are covered by the descent theorem and fixed-GF endpoint checks)
def rho_i(j, t):
    kj, aj, cj = M.K.K[j], M.K.A[j], M.K.C[j]
    c0j = pi0 - R / kj; c2j = P6[j] - pi0 + R / kj
    A = A0 - v * t
    return (c0j + R * t + c2j * iv.exp(-kj * t) - A) / (aj + cj * A)
neg_all = True; sep = None
for j in range(800):
    tt_ = iv.mpf([M.q(j).a, M.q(j + 1).b])
    neg_all &= parts(tt_)[2].b < 0
    r16 = rho_i(15, tt_)
    gapj = min(r16.a - rho_i(jj, tt_).b for jj in range(15))
    sep = gapj if sep is None else min(sep, gapj)
out.append(f"whole last ascent [0, 800] min (800 pieces): rho'' < 0 for compartment 16: {neg_all}; "
           f"compartment 16 exceeds all others by > {M.fmt_down(iv.mpf(sep), 6)}")
L0 = parts(iv.mpf(0))[0]; H0 = L0 + T * parts(iv.mpf(0))[1]
out.append(f"least admissible GF_low L0 = rho16(0) in [{M.fmt_down(L0, 17)}, {M.fmt_up(L0, 17)}]; "
           f"at L = L0 the least GF_high is the limit L0 + T rho16'(0) in [{M.fmt_down(H0, 15)}, {M.fmt_up(H0, 15)}]; "
           f"an interior contact exists for L0 < L < l(T)")
# (ii) contact at L = 0.20
L = M.q("0.2"); lo, hi = M.q("306.0"), M.q("306.2")
ell = lambda t: (lambda r: r[0] - t * r[1])(parts(t))
for _ in range(120):
    mid = (lo + hi) / 2
    if ell(iv.mpf(mid.mid)).b < L.a:
        lo = iv.mpf(mid.mid)
    elif ell(iv.mpf(mid.mid)).a > L.b:
        hi = iv.mpf(mid.mid)
    else:
        break
tt = iv.mpf([lo.a, hi.b])
H2 = -T / (tt**3 * parts(tt)[2])
out.append(f"contact time for GF_low = 0.20: t in [{M.fmt_down(tt, 17)}, {M.fmt_up(tt, 17)}] min")
out.append(f"H_min''(0.20) in [{M.fmt_down(H2, 12)}, {M.fmt_up(H2, 12)}]")
# (iii) switch to the surfacing endpoint
lT = ell(T)
out.append(f"l(T): binding reaches surfacing at GF_low in [{M.fmt_down(lT, 15)}, {M.fmt_up(lT, 15)}]")
txt = "\n".join(out); open("slow_curvature_out.txt", "w").write(txt + "\n"); print(txt)
