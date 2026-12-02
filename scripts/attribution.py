"""One-factor swaps inside a reconstruction (all other parameters fixed),
to test the causal attributions of the reconstructions (hwOS depth conversion and
first compartment; dive-deco GF evaluation point and anchor)."""
from dataclasses import replace
from engine import Model
from impls import IMPL, PROF
from maxgf import max_gf

GL, GH = 0.40, 0.85
def row(label, p):
    m = Model(replace(p, gf_lo=GL, gf_hi=GH)); gs = []; st = []
    for _, pr in PROF:
        r = m.plan(pr); gs.append(max_gf(r["segs"])[1]); st.append(r["total_stop"])
    return f"| {label} | {min(gs):.3f}–{max(gs):.3f} | {st[0]:.1f} |"

hw, dd = IMPL["hwOS"], IMPL["dive-deco"]
lines = ["# attribution.py output (nominal 40/85; g* range over 5 profiles; stop min at 30 m/25 min)", "",
         "Each row changes one parameter of the named parametric reconstruction; the original programs were not run.", "",
         "| variant | g* range | stop 30/25 |", "|---|---|---:|",
         row("hwOS reconstruction", hw),
         row("hwOS, depth conversion 0.1 bar/m (others fixed)", replace(hw, bar_per_m=0.1)),
         row("hwOS, compartment 1 = 5.0 min (others fixed)", replace(hw, variant="C-1b")),
         row("hwOS, both swaps", replace(hw, bar_per_m=0.1, variant="C-1b")),
         row("dive-deco reconstruction (GF at segment start)", dd),
         row("dive-deco, exact linear-GF check (others fixed)", replace(dd, check="exact")),
         row("dive-deco, GF of destination (others fixed)", replace(dd, check="dest")),
         row("dive-deco, compartment 1 = 5.0 min (others fixed)", replace(dd, variant="C-1b")),
         row("dive-deco, anchor rounded up to 3 m grid (others fixed)", replace(dd, anchor="first_stop"))]
text = "\n".join(lines); print(text); open("attribution_out.md", "w").write(text + "\n")
