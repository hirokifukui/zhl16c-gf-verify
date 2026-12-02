"""Parametric Bühlmann ZHL-16 + GF engine (air / nitrox, N2 only for now).
Every implementation choice that differs between dive computers is a field of
Params. Each move between stops is decided by the exact segment check of
Decide.lean (segOK); `verify` re-checks a finished plan independently."""
from dataclasses import dataclass, replace, asdict
import math

# --- coefficient tables -----------------------------------------------------
T_1B = [5.0, 8.0, 12.5, 18.5, 27.0, 38.3, 54.3, 77.0, 109.0, 146.0, 187.0, 239.0, 305.0, 390.0, 498.0, 635.0]
A_1B = [1.1696, 1.0, 0.8618, 0.7562, 0.62, 0.5043, 0.441, 0.4, 0.375, 0.35, 0.3295, 0.3065, 0.2835, 0.261, 0.248, 0.2327]
B_C  = [0.5578, 0.6514, 0.7222, 0.7825, 0.8126, 0.8434, 0.8693, 0.8910, 0.9092, 0.9222, 0.9319, 0.9403, 0.9477, 0.9544, 0.9602, 0.9653]
# ZHL-16B nitrogen a-values as in Baker's gfdeco.f (DATA AN2, msw -> bar at 10 msw/bar),
# DecoTengu 0.14.1 distribution, doc/gfdeco.f lines 2067-2071. b-values and
# half-times are the same as C (compartment 1b, 5.0 min).
A_B = [1.1696, 1.0, 0.8618, 0.7562, 0.6667, 0.56, 0.4947, 0.45, 0.4187, 0.3798, 0.3497, 0.3223, 0.285, 0.2737, 0.2523, 0.2327]

def table(variant="C-1b", b45="impl"):
    T, A, B = T_1B[:], A_1B[:], B_C[:]
    if variant.endswith("-1"):          # compartment 1 at 4.0 min
        T[0], A[0], B[0] = 4.0, 1.2599, 0.5050
    if variant.startswith("B"):
        A = A_B[:]
    if b45 == "approx":                 # Bühlmann approximation formula values
        B[3], B[4] = 0.7725, 0.8125
    return T, A, B

# --- parameters -------------------------------------------------------------
@dataclass(frozen=True)
class Params:
    variant: str = "C-1b"        # "C-1b" | "C-1" | "B-1b" (gfdeco.f a-values)
    b45: str = "impl"            # "impl" (0.7825/0.8126) | "approx" (0.7725/0.8125)
    pw: float = 0.0627           # water vapour pressure (bar)
    gf_lo: float = 0.30
    gf_hi: float = 0.70
    anchor: str = "first_stop"   # "first_stop" | "fixed:<m>" | "unrounded" | "unrounded_floor" | "baker_round"
    anchor_floor_bar: float = 0.0  # "unrounded_floor": anchor at least this many bar below the surface
                                   # (Subsurface core/deco.cpp: gf_low_position_min = 1.0 bar)
    stop_step: float = 3.0       # m
    last_stop: float = 3.0       # m (3 or 6)
    v_up: float = 9.0            # m/min
    v_down: float = 20.0         # m/min
    p_surf: float = 1.01325      # bar
    bar_per_m: float = 0.1       # 0.1 ~ "10 m = 1 bar"; salt 1.025 kg/l -> 0.10052; fresh -> 0.09807
    stop_res: float = 1.0        # min, stop time granularity
    fO2: float = 0.21
    check: str = "interp"        # "dest" (GF of destination, industry style; not sound mid-segment)
                                 # "start" (GF at segment start; sound, conservative)
                                 # "interp" (segment split into n pieces, GF at each piece start; sound)
    n_sub: int = 6
    ndl_rule: str = "gf_hi"      # "gf_hi": no deco obligation while ceiling(GF_hi)=0 (schedule = GF_hi)
                                 # "gf_lo": anchor always from ceiling(GF_lo)

    def amb(self, d): return self.p_surf + d * self.bar_per_m

# --- core math (mirrors Lean) ------------------------------------------------
def schreiner(k, pi0, R, p0, t):
    return pi0 + R * (t - 1 / k) - (pi0 - p0 - R / k) * math.exp(-k * t)

def tol(a, b, g, p):
    return (p - a * g) / (g / b + 1 - g)

def segok(al, be, ga, k, T):
    h = lambda t: al + be * t + ga * math.exp(-k * t)
    hd = lambda t: be - k * ga * math.exp(-k * t)
    if h(0) > 0 or h(T) > 0: return False
    if ga < 0 and hd(0) > 0 and hd(T) < 0:
        return h(math.log(k * ga / be) / k) <= 0
    return True

