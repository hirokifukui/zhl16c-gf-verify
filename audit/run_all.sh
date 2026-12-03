#!/usr/bin/env bash
# Rebuild every output from the pinned upstream commits, then check that each expected output is there.
# Requires: git, cargo, gcc, python3 with mpmath.   Usage: bash run_all.sh [WORKDIR]   (default ./work)
# WITH_SUBSURFACE=1 rebuilds Subsurface (needs qtbase5-dev, libxml2-dev, libxslt1-dev, libgit2-dev); otherwise the
# saved Subsurface schedules in results/subsurface are reused and the log says so.
set -euo pipefail
PKG="$(cd "$(dirname "$0")" && pwd)"
W="$(mkdir -p "${1:-$PKG/work}" && cd "${1:-$PKG/work}" && pwd)"
export PYTHONDONTWRITEBYTECODE=1
J="${JOBS:-$(nproc 2>/dev/null || sysctl -n hw.ncpu)}"
GRID="$W/grid_in.txt"; OUT="$W/out"; mkdir -p "$OUT"
cd "$W"
log() { echo "[run_all] $*" | tee -a "$W/run_all.log"; }
: > "$W/run_all.log"

# 0. grid, and one fixed permutation of it (order-independence checks)
python3 "$PKG/code/reference/grid.py" > "$GRID"
cmp "$GRID" "$PKG/results/grid_in.txt"
python3 -c "import random,sys; L=open(sys.argv[1]).readlines(); random.Random(20261201).shuffle(L); sys.stdout.writelines(L)" "$GRID" > grid_perm.txt
bykey() { python3 -c "
import sys
A={tuple(l.split('|')[0].split()[:4]):l for l in open(sys.argv[1])}; B={tuple(l.split('|')[0].split()[:4]):l for l in open(sys.argv[2])}
assert set(A)==set(B), 'different keys'; print(sum(A[k]!=B[k] for k in A))" "$1" "$2"; }

# 1. upstream at the pinned commits
pin() { grep "^$1 " "$PKG/code/UPSTREAM_PINS.txt" | awk '{print $2, $3}'; }
fetch() { read -r url sha <<< "$(pin "$1")"; [ -d "$2" ] || git clone -q "$url" "$2"; git -C "$2" checkout -q "$sha"; }
fetch dive-deco dive-deco; fetch ostc4 ostc4; fetch hwos_code hwos_code
for v in orig instr fix; do rm -rf dd-$v; cp -r dive-deco dd-$v; done
git -C dd-instr apply "$PKG/code/divedeco/patch_instr_getter.diff"
git -C dd-fix   apply "$PKG/code/divedeco/patch_D1_fix_plus_getter.diff"
rm -rf ostc4-fix ostc4-obs ostc4-ceil; cp -r ostc4 ostc4-fix
patch -s ostc4-fix/Common/Src/decom.c < "$PKG/code/ostc4/patch_D3_decom_10s_table.diff"
cp -r ostc4-fix ostc4-obs; cp -r ostc4-fix ostc4-ceil
patch -s -p1 -d ostc4-obs  < "$PKG/code/ostc4/patch_observe_adopted_path.diff"
patch -s -p1 -d ostc4-ceil < "$PKG/code/ostc4/patch_observe_first_stop_ceiling.diff"

# 2. dive-deco drivers (driver2 = upstream + getter, driver3 = + D1 fix)
for n in 2 3; do
  lib=$([ $n = 2 ] && echo "$W/dd-instr" || echo "$W/dd-fix")
  rm -rf drv$n; cp -r "$PKG/code/divedeco/divedeco_driver$n" drv$n
  sed -i.bak "s#@DIVEDECO@#$lib#" drv$n/Cargo.toml
  (cd drv$n && cargo build --release -q)
  SURF_MBAR=1000          drv$n/target/release/divedeco_driver$n < "$GRID" > dd${n}_single.txt
  SURF_MBAR=1000 STEP_S=1 drv$n/target/release/divedeco_driver$n < "$GRID" > dd${n}_1.txt
done
SURF_MBAR=1000 STEP_S=1 drv2/target/release/divedeco_driver2 < grid_perm.txt > dd2_1_perm.txt

# 3. OSTC4 harness: original, D3 fix, D3 fix + observation logs (stdout unchanged).
#    STEP_S=1 updates the tissues and calls the planner every second during the bottom, as the firmware updates its
#    tissues once a second in dive mode (primary condition); a single call and STEP_S=10 are sensitivity conditions.
#    The harness restores the zero-initialised global gGF_low_depth_bar at every grid line (RESET_CASE=1, default),
#    so each line is an independent dive; RESET_CASE=0 reproduces the order dependence for the record.
H="$PKG/code/ostc4"
for v in ostc4 ostc4-fix ostc4-obs ostc4-ceil; do
  gcc -O2 -o h_$v -I"$H/stub_headers" -I$v/Common/Inc -I$v/Discovery/Inc \
      "$H/harness.c" "$H/stub.c" $v/Common/Src/decom.c $v/Discovery/Src/buehlmann.c -lm
done
./h_ostc4     < "$GRID" > o_single.txt;   STEP_S=10 ./h_ostc4     < "$GRID" > o_step10.txt
./h_ostc4-fix < "$GRID" > of_single.txt;  STEP_S=10 ./h_ostc4-fix < "$GRID" > of_step10.txt
STEP_S=1 ./h_ostc4 < "$GRID" > o_step1.txt & STEP_S=1 ./h_ostc4-fix < "$GRID" > of_step1.txt & wait
: > obs_stdout.txt; : > obs_trace.txt
while read -r l; do echo "ROW $l" >> obs_trace.txt; echo "$l" | ./h_ostc4-obs >> obs_stdout.txt 2>> obs_trace.txt; done < "$GRID"
cmp obs_stdout.txt of_single.txt          # the observation log does not change the schedule
python3 "$H/replay.py" obs_trace.txt obs_stdout.txt adopted605.txt jumps.txt replay_summary.txt
python3 - <<'EOF'
keys = {tuple(l.split()[:4]) for l in open("adopted605.txt")}
open("harness605.txt", "w").writelines(l for l in open("of_single.txt") if tuple(l.split()[:4]) in keys)
EOF
# first-stop decision inside the planner: ceiling after the rolled-back 3 m trial ascent vs on arrival at the stop
: > ostc_first_stop_ceiling.txt
for r in "30 25 40 85 18" "45 15 100 100 18"; do
  echo "$r" | ./h_ostc4-ceil > ceil_out.txt 2> ceil_err.txt
  grep -F "$(echo "$r" | cut -d' ' -f1-4) " of_single.txt | cmp - ceil_out.txt
  echo "OSTC4 + D3 fix, $(echo "$r" | cut -d' ' -f1-4): $(grep -E 'TRIAL|ARRIVAL' ceil_err.txt | tail -2 | tr '\n' ' ')" >> ostc_first_stop_ceiling.txt
done
# order independence of the independent grid lines
: > order_check.txt
for v in ostc4 ostc4-fix; do for st in 0 10; do
  STEP_S=$st ./h_$v < grid_perm.txt > ${v}_s${st}_perm.txt
  STEP_S=$st RESET_CASE=0 ./h_$v < "$GRID" > ${v}_s${st}_r0.txt
  STEP_S=$st RESET_CASE=0 ./h_$v < grid_perm.txt > ${v}_s${st}_r0perm.txt
  ref=$([ $v = ostc4 ] && echo o || echo of)_$([ $st = 0 ] && echo single || echo step10).txt
  cmp ${v}_s${st}_r0.txt "$ref"           # with the bundled order the old behaviour gives the same output
  n_reset=$(bykey "$ref" ${v}_s${st}_perm.txt); n_old=$(bykey "$ref" ${v}_s${st}_r0perm.txt)
  echo "$v step ${st}s: rows changed by the permutation: per-line reset $n_reset, without reset $n_old" >> order_check.txt
  [ "$n_reset" = 0 ]
done; done
cp ostc4_s0_r0perm.txt o_single_r0perm.txt; cp ostc4-fix_s0_r0perm.txt of_single_r0perm.txt

# 3b. hwOS deco engine (src/p2_deco.c compiled unchanged except the bank-layout copies; see code/hwos/make_host.py)
HW="$PKG/code/hwos"; mkdir -p hwos_build
python3 "$HW/make_host.py" hwos_code/src/p2_deco.c hwos_build
for v in host strict; do sed "s#p2_deco_host.c#p2_deco_$v.c#" "$HW/hw_driver.c" > hwos_build/drv_$v.c; done
for v in obs state obs_strict state_strict; do sed "s#p2_deco_obs.c#p2_deco_$v.c#" "$HW/hw_driver_obs.c" > hwos_build/drv_$v.c; done
for v in host strict obs state obs_strict state_strict; do
  gcc -O2 -DUNIX -DNDEBUG -Ihwos_code/src -Ihwos_build -o h_hwos_$v hwos_build/drv_$v.c -lm
done
./h_hwos_host < "$GRID" > hw_out.txt
./h_hwos_obs   < "$GRID" > hw_obs_stdout.txt   2> hw_obs_trace.txt;   cmp hw_obs_stdout.txt hw_out.txt
./h_hwos_state < "$GRID" > hw_state_stdout.txt 2> hw_state_trace.txt; cmp hw_state_stdout.txt hw_out.txt
./h_hwos_strict < "$GRID" > hw_strict.txt
./h_hwos_obs_strict   < "$GRID" > hw_obs_strict_stdout.txt   2> hw_obs_strict_trace.txt;   cmp hw_obs_strict_stdout.txt hw_strict.txt
./h_hwos_state_strict < "$GRID" > hw_state_strict_stdout.txt 2> hw_state_strict_trace.txt; cmp hw_state_strict_stdout.txt hw_strict.txt
./h_hwos_host < grid_perm.txt > hw_out_perm.txt
echo "hwOS: rows changed by the permutation: $(bykey hw_out.txt hw_out_perm.txt)" >> order_check.txt
echo "dive-deco 1 s: rows changed by the permutation: $(bykey dd2_1.txt dd2_1_perm.txt)" >> order_check.txt
python3 "$HW/to_ref.py" < hw_out.txt    > hw_ref.txt
python3 "$HW/to_ref.py" < hw_strict.txt > hw_strict_ref.txt
python3 "$HW/obs_to_ref.py" hw_obs_trace.txt hw_out.txt            > hw_internal_ref.txt
python3 "$HW/obs_to_ref.py" hw_obs_trace.txt hw_out.txt fill       > hw_int_fill.txt
python3 "$HW/obs_to_ref.py" hw_obs_trace.txt hw_out.txt fill,linear > hw_int_fill_lin.txt
python3 "$HW/obs_to_ref.py" hw_obs_strict_trace.txt hw_strict.txt  > hw_internal_strict_ref.txt
python3 "$HW/state_summary.py" hw_state_trace.txt hw_out.txt \
  "hwOS 794b0dc, planner's own tissues and GF at every plan event" > hw_state.txt
python3 "$HW/state_summary.py" hw_state_strict_trace.txt hw_strict.txt \
  "hwOS, ceiling round-up exact, planner's own tissues and GF at every plan event" > hw_state_strict.txt
python3 -c "import sys; sys.stdout.writelines(l for l in open('hw_ref.txt') if not int((l.split('|')[0].split()+['0']*6)[5], 16) & 0x80)" > hw_ref_complete.txt

# 3c. Subsurface planner
SSD="$PKG/code/subsurface"
if [ "${WITH_SUBSURFACE:-0}" = 1 ]; then
  log "Subsurface: rebuilding 22804ae (orig, final surfacing unrounded, initial N2 0.790)"
  fetch subsurface subsurface
  for v in orig final init790; do
    rm -rf ss_$v; cp -r "$SSD" ss_$v; mkdir -p ss_$v/src; cp -r subsurface/core ss_$v/src/core
    case $v in final) patch -s -p1 -d ss_$v/src < "$SSD/patch_compare_final_surfacing_unrounded.diff";;
               init790) patch -s -p1 -d ss_$v/src < "$SSD/patch_compare_initial_n2_790.diff";; esac
    bash ss_$v/build.sh > ss_$v/build.log
  done
  SS_OBS=1 ss_orig/ss_drv "$GRID"    > ss.txt          2> ss_obs.txt
  SS_OBS=1 ss_final/ss_drv "$GRID"   > ss_final.txt    2> ss_obs_final.txt
  SS_OBS=1 ss_init790/ss_drv "$GRID" > ss_init790.txt  2> ss_obs_init790.txt
  cmp ss.txt "$PKG/results/subsurface/ss.txt" || { log "Subsurface: rebuilt schedules differ from the saved ones"; exit 1; }
  log "Subsurface: rebuilt schedules identical to the saved ones"
