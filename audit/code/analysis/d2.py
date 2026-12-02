"""D2: anchor and stop table, bulk record vs 1-s records (same grid, same driver)."""
import sys, statistics as S
def load(p):
    out = {}
    for l in open(p):
        h, t = l.split("|", 1); h = h.split()
        stops = tuple(x.strip() for x in t.split(";") if x.strip().startswith("S"))
        out[tuple(h[:4])] = (float(h[4]), stops)
    return out
for tag, a, b in (("orig", "in/dd2_single.txt", "in/dd2_1.txt"), ("D1 fix", "in/dd3_single.txt", "in/dd3_1.txt")):
    A, B = load(a), load(b)
    anc = [k for k in A if abs(A[k][0] - B[k][0]) > 1e-9]
    st = {k for k in A if A[k][1] != B[k][1]}
    pos = [k for k in A if A[k][0] > 0 and B[k][0] > 0 and k in anc]
    print(f"{tag}: anchor differs {len(anc)}/720; stop table differs {len(st)} (with anchor diff {len(st & set(anc))}, anchor same {len(st - set(anc))}); "
          f"anchor same {720-len(anc)}")
    if pos:
        print(f"   positive-anchor pairs {len(pos)}: median bulk {S.median(A[k][0] for k in pos):.3f} m, 1-s {S.median(B[k][0] for k in pos):.3f} m, "
              f"1-s range {min(B[k][0] for k in pos):.3f}-{max(B[k][0] for k in pos):.3f} m")
    globals()[tag.replace(" ", "")] = st
print("stop-table-change sets: orig", len(orig), "fix", len(D1fix), "common", len(orig & D1fix))
