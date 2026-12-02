"""Least compliant GF_high on the 800-min example (anchor 6 m) as GF_low varies.
Endpoint values (finite half-planes) are compared with the rigorous minimum from the
three-valued scorer (interior checks where the rate condition fails).

Printed brackets are outward: the lower end (a violating H, so H_min > lo) is rounded
down and the upper end (a complying H, so H_min <= hi) is rounded up; hence
"lo < H_min <= hi". Second differences use the outward ends."""
import math
from fractions import Fraction as F
import maxgf as M
from fractions import Fraction as _Fr
D142 = _Fr(71, 5)   # 14.2 m = 2.42 bar, exact decimal input (not the binary64 value of 14.2)

S = [("move", 0, D142, 60), ("stay", D142, D142, 10080), ("move", D142, 6, 755), ("move", 6, 0, 800)]
ND = 14
dn = lambda x: F(math.floor(x * 10**ND), 10**ND)
up = lambda x: F(math.ceil(x * 10**ND), 10**ND)
s = lambda x: f"{float(x):.{ND}f}" if x.denominator <= 10**ND else str(x)


def sci_down(x, sig):
    """x > 0 rounded DOWN to sig significant digits, in scientific notation (a valid strict lower bound
    when x itself is a lower bound)."""
    e = math.floor(math.log10(x))
    if F(10) ** e > x:
        e -= 1
    m = math.floor(x / F(10) ** e * 10 ** (sig - 1))
    return f"{m // 10 ** (sig - 1)}.{str(m % 10 ** (sig - 1)).rjust(sig - 1, '0')}e{e:+03d}"


def bracket(L):
    return M.h_min_bracket(S, L, 6, tol=F(1, 10**16))


if __name__ == "__main__":
    out = ["# slow_region.py output", "",
           "| GF_low | endpoint-only Hmin | certified Hmin | binding |", "|---:|---:|---|---|"]
    g_star = M.certify(S)["g"]
    Ls = ["0.19", "0.1995", "0.2", "0.2025", "0.205", "0.2075", "0.21", "0.2125", "0.215", "0.2175", "0.22", "0.25", "0.5", "0.95"]
    res = {}
    for L in Ls:
        b = bracket(L)
        if b["status"] != "ok":
            a = b["endpoint"]["active"][0]
            out.append(f"| {L} | — | infeasible: the 6 m endpoint (u = 0) needs more than GF_low (compartment {a['compartment']}) | — |")
            continue
        r = M.complies(S, L, b["lo"], 6)
        it = r.get("interior")
        lo_c, hi_c = dn(b["lo"]), up(b["hi"])
        res[F(L)] = (lo_c, hi_c)
        if it:
            bind = f"interior: compartment {it['compartment']} at {M.fmt_near(it['t_piece'], 4)} min into the last ascent"
            cell = f"{s(lo_c)} < Hmin <= {s(hi_c)}"
        elif b["lo"] == b["hi"] == F(L):
            bind, cell = "H = L (domain bound)", f"Hmin = GF_low = {L}"
        else:
            bind, cell = "endpoint (surfacing): Hmin = g*", f"{s(lo_c)} <= Hmin <= {s(hi_c)}"
        out.append(f"| {L} | {M.fmt_near(b['endpoint']['H'], 10)} | {cell} | {bind} |")
    out += ["", f"g* of the plan (constant GF) = {M.fmt_near(g_star, 12)}.", "",
            "Second differences H(L-d) - 2H(L) + H(L+d), lower bound from outward ends:"]
    for a, m, z in [("0.2", "0.2025", "0.205"), ("0.2025", "0.205", "0.2075"), ("0.205", "0.2075", "0.21"), ("0.2", "0.205", "0.21")]:
        A, Mm, Z = res[F(a)], res[F(m)], res[F(z)]
        out.append(f"{a}, {m}, {z}: > {sci_down(A[0] - 2 * Mm[1] + Z[0], 4)}")
    out += ["", "The binding time reaches surfacing at GF_low = 0.217756296543 (slow_curvature.py); above it Hmin = g* "
            "up to GF_low = g*, and Hmin = GF_low beyond."]
    txt = "\n".join(out); open("slow_region_out.txt", "w").write(txt + "\n"); print(txt)