else
  log "Subsurface: WITH_SUBSURFACE=0, reusing the saved schedules and observation logs in results/subsurface"
  for f in ss.txt ss_final.txt ss_init790.txt ss_obs.txt ss_obs_final.txt ss_obs_init790.txt; do cp "$PKG/results/subsurface/$f" .; done
fi
python3 "$SSD/internal_summary.py" ss_obs.txt         "Subsurface 22804ae, plan() state on reaching the surface" > ss_internal.txt
python3 "$SSD/internal_summary.py" ss_obs_final.txt   "Subsurface, final surfacing unrounded, plan() state at the surface" > ss_internal_final.txt
python3 "$SSD/internal_summary.py" ss_obs_init790.txt "Subsurface, planner initial 0.790, plan() state at the surface" > ss_internal_init790.txt

# 4. scoring (conditions are written into every row)
S="$PKG/code/reference/score2.py"; T1="4,1.2599,0.5050"
score() {  # out input [ENV=VAL ...]
  local o=$1 i=$2; shift 2
  env "$@" PYTHONPATH="$PKG/code/reference" python3 "$S" < "$i" > "$OUT/$o.jsonl"
}
export -f score; export S PKG OUT
{
for k in dd2_single dd2_1 dd3_single dd3_1; do
  echo "score ${k}_stop $k.txt ANCHOR=stop COND=$k"
  echo "score ${k}_nat  $k.txt ANCHOR=native COND=$k"
  echo "score ${k}_t1   $k.txt ANCHOR=native T1=$T1 COND=$k"
done
for k in o_single of_single o_step10 of_step10 o_step1 of_step1; do echo "score ${k}_nat $k.txt ANCHOR=native COND=$k"; done
echo "score o_single_r0perm_nat o_single_r0perm.txt ANCHOR=native COND=o_single_permuted_no_reset"
echo "score of_single_r0perm_nat of_single_r0perm.txt ANCHOR=native COND=of_single_permuted_no_reset"
for k in o_single of_single o_step10 of_step10 o_step1 of_step1; do echo "score ${k}_own $k.txt ANCHOR=native W=0.0493 FINIT=0.7902 COND=${k}_own_constants"; done
echo "score of_single_W0493 of_single.txt ANCHOR=native W=0.0493 COND=of_single"
echo "score o_single_W0493 o_single.txt ANCHOR=native W=0.0493 COND=o_single"
echo "score h605_W0493 harness605.txt ANCHOR=native W=0.0493 COND=harness_reconstructed_ascent"
echo "score a605_W0493 adopted605.txt ANCHOR=native W=0.0493 COND=adopted_internal_ascent"
echo "score a605_W0493_F7902 adopted605.txt ANCHOR=native W=0.0493 FINIT=0.7902 COND=adopted_internal_ascent_initial_0.7902"
H1="T1=$T1 FINIT=0.7902"
echo "score hw_nat hw_ref.txt ANCHOR=native COND=hwos_displayed"
echo "score hw_own hw_ref.txt ANCHOR=native $H1 COND=hwos_displayed_own_constants"
echo "score hw_stop hw_ref.txt ANCHOR=stop COND=hwos_displayed"
echo "score hw_strict_own hw_strict_ref.txt ANCHOR=native $H1 COND=hwos_ceiling_roundup_exact_displayed"
echo "score hw_internal_own hw_internal_ref.txt ANCHOR=native $H1 COND=hwos_internal_path"
echo "score hw_internal_strict_own hw_internal_strict_ref.txt ANCHOR=native $H1 COND=hwos_ceiling_roundup_exact_internal_path"
echo "score hw_int_fill_own hw_int_fill.txt ANCHOR=native $H1 COND=hwos_internal_plus_skipped_time"
echo "score hw_int_fill_lin_own hw_int_fill_lin.txt ANCHOR=native $H1 COND=hwos_internal_plus_skipped_time_linear"
echo "score ss_nat ss.txt ANCHOR=native COND=subsurface"
echo "score ss_own ss.txt ANCHOR=native FINIT=0.781 COND=subsurface_own_constants"
echo "score ss_stop ss.txt ANCHOR=stop COND=subsurface"
echo "score ss_final_own ss_final.txt ANCHOR=native FINIT=0.781 COND=subsurface_final_surfacing_unrounded"
echo "score ss_init790_own ss_init790.txt ANCHOR=native FINIT=0.790 COND=subsurface_planner_initial_0.790"
} | xargs -P "$J" -I{} bash -c '{}'
python3 - "$OUT" >> order_check.txt <<'EOF'
import json, sys
v = lambda f: sum(json.loads(l).get("verdict") == "violate" for l in open(f"{sys.argv[1]}/{f}.jsonl"))
print(f"OSTC4 planner called once, ref. 1b, W 0.0627: bundled order {v('o_single_nat')} (D3 fix {v('of_single_nat')}); "
      f"permuted without per-line reset {v('o_single_r0perm_nat')} (D3 fix {v('of_single_r0perm_nat')})")
