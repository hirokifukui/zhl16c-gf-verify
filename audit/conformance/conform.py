#!/usr/bin/env python3
"""Gradient-factor conformance test for Buhlmann ZH-L16 + GF dive planners.

  python3 conform.py SCHEDULES.txt CONFIG.json [--expect grid|any|KEYFILE] [--jobs N] [--out DIR]

SCHEDULES.txt : one line per profile in the driver format of DRIVER_FORMAT.md
CONFIG.json   : the implementation's model constants and anchor convention (see configs/). Only the config sets
                model constants; T1, W, FINSP, FINIT, SURF, BAR_PER_M, ANCHOR in the calling environment are ignored.
--expect      : the set of profiles the file must contain, each exactly once.
                grid (default) = the 720 grid profiles of grid.py; KEYFILE = a file whose lines start with
                'depth bt gfl gfh' (a grid file, a schedule file, or a list of keys); any = whatever the file holds
                (at least one profile). The config may also give "expect".

Every line is first checked in the driver format (tags, numbers, continuity, ascent to the surface, status word);
valid complete schedules are then checked against their own GF line with interval arithmetic.

Exit status
  0  every expected profile is present once, readable, complete, and complies
  1  at least one schedule violates its GF line (certain)
  2  otherwise not a pass: missing, duplicate or unexpected profiles, unreadable lines, driver errors,
     planner warnings (incomplete schedule), undetermined verdicts, or no profile at all
Outputs (--out, default ./conform_out): rows.jsonl (one status per input line and per missing key, in input order),
scores.jsonl, impact.jsonl, summary.json, and a short summary on stdout."""
import json, math, os, subprocess, sys, statistics as S
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "code", "reference")
MODEL_KEYS = ("T1", "W", "FINSP", "FINIT", "SURF", "BAR_PER_M", "ANCHOR", "COND")
CONFIG_KEYS = {"name", "anchor", "expect", "T1", "W", "FINSP", "FINIT", "SURF", "BAR_PER_M"}
OUTPUTS = ("rows.jsonl", "scores.jsonl", "impact.jsonl", "summary.json")


def fail(msg):
    """Errors of the inputs or of the tool itself: exit 2 (never 1, which means a certain violation)."""
    print(f"conform.py: {msg}", file=sys.stderr)
    sys.exit(2)


def check_config(cfg):
    if not isinstance(cfg, dict): fail("config must be a JSON object")
    unknown = set(cfg) - CONFIG_KEYS
    if unknown: fail(f"config: unknown keys {sorted(unknown)}")
    if cfg.get("anchor", "native") not in ("native", "stop"): fail(f"config: anchor must be 'native' or 'stop', not {cfg['anchor']!r}")
    for k in ("W", "FINSP", "FINIT", "SURF", "BAR_PER_M"):
        if cfg.get(k) not in (None, ""):
            try: num(str(cfg[k]))
            except ValueError: fail(f"config: {k} is not a number: {cfg[k]!r}")
    if cfg.get("T1") not in (None, ""):
        try:
            parts = [num(x) for x in str(cfg["T1"]).split(",")]
            if len(parts) != 3: raise ValueError
        except ValueError: fail(f"config: T1 must be 'half,a,b', not {cfg['T1']!r}")


def env_for(cfg):
    e = {k: v for k, v in os.environ.items() if k not in MODEL_KEYS}
    e.update(PYTHONPATH=REF, PYTHONDONTWRITEBYTECODE="1", ANCHOR=cfg.get("anchor", "native"), COND=cfg.get("name", ""))
    for k in MODEL_KEYS[:6]:
        if cfg.get(k) not in (None, ""): e[k] = str(cfg[k])
    return e


def num(s):
    x = float(s)
    if not math.isfinite(x): raise ValueError(f"not a finite number: {s}")
    return F(s) if "e" not in s.lower() else F(x)


def key_of(tokens):
    return (num(tokens[0]), num(tokens[1]), int(tokens[2]), int(tokens[3]))


