"""Figure S2: two continuous paths with identical 10-s depth samples and opposite verdicts at 40/85.
Data: scripts/log_sampling.json (written by log_sampling.py).
Usage: python3 make_figS2.py <log_sampling.json> <outdir>"""
import sys, json
from fractions import Fraction as F
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

if len(sys.argv) != 3:
    sys.exit("usage: python3 make_figS2.py INPUT_JSON OUT_DIR")
data = json.load(open(sys.argv[1])); OUT = sys.argv[2]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
C = ["#257de0", "#f47230", "#7c4dbd"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TEXT2,
                     "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8})
V = {v["label"]: v for v in data["variants"]}
from decimal import Decimal, ROUND_HALF_UP


def r7(iv_pair):
    """Nearest 7-decimal value of a certified enclosure (both ends must round alike)."""
    lo, hi = (Decimal(x).quantize(Decimal("1e-7"), rounding=ROUND_HALF_UP) for x in iv_pair)
    assert lo == hi, iv_pair
    return str(lo)
fig, ax = plt.subplots(figsize=(6.2, 3.4))
ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
for lab, col, ls in (("A", C[0], "-"), ("B", C[1], (0, (4, 2))), ("C", C[2], (0, (1, 1.5)))):
    v = V[lab]
    pts = [(5878.0, 3.0)] + [(float(F(t)), float(F(d))) for t, d in v["knots_last"]]
    verdict = "violates" if v["verdict_40_85"] == "violate" else "complies"
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=1.8, ls=ls,
            label=f"{lab}: {v['rates_m_per_min'][0]} + {v['rates_m_per_min'][1]} m/min; least GF_high {r7(v['H_min_L040'])}; {verdict} 40/85")
ts = [5880, 5890, 5900, 5910]
ds = [3, 3, float(F(5, 3)), 0]
ax.plot(ts, ds, ls="none", marker="o", ms=6, mfc="white", mec=TEXT, mew=1.2, label="10-s log samples (identical)")
ax.axvline(5905, color=TEXT2, lw=0.8, ls=(0, (1, 2)))
ax.text(5905.3, 2.75, "unobserved knot\nt = 5905 s", fontsize=7, color=TEXT2, va="top")
ax.set_xlim(5878, 5912); ax.set_ylim(3.3, -0.2)
ax.set_xlabel("time since leaving the surface (s)"); ax.set_ylabel("depth (m)")
ax.legend(fontsize=7, frameon=False, loc="upper left")
for ext in ("png", "pdf"):
    fig.savefig(f"{OUT}/figS2_log_sampling.{ext}", dpi=300, bbox_inches="tight")