class Model:
    def __init__(self, p: Params):
        self.p = p
        T, self.A, self.B = table(p.variant, p.b45)
        self.K = [math.log(2) / t for t in T]
        self.fN2 = 1 - p.fO2

    def insp(self, d): return (self.p.amb(d) - self.p.pw) * self.fN2

    def surface_state(self):
        return [(self.p.p_surf - self.p.pw) * 0.7902] * 16

    def move(self, P, d0, d1, T):
        if T <= 0: return P[:]
        R = (self.insp(d1) - self.insp(d0)) / T
        return [schreiner(self.K[i], self.insp(d0), R, P[i], T) for i in range(16)]

    def ceiling_m(self, P, g):
        pt = max(tol(self.A[i], self.B[i], g, P[i]) for i in range(16))
        return max(0.0, (pt - self.p.p_surf) / self.p.bar_per_m)

    def seg_ok(self, P, d0, d1, g):
        """exact check of a constant-rate move d0 -> d1 (d1 < d0) at fixed GF g"""
        T = (d0 - d1) / self.p.v_up
        R = (self.insp(d1) - self.insp(d0)) / T
        vb = (self.p.amb(d0) - self.p.amb(d1)) / T
        for i in range(16):
            k, a, b = self.K[i], self.A[i], self.B[i]
            D = g / b + 1 - g; pi0 = self.insp(d0)
            al = (pi0 - R / k - a * g) / D - self.p.amb(d0)
            be = R / D + vb
            ga = -(pi0 - P[i] - R / k) / D
            if not segok(al, be, ga, k, T): return False
        return True

    def move_ok(self, P, d0, d1, gf):
        mode = self.p.check
        if mode == "exact":
            from exactgf import move_ok_linear_gf
            f = self._first
            cuts = [d0] + ([f] if f is not None and d1 < f < d0 else []) + [d1]
            Q = P[:]
            for a, b in zip(cuts, cuts[1:]):
                if move_ok_linear_gf(self, Q, a, b, gf(a), gf(b)) is not True: return False
                Q = self.move(Q, a, b, (a - b) / self.p.v_up)
            return True
        if mode == "dest":  return self.seg_ok(P, d0, d1, gf(d1))
        if mode == "depart":               # next stop from the tissue state at departure only
            return self.ceiling_m(P, gf(d1)) <= d1 + 1e-12
        if mode == "start": return self.seg_ok(P, d0, d1, gf(d0))
        n = self.p.n_sub; Q = P[:]
        for j in range(n):
            a = d0 - (d0 - d1) * j / n; b = d0 - (d0 - d1) * (j + 1) / n
            if not self.seg_ok(Q, a, b, gf(a)): return False
            Q = self.move(Q, a, b, (a - b) / self.p.v_up)
        return True

    def stop_ok(self, P, d, g, T):
        """exact check of staying at depth d for T minutes (v = R = 0)"""
        for i in range(16):
            k, a, b = self.K[i], self.A[i], self.B[i]
            D = g / b + 1 - g; pi0 = self.insp(d)
            al = (pi0 - a * g) / D - self.p.amb(d); ga = -(pi0 - P[i]) / D
            if not segok(al, 0.0, ga, k, T): return False
        return True

    def next_level(self, d):
        s, L = self.p.stop_step, self.p.last_stop
        n = math.ceil(d / s - 1e-9) - 1
        nxt = max(0.0, n * s)
        if 0 < nxt < L: nxt = 0.0      # skip levels shallower than last stop
        return nxt

    def plan(self, profile, max_stop=3000):
        """profile: list of (depth m, minutes at depth). Returns dict."""
        p = self.p; P = self.surface_state(); d = 0.0; segs = []
        for dd, t in profile:
            T = abs(dd - d) / (p.v_down if dd > d else p.v_up)
            P = self.move(P, d, dd, T); segs.append(("move", d, dd, T)); d = dd
            P = self.move(P, d, d, t); segs.append(("stay", d, d, t))
        # anchor
        if p.ndl_rule == "gf_hi" and self.ceiling_m(P, p.gf_hi) <= 0:
            first = None
        elif p.anchor.startswith("fixed:"):
            first = float(p.anchor.split(":")[1])
        elif p.anchor == "unrounded":          # dive-deco
            first = self.ceiling_m(P, p.gf_lo)
        elif p.anchor == "unrounded_floor":    # Subsurface: max(GF_low ceiling, surface + 1 bar)
            first = max(self.ceiling_m(P, p.gf_lo), p.anchor_floor_bar / p.bar_per_m)
        elif p.anchor == "baker_round":        # gfdeco.f: ANINT(c/step + 0.5) * step
            c = self.ceiling_m(P, p.gf_lo)
            first = math.floor(c / p.stop_step + 0.5 + 0.5) * p.stop_step
        else:                                  # "first_stop": ceiling rounded up to the grid
            c = self.ceiling_m(P, p.gf_lo)
            first = math.ceil(c / p.stop_step - 1e-9) * p.stop_step
            if 0 < first < p.last_stop: first = p.last_stop
        if first is None:
            gf = lambda depth: p.gf_hi
        else:
            first = max(first, 1e-6)
            gf = lambda depth: p.gf_lo if depth >= first else p.gf_hi + (p.gf_lo - p.gf_hi) * depth / first
        self._first = first
        stops = []; total_stop = 0.0
        # first move: from bottom to the stop grid
        while d > 0:
            nxt = self.next_level(d) if abs(d / p.stop_step - round(d / p.stop_step)) < 1e-9 else \
                  math.floor(d / p.stop_step) * p.stop_step
            if 0 < nxt < p.last_stop: nxt = 0.0
            if self.move_ok(P, d, nxt, gf):
                T = (d - nxt) / p.v_up
                P = self.move(P, d, nxt, T); segs.append(("move", d, nxt, T)); d = nxt
            else:
                P = self.move(P, d, d, p.stop_res); segs.append(("stop", d, d, p.stop_res))
                total_stop += p.stop_res
                if stops and stops[-1][0] == d: stops[-1][1] += p.stop_res
                else: stops.append([d, p.stop_res])
                if total_stop > max_stop: return dict(ok=False, reason="runaway")
        tts_ascent = sum(s[3] for s in segs if s[0] in ("move", "stop") and s[1] >= s[2]) 
        self._first = first
        return dict(ok=True, stops=stops, total_stop=total_stop, first=first, segs=segs, gf=gf,
                    first_positive_stop=(stops[0][0] if stops else None))

    def verify(self, result):
        """independent re-check: every ascent move and stop of the plan, at its GF,
        is safe under the exact criterion (and stops are safe while waiting)."""
        P = self.surface_state(); gf = result["gf"]; asc = False; self._first = result["first"]
        for kind, d0, d1, T in result["segs"]:
            if kind == "move" and d1 < d0:
                asc = True
                # sound re-check under the instantaneous GF schedule. The schedule is
                # linear in depth on each side of the anchor; split there if needed.
                from exactgf import move_ok_linear_gf
                cuts = [d0] + [x for x in (self._first,) if x is not None and d1 < x < d0] + [d1]
                Q = P[:]
                for a, b in zip(cuts, cuts[1:]):
                    r = move_ok_linear_gf(self, Q, a, b, gf(a), gf(b))
                    if r is not True: return r
                    Q = self.move(Q, a, b, (a - b) / self.p.v_up)
            if kind == "stop" and not self.stop_ok(P, d0, gf(d0), T): return False
            P = self.move(P, d0, d1, T)
        return True

    def ndl(self, depth, tmax=400):
        """largest whole-minute bottom time with no mandatory stop (direct ascent)."""
        lo = 0
        for t in range(1, tmax + 1):
            r = self.plan([(depth, t)])
            if not r["ok"] or r["total_stop"] > 0: return lo
            lo = t
        return lo

if __name__ == "__main__":
    base = Params()
    for mode in ("dest", "interp", "start"):
        b = replace(base, check=mode); m = Model(b); r = m.plan([(30, 25)])
        print(mode, "30m/25min GF30/70:", r["stops"], "total", r["total_stop"], "verify(sound)", m.verify(r))
        print("   NDL GF40/85 18/24/30/40 m:", [Model(replace(b, gf_lo=0.4, gf_hi=0.85)).ndl(d) for d in (18, 24, 30, 40)])
    m = Model(base)
    r = m.plan([(30, 25)])
    print("30m/25min GF30/70:", r["stops"], "total", r["total_stop"], "verify", m.verify(r))
    for d in (18, 24, 30, 40):
        print("NDL", d, "m:", Model(replace(base, gf_lo=1.0, gf_hi=1.0)).ndl(d), "(GF100/100)",
              Model(replace(base, gf_lo=0.4, gf_hi=0.85)).ndl(d), "(GF40/85)")
