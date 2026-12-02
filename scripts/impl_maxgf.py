"""Per-profile results (supplement/reference_planner/reconstructions.md) for the six parametric reconstructions.
For every plan: certified GF g* (interval enclosure, finite maximum) with witness;
the GF interpolation anchor used by the generator and the first depth with a positive
stop (reported separately); least compliant GF_high at the nominal GF_low with the
generator's own anchor, with its active endpoint(s); and the three-valued verdict of
the nominal pair (L, H). Outputs impl_maxgf_out.md and impl_maxgf_out.csv.
External published schedules are rescored at the end."""
import csv
from dataclasses import replace
from fractions import Fraction
from engine import Model
from impls import IMPL, GFS, PROF
from maxgf import certify, h_min, complies, fmt_near, pieces, rate_ok


def tts(r):
    return sum(T for k, d0, d1, T in r["segs"] if (k == "move" and d1 < d0) or k == "stop")


def wit(c):
    if c["zero_floor"] == "active":
        return "zero floor"
    w = c["witnesses"]
    s = ", ".join(f"{x['depth_m']:g} m c{x['compartment']}" for x in w[:3])
    return s + ("" if c["unique"] else f" (tie, {len(w)})")


def act(h):
    a = h["active"]
    if not a:
        return "-"
    if "note" in a[0]:
        return a[0]["note"]
    return ", ".join(f"{x['depth_m']:g} m c{x['compartment']}" for x in a[:3]) + ("" if len(a) == 1 else f" ({len(a)})")


def rate_all(segs, anchor):
    return all(rate_ok(p)[0] is True for p in pieces(segs, anchor)[0] if p["asc"] and p["u0"] != p["u1"])


def run_plans():
    rows = []
    for gl, gh in GFS:
        L, H = Fraction(str(gl)), Fraction(str(gh))
        for name, p in IMPL.items():
            m = Model(replace(p, gf_lo=gl, gf_hi=gh))
            for pn, pr in PROF:
                r = m.plan(pr)
                c = certify(r["segs"])
                h = h_min(r["segs"], L, r["first"])
                v = complies(r["segs"], L, H, r["first"])
                rows.append(dict(setting=f"{int(gl*100)}/{int(gh*100)}", reconstruction=name, profile=pn,
                                 stop_min=r["total_stop"], tts_min=tts(r),
                                 anchor_m=r["first"], first_positive_stop_m=r["first_positive_stop"],
                                 g=c, h=h, verdict=v["verdict"], rate_ok=rate_all(r["segs"], r["first"]),
                                 self_verify=m.verify(r)))
    return rows


def main():
    rows = run_plans()
    lines = ["# impl_maxgf.py output", "",
             "Reference: ZHL-16C 1b, N2 0.79, vapour 0.0627 bar, surface 1.0 bar, 10 m = 1 bar, surface equilibrium.",
             "stop = stop minutes; TTS = ascent time incl. stops; anchor = depth at and below which the generator applied GF_low",
             "(GF linear in depth to GF_high at the surface); first stop = first depth with a positive stop;",
             "g* = certified GF (finite maximum, 40-digit enclosure, rounded to nearest); witness = (depth, compartment);",
             "Hmin = least GF_high complying at the nominal GF_low with the generator's anchor; active = endpoint(s) attaining Hmin;",
             "pair = verdict for the nominal (GF_low, GF_high) at every instant (comply / violate / undetermined);",
             "rate = rate condition met on every piece whose GF varies (Lean wplanSafe_iff_wplanEnd applies).", ""]
    for setting in ("30/70", "40/85", "50/80"):
        lines += [f"## nominal {setting}",
                  "| reconstruction | profile | stop min | TTS min | anchor m | first stop m | g* | witness | Hmin@L | active | pair | rate |",
                  "|---|---|---:|---:|---:|---:|---:|---|---:|---|---|---|"]
        sub = [r for r in rows if r["setting"] == setting]
        for r in sub:
            hs = "infeasible" if r["h"]["status"] == "infeasible" else fmt_near(r["h"]["H"], 6)
            fp = "-" if r["first_positive_stop_m"] is None else f"{r['first_positive_stop_m']:g}"
            an = "none" if r["anchor_m"] is None else f"{r['anchor_m']:.2f}".rstrip("0").rstrip(".")
            lines.append(f"| {r['reconstruction']} | {r['profile']} | {r['stop_min']:.1f} | {r['tts_min']:.1f} | {an} | {fp} | "
                         f"{fmt_near(r['g']['g'], 6)} | {wit(r['g'])} | {hs} | {act(r['h'])} | {r['verdict']} | {'yes' if r['rate_ok'] else 'NO'} |")
        H = float(setting.split("/")[1]) / 100
        above = sum(1 for r in sub if r["g"]["g"].a > H)
        viol = sum(1 for r in sub if r["verdict"] == "violate")
        und = sum(1 for r in sub if r["verdict"] == "undetermined")
        lines += ["", f"g* > GF_high: {above}/30; pair (GF_low, GF_high) violated with the generator's anchor: {viol}/30; undetermined: {und}.", ""]
    anc = sum(1 for r in rows if r["anchor_m"] != r["first_positive_stop_m"])
    lines.append(f"Anchor differs from the first positive stop in {anc} of {len(rows)} plans. "
                 f"Self-verification against each reconstruction's own model: {sum(r['self_verify'] is True for r in rows)}/{len(rows)}. "
                 f"Rate condition met on all sloped pieces: {sum(r['rate_ok'] for r in rows)}/{len(rows)}.")
    with open("impl_maxgf_out.csv", "w", newline="") as f:
        wtr = csv.writer(f)
        wtr.writerow(["setting", "reconstruction", "profile", "stop_min", "tts_min", "anchor_m", "first_positive_stop_m",
                      "g_star_lo", "g_star_hi", "witness", "Hmin_lo", "Hmin_hi", "Hmin_active", "pair_verdict", "rate_ok"])
        from maxgf import fmt_down, fmt_up
        for r in rows:
            hl = hh = ""
            if r["h"]["status"] != "infeasible":
                hl, hh = fmt_down(r["h"]["H"], 12), fmt_up(r["h"]["H"], 12)
            wtr.writerow([r["setting"], r["reconstruction"], r["profile"], f"{r['stop_min']:.4f}", f"{r['tts_min']:.4f}",
                          r["anchor_m"], r["first_positive_stop_m"], fmt_down(r["g"]["g"], 12), fmt_up(r["g"]["g"], 12),
                          wit(r["g"]), hl, hh, act(r["h"]), r["verdict"], r["rate_ok"]])
    text = "\n".join(lines)
    print(text)
    open("impl_maxgf_out.md", "w").write(text + "\n")
    return rows


if __name__ == "__main__":
    main()
