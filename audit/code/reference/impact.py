"""Size of each violation in diver units.

stdin: driver lines; argv[1]: score2 JSONL for the same lines (same environment variables as score2.py).
stdout: one JSON line per violating schedule.

Evidence point
  The compliance check (maxgf.complies) tests the start of the plan and the end of every *piece*; an ascent that
  crosses the GF_low anchor is split there. The evidence point is the piece end with the least slack
  (same order and tie rule as maxgf.complies), or the certified interior point when the verdict is "interior".
  It is reported with its piece index, segment index, depth, time, compartment and GF weight u.

Ceiling distance at the evidence point (tissue state fixed at that point; floats, not certified)
  gap_fixed_m : GF frozen at its value at the evidence point; depth of the resulting ceiling minus actual depth.
  gap_line_m  : GF follows the GF line as a function of depth (GF_low at and below the anchor, linear to
                GF_high at the surface; GF_low before the ascent starts); least depth >= actual depth at which
                every compartment is within its GF, minus actual depth.
  gap_fixed_path_max_m : largest gap_fixed over every piece end of the plan and the evidence point, and where it occurs.

Extra stop time (greedy)
  Walk the existing stops (and the bottom) in order. At each, find by bisection the least whole number of extra
  seconds (0..3600) after which every piece end from that stop to the end of the next stop satisfies the GF line
  (the same piece ends as maxgf.complies, anchor crossings included). Then the whole repaired plan is checked with
  maxgf.complies. Only a plan that passes this final check counts as repaired; extra_s is then an achievable
  total for this procedure (an upper bound on the least total extra time at the existing stop depths), not a
  proven minimum: the bisection assumes the per-stop test is monotone in the added time.
  outcome:
    repaired              final check: comply
    final_check_failed    the greedy candidate does not pass the final check (verdict and reason given)
    before_first_stop     violated before, or on arrival at, the first existing stop that can be extended
    no_repair_at_stop     no added time up to 3600 s at one stop satisfied its piece ends"""
import json, os, sys
from fractions import Fraction as F
import maxgf as M
import driverline as D
from mpmath import iv, mp, mpf

MODE = D.anchor_mode()
W = os.environ.get("W", "0.0627"); FINSP = os.environ.get("FINSP", "0.79")
FINIT = os.environ.get("FINIT", FINSP); T1 = os.environ.get("T1", "")
MAX_S = 3600
_build = M._Consts.build


def _b(self):
    _build(self); self.W = M.q(W); self.F = M.q(FINSP)
    if T1:
        h, a, b = T1.split(",")
        self.A[0] = M.q(a); self.B[0] = M.q(b); self.C[0] = 1 / self.B[0] - 1; self.K[0] = iv.ln(2) / M.q(h)


M._Consts.build = _b; M.K.build()
M.equilibrium = lambda: [M.q(FINIT) * (M.K.SURF - M.K.W)] * 16
if os.environ.get("BAR_PER_M") or os.environ.get("SURF"):
    M.set_pressure(os.environ.get("SURF", "1"), M.exact(os.environ.get("BAR_PER_M", "0.1")))
mp.dps = 50


def parse(line):
    h, segs, anc, _, err = D.parse(line, MODE)
    if err: raise ValueError(err)
    return h, segs, anc


def gf(u, L, H):
    return (1 - M.q(u)) * M.q(L) + M.q(u) * M.q(H)


def piece_ends(segs, anc):
    """[(piece, seg, depth, u, P, t_end, started)] for the start of the plan and every piece end,
    exactly the points maxgf.complies tests."""
    pcs, _ = M.pieces(segs, anc)
    out = [(0, 0, F(0), F(1) if anc is None else F(0), M.equilibrium(), F(0), False)]
    t = F(0)
    for n, p in enumerate(pcs, 1):
        P = M.propagate(p["P0"], p["d0"], p["d1"], p["T"]); t += p["T"]
        started = any(q["asc"] for q in pcs[:n])
        out.append((n, p["seg"], p["d1"], p["u1"], P, t, started))
    return out, pcs


