#!/usr/bin/env python3
"""Self-test of conform.py: inputs that must not pass, and the cases that must.
  python3 selftest.py [RESULTS_DIR]     (default ../results; or a run_all.sh work directory)
Prints one line per case and exits 1 if any case gives an unexpected exit status."""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results")
CONF = os.environ.get("CONFORM", os.path.join(HERE, "conform.py"))
CFG = os.path.join(HERE, "configs")


def row(path, prefix):
    flat = os.path.join(RES, os.path.basename(path))         # a run_all.sh work directory keeps files flat
    for l in open(flat if os.path.exists(flat) else os.path.join(RES, path)):
        if l.startswith(prefix + " "): return l
    raise SystemExit(f"{prefix} not in {path}")


OK = row("divedeco/dd3_1.txt", "18 10 30 70")            # dive-deco + D1 fix: complies (own constants)
OK2 = row("divedeco/dd3_1.txt", "21 10 30 70")
BAD = row("divedeco/dd2_1.txt", "36 20 20 85")           # dive-deco original: violates
WARN = row("hwos/hw_ref.txt", "60 60 30 70")             # hwOS: planner warning 0x80 (incomplete)
head = OK.split("|")[0]
ANC = row("divedeco/dd2_1.txt", "18 50 50 80")          # violates with the driver's anchor 3.1185 m
NOANC = " ".join(ANC.split("|")[0].split()[:4]) + " |" + ANC.split("|", 1)[1]
# certified counterexample (S3 item 1) as a driver line, explicit anchor 6 m and no stop: complies at both ends of
# every segment, violates inside the last ascent
INTERIOR = "14.2 10140 20 90 6 | A 14.2 6 755; A 6 0 800;\n"


def run(name, text, cfg, expect, want, env=None, jobs="1"):
    d = tempfile.mkdtemp()
    f = os.path.join(d, "in.txt"); open(f, "w").write(text)
    if cfg.startswith("{"):
        c = os.path.join(d, "cfg.json"); open(c, "w").write(cfg); cfg = c
    cmd = [sys.executable, CONF, f, os.path.join(CFG, cfg), "--out", os.path.join(d, "o"), "--jobs", jobs]
    if expect is not None:
        if expect not in ("grid", "any"):
            k = os.path.join(d, "keys.txt"); open(k, "w").write(expect); expect = k
        cmd += ["--expect", expect]
    p = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    flag = "ok " if p.returncode == want else "BAD"
    print(f"{flag} {name}: exit {p.returncode} (want {want}) | {p.stdout.strip().splitlines()[0] if p.stdout.strip() else p.stderr.strip()[-120:]}")
    return p.returncode == want, os.path.join(d, "o")


key = lambda l: " ".join(l.split()[:4]) + "\n"
cases = [
    ("empty file", "", "dive-deco.json", "any", 2),
    ("lines without separator only", "18 10 30 70\nfoo\n", "dive-deco.json", "any", 2),
    ("driver error only", head + "| ERR planner failed;\n", "dive-deco.json", "any", 2),
    ("header without ascent", head + "|\n", "dive-deco.json", "any", 2),
    ("unknown tag", OK.replace("| A", "| X 1 2 3; A", 1), "dive-deco.json", "any", 2),
    ("stop with different ends", head + "| A 18 3 1.5; S 3 6 2; A 6 0 0.6;\n", "dive-deco.json", "any", 2),
    ("schedule not reaching the surface", head + "| A 18 3 1.5; S 3 3 2;\n", "dive-deco.json", "any", 2),
    ("one row against the full grid", OK, "dive-deco.json", None, 2),
    ("compliant row twice", OK + OK, "dive-deco.json", key(OK), 2),
    ("planner warning (incomplete schedule)", WARN, "hwos.json", key(WARN), 2),
    ("row outside the expected set", OK + OK2, "dive-deco.json", key(OK), 2),
    ("compliant row, expected set = that row", OK, "dive-deco.json", key(OK), 0),
    ("compliant rows, expect any", OK + OK2, "dive-deco.json", "any", 0),
    ("violating row", BAD, "dive-deco.json", key(BAD), 1),
    ("violating row among missing ones", BAD, "dive-deco.json", None, 1),
    ("anchor_m missing", NOANC, "reference.json", key(ANC), 2),
    ("same row with its anchor_m", ANC, "reference.json", key(ANC), 1),
    ("seven fields before '|'", ANC.replace(" |", " 0 7 |", 1), "reference.json", key(ANC), 2),
    ("anchor convention misspelt in the config", ANC, '{"name": "typo", "anchor": "nativ"}', key(ANC), 2),
    ("unknown config key", ANC, '{"name": "typo", "anchr": "native"}', key(ANC), 2),
    ("expected-set file with a short line", ANC, "reference.json", "18 50 50\n" + key(ANC), 2),
    ("explicit anchor, no stop, interior violation", INTERIOR, "reference.json", "any", 1),
]
good = True
for c in cases:
    good &= run(*c)[0]
