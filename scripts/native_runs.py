"""Original programs executed and rescored in the reference model.

(1) DecoTengu 0.14.1 (PyPI sdist, SHA-256 1c59b41c...ac6f0b), public API
    decotengu.create(); engine.model = ZH_L16C_GF() (or ZH_L16B_GF for the published
    fixture); air; descent 20 m/min, ascent 10 m/min (library defaults, asserted).
    DecoTengu's bottom time includes the descent, so time at depth + depth/20 is passed.
    The multilevel profile is omitted (the API takes one square profile per call).
(2) Baker's gfdeco.f (doc/gfdeco.f in the same sdist, SHA-256 5387bef0...3c73), source
    unmodified, compiled with gfortran -std=legacy; msw units, sea level, minimum stop
    1 min, ascent 10 m/min, 3 m steps, descent 20 m/min; model ZH-L16B/GF (as printed by
    the program). Stop durations are exact: each stop ends at the whole-minute run time
    printed by the program and travel between stops takes (depth difference)/10 min.

Each schedule is rebuilt as a pressure path (descent 20 m/min, ascent 10 m/min) and
scored with maxgf.py: certified GF, least GF_high at the nominal GF_low with the
program's anchor (DecoTengu: its first stop; Baker: Deco_Stop_Depth after the projected
ascent, which the program uses for the GF slope), and the verdict of the nominal pair.

usage: python3 native_runs.py DECOTENGU_SRC_DIR GFDECO_BINARY
"""
import json, os, re, shutil, subprocess, sys, tempfile
from dataclasses import replace
from fractions import Fraction as Fr
from engine import Model
from impls import IMPL, GFS, PROF
from maxgf import certify, h_min, complies, fmt_near

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python3 native_runs.py DECOTENGU_SRC_DIR GFDECO_BINARY")
    DT_SRC, GFDECO = sys.argv[1], os.path.abspath(sys.argv[2])
    sys.path.insert(0, DT_SRC)
import decotengu  # noqa: E402  (DECOTENGU_SRC_DIR must be on sys.path)

VD, VU = Fr(20), Fr(10)


def path(prof, stops, last=None):
    """prof: [(depth, minutes at depth)]; stops: [(depth, Fraction minutes)]"""
    segs = []; d = Fr(0)
    for dd, t in prof:
        v = VD if dd > d else VU
        segs.append(("move", float(d), float(dd), abs(Fr(dd) - d) / v)); d = Fr(dd)
        segs.append(("stay", float(d), float(d), Fr(str(t))))
    for sd, st in stops:
        segs.append(("move", float(d), float(sd), (d - Fr(sd)) / VU)); d = Fr(sd)
        if st: segs.append(("stop", float(d), float(d), st))
    segs.append(("move", float(d), 0.0, d / VU))
    return segs


def decotengu_run(depth, dwell, L, H, model):
    e = decotengu.create()
    e.model = model()
    e.model.gf_low, e.model.gf_high = L, H
    e.add_gas(0, 21)
    assert e.descent_rate == 20 and e.ascent_rate == 10
    list(e.calculate(depth, float(Fr(str(dwell)) + Fr(depth) / 20)))
    return [(int(s.depth), Fr(str(s.time))) for s in e.deco_table]