def least_slack(ends, L, H):
    worst = None
    for e in ends:
        g = gf(e[3], L, H)
        for i, r in enumerate(M.rhos(e[4], e[2])):
            s = g - r
            if worst is None or s.a < worst[0].a:
                worst = (s, e, i + 1)
    return worst


def _m(x):          # interval -> mpf midpoint
    return mpf(x.mid) if hasattr(x, "mid") else mpf(x)


def gap_fixed(P, d, g):
    """ceiling depth with GF frozen at g, minus d (m)."""
    amb = max((p - g * a) / (1 + g * c) for p, a, c in zip(P, M.K.A, M.K.C))
    return float(_m((amb - M.K.SURF) / M.K.G)) - float(d)


def gap_line(P, d, L, H, anc, started):
    """least x >= d with every compartment within the GF line at depth x (tissue P fixed), minus d (m)."""
    S, G = _m(M.K.SURF), _m(M.K.G); Lm, Hm = mpf(L.numerator) / L.denominator, mpf(H.numerator) / H.denominator
    d = mpf(d.numerator) / d.denominator if isinstance(d, F) else mpf(d)
    if anc is None or not started:      # GF does not depend on depth
        g = Hm if anc is None else Lm
        x = max((_m(p) - S - g * (_m(a) + _m(c) * S)) / (G * (1 + g * _m(c))) for p, a, c in zip(P, M.K.A, M.K.C))
        return float(max(x, d) - d)
    an = mpf(anc.numerator) / anc.denominator
    k = (Hm - Lm) / an
    comps = [(_m(p), _m(a), _m(c)) for p, a, c in zip(P, M.K.A, M.K.C)]

    def f(i, x):
        p, a, c = comps[i]; A = S + G * x
        g = Lm if x >= an else Hm - k * x
        return g * (a + c * A) + A - p
    cands = {d}
    for i, (p, a, c) in enumerate(comps):
        al, be = a + c * S, c * G
        x2 = (p - S - Lm * al) / (Lm * be + G)          # region x >= anchor: linear, increasing
        cands.add(max(an, x2))
        qa, qb, qc = -k * be, Hm * be - k * al + G, Hm * al - p + S   # region x < anchor: concave quadratic
        if qa != 0:
            disc = qb * qb - 4 * qa * qc
            if disc >= 0:
                r = sorted([(-qb - mp.sqrt(disc)) / (2 * qa), (-qb + mp.sqrt(disc)) / (2 * qa)])
                cands.add(r[0])
        elif qb != 0:
            cands.add(-qc / qb)
    eps = mpf(10) ** (-30)
    for x in sorted(c for c in cands if c >= d):
        if all(f(i, x) >= -eps for i in range(16)):
            return float(x - d)
    return None


def interior_point(pcs, info, L, H):
    """tissue, depth and u at the certified interior violation (seg, time into the piece)."""
    t = M.exact(M.to_frac(info["t_piece"], "lo")) if info.get("t_piece") is not None else None
    for n, p in enumerate(pcs, 1):
        if p["seg"] == info["seg"] and p["asc"] and p["u0"] != p["u1"] and t is not None and t <= p["T"]:
            x = p["d0"] + (p["d1"] - p["d0"]) * t / p["T"]
            P = M.propagate(p["P0"], p["d0"], x, t)
            u = p["u0"] + (p["u1"] - p["u0"]) * t / p["T"]
            return n, x, u, P, t
    return None


