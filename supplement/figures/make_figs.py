"""Figures S3, S4 and S1 (Figure S3: published NDL tables and chamber-measured no-stop times of 43 models). Data: scripts/fig_data.json
(written by scripts/fig_data.py: G_d(n) intervals and certified GFs by the finite maximum).
Usage: python3 make_figs.py <fig_data.json> <outdir>"""
import sys, json, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

if len(sys.argv) != 3:
    sys.exit("usage: python3 make_figs.py INPUT_JSON OUT_DIR")
data = json.load(open(sys.argv[1])); OUT = sys.argv[2]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TEXT2,
                     "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8})

def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(f"{OUT}/{name}.{ext}", dpi=300, bbox_inches="tight")

# ---- Figure S3: equivalent-GF sets [G_d(n), G_d(n+1)) under two time conventions
series = [("PZ+", C[1], "o", "Pelagic Z+ (Oceanic, Aqua Lung, older TUSA)"),
          ("IQ-1204 SF0", C[2], "s", "TUSA IQ-1204, SF0 (default)"),
          ("IQ-1204 SF2", C[3], "^", "TUSA IQ-1204, SF2 (most conservative)"),
          ("DSAT", C[4], "D", "Oceanic DSAT"),
          ("Suunto RGBM P0", C[0], "v", "Suunto RGBM (D9, Cobra 2)")]
fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.9), sharey=True)
for ax, conv, title in zip(axes, ("dwell", "total"),
                           ("(a) tabulated time = time at depth", "(b) tabulated time includes descent")):
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.axhline(1.0, color=TEXT2, lw=1.0, ls=(0, (4, 3)))
    ax.axhline(0.85, color=GRID, lw=1.6); ax.axhline(0.70, color=GRID, lw=1.6, ls=(0, (1, 1.5)))
    if conv != "dwell":
        sy = np.array(data["sayer"])
        ax.fill_between(sy[:, 0], sy[:, 1], sy[:, 3], color=TEXT2, alpha=0.16, lw=0)
        ax.plot(sy[:, 0], sy[:, 2], color=TEXT2, lw=1.4, marker="o", ms=3.5, mfc="white")
        ax.text(50.5, sy[-1, 3], "43 models,\nchamber-measured\n(min–median–max)", fontsize=6.8, color=TEXT2, va="top", ha="right")
    for j, (name, col, mk, lab) in enumerate(series):
        rows = [r for r in data["ndl"][f"{name}|{conv}"] if r[0] <= 48]
        off = (j - 2) * 0.42
        for d, n, lo, hi in rows:
            ax.plot([d + off, d + off], [lo, hi], color=col, lw=3.2, solid_capstyle="butt", alpha=0.85)
        ax.plot([r[0] + off for r in rows], [(r[2] + r[3]) / 2 for r in rows], color=col, lw=0.9,
                marker=mk, ms=3.6, mec="white", mew=0.5)
    ax.set_title(title, loc="left", fontsize=8.5, color=TEXT)
    ax.set_xticks(range(12, 51, 6)); ax.set_xlim(10.5, 51.5); ax.set_xlabel("Depth (m)")
axes[0].set_ylim(0.62, 1.47); axes[0].set_ylabel("Equivalent constant GF (reference model)")
axes[1].text(49.3, 1.0, "GF 1.00", fontsize=7, color=TEXT2, va="bottom", ha="right")
axes[1].text(49.3, 0.85, "0.85", fontsize=7, color=TEXT2, va="bottom", ha="right")
axes[1].text(49.3, 0.70, "0.70", fontsize=7, color=TEXT2, va="bottom", ha="right")
h = [Line2D([], [], color=c, lw=3, marker=m, ms=4, mec="white", label=l) for _, c, m, l in series]
h += [Line2D([], [], color=TEXT2, lw=1.4, marker="o", ms=3.5, mfc="white", label="43 models, Sayer et al. 2014 chamber data (b)")]
fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, -0.17))
fig.suptitle("Figure S3. Equivalent GF of published NDL tables and measured no-stop times",
             x=0.01, ha="left", fontsize=9.5, color=TEXT)
save(fig, "figS3_equivalent_gf"); plt.close(fig)

