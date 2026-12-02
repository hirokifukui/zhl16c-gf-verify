"""Regenerate Supplementary File S2 from the Lean sources, a clean-build log and an axiom-audit log.
usage: python3 make_s2.py FORMAL_DIR BUILD_LOG AUDIT_LOG OUT_MD
BUILD_LOG is the output of `lake build`, AUDIT_LOG that of `lake env lean Audit.lean` (archived: lean_logs/).
S2 is written only if the build completed, the audit printed every declaration listed in Audit.lean exactly
once, nothing else, and each depends exactly on propext, Classical.choice and Quot.sound; otherwise exit 1."""
import re, sys
from pathlib import Path

if len(sys.argv) != 5:
    sys.exit("usage: python3 make_s2.py FORMAL_DIR BUILD_LOG AUDIT_LOG OUT_MD")
formal, out = Path(sys.argv[1]), Path(sys.argv[4])
buildtext, audittext = Path(sys.argv[2]).read_text(), Path(sys.argv[3]).read_text()
logtext = buildtext + audittext
mods = re.findall(r"^import Deco\.(\w+)", (formal / "Deco.lean").read_text(), re.M)
audit = re.findall(r"^#print axioms (\S+)", (formal / "Audit.lean").read_text(), re.M)
STD = "[propext, Classical.choice, Quot.sound]"
errors = []
if not re.search(r"^Build completed successfully", buildtext, re.M):
    errors.append("build log: no 'Build completed successfully'")
if re.search(r"^(error|BUILD_RC=[1-9])", buildtext, re.M):
    errors.append("build log: error")
if re.search(r"^(.*error:|AUDIT_RC=[1-9])", audittext, re.M) or "sorryAx" in audittext:
    errors.append("audit log: error or sorryAx")
printed = re.findall(r"^'(?:Deco\.)?([^']+)' (depends on axioms: \[.*\]|does not depend on any axioms)$", audittext, re.M)
names = [n for n, _ in printed]
if len(audit) != len(set(audit)):
    errors.append("Audit.lean lists a declaration twice")
for n in audit:
    if names.count(n) != 1:
        errors.append(f"audit log: {n} printed {names.count(n)} times")
for n, ax in printed:
    if n not in audit:
        errors.append(f"audit log: unexpected declaration {n}")
    elif ax != "depends on axioms: " + STD:
        errors.append(f"audit log: {n} {ax}")
if not audit or not mods:
    errors.append("no modules or no audited declarations")
if errors:
    sys.exit("make_s2.py: S2 not written\n" + "\n".join(errors[:20]))
L = ["# Supplementary File S2 — Lean 4 development", "",
     f"{len(mods)} files imported by `Deco.lean`; {len(audit)} declarations audited in `Audit.lean`. "
     "Every audited declaration depends only on `propext`, `Classical.choice` and `Quot.sound` (log at the end). "
     "Declarations are listed per file with the first sentence of their documentation comment.", ""]
KEY = ["physical_segment_safe", "linear_gf_endpoint_safe", "zhl16c_linear_gf_endpoint", "certGF_eq_planRho",
       "planSafe_certGF", "wplanSafe_iff_wplanEnd", "rise_safe_anyGF", "rise_end_le"]
DEFS = ["Seg", "step", "planSafe", "WSeg", "wsegSafe", "wsegEnd", "wplanSafe", "wplanEnd", "WSeg.Good", "gfAt", "rho", "tolGF", "schreiner"]
def block(name):
    for m in mods:
        src = (formal / "Deco" / f"{m}.lean").read_text()
        mt = re.search(rf"^(?:noncomputable )?(?:theorem|lemma|def|structure)\s+{re.escape(name)}\b.*?(?=:= by|:= fun|:=\s*$|:=\s*\n|\n\n)", src, re.M | re.S)
        if mt:
            txt = mt.group(0).rstrip()
            if txt.startswith(("def", "noncomputable def", "structure")):
                end = src.find("\n\n", mt.start())
                txt = src[mt.start():end].rstrip()
            txt = re.split(r"\n\s*\| \[\]", txt)[0]
            return m, txt
    return None, None