def baker_run(prof, L, H, binary=None, keep=None):
    """keep: directory to which the raw GFDECO.SET/IN/OUT and DIVEDATA.OUT are copied."""
    binary = binary or GFDECO
    lines = ["run", "1", "0.21,0.00,0.79"]
    d = Fr(0); rt = Fr(0)
    for dd, t in prof:
        v = VD if dd > d else VU
        lines += ["1", f"{float(d)},{dd},{float(v if dd > d else -v)},1"]
        rt += abs(Fr(dd) - d) / v; d = Fr(dd); rt += Fr(str(t))
        lines += ["2", f"{dd},{float(rt)},1"]
    lines += ["99", "1", f"{float(d)},1,-10,3", "0"]       # final 0 = no repetitive dive
    with tempfile.TemporaryDirectory() as wd:
        open(f"{wd}/GFDECO.SET", "w").write(
            "&Program_Settings\nUnits = 'msw',\nAltitude_Dive_Algorithm = 'OFF',\nMinimum_Deco_Stop_Time = 1.0,\n"
            f"Gradient_Factor_Lo = {L},\nGradient_Factor_Hi = {H},\nRMV_During_Dive = 20.0,\nRMV_During_Deco = 15.0\n/\n")
        open(f"{wd}/GFDECO.IN", "w").write("\n".join(lines) + "\n")
        rc = subprocess.run([binary], cwd=wd, capture_output=True).returncode
        if rc != 0:
            raise RuntimeError(f"gfdeco exited with status {rc}")
        txt = open(f"{wd}/GFDECO.OUT").read()
        dd_txt = open(f"{wd}/DIVEDATA.OUT").read()
        if keep:
            os.makedirs(keep, exist_ok=True)
            for fn in ("GFDECO.SET", "GFDECO.IN", "GFDECO.OUT", "DIVEDATA.OUT"):
                shutil.copy(f"{wd}/{fn}", f"{keep}/{fn}")
    model = re.search(r"Model: (\S+)", dd_txt)
    deco = txt.split("DECOMPRESSION PROFILE")[1]
    ends = [(int(a), int(c)) for a, b, c in
            re.findall(r"\|\s+[\d.]+\s+\|\s+(\d+)\s+(\d+)\s+(\d+)\s*$", deco, re.M)]
    first = int(re.search(r"\|\s+(\d+)\.\s+-10\.0", deco).group(1))
    stops = []; cur = d
    baker_run.last_runtimes = [(sd, run) for sd, run in ends]
    for sd, run in ends:
        rt += (cur - sd) / VU
        stops.append((sd, Fr(run) - rt)); rt = Fr(run); cur = Fr(sd)
    return stops, first, (model.group(1) if model else "?")


def score(prof, stops, anchor, L, H):
    segs = path(prof, stops)
    c = certify(segs)
    h = h_min(segs, Fr(str(L)), anchor)
    v = complies(segs, Fr(str(L)), Fr(str(H)), anchor)
    return c, h, v


def act(h):
    a = h["active"]
    return ", ".join(f"{x['depth_m']:g} m c{x['compartment']}" for x in a[:2]) if a and "note" not in a[0] else "-"


def fmt_stops(st):
    return " ".join(f"{d}/{float(t):g}" for d, t in st)


