"""Put the outputs of a run_all.sh work directory into the layout of results/, and compare them with results/.
usage: python3 assemble_results.py WORKDIR COMMITTED_RESULTS_DIR
Writes WORKDIR/results/ (same relative paths as the committed results/), so that the scripts in paper/ can be run
on it. Each committed file is looked up by name in WORKDIR and WORKDIR/out. Prints one line per file:
identical, different, or not produced by run_all.sh (official_repository_check.txt is a separate record).
Exit 1 if a file that run_all.sh should produce is missing."""
import filecmp, os, shutil, sys

W, COMMITTED = sys.argv[1], sys.argv[2]
DST = os.path.join(W, "results")
NOT_GENERATED = {"official_repository_check.txt"}
LOG = {"run_all.log"}                    # contains the paths of the machine that ran it
missing = 0
for root, _, files in sorted(os.walk(COMMITTED)):
    for f in sorted(files):
        rel = os.path.relpath(os.path.join(root, f), COMMITTED)
        if f in NOT_GENERATED:
            print(f"not produced by run_all.sh  {rel}"); continue
        src = next((p for p in (os.path.join(W, f), os.path.join(W, "out", f)) if os.path.isfile(p)), None)
        if src is None:
            print(f"MISSING                     {rel}"); missing += 1; continue
        os.makedirs(os.path.dirname(os.path.join(DST, rel)), exist_ok=True)
        shutil.copyfile(src, os.path.join(DST, rel))
        if f in LOG:
            print(f"log (machine paths)         {rel}")
        else:
            print(f"{'identical' if filecmp.cmp(src, os.path.join(root, f), shallow=False) else 'DIFFERENT':<28}{rel}")
sys.exit(1 if missing else 0)