L += ["## What is proved, what is computed", "",
      "| Manuscript claim | Status | Where |", "|---|---|---|",
      "| Fixed GF: endpoints decide a constant-rate ascent or stop, any initial state (2.2) | Lean | `physical_segment_safe` |",
      "| Linear GF: endpoints decide under 2cv ≥ k(a + cA₀) (2.2) | Lean | `linear_gf_endpoint_safe` |",
      "| Reference 1b table meets the rate condition for v ≥ 0.9 bar/min, A₀ ≤ 10 bar (2.2) | Lean | `zhl16c_linear_gf_endpoint`, `rate_ok` |",
      "| Certified GF = finite endpoint maximum, attained (2.2) | Lean | `certGF_eq_planRho`, `planSafe_certGF` |",
      "| Fixed anchor, every segment on which GF varies meeting the rate condition: plan complies at (L, H) iff the endpoint inequalities hold (2.2) | Lean | `wplanSafe_iff_wplanEnd` |",
      "| Descents and stops below ambient comply under any non-negative GF; they chain (2.2) | Lean | `rise_safe_anyGF`, `rise_end_le` |",
      "| A move decided from the departure state complies throughout when inspired pressure at departure does not exceed destination ambient (S3 item 14) | Lean | `departure_move_safe`, `departure_move_safe_all` |",
      "| Premises of the departure rule in DecoTengu's runs; every continuation of the last log interval (S3 items 13–14) | interval arithmetic and DecoTengu's own model | S3 items 13–14 |",
      "| Least H for given L, infeasibility when a u = 0 endpoint needs more than L | elementary consequence of the line above | S3 |",
      "| Counterexample: both endpoints comply, interior violates; least GF_high outside the rate condition; curved boundary (2.2) | interval arithmetic | S3 items 1–2 |",
      "| Every number scored for schedules, tables and figures | interval arithmetic in `maxgf.py` (same formulas as the Lean definitions; outward rounding) | S3, S4 |", "",
      "The Lean statements concern real numbers. `maxgf.py` evaluates the same Schreiner solution, required GF ρ and endpoint weights with outward-rounded intervals, and decides a verdict only when the whole enclosure lies on one side; it is checked by `test_maxgf.py` (S3), not proved.", "",
      "## Key definitions and statements", ""]
for nm in DEFS + KEY:
    m, txt = block(nm)
    if txt:
        L += [f"`{m}.lean`", "", "```lean", txt, "```", ""]
# one-line summaries where the first sentence of the documentation comment ends in a colon or formula
SUMMARY = {
    "tolGF_le_iff_bound": "The GF ceiling as a bound on tissue pressure: tolerated ambient ≤ A iff P ≤ A + g(a + (1/b − 1)A).",
    "schreiner_le_of_falling": "With falling inspired pressure, tissue never exceeds a level that bounds both the initial tissue and the initial inspired pressure.",
    "bound_above_chord": "The allowed tissue pressure along the move is concave in time and lies above its chord.",
    "departure_move_safe": "Departure-state rule, one compartment: complies at departure, passes the destination check with the departure tissue, inspired pressure at departure not above destination ambient ⇒ complies at every instant of the move.",
    "departure_move_safe_all": "The same for all sixteen compartments.",
}
decl = re.compile(r"^(?:noncomputable )?(theorem|lemma|def|structure)\s+([\w.']+)", re.M)
for m in mods:
    src = (formal / "Deco" / f"{m}.lean").read_text()
    L.append(f"## {m}.lean")
    L.append("")
    for mt in decl.finditer(src):
        kind, name = mt.groups()
        pre = src[:mt.start()].rstrip()
        doc = ""
        if pre.endswith("-/"):
            s = pre.rfind("/--")
            if s != -1 and pre.rfind("-/", 0, len(pre) - 2) < s:
                doc = " ".join(pre[s + 3:-2].split())
                doc = re.split(r"(?<=[.:])\s", doc)[0]
        doc = SUMMARY.get(name, doc)
        tag = "" if kind in ("theorem", "lemma") else f" ({kind})"
        audited = any(a == name or a.endswith("." + name) for a in audit)   # Audit.lean may qualify names by namespace
        mark = "" if audited or kind not in ("theorem", "lemma") else " (not in audit list)"
        L.append(f"- `{name}`{tag}" + (f" — {doc}" if doc else "") + mark)
    L.append("")
lg = logtext.splitlines()
L += ["## Build, versions, hashes and axiom audit", "",
      "Clean build of the `Deco` package: its build directory `.lake/build` removed, Mathlib build files for the "
      "pinned revision taken from the Mathlib cache (`lake exe cache get`), then `lake build` and, as a separate "
      "step, `lake env lean Audit.lean`.", "", "```"]
L += [x for x in lg if not x.startswith(("✔", "⚠", "trace"))]
L += ["```", ""]
n_ok = sum(1 for _, ax in printed if ax.endswith(STD))
n_all = len(printed)
L.insert(4, f"Audit result: all {n_all} declarations listed in `Audit.lean` were printed once each and use exactly "
            f"these three axioms; none uses `sorryAx`.")
L.insert(5, "")
out.write_text("\n".join(L) + "\n")
print(len(mods), "modules,", len(audit), "audited,", n_ok, "/", n_all, "std axioms")
