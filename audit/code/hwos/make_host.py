# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 Hiroki Fukui.
"""Make host builds of hwOS src/p2_deco.c (hwos_code 794b0dc) without touching the algorithm.
  p2_deco_host.c : the three 256-byte memcpy calls that rely on the PIC bank layout (tissue N2, He,
                   delta N2, delta He stored back to back) are replaced by four explicit copies of the same arrays.
  p2_deco_obs.c  : as host, plus a stderr log of every exposure of the planner's simulated tissues
                   ("E depth_m increment", increment 0 = 6 s, n = n minutes) and of each plan start ("PLAN depth").
  p2_deco_state.c: as obs, and each exposure line also carries the least GF margin of the planner's own 16 simulated
                   tissues with its own coefficients and the GF it uses at that depth ("margin"), and the margin the
                   same tissues would have at the surface with GF_high ("surf").
  p2_deco_strict.c, p2_deco_obs_strict.c, p2_deco_state_strict.c : comparison builds; only the two conversions of the ceiling to whole metres
                   ((unsigned char)(ceiling * BAR_TO_METER + 0.99), stop search and surfacing check) are replaced by
                   an exact round-up; nothing else changes.
usage: python3 make_host.py path/to/src/p2_deco.c outdir"""
import re, sys
src = open(sys.argv[1], encoding="latin-1").read()
n = 0
def rep(m):
    global n; n += 1
    a, b = m.group(1), m.group(2)
    return "(" + ",".join(f"memcpy({a}_pres_{x},{b}_pres_{x},sizeof {a}_pres_{x})"
                          for x in ("tissue_N2", "tissue_He", "delta_N2", "delta_He")) + ")"
host = re.sub(r"memcpy\((\w+)_pres_tissue_N2, (\w+)_pres_tissue_N2, 256\)", rep, src)
assert n == 3, n
open(f"{sys.argv[2]}/p2_deco_host.c", "w", encoding="latin-1").write(host)
obs = host
a = """		// update the tissues
		calc_tissues();

		// update the CNS
		calc_CNS();

		// finish stops calculation"""
assert obs.count(a) == 1
obs = obs.replace(a, a.replace("calc_tissues();", 'calc_tissues();\n\t\tif(obs_on) fprintf(stderr,"E %d %d\\n", (int)char_depth_sim, (int)(tissue_increment & TIME_MASK));', 1))
b = "		char_depth_sim = char_depth_start = char_depth_real;"
assert obs.count(b) == 1
obs = obs.replace(b, b + '\n\t\tif(obs_on) fprintf(stderr,"PLAN %d\\n", (int)char_depth_start);')
open(f"{sys.argv[2]}/p2_deco_obs.c", "w", encoding="latin-1").write("#include <stdio.h>\nint obs_on=0;\n" + obs)
# state observation: margins from the engine's own tissues, coefficients and GF rule (model 1, N2 only: air)
st = obs.replace('calc_tissues();\n\t\tif(obs_on) fprintf(stderr,"E %d %d\\n", (int)char_depth_sim, (int)(tissue_increment & TIME_MASK));',
                 'if(obs_on) obs_state(0);\n\t\tcalc_tissues();\n\t\tif(obs_on) obs_state(1);', 1)
assert st.count("obs_state(1)") == 1
helper = r"""
static void read_Buhlmann_coefficients(void);
static void adopt_Buhlmann_coefficients(void);
static void obs_state(int after)
{
	unsigned char ci_save = ci; float g, gs = GF_high, amb = sim_pres_respiration, surf = int_I_pres_surface * 0.001;
	float worst = 1e9, worst_s = 1e9; unsigned char k;
	if      ( NDL_time                   ) g = GF_high;
	else if ( char_depth_sim >= GF_depth ) g = GF_low;
	else                                   g = GF_high - GF_slope * (float)char_depth_sim;
	for( k = 0; k < NUM_COMP; k++ )
	{
		ci = k; read_Buhlmann_coefficients();
		calc_pres_tissue_N2 = sim_pres_tissue_N2[k]; calc_pres_tissue_He = sim_pres_tissue_He[k];
		calc_pres_tissue = calc_pres_tissue_N2 + calc_pres_tissue_He; adopt_Buhlmann_coefficients();
		{ float m  = g  - (calc_pres_tissue - amb ) / (amb  / var_b + var_a - amb ); if (m  < worst  ) worst   = m;  }
		{ float ms = gs - (calc_pres_tissue - surf) / (surf / var_b + var_a - surf); if (ms < worst_s) worst_s = ms; }
	}
	ci = ci_save;
	/* after = 0: arrival at this depth, tissue before the exposure; after = 1: end of the exposure */
	if (after) fprintf(stderr, "E %d %d margin %.9g surf %.9g\n", (int)char_depth_sim, (int)(tissue_increment & TIME_MASK), worst, worst_s);
	else       fprintf(stderr, "R %d margin %.9g\n", (int)char_depth_sim, worst);
}
"""
j = st.index("if(obs_on) obs_state(0);")
# put the helper before the first function that calls it
fn = st.rfind("\nstatic ", 0, j)
st = st[:fn] + helper + st[fn:]
open(f"{sys.argv[2]}/p2_deco_state.c", "w", encoding="latin-1").write("#include <stdio.h>\nint obs_on=0;\n" + st)
c = "(unsigned char)(ceiling * BAR_TO_METER + 0.99)"
assert host.count(c) == 2, host.count(c)
strict = host.replace(c, "(unsigned char)((ceiling > 0.0) ? ceil(ceiling * BAR_TO_METER) : 0.0)")
open(f"{sys.argv[2]}/p2_deco_strict.c", "w", encoding="latin-1").write("#include <math.h>\n" + strict)
for name, text in (("obs", obs), ("state", st)):          # the same observations on the comparison build
    assert text.count(c) == 2
    open(f"{sys.argv[2]}/p2_deco_{name}_strict.c", "w", encoding="latin-1").write(
        "#include <math.h>\n#include <stdio.h>\nint obs_on=0;\n" + text.replace(c, "(unsigned char)((ceiling > 0.0) ? ceil(ceiling * BAR_TO_METER) : 0.0)"))
print("ok")
