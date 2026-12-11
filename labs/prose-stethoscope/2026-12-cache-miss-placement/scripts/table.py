#!/usr/bin/env python3
"""Compare the cache-miss vector's two placements, and flow's own vectors with and without it beside them.
usage: table.py OUT_DIR
For each text in OUT_DIR (as prepare.py wrote it, with each reader's reply beside its prompt): the sentences any run
scored 2 or more for cache-miss, with each placement's score by run and the readers' reasons; then, for each of flow's
vectors, its flags (4 or more) a run in each placement."""
import glob, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../skills/prose-stethoscope"))
import stethoscope as st

def vectors(path):
    return [v.strip() for v in st.front(path)[0]["vectors"].split(",")]

FLOW = vectors(os.path.join(HERE, "../../../../skills/prose-stethoscope/flow.md"))
WITH = vectors(os.path.join(HERE, "../candidates/flow-with-cache-miss.md"))

def rows(path, width):
    if not os.path.exists(path):
        return None
    r = open(path).read()
    if "END" not in r:
        return None
    return {f"{p}.{s}": ([int(x) for x in re.split(r"[ ,]+", sc.strip())], why) for p, s, sc, why in
            re.findall(rf"^\s*P?(\d+)\.(\d+)\t((?:\d[ ,]*){{{width - 1}}}\d) *(?:[\t,](.*))?$", r, re.M)}

out = sys.argv[1]
for d in sorted(glob.glob(os.path.join(out, "*", ""))):
    lines = open(os.path.join(d, "draft.md")).read().split("\n")
    if lines and lines[0].startswith("#"):
        lines = lines[1:]
    sent = {f"{pi}.{si}": t for pi, u in enumerate(st.units(lines), 1) for si, t in enumerate(st.SPLIT.split(u), 1)}
    runs = sorted({int(m) for m in re.findall(r"\.(\d+)\.prompt", " ".join(os.listdir(os.path.join(d, "A")) + os.listdir(os.path.join(d, "B"))))})
    A = {r: rows(os.path.join(d, "A", f"flow-with-cache-miss.{r}.reply"), len(WITH)) for r in runs}
    BF = {r: rows(os.path.join(d, "B", f"flow.{r}.reply"), len(FLOW)) for r in runs}
    BC = {r: rows(os.path.join(d, "B", f"cache-miss.{r}.reply"), 1) for r in runs}
    ra, rb = [r for r in runs if A[r] is not None], [r for r in runs if BF[r] is not None and BC[r] is not None]
    print(f"\n== {os.path.basename(d.rstrip('/'))}: {len(sent)} sentences; runs answered, A {ra}, B {rb}")
    ca = lambda r, k: A[r].get(k, ([0] * len(WITH), ""))[0][-1]
    cb = lambda r, k: BC[r].get(k, ([0], ""))[0][0]
    print("cache-miss flags a run: A", [sum(ca(r, k) >= 4 for k in sent) for r in ra], " B", [sum(cb(r, k) >= 4 for k in sent) for r in rb])
    print("sentence\tA runs\tB runs\ttext\treasons A | B")
    for k in sent:
        sa, sb = [ca(r, k) for r in ra], [cb(r, k) for r in rb]
        if max(sa + sb + [0]) >= 2:
            wa = " / ".join(A[r][k][1] for r in ra if k in A[r] and A[r][k][0][-1] >= 2)
            wb = " / ".join(BC[r][k][1] for r in rb if k in BC[r])
            print(f"{k}\t{','.join(map(str, sa))}\t{','.join(map(str, sb))}\t{sent[k][:110]}\t{wa[:220]} | {wb[:220]}")
    print("flow's vectors, flags a run (mean): A with cache-miss beside them / B as shipped")
    for i, v in enumerate(FLOW):
        fa = [sum(A[r].get(k, ([0] * len(WITH), ""))[0][i] >= 4 for k in sent) for r in ra]
        fb = [sum(BF[r].get(k, ([0] * len(FLOW), ""))[0][i] >= 4 for k in sent) for r in rb]
        print(f"  {v:28} {statistics.mean(fa) if fa else float('nan'):5.1f} / {statistics.mean(fb) if fb else float('nan'):5.1f}   {fa} / {fb}")
