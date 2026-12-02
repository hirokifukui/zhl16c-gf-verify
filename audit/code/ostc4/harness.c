/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Copyright (c) 2026 Hiroki Fukui. */
/* Host harness for OSTC4 buehlmann_calc_deco (Discovery/Src/buehlmann.c, Common/Src/decom.c, commit 28d8ed2).
   stdin: depth_m bt_min gfl gfh descent_m_per_min ; stdout: depth bt gfl gfh | A d0 d1 t; S d d t; ... (minutes) */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "buehlmann.h"
#include "decom.h"
/* buehlmann.c keeps the GF_low anchor of the last plan in this global (zero-initialised) and reads it before the
   current plan assigns it. Each grid line is an independent dive: restore the value a fresh process starts with,
   so the output does not depend on which lines ran before (RESET_CASE=0 keeps the old, order-dependent behaviour). */
extern float gGF_low_depth_bar;
int main(void){
  int reset_case = getenv("RESET_CASE") ? atoi(getenv("RESET_CASE")) : 1;
  double d, bt, rate; int gl, gh;
  float asc = getenv("ASC") ? atof(getenv("ASC")) : 10.0f;
  float surf = getenv("SURF") ? atof(getenv("SURF")) : 1.0f;
  while (scanf("%lf %lf %d %d %lf", &d, &bt, &gl, &gh, &rate) == 5){
    static SLifeData L; static SDiveSettings S; static SDecoinfo I;
    if (reset_case) gGF_low_depth_bar = 0.0f;
    memset(&L,0,sizeof L); memset(&S,0,sizeof S); memset(&I,0,sizeof I);
    decom_reset_with_ambientmbar(surf, &L);
    L.pressure_surface_bar = surf;
    SGas air; memset(&air,0,sizeof air); air.nitrogen_percentage = 79; air.helium_percentage = 0;
    S.decogaslist[0] = air; /* decogaslist[1..] zero -> no gas changes */
    S.gf_low = gl; S.gf_high = gh; S.ascentRate_meterperminute = asc;
    S.last_stop_depth_bar = 0.3f; S.input_second_to_last_stop_depth_bar = 0.6f; S.input_next_stop_increment_depth_bar = 0.3f;
    S.internal__pressure_first_stop_ambient_bar_as_upper_limit_for_gf_low_otherwise_zero = 0;
    float P = surf + (float)d / 10.0f;
    int tdesc = (int)(d / rate * 60.0 + 0.5);
    decom_tissues_exposure_stage_schreiner(tdesc, &air, surf, P, L.tissue_nitrogen_bar, L.tissue_helium_bar);
    int tb = (int)((bt * 60.0) - tdesc + 0.5);
    int step = getenv("STEP_S") ? atoi(getenv("STEP_S")) : 0;
    if (step > 0) {
      for (int t = 0; t < tb; t += step) {
        int dt = (tb - t < step) ? tb - t : step;
        decom_tissues_exposure2(dt, &air, P, L.tissue_nitrogen_bar, L.tissue_helium_bar);
        L.pressure_ambient_bar = P; L.dive_time_seconds_without_surface_time = tdesc + t + dt; L.max_depth_meter = d;
        buehlmann_calc_deco(&L, &S, &I);   /* the dive computer recomputes during the dive; anchor state carries over */
      }
    } else {
      decom_tissues_exposure2(tb, &air, P, L.tissue_nitrogen_bar, L.tissue_helium_bar);
    }
    L.pressure_ambient_bar = P; L.dive_time_seconds_without_surface_time = (int)(bt*60); L.max_depth_meter = d;
    buehlmann_calc_deco(&L, &S, &I);
    printf("%g %g %d %d %.9f |", d, bt, gl, gh, (S.internal__pressure_first_stop_ambient_bar_as_upper_limit_for_gf_low_otherwise_zero - surf) * 10.0f);
    int top = -1;
    for (int i = DECOINFO_STRUCT_MAX_STOPS - 1; i >= 0; i--) if (I.output_stop_length_seconds[i]) { top = i; break; }
    double cur = d;
    for (int i = top; i >= 0; i--) {
      double sd = (i == 0) ? 3.0 : 6.0 + 3.0 * (i - 1);
      if (!I.output_stop_length_seconds[i]) continue;
      if (cur > sd) printf(" A %.6f %.6f %.9f;", cur, sd, (cur - sd) / asc);
      printf(" S %.6f %.6f %.9f;", sd, sd, I.output_stop_length_seconds[i] / 60.0);
      cur = sd;
    }
    printf(" A %.6f 0.000000 %.9f;\n", cur, cur / asc);
  }
  return 0;
}
