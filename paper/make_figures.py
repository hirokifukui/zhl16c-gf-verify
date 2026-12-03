"""Figures 1-4 of the paper from the committed outputs.
usage: python3 make_figures.py AUDIT_RESULTS_DIR OUT_DIR      (needs matplotlib; maxgf.py from audit/code/reference)
Figure 1: the audit (schematic). Figure 2: violations on the grid, before and after the comparison build.
Figure 3: OSTC4 first-stop decision. Figure 4: required GF over time for the two NEDU TR 11-06 schedules."""
import json, math, os, re, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch

RES, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.6, "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                     "xtick.color": "#666666", "ytick.color": "#666666", "text.color": "#191919",
                     "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.dpi": 300})
VIOL, OK, NA = "#ec4647", "#e6e6e6", "#9c9c9c"
BLUE, ORANGE = "#257de0", "#f47230"
TXT2 = "#666666"


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 1
def fig1():
    fig, ax = plt.subplots(figsize=(7.2, 2.8)); ax.set_xlim(0, 100); ax.set_ylim(0, 36); ax.axis("off")
    def box(x, y, w, h, title, body, edge="#666666"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc="white", ec=edge, lw=0.8))
        ax.text(x + w / 2, y + h - 2.0, title, ha="center", va="top", fontsize=7, weight="bold")
        ax.text(x + w / 2, y + h - 5.8, body, ha="center", va="top", fontsize=5.9, color=TXT2, linespacing=1.3)
    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.8, color="#666666"))
    box(1, 20, 17, 14, "Planner", "pinned commit,\nbuilt on a host")
    box(23, 20, 17, 14, "Driver", "720-profile grid;\nschedule, anchor,\ncompletion flag")
    box(45, 20, 19, 14, "Certified scorer", "own constants, GF line;\nLean endpoint theorems,\ninterval arithmetic", edge=BLUE)
    box(69, 20, 14, 14, "Verdict", "comply /\nviolate /\nundetermined")
    box(86, 20, 13, 14, "Impact", "extra stop time,\nceiling distance")
    box(1, 1, 17, 14, "Observation build", "logging only;\nschedules unchanged")
    box(23, 1, 17, 14, "Comparison build", "one comparison\nchange")
    box(45, 1, 19, 14, "Cause", "violations before\nand after the change")
    box(69, 1, 30, 14, "Conformance test", "expected profile set, format and\ncompleteness checks; exit 0 only\nfor a complete, compliant grid")
    for a, b in ((18.8, 23), (40.8, 45), (64.8, 69), (83.8, 86)):
        arrow(a, 27, b - 0.2, 27)
    arrow(9.5, 19.6, 9.5, 15.6); arrow(31.5, 19.6, 31.5, 15.6); arrow(40.8, 8, 44.8, 8); arrow(54.5, 19.6, 54.5, 15.6)
    arrow(76, 19.6, 82, 15.6)
    save(fig, "fig1_audit")


# ---------------------------------------------------------------- Figure 2
GFS = [(30, 70), (40, 85), (50, 80), (20, 85), (35, 75), (100, 100)]
DEPTHS = list(range(18, 61, 3)); BTS = [10, 15, 20, 25, 30, 40, 50, 60]


def verdicts(f):
    out = {}
    for l in open(os.path.join(RES, f)):
        r = json.loads(l); out[(r["depth"], r["bt"], tuple(r["gf"]))] = r.get("verdict")
    return out


def incomplete_keys():
    ks = set()
    for l in open(os.path.join(RES, "hwos", "hw_ref.txt")):
        h = l.split("|")[0].split()
        if len(h) > 5 and int(h[5], 16) & 0x80:
            ks.add((float(h[0]), float(h[1]), (int(h[2]), int(h[3]))))
    return ks


def grid(v, skip=()):
    m = []
    for d in DEPTHS:
        row = []
        for g in GFS:
            for b in BTS:
                k = (float(d), float(b), g)
                row.append(2 if k in skip else (1 if v[k] == "violate" else 0))
        m.append(row)
    return m