if __name__ == "__main__":
    rows = []
    # published fixture (DecoTengu usage page): 35 m, 40 min incl. descent, 30/85
    for mdl in (decotengu.ZH_L16B_GF, decotengu.ZH_L16C_GF):
        st = decotengu_run(35, 38.25, 0.30, 0.85, mdl)
        c, h, v = score([(35, 38.25)], st, st[0][0], 0.30, 0.85)
        rows.append(dict(src=f"DecoTengu 0.14.1 {mdl.__name__} (usage example)", setting="30/85", profile="35m/38.25",
                         stops=st, total=sum(t for _, t in st), anchor=st[0][0], c=c, h=h, v=v["verdict"]))
    recon = {}
    for L, H in GFS:
        for name, prof in PROF:
            rr = Model(replace(IMPL["DecoTengu(16C)"], gf_lo=L, gf_hi=H)).plan(prof)
            recon[(L, H, name, "dt")] = rr
            if len(prof) == 1:
                dpt, dw = prof[0]
                st = decotengu_run(dpt, dw, L, H, decotengu.ZH_L16C_GF)
                c, h, v = score(prof, st, st[0][0], L, H)
                rows.append(dict(src="DecoTengu 0.14.1 ZH_L16C_GF", setting=f"{int(L*100)}/{int(H*100)}", profile=name,
                                 stops=st, total=sum(t for _, t in st), anchor=st[0][0], c=c, h=h, v=v["verdict"],
                                 recon_total=rr["total_stop"], recon_stops=[(int(a), Fr(b)) for a, b in rr["stops"]],
                                 recon_anchor=rr["first"]))
            st, first, mdl = baker_run(prof, L, H)
            c, h, v = score(prof, st, first, L, H)
            rb = Model(replace(IMPL["Baker-type (C-1b)"], gf_lo=L, gf_hi=H)).plan(prof)
            rows.append(dict(src=f"Baker gfdeco.f ({mdl})", setting=f"{int(L*100)}/{int(H*100)}", profile=name,
                             stops=st, total=sum(t for _, t in st), anchor=first, c=c, h=h, v=v["verdict"],
                             recon_total=rb["total_stop"], recon_stops=[(int(a), Fr(b)) for a, b in rb["stops"]],
                             recon_anchor=rb["first"]))

    L_ = ["# native_runs.py output: original programs executed, rescored in the reference model", "",
          "Reference: ZHL-16C 1b, N2 0.79, vapour 0.0627 bar, surface 1.0 bar, 10 m = 1 bar. Paths: descent 20 m/min, ascent 10 m/min.",
          "anchor = the program's GF anchor (DecoTengu: first stop; Baker: Deco_Stop_Depth after the projected ascent).",
          "recon = the corresponding parametric reconstruction (supplement/reference_planner/reconstructions.md). Hmin at the nominal GF_low with the program's anchor.", "",
          "| program | setting | profile | stops (m/min) | stop min | anchor m | g* | Hmin@L | active | pair | recon stop min | recon anchor m | same stops |",
          "|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|"]
    for r in rows:
        hs = "infeasible" if r["h"]["status"] == "infeasible" else fmt_near(r["h"]["H"], 6)
        same = "-" if "recon_stops" not in r else ("yes" if [(a, Fr(b)) for a, b in r["stops"]] == r["recon_stops"] else "no")
        rt = "-" if "recon_total" not in r else f"{r['recon_total']:.0f}"
        ra = "-" if r.get("recon_anchor") is None else f"{r['recon_anchor']:g}"
        L_.append(f"| {r['src']} | {r['setting']} | {r['profile']} | {fmt_stops(r['stops'])} | {float(r['total']):.2f} | {r['anchor']} | "
                  f"{fmt_near(r['c']['g'], 6)} | {hs} | {act(r['h'])} | {r['v']} | {rt} | {ra} | {same} |")
    L_.append("")
    for prog in ("DecoTengu 0.14.1 ZH_L16C_GF", "Baker gfdeco.f"):
        sub = [r for r in rows if r["src"].startswith(prog)]
        for s in ("30/70", "40/85", "50/80"):
            ss = [r for r in sub if r["setting"] == s]
            if not ss: continue
            H = int(s.split("/")[1]) / 100
            L_.append(f"{prog} {s}: plans {len(ss)}; g* > H {sum(r['c']['g'].a > H for r in ss)}; pair violated {sum(r['v'] == 'violate' for r in ss)}; "
                      f"stop sequence equal to reconstruction {sum(1 for r in ss if [(a, Fr(b)) for a, b in r['stops']] == r['recon_stops'])}; "
                      f"stop-total difference program − reconstruction: {', '.join(f'{float(r['total']) - r['recon_total']:+.2f}' for r in ss)}")
    # reconstruction-vs-native verdict flips for DecoTengu
    flips = []
    for r in rows:
        if r["src"] == "DecoTengu 0.14.1 ZH_L16C_GF":
            L, H = [int(x) / 100 for x in r["setting"].split("/")]
            rr = recon[(L, H, r["profile"], "dt")]
            vr = complies(rr["segs"], Fr(str(L)), Fr(str(H)), rr["first"])["verdict"]
            if vr != r["v"]:
                flips.append(f"{r['setting']} {r['profile']}: reconstruction {vr} -> official {r['v']}")
    L_.append("DecoTengu verdict changes when the reconstruction's schedule is replaced by the official one: "
              + (f"{len(flips)} — " + "; ".join(flips) if flips else "none"))
    text = "\n".join(L_)
    print(text)
    open("native_runs_out.md", "w").write(text + "\n")
    json.dump([{k: (str(v) if not isinstance(v, (str, int, float, list)) else v) for k, v in r.items() if k not in ("c", "h")}
               | dict(g_star=fmt_near(r["c"]["g"], 12), Hmin=None if r["h"]["H"] is None else fmt_near(r["h"]["H"], 12),
                      stops=[[a, str(b)] for a, b in r["stops"]])
               for r in rows], open("native_runs_out.json", "w"), indent=1, ensure_ascii=False, default=str)