def check_line(line):
    """Driver-format check. Returns (key or None, status, message). status: ok | warning | driver_error | invalid.
    A schedule line has 5 or 6 fields before '|' (depth bt gfl gfh anchor_m [status]); a driver-error line
    ('... | ERR message;') may omit anchor_m and status. A warning (non-zero status) is reported only for a line that
    is otherwise valid."""
    if "|" not in line: return None, "invalid", "no '|' separator"
    head, tail = line.split("|", 1); h = head.split()
    segs = [s.split() for s in tail.strip().split(";")]
    segs = [s for s in segs if s]
    is_err = bool(segs) and segs[0][0] == "ERR"
    try:
        if len(h) < 4: raise ValueError("fewer than 4 fields before '|'")
        if len(h) > 6: raise ValueError(f"{len(h)} fields before '|' (at most 6: depth bt gfl gfh anchor_m status)")
        if not is_err and len(h) < 5: raise ValueError("anchor_m (field 5) is missing")
        key = key_of(h)
        if key[0] <= 0 or key[1] <= 0: raise ValueError("depth and bottom time must be positive")
        if not (0 <= key[2] <= key[3]): raise ValueError("needs 0 <= GF_low <= GF_high")
        if len(h) > 4: num(h[4])
        status = h[5] if len(h) > 5 else "0"
        warn = int(status, 16) != 0
    except ValueError as e:
        return None, "invalid", str(e)
    if not segs: return key, "invalid", "no segments after the bottom"
    lim = lambda x: x.limit_denominator(10**6)          # what the scorer reads
    cur = lim(key[0])
    for n, p in enumerate(segs, 1):
        if p[0] == "ERR": return key, "driver_error", " ".join(p[1:]) or "ERR"
        if p[0] not in ("A", "S"): return key, "invalid", f"segment {n}: unknown tag {p[0]!r}"
        if len(p) != 4: return key, "invalid", f"segment {n}: expected 'tag d0 d1 t'"
        try: a, b, t = (num(x) for x in p[1:])
        except ValueError as e: return key, "invalid", f"segment {n}: {e}"
        if min(a, b, t) < 0: return key, "invalid", f"segment {n}: negative value"
        if lim(a) != cur: return key, "invalid", f"segment {n} starts at {p[1]} m, previous ended at {float(cur):g} m"
        if p[0] == "S" and a != b: return key, "invalid", f"segment {n}: stop changes depth {p[1]} -> {p[2]}"
        if p[0] == "A" and b > a: return key, "invalid", f"segment {n}: descent {p[1]} -> {p[2]}"
        cur = lim(b)
    if cur != 0: return key, "invalid", f"schedule ends at {float(cur):g} m, not at the surface"
    if warn: return key, "warning", f"planner status word {status}: schedule incomplete"
    return key, "ok", ""