# ---- Figure S4: (a) nominal setting vs certified GF; (b) at 40/85, g* vs least compliant GF_high
cert = data["cert"]; hmin = data["hmin"]; act = data["active"]; off = data["official"]
keys = ["0.3/0.7", "0.5/0.8", "0.4/0.85"]; xs = [0.70, 0.80, 0.85]
impls = list(cert[keys[0]].keys())
mk = ["o", "s", "^", "D", "v", "P"]; cols = [C[0], C[1], C[2], C[3], C[4], TEXT2]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.6, 4.3), gridspec_kw=dict(width_ratios=[1, 1.15]))
ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.plot([0.55, 0.92], [0.55, 0.92], color=TEXT2, lw=1, ls=(0, (4, 3)))
ax.text(0.75, 0.725, "g* = nominal GF_high", fontsize=7.5, color=TEXT2, ha="center", rotation=37)
offs = np.linspace(-0.012, 0.012, len(impls))
for j, name in enumerate(impls):
    for k, x in zip(keys, xs):
        ys = cert[k][name]
        ax.plot([x + offs[j]] * len(ys), ys, ls="none", marker=mk[j], ms=5, color=cols[j], mec="white", mew=0.6,
                label=name.replace("(16C)", "") if k == keys[2] else None)
ax.set_xlim(0.66, 0.89); ax.set_ylim(0.57, 0.90)
ax.set_xticks(xs); ax.set_xticklabels(["30/70", "50/80", "40/85"])
ax.set_xlabel("Nominal setting (GF_low/GF_high)"); ax.set_ylabel("Certified GF g* in the reference model")
ax.legend(frameon=False, fontsize=7.0, loc="upper left", title="Parametric reconstruction (5 dives each)", title_fontsize=7.2)
ax.set_title("(a) certified GF", loc="left", fontsize=8.5, color=TEXT)
# panel b
k = "0.4/0.85"
bx.grid(axis="y", color=GRID, lw=0.6); bx.set_axisbelow(True)
bx.axhline(0.85, color=C[0], lw=1.2)
bx.text(-0.55, 0.8505, "nominal GF_high 0.85", fontsize=7, color=C[0], ha="left", va="bottom")
for j, name in enumerate(impls):
    g = cert[k][name]; h = hmin[k][name]
    for i, (gv, hv) in enumerate(zip(g, h)):
        x = j + (i - 2) * 0.12
        bx.plot([x, x], [gv, hv], color=cols[j], lw=0.9)
        bx.plot([x], [gv], marker=mk[j], ms=4.6, color=cols[j], mec="white", mew=0.5, ls="none")
        bx.plot([x], [hv], marker=mk[j], ms=5.2, mfc="white", mec=cols[j], mew=1.0, ls="none")
dj = impls.index("DecoTengu(16C)")
for i, (prof, a_, v) in enumerate(act[k]["DecoTengu(16C)"]):
    if prof in ("45m/30", "50m/25"):
        x = dj + (i - 2) * 0.12; hv = hmin[k]["DecoTengu(16C)"][i]
        bx.annotate(f"{prof.replace('m/', ' m/')} min: g* {cert[k]['DecoTengu(16C)'][i]:.3f},\nleast GF_high {hv:.3f} ({a_})",
                    (x, hv), xytext=(1.3, 0.790 if prof == "45m/30" else 0.770),
                    fontsize=6.6, color=TEXT, arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6))
for i, (prof, gv, hv, v) in enumerate(off["40/85"]):
    x = dj - 0.62 + i * 0.07
    bx.plot([x], [hv], marker="*", ms=7, color=TEXT, ls="none")
    hn = data["official_native"]["40/85"][i][1]
    bx.plot([x], [hn], marker="*", ms=7.5, mfc="white", mec=TEXT, mew=0.8, ls="none")
    bx.plot([x, x], [hn, hv], color=TEXT2, lw=0.6, ls=":")
bx.set_xticks(range(len(impls))); bx.set_xticklabels([n.replace("(16C)", "").replace(" (C-1b)", "\n(C-1b)") for n in impls], fontsize=7)
bx.set_ylim(0.70, 0.895); bx.set_xlim(-0.6, len(impls) - 0.2)
bx.set_ylabel("GF at nominal 40/85")
bx.legend(handles=[Line2D([], [], marker="o", color=TEXT2, ls="none", ms=4.5, label="certified GF g* (filled)"),
                   Line2D([], [], marker="o", mfc="white", mec=TEXT2, ls="none", ms=5, label="least GF_high at GF_low 0.40, own anchor (open)"),
                   Line2D([], [], marker="*", color=TEXT, ls="none", ms=7, label="official DecoTengu 0.14.1, least GF_high (reference map)"),
                   Line2D([], [], marker="*", mfc="white", mec=TEXT, ls="none", ms=7, label="same, DecoTengu's map (1.01325 bar, 0.09985 bar/m)")],
          frameon=False, fontsize=6.8, loc="lower left")
bx.set_title("(b) single GF vs the setting pair, nominal 40/85", loc="left", fontsize=8.5, color=TEXT)
fig.suptitle("Figure S4. Same nominal setting, different schedules in the reference model", x=0.01, ha="left", fontsize=9.5, color=TEXT)
save(fig, "figS4_certified_gf"); plt.close(fig)

