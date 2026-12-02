// SPDX-License-Identifier: GPL-2.0-only
// Copyright (c) 2026 Hiroki Fukui.
// Headless driver for the Subsurface planner (commit 22804ae1).
// Reads "depth_m bottom_min gf_low gf_high descent_m_per_min" lines from argv[1]
// (or stdin), plans each air dive with Subsurface's plan() in Buehlmann mode,
// and prints one line per dive built from the final dive-computer samples.
//
//   ./ss_drv grid_in.txt            -> one-line output for each line
//   ./ss_drv grid_in.txt -v N1,N2   -> additionally dump plan entries, samples
//                                       and Subsurface's planner notes (to stderr)
#include "core/deco.h"
#include "core/dive.h"
#include "core/divecomputer.h"
#include "core/divelog.h"
#include "core/equipment.h"
#include "core/gas.h"
#include "core/planner.h"
#include "core/pref.h"
#include "core/sample.h"
#include "core/units.h"

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <set>
#include <string>
#include <vector>
#include <chrono>

static const int SALINITY = 10194; // g/10l; 10194*0.981/1e5 = 0.10000314 mbar/mm
static const int SURFACE_MBAR = 1000;
static const int DECOTIMESTEP = 60; // seconds; same constant the desktop planner passes to plan()

static void setup_prefs(int descent_m_per_min)
{
	prefs = default_prefs;
	prefs.planner_deco_mode = BUEHLMANN;
	prefs.units.length = units::METERS;           // metric deco stop levels (3 m steps)
	prefs.ascrate75 = 10000 / 60;                 // mm/s (int) -> 166 mm/s
	prefs.ascrate50 = 10000 / 60;
	prefs.ascratestops = 10000 / 60;
	prefs.ascratelast6m = 10000 / 60;
	prefs.descrate = descent_m_per_min * 1000 / 60; // 18 m/min -> 300 mm/s exactly
	prefs.last_stop = false;                      // false => last stop at 3 m (true => 6 m)
	prefs.safetystop = false;                     // only used in recreational mode anyway
	prefs.problemsolvingtime = 0;
	prefs.doo2breaks = false;
	prefs.dobailout = false;
	prefs.switch_at_req_stop = false;
	prefs.surface_segment = 0;
	prefs.drop_stone_mode = true;                 // descent segment at descrate, as GUI does
	prefs.display_variations = false;
}

struct Seg { char kind; double d0, d1, t; };

