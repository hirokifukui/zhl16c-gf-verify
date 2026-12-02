"""Shared reading of a driver line and of the GF_low anchor, used by score2.py and impact.py.

A driver line is 'depth bt gfl gfh anchor_m [status] | A d0 d1 t; S d d t; ...' (minutes; see DRIVER_FORMAT.md).
Anchor rule (ANCHOR environment variable):
  native  the driver's anchor_m when it is positive, whether or not the schedule has stops;
          otherwise the deepest stop; no stop either -> no anchor (GF_high throughout)
  stop    the deepest stop; no stop -> no anchor"""
import os
from fractions import Fraction as F

DESCENT_RATE = 18
MODES = ("native", "stop")


def anchor_mode():
    m = os.environ.get("ANCHOR", "native")
    if m not in MODES:
        raise SystemExit(f"ANCHOR must be one of {MODES}, not {m!r}")
    return m


def parse(line, mode):
    """-> (head tokens, segments or None, anchor or None, driver anchor or None, error or None)."""
    head, tail = line.split("|", 1)
    h = head.split()
    d, bt = F(h[0]), F(h[1])
    td = d / DESCENT_RATE
    segs = [("move", 0, d, td), ("stay", d, d, bt - td)]
    stops = []
    for st in tail.strip().strip(";").split(";"):
        p = st.split()
        if not p:
            continue
        if p[0] == "ERR":
            return h, None, None, None, "ERR " + " ".join(p[1:])
        k, a, b, t = p[0], F(p[1]), F(p[2]), F(p[3])
        a = a.limit_denominator(10**6); b = b.limit_denominator(10**6); t = t.limit_denominator(10**9)
        if k == "A":
            segs.append(("move", a, b, t))
        elif k == "S":
            segs.append(("stop", a, a, t)); stops.append(a)
    native = F(h[4]).limit_denominator(10**9) if len(h) > 4 else None
    anc = max(stops) if stops else None
    if mode == "native" and native is not None and native > 0:
        anc = native
    return h, segs, anc, native, None
