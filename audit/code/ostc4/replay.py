# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Hiroki Fukui.
"""Rebuild the path that OSTC4 buehlmann_calc_deco actually adopted, from the observation log.

Log events (last BEGIN..END block of each ROW): B backup, R restore, A pb pt sec (ascent exposure),
S p 10 (stop exposure), P p (pressure set at the end of an ascent call), P0 p (start pressure), J (step back).
Events between a backup and a restore are discarded; a backup or END commits the pending events.
Output: one driver-format line per deco row:  depth bt gfl gfh anchor | A d0 d1 t; S d d t; ...  (minutes)
with depths in metres = (p - surface) * 10, integer metres snapped within 1e-4 m.
Rows whose adopted path has a pressure change without an exposure event are written to the
'jump' file and not to the main output."""
import sys
from fractions import Fraction as F

SURF = F(1)


def depth(p):
    d = (F(p) - SURF) * 10
    r = round(d)
    if abs(d - r) <= F(1, 10**4):
        return F(r)
    return d.limit_denominator(10**6)


def blocks(path):
    row, ev = None, []
    for line in open(path):
        line = line.split()
        if not line:
            continue
        if line[0] == "ROW":
            if row:
                yield row, ev
            row, ev = line[1:], []
        else:
            ev.append(line)
    if row:
        yield row, ev


def adopted(ev):
    begins = [i for i, e in enumerate(ev) if e[0] == "BEGIN"]
    blk = ev[begins[-1] + 1:]
    if not blk or blk[-1][0] != "END":
        return None, None
    committed, pending = [], []
    for e in blk:
        k = e[0]
        if k == "B":
            committed += pending; pending = []
        elif k == "R":
            pending = []
        elif k == "END":
            committed += pending; pending = []
        else:
            pending.append(e)
    return committed, int(blk[-1][1])


def segments(committed):
    """returns (segs after the bottom, jumps, total seconds)"""
    pos = None; segs = []; jumps = []
    for e in committed:
        k = e[0]
        if k == "P0":
            pos = F(e[1]); continue
        if k == "A":
            pb, pt, s = F(e[1]), F(e[2]), int(e[3])
            if depth(pb) != depth(pos):
                jumps.append(("A-start", float(depth(pos)), float(depth(pb))))
            segs.append(("move", depth(pb), depth(pt), F(s, 60))); pos = pt
        elif k == "S":
            p = F(e[1])
            if depth(p) != depth(pos):
                jumps.append(("S", float(depth(pos)), float(depth(p))))
            d = depth(p)
            if segs and segs[-1][0] == "stop" and segs[-1][1] == d:
                segs[-1] = ("stop", d, d, segs[-1][3] + F(10, 60))
            else:
                segs.append(("stop", d, d, F(10, 60)))
            pos = p
        elif k == "P":
            p = F(e[1])
            if depth(p) != depth(pos):
                jumps.append(("P", float(depth(pos)), float(depth(p))))
            pos = p
        elif k == "J":
            pass
    if depth(pos) != 0:
        jumps.append(("end", float(depth(pos)), 0.0))
    return segs, jumps


def main(trace, stdout_file, out, jumpfile, summary):
    anchors = {}
    for line in open(stdout_file):
        h = line.split("|")[0].split()
        anchors[tuple(h[:4])] = h[4]
    n_deco = n_jump = n_ok = 0; dt = []
    with open(out, "w") as fo, open(jumpfile, "w") as fj:
        for row, ev in blocks(trace):
            committed, tts = adopted(ev)
            if committed is None:
                continue
            n_deco += 1
            segs, jumps = segments(committed)
            key = tuple(row[:4])
            body = " ".join((f"S {float(a):.9f} {float(b):.9f} {float(t):.9f};" if k == "stop" else
                             f"A {float(a):.9f} {float(b):.9f} {float(t):.9f};") for k, a, b, t in segs)
            line = f"{row[0]} {row[1]} {row[2]} {row[3]} {anchors[key]} | {body}\n"
            if jumps:
                n_jump += 1; fj.write(line.rstrip() + "  # " + repr(jumps) + "\n")
            else:
                n_ok += 1; fo.write(line)
    with open(summary, "w") as fs:
        fs.write(f"deco rows {n_deco}, continuous {n_ok}, with pressure change outside an exposure {n_jump}\n")
    print(open(summary).read(), end="")


if __name__ == "__main__":
    main(*sys.argv[1:6])
