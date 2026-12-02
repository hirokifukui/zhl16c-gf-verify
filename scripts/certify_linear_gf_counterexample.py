"""Interval-arithmetic certificate (mpmath iv, 50 digits) of a reachable
counterexample to unconditional endpoint sufficiency under LINEAR GF.
Air (fN2 0.79), ZHL-16C 1b N2, pw 0.0627, surface 1.00 bar, start at surface
equilibrium. Profile in absolute pressure (bar):
  S1 1.00 -> 2.42 in 60 min, GF 0.20
  S2 hold 2.42 for 10080 min, GF 0.20
  S3 2.42 -> 1.60 in 755 min, GF 0.20
  S4 1.60 -> 1.00 in 800 min, GF 0.20 -> 0.90 linear in time
Claims certified:
  (a) S2, S3 comply with the ceiling at every instant (S3 by the fixed-GF
      endpoint theorem physical_segment_safe: both endpoints certified; S2 is
      a hold where tissues only approach the inspired pressure, checked at
      both ends with the same theorem, v = 0);
  (b) at both ends of S4 every compartment complies;
  (c) at t = 320 min in S4 compartment 16 violates (margin > 0, certified).
(The rate condition of Endpoint.lean fails here: v = 0.6/800 bar/min.)"""
from mpmath import iv
iv.dps = 50
T = ['5.0','8.0','12.5','18.5','27.0','38.3','54.3','77.0','109.0','146.0','187.0','239.0','305.0','390.0','498.0','635.0']
A = ['1.1696','1.0','0.8618','0.7562','0.62','0.5043','0.441','0.4','0.375','0.35','0.3295','0.3065','0.2835','0.261','0.248','0.2327']
B = ['0.5578','0.6514','0.7222','0.7825','0.8126','0.8434','0.8693','0.8910','0.9092','0.9222','0.9319','0.9403','0.9477','0.9544','0.9602','0.9653']
K = [iv.log(2) / iv.mpf(t) for t in T]; A = [iv.mpf(x) for x in A]; B = [iv.mpf(x) for x in B]
F, PW = iv.mpf('0.79'), iv.mpf('0.0627')
insp = lambda amb: (amb - PW) * F
def sch(k, pi0, R, p0, t): return pi0 + R * (t - 1 / k) - (pi0 - p0 - R / k) * iv.exp(-k * t)
def seg(P, A0, A1, Tm, t=None):
    Tm = iv.mpf(Tm); t = Tm if t is None else iv.mpf(t)
    R = (insp(iv.mpf(A1)) - insp(iv.mpf(A0))) / Tm
    return [sch(K[i], insp(iv.mpf(A0)), R, P[i], t) for i in range(16)]
def tol(i, g, p): return (p - A[i] * g) / (g / B[i] + 1 - g)
def margins(P, g, amb): return [tol(i, iv.mpf(g), P[i]) - iv.mpf(amb) for i in range(16)]
neg = lambda x: x.b < 0
pos = lambda x: x.a > 0

P0 = [insp(iv.mpf('1.00'))] * 16
P1 = seg(P0, '1.00', '2.42', 60)
P2 = seg(P1, '2.42', '2.42', 10080)
P3 = seg(P2, '2.42', '1.60', 755)
out = {}
# (a) S2 hold and S3 ascent at fixed GF 0.20: endpoints certified (theorem gives the interior)
out["S2 start"] = all(neg(m) for m in margins(P1, '0.20', '2.42'))
out["S2 end"]   = all(neg(m) for m in margins(P2, '0.20', '2.42'))
out["S3 end"]   = all(neg(m) for m in margins(P3, '0.20', '1.60'))
# (b) S4 endpoints with linear GF
P4 = seg(P3, '1.60', '1.00', 800)
m_start = margins(P3, '0.20', '1.60'); m_end = margins(P4, '0.90', '1.00')
out["S4 start"] = all(neg(m) for m in m_start)
out["S4 end"]   = all(neg(m) for m in m_end)
# (c) S4 at t = 320: GF 0.48, ambient 1.36
Pm = seg(P3, '1.60', '1.00', 800, 320)
m_mid = margins(Pm, '0.48', '1.36')
out["S4 t=320 compartment 16 violates"] = pos(m_mid[15])
for k_, v in out.items(): print(f"{k_:36s} {v}")
from math import floor, ceil
from mpmath.libmp import to_rational
from fractions import Fraction as _F
def _q(raw): p, q_ = to_rational(raw); return _F(p, q_)
def _s(n): return ("-" if n < 0 else "+") + f"{abs(n) // 10**9}.{abs(n) % 10**9:09d}"
fmt = lambda x: f"[{_s(floor(_q(x._mpi_[0]) * 10**9))}, {_s(ceil(_q(x._mpi_[1]) * 10**9))}]"   # outward, 9 decimals
print("max margin S4 start:", fmt(max(m_start, key=lambda x: x.b)))
print("margin comp16 t=320:", fmt(m_mid[15]))
print("max margin S4 end:  ", fmt(max(m_end, key=lambda x: x.b)))
print("ALL CERTIFIED:", all(out.values()))
import sys as _sys
_sys.exit(0 if all(out.values()) else 1)