EOF

# 5. analyses
mkdir -p in; cp dd*_single.txt dd*_1.txt o*_*.txt *605.txt in/ 2>/dev/null || true
python3 "$PKG/code/analysis/aggregate.py"            > aggregate.txt
python3 "$PKG/code/analysis/d2.py"                   > d2.txt
python3 "$PKG/code/analysis/d3_static.py" ostc4/Common/Src/decom.c     > d3_static_orig.txt
python3 "$PKG/code/analysis/d3_static.py" ostc4-fix/Common/Src/decom.c > d3_static_fix.txt
PYTHONPATH="$PKG/code/reference" python3 "$PKG/code/analysis/firststop.py" dd2_1.txt > firststop_dd2_1.txt
PYTHONPATH="$PKG/code/reference" python3 "$PKG/code/ostc4/probe_check.py"         > ostc_probe.txt
PYTHONPATH="$PKG/code/reference" python3 "$PKG/code/trials/trials.py"             > trials_out.txt
PYTHONPATH="$PKG/code/reference" python3 "$PKG/code/trials/trials_units.py"       > trials_units.txt

# 6. size of each violation (extra stop time, ceiling distance); every background job's exit status is checked
imp() { env ANCHOR=native "${@:3}" PYTHONPATH="$PKG/code/reference" python3 "$PKG/code/reference/impact.py" "$OUT/$2.jsonl" < "$1" > "$OUT/impact_$2.jsonl"; }
pids=()
imp dd2_1.txt dd2_1_t1 T1=$T1 & pids+=($!)
imp dd2_single.txt dd2_single_t1 T1=$T1 & pids+=($!)
imp o_single.txt o_single_nat & pids+=($!)
imp o_step1.txt o_step1_nat & pids+=($!)
imp o_step1.txt o_step1_own W=0.0493 FINIT=0.7902 & pids+=($!)
imp hw_ref_complete.txt hw_own T1=$T1 FINIT=0.7902 & pids+=($!)
imp ss.txt ss_own FINIT=0.781 & pids+=($!)
imp adopted605.txt a605_W0493_F7902 W=0.0493 FINIT=0.7902 & pids+=($!)
for p in "${pids[@]}"; do wait "$p" || { log "impact job $p failed"; exit 1; }; done
python3 "$PKG/code/analysis/imp_summary.py" "$OUT"/impact_*.jsonl > impact_summary.txt

# 7. checks and tables
python3 "$PKG/code/analysis/check_outputs.py" "$W" > check_outputs.txt || { cat check_outputs.txt; log "output check failed"; exit 1; }
python3 "$PKG/conformance/selftest.py" "$W" > conformance_selftest.txt || { cat conformance_selftest.txt; log "conformance self-test failed"; exit 1; }
python3 "$PKG/code/analysis/audit_table.py" "$OUT" > audit_table.txt
# 8. the same layout as results/, so that paper/ can read this run; then compare file by file with results/
python3 "$PKG/code/analysis/assemble_results.py" "$W" "$PKG/results" > assemble_results.txt || { cat assemble_results.txt; log "assembling results/ failed"; exit 1; }
log "done: $W (paper inputs in $W/results; comparison with the committed results in assemble_results.txt)"