def repair(segs, anc, L, H):
    stop_idx = [i for i, sg in enumerate(segs) if sg[0] in ("stop", "stay")]
    started_from = next(i for i, sg in enumerate(segs) if sg[0] == "move" and sg[2] < sg[1])

    def u_at(i, depth):
        if anc is None: return F(1)
        return M.weight(depth, anc) if i >= started_from else F(0)

    def ends_ok(s2, i0, i1, P0):
        P = P0
        for i in range(i0, i1):
            kind, a, b, t = s2[i]
            pts = []
            if kind == "move" and b < a and anc is not None and b < anc < a:
                pts.append((anc, t * (a - anc) / (a - b)))          # anchor crossing: a piece end in maxgf.pieces
            pts.append((b, t))
            d0, t0 = a, F(0)
            for dx, tx in pts:
                P = M.propagate(P, d0, dx, tx - t0); d0, t0 = dx, tx
                g = gf(u_at(i, dx), L, H)
                if any((g - r).b < 0 for r in M.rhos(P, dx)): return False
        return True

    s2 = list(segs); extra = 0; P0 = M.equilibrium(); i_prev = 0
    for n, k in enumerate(stop_idx):
        for i in range(i_prev, k): P0 = M.propagate(P0, *s2[i][1:])
        i_prev = k
        nxt = stop_idx[n + 1] + 1 if n + 1 < len(stop_idx) else len(s2)

        def ok(x):
            s3 = list(s2); kind, a, b, t = s3[k]; s3[k] = (kind, a, b, t + F(x, 60))
            return ends_ok(s3, k, nxt, P0)
        if ok(0): continue
        if segs[k][0] == "stay": return None, "before_first_stop", None
        if not ok(MAX_S): return None, "no_repair_at_stop", None
        lo, hi = 0, MAX_S
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if ok(mid): hi = mid
            else: lo = mid
        kind, a, b, t = s2[k]; s2[k] = (kind, a, b, t + F(hi, 60)); extra += hi
    v = M.complies(s2, L, H, anc)
    if v["verdict"] == "comply": return extra, "repaired", v
    return extra, "final_check_failed", v


def main():
    rows = {}
    for l in open(sys.argv[1]):
        r = json.loads(l); rows[(r["depth"], r["bt"], tuple(r["gf"]))] = r
    for line in sys.stdin:
        if "|" not in line: continue
        h, segs, anc = parse(line)
        r = rows.get((float(h[0]), float(h[1]), (int(h[2]), int(h[3]))))
        if not r or r.get("verdict") != "violate": continue
        L, H = F(int(h[2]), 100), F(int(h[3]), 100)
        v0 = M.complies(segs, L, H, anc)
        ends, pcs = piece_ends(segs, anc)
        s, e, comp = least_slack(ends, L, H)
        assert (e[1], float(e[2])) == (r["worst_seg"], r["worst_depth"]), "evidence point differs from score2"
        piece, seg, d, u, P, t, started = e
        ev = dict(kind="endpoint", piece=piece, seg=seg, depth_m=float(d), time_min=float(t), compartment=comp,
                  u=float(u), slack_lo=M.down_float(s))
        if v0["reason"] == "interior":
            ip = interior_point(pcs, v0["interior"], L, H)
            if ip:
                piece, d, u, P, ti = ip
                ev = dict(kind="interior", piece=piece, seg=v0["interior"]["seg"], depth_m=float(d),
                          time_into_piece_min=float(ti), compartment=v0["interior"]["compartment"], u=float(u))
        g = gf(u, L, H)
        gfix = gap_fixed(P, d, g)
        path = [(gap_fixed(e2[4], e2[2], gf(e2[3], L, H)), e2) for e2 in ends]
        pm, pe = max(path, key=lambda x: x[0])
        pm_at = dict(piece=pe[0], seg=pe[1], depth_m=float(pe[2]))
        if gfix > pm:                    # an interior evidence point lies beyond every piece end
            pm, pm_at = gfix, dict(piece=ev["piece"], seg=ev["seg"], depth_m=ev["depth_m"], interior=True)
        extra, outcome, vf = repair(segs, anc, L, H)
        tst = sum(float(sg[3]) for sg in segs if sg[0] == "stop")
        print(json.dumps(dict(
            depth=float(h[0]), bt=float(h[1]), gf=[int(h[2]), int(h[3])], verdict_reason=v0["reason"],
            evidence=ev, gap_fixed_m=gfix, gap_line_m=gap_line(P, d, L, H, anc, started),
            gap_fixed_path_max_m=pm, gap_fixed_path_max_at=pm_at,
            outcome=outcome, extra_s=extra if outcome == "repaired" else None,
            candidate_extra_s=extra if outcome == "final_check_failed" else None,
            final=None if vf is None else dict(verdict=vf["verdict"], reason=vf["reason"]),
            tst_min=tst, slack=r["worst_slack_lo"])))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