# model constants come only from the config
ok, o = run("parent environment sets T1/W", OK, "reference.json", key(OK), 0, env=dict(T1="4,1.2599,0.5050", W="0.0493"))
m = json.loads(open(os.path.join(o, "scores.jsonl")).readline())["model"]
leak = "compartment 1" in m["coeffs"] or m["W"] != "0.0627"
print(("BAD" if leak else "ok ") + f" model used: {m['coeffs']}, W {m['W']}")
good &= ok and not leak
# order does not depend on --jobs
three = OK + BAD + OK2
_, o1 = run("three rows, --jobs 1", three, "dive-deco.json", "any", 1, jobs="1")
_, o2 = run("three rows, --jobs 2", three, "dive-deco.json", "any", 1, jobs="2")
same = open(os.path.join(o1, "scores.jsonl")).read() == open(os.path.join(o2, "scores.jsonl")).read()
print(("ok " if same else "BAD") + " scores.jsonl identical for --jobs 1 and 2")
good &= same
# a warning-flagged line with a broken path is reported as invalid, not as a warning
_, o = run("planner warning with a broken path", WARN.split("|")[0] + "| A 60 3 5.7; S 3 3 2;\n", "hwos.json", key(WARN), 2)
st = json.loads(open(os.path.join(o, "rows.jsonl")).readline())["status"]
print(("ok " if st == "invalid" else "BAD") + f" status of that line: {st}")
good &= st == "invalid"
# summary extremes cover complete schedules only
_, o = run("complete row plus a warning row", OK + WARN, "hwos.json", "any", 2)
_, o1 = run("complete row alone", OK, "hwos.json", "any", 0)
w2, w1 = (json.load(open(os.path.join(x, "summary.json")))["worst_slack"] for x in (o, o1))
print(("ok " if w2 == w1 else "BAD") + f" worst_slack ignores the warning row: {w2} = {w1}")
good &= w2 == w1
# a failed run leaves no outputs of an earlier run in the same directory
d = tempfile.mkdtemp(); f = os.path.join(d, "in.txt"); open(f, "w").write(OK); out = os.path.join(d, "o")
r1 = subprocess.run([sys.executable, CONF, f, os.path.join(CFG, "dive-deco.json"), "--expect", "any", "--out", out], capture_output=True)
bad_cfg = os.path.join(d, "bad.json"); open(bad_cfg, "w").write('{"anchor": "nativ"}')
r2 = subprocess.run([sys.executable, CONF, f, bad_cfg, "--expect", "any", "--out", out], capture_output=True)
left = [x for x in ("rows.jsonl", "scores.jsonl", "impact.jsonl", "summary.json") if os.path.exists(os.path.join(out, x))]
okst = r1.returncode == 0 and r2.returncode == 2 and not left
print(("ok " if okst else "BAD") + f" failed rerun in the same --out: exits {r1.returncode}, {r2.returncode}; files left {left}")
good &= okst
sys.exit(0 if good else 1)