def fig2():
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([OK, VIOL, NA])
    skip = incomplete_keys()
    rows = [("dive-deco (1 s logging)", "divedeco/dd2_1_t1.jsonl", "divedeco/dd3_1_t1.jsonl", "D1: all compartments recomputed", ()),
            ("OSTC4 (1-s updates, OSTC4 model constants)", "ostc4/o_step1_own.jsonl", "ostc4/of_step1_own.jsonl", "D3: four table entries corrected", ()),
            ("hwOS (displayed schedule)", "hwos/hw_own.jsonl", "hwos/hw_strict_own.jsonl", "exact round-up of the ceiling", skip),
            ("Subsurface (plan samples)", "subsurface/ss_own.jsonl", "subsurface/ss_final_own.jsonl", "unrounded final surfacing check", ())]
    fig, axes = plt.subplots(4, 2, figsize=(7.0, 7.6), sharex=True, sharey=True)
    for i, (name, a, b, change, sk) in enumerate(rows):
        for j, f in enumerate((a, b)):
            ax = axes[i, j]; m = grid(verdicts(f), sk)
            n = sum(x == 1 for r in m for x in r); tot = sum(x != 2 for r in m for x in r)
            ax.imshow(m, cmap=cmap, vmin=0, vmax=2, aspect="auto", interpolation="nearest",
                      extent=(0, 48, DEPTHS[-1] + 1.5, DEPTHS[0] - 1.5))
            for x in range(8, 48, 8):
                ax.axvline(x, color="white", lw=1.6)
            ttl = (name if j == 0 else change) + f": {n}/{tot}"
            ax.set_title(ttl, fontsize=7.4, loc="left")
            ax.set_yticks([18, 30, 42, 54, 60])
            if j == 0: ax.set_ylabel("depth (m)")
            for s in ax.spines.values(): s.set_visible(False)
            ax.tick_params(length=0)
    for ax in axes[-1]:
        ax.set_xticks([4 + 8 * k for k in range(6)]); ax.set_xticklabels([f"{l}/{h}" for l, h in GFS])
        ax.set_xlabel("GF pair (bottom time 10-60 min within each block)")
    fig.legend(handles=[Patch(color=VIOL, label="violates its own GF line"), Patch(color=OK, label="complies"),
                        Patch(color=NA, label="incomplete plan (planner warning)")],
               loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    fig.text(axes[0, 0].get_position().x0, 0.985, "ORIGINAL", fontsize=7, color=TXT2, weight="bold")
    fig.text(axes[0, 1].get_position().x0, 0.985, "COMPARISON BUILD (one comparison change)", fontsize=7, color=TXT2, weight="bold")
    save(fig, "fig2_grid")


# ---------------------------------------------------------------- Figure 3
def fig3():
    rows = []
    for l in open(os.path.join(RES, "ostc_first_stop_ceiling.txt")):
        prof = re.search(r"fix, (\d+ \d+ \d+ \d+):", l).group(1).split()
        trial, stop = map(float, re.search(r"TRIAL_CEILING_M ([\d.]+) STOP_M ([\d.]+)", l).groups())
        arr = float(re.search(r"ARRIVAL_CEILING_M ([\d.]+)", l).group(1))
        rows.append((f"{prof[0]} m / {prof[1]} min, GF {prof[2]}/{prof[3]}", trial, stop, arr))
    fig, axes = plt.subplots(1, 2, figsize=(6.0, 2.4))
    for ax, (lab, trial, stop, arr) in zip(axes, rows):
        ax.axhline(round(stop), color="#191919", lw=1.2)
        ax.text(1.02, round(stop), f"adopted stop {round(stop):.0f} m", va="center", fontsize=6.6, transform=ax.get_yaxis_transform())
        ax.plot([0.3], [trial], "o", ms=6, color=BLUE, mec="white", mew=1.5)
        ax.plot([0.7], [arr], "o", ms=6, color=VIOL, mec="white", mew=1.5)
        ax.annotate("", xy=(0.66, arr), xytext=(0.34, trial), arrowprops=dict(arrowstyle="-|>", lw=0.7, color=TXT2))
        ax.text(0.3, trial - 0.06, f"{trial:.3f} m", ha="center", va="bottom", fontsize=6.6)
        ax.text(0.7, arr + 0.06, f"{arr:.3f} m", ha="center", va="top", fontsize=6.6)
        ax.set_xlim(0, 1); ax.set_ylim(round(stop) + 0.4, round(stop) - 0.25)
        ax.set_xticks([0.3, 0.7]); ax.set_xticklabels(["trial state\n(rolled back)", "on arrival"])
        ax.set_title(lab, fontsize=7.4, loc="left"); ax.set_ylabel("ceiling depth (m)")
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        ax.tick_params(length=2)
    fig.tight_layout(w_pad=4.5)
    save(fig, "fig3_ostc4_first_stop")


# ---------------------------------------------------------------- Figure 4
def fig4():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audit", "code", "reference"))
    import maxgf as M
    a = [float(x.mid) for x in M.K.A]; b = [float(x.mid) for x in M.K.B]; k = [float(x.mid) for x in M.K.K]
    S, G, W, f = 1.0, 0.1, 0.0627, 0.79
    mpf = 101325 / 330000          # reference metres per fsw (33 fsw = 1 atm; 10 m = 1 bar)
    sched = {"shallow stops (DCS 3/192)": [(40, 9), (30, 20), (20, 52), (10, 93)],
             "deep stops (DCS 10/198)": [(70, 12), (60, 17), (50, 15), (40, 18), (30, 23), (20, 17), (10, 72)]}
    fig, ax = plt.subplots(figsize=(5.6, 2.6))
    for (name, stops), col in zip(sched.items(), (BLUE, ORANGE)):
        segs = [(0, 170 * mpf, 170 / 60), (170 * mpf, 170 * mpf, 30 - 170 / 60)]; cur = 170 * mpf
        for d, m in stops:
            x = d * mpf; segs += [(cur, x, (cur - x) / (30 * mpf)), (x, x, m)]; cur = x
        segs.append((cur, 0, cur / (30 * mpf)))
        P = [f * (S - W)] * 16; t0 = 0.0; ts, rs, best = [], [], (-9, 0, 0)
        for si, (p0, p1, T) in enumerate(segs):
            n = max(2, int(T * 20)); A0 = S + G * p0; R = G * (p1 - p0) / T if T else 0
            for j in range(n + 1):
                t = T * j / n; A = A0 + R * t; pi0 = f * (A0 - W)
                Pt = [pi0 + f * R * (t - 1 / ki) - (pi0 - Pi - f * R / ki) * math.exp(-ki * t) for Pi, ki in zip(P, k)]
                if si >= 2:
                    rho = [(Pt[i] - A) / (a[i] + (1 / b[i] - 1) * A) for i in range(16)]
                    m_ = max(rho); ts.append(t0 + t); rs.append(m_)
                    if m_ > best[0]: best = (m_, t0 + t, rho.index(m_) + 1)
            P = Pt; t0 += T
        ax.plot(ts, rs, color=col, lw=2, label=name, solid_capstyle="round")
        ax.plot([best[1]], [best[0]], "o", ms=7, color=col, mec="white", mew=1.5)
        right = best[1] < 100
        ax.annotate(f"max {best[0]:.3f} (compartment {best[2]})", (best[1], best[0]), xytext=(8 if right else -8, 2),
                    textcoords="offset points", ha="left" if right else "right", va="bottom", fontsize=6.6)
    ax.set_xlabel("time from leaving the surface (min)"); ax.set_ylabel("largest required GF")
    ax.set_ylim(-0.25, 1.08); ax.axhline(0, color="#bbbbbb", lw=0.6); ax.grid(axis="y", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.2, 0.86), fontsize=7)
    save(fig, "fig4_nedu")


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4()
    print("figures written to", OUT)
