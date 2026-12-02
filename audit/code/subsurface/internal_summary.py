# SPDX-License-Identifier: GPL-2.0-only
# Copyright (c) 2026 Hiroki Fukui.
"""GF at the surface of the tissue state plan() returns (Subsurface's own discrete state on reaching the surface),
from the 'OBS depth bt gfl gfh surface_gf' lines of ss_drv with SS_OBS=1.
usage: python3 internal_summary.py OBS_LOG [LABEL]"""
import sys
x = [float(l.split()[5]) - float(l.split()[4]) / 100 for l in open(sys.argv[1]) if l.startswith("OBS")]
lab = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
print(f"{lab}: lines {len(x)}, surface GF above GF_high {sum(v > 0 for v in x)}, largest excess {max(x):.9f}")