def expected_keys(spec):
    if spec == "any": return None
    if spec == "grid":
        src = subprocess.run([sys.executable, os.path.join(REF, "grid.py")], capture_output=True, text=True,
                             check=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1")).stdout.splitlines()
    else:
        try: src = open(spec).read().splitlines()
        except OSError as e: fail(f"--expect {spec}: {e}")
    keys = []
    for n, l in enumerate(src, 1):
        if not l.strip(): continue
        t = l.split("|")[0].split()
        try:
            if len(t) < 4: raise ValueError("fewer than 4 fields")
            keys.append(key_of(t))
        except ValueError as e: fail(f"--expect {spec}, line {n}: not a profile key 'depth bt gfl gfh' ({e})")
    if not keys: fail(f"--expect {spec}: no profile keys")
    if len(set(keys)) != len(keys): fail(f"--expect {spec}: duplicate keys in the expected set")
    return keys


def run(script, lines, env, extra=()):
    p = subprocess.run([sys.executable, os.path.join(REF, script), *extra], input="".join(lines),
                       capture_output=True, text=True, env=env)
    if p.returncode != 0:
        fail(f"{script} failed (exit {p.returncode}):\n{p.stderr}")
    return p.stdout.splitlines(keepends=True)


def kstr(k): return f"{float(k[0]):g} {float(k[1]):g} {k[2]} {k[3]}"


def main():
    args = sys.argv[1:]
    opt = lambda name, default: args[args.index(name) + 1] if name in args else default
    if len(args) < 2: fail(__doc__.split("\n\n")[1])
    out = opt("--out", "conform_out")
    os.makedirs(out, exist_ok=True)
    for f in OUTPUTS:                     # never leave outputs of an earlier run behind, whatever happens next
        if os.path.exists(os.path.join(out, f)): os.remove(os.path.join(out, f))
    try: cfg = json.load(open(args[1]))
    except (OSError, ValueError) as e: fail(f"config {args[1]}: {e}")
    check_config(cfg)
    sched = args[0]
    try: jobs = max(1, int(opt("--jobs", os.cpu_count() or 1)))
    except ValueError: fail("--jobs needs an integer")
    expect = opt("--expect", cfg.get("expect", "grid"))
    env = env_for(cfg)
    exp = expected_keys(expect)
    try: raw = [l for l in open(sched).read().splitlines(keepends=True) if l.strip()]
    except OSError as e: fail(f"{sched}: {e}")
    rows, seen = [], {}
    for n, l in enumerate(raw, 1):
        k, st, msg = check_line(l)
        r = dict(line=n, key=kstr(k) if k else None, status=st, message=msg)
        if k is not None:
            if k in seen: r["status"], r["message"] = "duplicate", f"same profile as line {seen[k]}"
            else: seen[k] = n
            if exp is not None and k not in set(exp) and r["status"] != "duplicate":
                r["status"], r["message"] = "unexpected", "profile not in the expected set"
        rows.append((r, l))
    missing = [] if exp is None else [k for k in exp if k not in seen]
    # score valid lines (complete and warning-flagged), in input order
    to_score = [(r, l) for r, l in rows if r["status"] in ("ok", "warning")]
    lines = [l for _, l in to_score]
    size = math.ceil(len(lines) / jobs) if lines else 0
    chunks = [lines[i:i + size] for i in range(0, len(lines), size)] if lines else []
    with ThreadPoolExecutor(max(1, len(chunks))) as ex:
        parts = list(ex.map(lambda c: run("score2.py", c, env), chunks))
    scores = [s for p in parts for s in p]
    if len(scores) != len(lines): fail("scorer returned a different number of rows")
    open(f"{out}/scores.jsonl", "w").writelines(scores)
    sc = [json.loads(s) for s in scores]
    for (r, _), s in zip(to_score, sc):
        if "error" in s: r["status"], r["message"] = "invalid", s["error"]
        elif r["status"] == "ok": r["status"] = s["verdict"]
        else: r["scored_as_complete"] = s["verdict"]
    viol_lines = [l for (r, l) in to_score if r["status"] == "violate"]
    vkeys = {r["key"] for r, _ in to_score if r["status"] == "violate"}
    sc_v = [s for (r, _), s in zip(to_score, sc) if r["status"] == "violate"]
    if viol_lines:
        tmp = f"{out}/.violating_scores.jsonl"; open(tmp, "w").writelines(json.dumps(s) + "\n" for s in sc_v)
        imp = run("impact.py", viol_lines, env, [tmp]); os.remove(tmp)
    else:
        imp = []
    open(f"{out}/impact.jsonl", "w").writelines(imp)
    imp = [json.loads(x) for x in imp]
    with open(f"{out}/rows.jsonl", "w") as f:
        for r, _ in rows: f.write(json.dumps(r) + "\n")
        for k in missing: f.write(json.dumps(dict(line=None, key=kstr(k), status="missing", message="")) + "\n")
    cnt = {}
    for r, _ in rows: cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    if missing: cnt["missing"] = len(missing)
    rep = [x for x in imp if x["outcome"] == "repaired"]
    # extremes over complete schedules only; a warning-flagged line keeps its provisional verdict in rows.jsonl
    sc_c = [s for (r, _), s in zip(to_score, sc) if r["status"] in ("comply", "violate", "undetermined")]
    ev_depth = {(x["depth"], x["bt"], tuple(x["gf"])): x["evidence"]["depth_m"] for x in imp}
    vdepth = [ev_depth.get((s["depth"], s["bt"], tuple(s["gf"])), s["worst_depth"]) for s in sc_v]
    summary = dict(
        name=cfg.get("name", ""), config=cfg, expect=expect, expected=None if exp is None else len(exp),
        lines=len(raw), counts=cnt,
        worst_slack=min((s["worst_slack_lo"] for s in sc_c if "worst_slack_lo" in s), default=None),
        max_excess_over_GF_high=max((s["g_hi"] - s["gf"][1] / 100 for s in sc_c if "g_hi" in s), default=None),
        violations_by_depth={str(d): vdepth.count(d) for d in sorted(set(vdepth))},
        impact=dict(
            outcomes={o: sum(x["outcome"] == o for x in imp) for o in sorted({x["outcome"] for x in imp})},
            repaired_extra_s_median=S.median([x["extra_s"] for x in rep]) if rep else None,
            repaired_extra_s_max=max([x["extra_s"] for x in rep]) if rep else None,
            gap_fixed_m_max=max((x["gap_fixed_m"] for x in imp), default=None),
            gap_line_m_max=max((x["gap_line_m"] for x in imp if x["gap_line_m"] is not None), default=None),
            definitions="gap_* at the evidence point (least-slack piece end, or the certified interior point; "
                        "impact.py); extra_s counted only when the repaired plan passes the final compliance check; "
                        "worst_slack (least endpoint slack), max_excess_over_GF_high and violations_by_depth cover complete "
                        "schedules only, "
                        "violation depth taken at the evidence point"))
    passed = (cnt.get("comply", 0) == len(raw) and not missing and len(raw) > 0)
    code = 0 if passed else (1 if cnt.get("violate") else 2)
    summary["exit"] = code
    json.dump(summary, open(f"{out}/summary.json", "w"), indent=1)
    print(f"{summary['name']}: " + ", ".join(f"{v} {k}" for k, v in sorted(cnt.items()))
          + f" (lines {len(raw)}, expected {summary['expected'] if exp is not None else 'any'})")
    if rep or imp:
        print(f"  impact: {summary['impact']['outcomes']}; extra stop time (repaired) median "
              f"{summary['impact']['repaired_extra_s_median']} s, max {summary['impact']['repaired_extra_s_max']} s")
    print("PASS" if code == 0 else f"FAIL (exit {code})")
    sys.exit(code)


if __name__ == "__main__":
    main()