int main(int argc, char **argv)
{
	FILE *in = stdin;
	std::set<int> verbose;
	for (int i = 1; i < argc; i++) {
		if (!strcmp(argv[i], "-v") && i + 1 < argc) {
			char *s = argv[++i];
			for (char *tok = strtok(s, ","); tok; tok = strtok(nullptr, ","))
				verbose.insert(atoi(tok));
		} else {
			in = fopen(argv[i], "r");
			if (!in) { perror(argv[i]); return 1; }
		}
	}
	auto t_start = std::chrono::steady_clock::now();
	int lineno = 0, nerr = 0;
	long merged = 0, dropped_zero = 0;
	double depth_m, bottom_min, gfl, gfh, desc;
	while (fscanf(in, "%lf %lf %lf %lf %lf", &depth_m, &bottom_min, &gfl, &gfh, &desc) == 5) {
		lineno++;
		setup_prefs((int)desc);
		prefs.gflow = (int)gfl;
		prefs.gfhigh = (int)gfh;

		dive d;
		make_planner_dc(&d.dcs[0]);
		d.when = 0;
		d.surface_pressure.mbar = SURFACE_MBAR;
		d.dcs[0].surface_pressure.mbar = SURFACE_MBAR;
		d.dcs[0].salinity = SALINITY;
		cylinder_t *cyl = d.get_or_create_cylinder(0);
		cyl->gasmix.o2.permille = 210;
		cyl->gasmix.he.permille = 0;
		cyl->cylinder_use = OC_GAS;
		reset_cylinders(&d, true);

		diveplan dp;
		dp.when = 0;
		dp.surface_pressure.mbar = SURFACE_MBAR;
		dp.salinity = SALINITY;
		dp.gflow = (short)gfl;
		dp.gfhigh = (short)gfh;
		dp.bottomsac = prefs.bottomsac;
		dp.decosac = prefs.decosac;
		// as DivePlannerPointsModel::createTemporaryPlan(): available gases as time=0 entries
		for (size_t i = 0; i < d.cylinders.size(); i++) {
			const cylinder_t &c = d.cylinders[i];
			if (c.depth.mm && c.cylinder_use == OC_GAS)
				plan_add_segment(dp, 0, c.depth, (int)i, 0, false, OC);
		}
		depth_t depth { .mm = (int)lrint(depth_m * 1000) };
		int bt = (int)lrint(bottom_min * 60);
		// drop_stone_mode as in createTemporaryPlan(): descent at descrate, then the rest at depth
		int droptime = depth.mm / prefs.descrate;
		plan_add_segment(dp, droptime, depth, 0, 0, true, OC);
		plan_add_segment(dp, bt - droptime, depth, 0, 0, true, OC);

		deco_state ds;
		deco_state_cache cache;
		planner_error_t err = plan(&ds, dp, &d, 0, DECOTIMESTEP, cache, true, false, nullptr);
		if (err != PLAN_OK)
			nerr++;

		const divecomputer &dc = d.dcs[0];
		double surf_bar = d.get_surface_pressure().mbar / 1000.0;
		double anchor = (ds.gf_low_pressure_this_dive - surf_bar) * 10.0;
		if (getenv("SS_OBS"))   // tissue state plan() returns = Subsurface's own state on reaching the surface
			fprintf(stderr, "OBS %g %g %g %g %.12f\n", depth_m, bottom_min, gfl, gfh, surface_gradient_factor(&ds, surf_bar) / 100.0);

		// samples after the end of the bottom (last manually entered point)
		size_t k0 = 0;
		for (size_t k = 0; k < dc.samples.size(); k++)
			if (dc.samples[k].time.seconds == bt && dc.samples[k].manually_entered)
				k0 = k;
		std::vector<Seg> segs;
		std::vector<std::pair<int,int>> raw; // (dt s, dd mm) for collinearity in integers
		for (size_t k = k0; k + 1 < dc.samples.size(); k++) {
			const sample &a = dc.samples[k], &b = dc.samples[k + 1];
			int dt = b.time.seconds - a.time.seconds;
			int dd = b.depth.mm - a.depth.mm;
			if (dt == 0 && dd == 0) { dropped_zero++; continue; }
			Seg s { dd == 0 ? 'S' : 'A', a.depth.mm / 1000.0, b.depth.mm / 1000.0, dt / 60.0 };
			if (!segs.empty() && segs.back().kind == s.kind && segs.back().d1 == s.d0 &&
			    (long)raw.back().second * dt == (long)dd * raw.back().first) {
				segs.back().d1 = s.d1;
				segs.back().t += s.t;
				raw.back().first += dt;
				raw.back().second += dd;
				merged++;
				continue;
			}
			segs.push_back(s);
			raw.push_back({ dt, dd });
		}
		printf("%g %g %g %g %.9f |", depth_m, bottom_min, gfl, gfh, anchor);
		for (auto &s: segs) {
			if (s.kind == 'A')
				printf(" A %.6f %.6f %.9f;", s.d0, s.d1, s.t);
			else
				printf(" S %.6f %.6f %.9f;", s.d0, s.d1, s.t);
		}
		if (err != PLAN_OK)
			printf(" ERR %d;", (int)err);
		printf("\n");

		if (verbose.count(lineno)) {
			fprintf(stderr, "===== line %d: %g m, %g min, GF %g/%g, err=%d, gf_low_pressure_this_dive=%.9f bar\n",
				lineno, depth_m, bottom_min, gfl, gfh, (int)err, ds.gf_low_pressure_this_dive);
			fprintf(stderr, "-- diveplan entries (cumulative time s, depth mm, cyl, entered):\n");
			for (auto &p: dp.dp)
				fprintf(stderr, "   t=%5d  d=%6d  cyl=%d  entered=%d\n", p.time, p.depth.mm, p.cylinderid, p.entered);
			fprintf(stderr, "-- dc samples (time s, depth mm):\n");
			for (auto &s: dc.samples)
				fprintf(stderr, "   %5d %6d%s\n", s.time.seconds, s.depth.mm, s.manually_entered ? " (entered)" : "");
			fprintf(stderr, "-- Subsurface planner notes (dive->notes, HTML):\n%s\n", d.notes.c_str());
		}
	}
	auto t_end = std::chrono::steady_clock::now();
	fprintf(stderr, "lines=%d plan_errors=%d merged_collinear=%ld dropped_zero_len=%ld elapsed=%.3f s\n",
		lineno, nerr, merged, dropped_zero,
		std::chrono::duration<double>(t_end - t_start).count());
	return 0;
}