# ---- Figure S1 -------------------------------------------
T = [5.0, 8.0, 12.5, 18.5, 27.0, 38.3, 54.3, 77.0, 109.0, 146.0, 187.0, 239.0, 305.0, 390.0, 498.0, 635.0]
A = [1.1696, 1.0, 0.8618, 0.7562, 0.62, 0.5043, 0.441, 0.4, 0.375, 0.35, 0.3295, 0.3065, 0.2835, 0.261, 0.248, 0.2327]
B = [0.5578, 0.6514, 0.7222, 0.7825, 0.8126, 0.8434, 0.8693, 0.8910, 0.9092, 0.9222, 0.9319, 0.9403, 0.9477, 0.9544, 0.9602, 0.9653]
def vstar(A0):
    return max((math.log(2) / t) * (a + (1 / b - 1) * A0) / (2 * (1 / b - 1)) for t, a, b in zip(T, A, B))
A0s = np.linspace(1.0, 10.0, 200); vs = np.array([vstar(x) for x in A0s]) * 10
fig, (ax, cx_) = plt.subplots(1, 2, figsize=(10.5, 4.0), gridspec_kw=dict(width_ratios=[1.15, 1])); ax.set_yscale("log")
ax.fill_between(A0s, vs, 100, color=C[2], alpha=0.18, lw=0); ax.plot(A0s, vs, color=C[2], lw=2)
ax.axhspan(9, 18, color=C[0], alpha=0.12, lw=0)
ax.text(1.15, 12.5, "typical ascent rates 9–18 m/min", fontsize=7.5, color=TEXT, va="center")
ax.text(5.6, 30, "endpoint checks proved sufficient\n(linear GF, all 16 compartments,\nreference 1b table)", fontsize=7.5, color=TEXT)
ax.text(5.6, 2.6, "rate threshold 2cv = k(a + cA₀)", fontsize=7.5, color=TEXT2)
cx, cy = 1.60, 0.6 / 800 * 10
ax.plot([cx], [cy], marker="X", ms=8, color=C[1], mec=TEXT, mew=0.6)
ax.annotate("certified counterexample:\nboth endpoints comply,\nviolation at 320 min", (cx, cy), xytext=(2.6, 0.02),
            fontsize=7.5, color=TEXT, arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.8))
ax.text(1.15, 0.25, "fixed GF: endpoints suffice at every rate (whole plane)", fontsize=7.5, color=TEXT2)
ax.set_xlim(1, 10); ax.set_ylim(0.004, 100)
ax.set_xlabel("Ambient pressure at segment start, A₀ (bar)   [10 m = 1 bar]")
ax.set_ylabel("Ascent rate (m/min, log scale)")
ax.set_title("(a) where endpoint checks are proved sufficient", loc="left", fontsize=8.5, color=TEXT)
sl = np.array(data["slow"]); L0 = data["slow_feasible_from"]
cx_.grid(color=GRID, lw=0.6); cx_.set_axisbelow(True)
cx_.axvspan(0.19, L0, color=GRID, alpha=0.6, lw=0)
cx_.text(0.1903, 0.928, "no GF_high\ncomplies\n(6 m endpoint\nneeds GF_low\n> 0.192)", fontsize=6.8, color=TEXT2, va="top")
cx_.plot(sl[:, 0], sl[:, 2], color=C[0], lw=1.4, ls="--", label="endpoint half-planes only (0.8966)")
cx_.plot(sl[:, 0], sl[:, 1], color=C[1], lw=1.8, marker="o", ms=3.5, label="certified least GF_high (interior checked)")
cx_.plot([0.20], [0.90], marker="X", ms=8, color=C[1], mec=TEXT, mew=0.6, ls="none")
cx_.annotate("20/90: passes the endpoint check,\nviolates at 320 min", (0.20, 0.90), xytext=(0.2065, 0.9075),
             fontsize=7, color=TEXT, arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.7))
cx_.annotate("H_min(0.20) = 0.908028,\nbound at 306.1 min (c16)", (0.20, 0.908028), xytext=(0.2065, 0.916),
             fontsize=7, color=TEXT, arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.7))
cx_.set_xlim(0.19, 0.225); cx_.set_ylim(0.893, 0.937)
cx_.set_xlabel("GF_low (anchor fixed at 6 m)"); cx_.set_ylabel("Least compliant GF_high")
cx_.legend(frameon=False, fontsize=7, loc="upper right")
cx_.set_title("(b) counterexample: the compliant region is curved", loc="left", fontsize=8.5, color=TEXT)
fig.suptitle("Figure S1. When endpoint checks certify the continuous ceiling", x=0.01, ha="left", fontsize=9.5, color=TEXT)
save(fig, "figS1_endpoint_region"); plt.close(fig)
print("threshold m/min at 1.3, 3.1, 10 bar:", [round(vstar(x) * 10, 5) for x in (1.3, 3.1, 10.0)])
