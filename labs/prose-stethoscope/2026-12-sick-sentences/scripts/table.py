#!/usr/bin/env python3
"""Each candidate's scores on each text, the watched sentences first, then every other sentence it flagged.
usage: table.py OUT_DIR WATCH.tsv
OUT_DIR is what prepare.py wrote, with each reader's reply beside its prompt. WATCH.tsv has a header and the columns
text, sentence, expect and why. A sentence a reader gave no row scored below 2 and shows as 0. Where a candidate is flow
with one vector added, its own score is the last, and a watched sentence also shows the best of flow's shipped vectors."""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../skills/prose-stethoscope"))
import stethoscope as st

FLOW = [v.strip() for v in st.front(os.path.join(HERE, '../../../../skills/prose-stethoscope/flow.md'))[0]['vectors'].split(',')]

out, watch = sys.argv[1], [l.rstrip("\n").split("\t") for l in open(sys.argv[2])][1:]
for d in sorted(glob.glob(os.path.join(out, "*", ""))):
    name = os.path.basename(d.rstrip("/"))
    lines = open(os.path.join(d, "draft.md")).read().split("\n")
    if lines and lines[0].startswith("#"):
        lines = lines[1:]
    sent = {f"{pi}.{si}": t for pi, u in enumerate(st.units(lines), 1) for si, t in enumerate(st.SPLIT.split(u), 1)}
    cands = sorted(c for c in os.listdir(d) if os.path.isdir(os.path.join(d, c)))
    got, rest = {}, {}
    for c in cands:
        for p in sorted(glob.glob(os.path.join(d, c, "*.reply"))):
            r = open(p).read()
            run = int(p.rsplit(".", 2)[-2])
            rows = {f"{a}.{b}": ([int(x) for x in re.split(r"[ ,]+", s.strip())], w or "") for a, b, s, w in
                    re.findall(r"^\s*P?(\d+)\.(\d+)\t([\d ,]*\d)[ \t]*(?:\t(.*))?$", r, re.M)}
            got[(c, run)] = {k: (v[-1], w) for k, (v, w) in rows.items()} if "END" in r else None
            rest[(c, run)] = {k: v[:-1] for k, (v, w) in rows.items()} if "END" in r else None
    print(f"\n== {name}: {len(sent)} sentences")
    for c in cands:
        runs = sorted(r for (cc, r) in got if cc == c)
        print(f"  {c:16} flags a run: {[sum(v >= 4 for v, _ in got[(c, r)].values()) if got[(c, r)] is not None else 'no reply' for r in runs]}")
    w = [x for x in watch if x[0] == name]
    print("watched: sentence, expect, scores by candidate and run")
    for _, k, expect, why in w:
        cells = "  ".join(f"{c} {','.join(str((got[(c, r)] or {}).get(k, (0, ''))[0]) for r in sorted(r for (cc, r) in got if cc == c))}" for c in cands)
        print(f"  {k:5} {expect:10} {cells}   | {sent.get(k, '?')[:90]}")
        for c in cands:
            runs = sorted(r for (cc, r) in got if cc == c)
            others = [(rest[(c, r)] or {}).get(k, []) for r in runs]
            if any(others):
                best = [max(o) if o else 0 for o in others]
                which = sorted({FLOW[i] for o in others for i, x in enumerate(o) if x >= 4 and i < len(FLOW)})
                print(f"        {c}: best of flow's shipped vectors by run {best} {which}")
    for c in cands:
        runs = sorted(r for (cc, r) in got if cc == c)
        other = [k for k in sent if k not in {x[1] for x in w} and any((got[(c, r)] or {}).get(k, (0, ''))[0] >= 4 for r in runs)]
        print(f"other sentences {c} flagged (4 or more in a run): {len(other)}")
        for k in other:
            sc = [(got[(c, r)] or {}).get(k, (0, ''))[0] for r in runs]
            why = " / ".join((got[(c, r)] or {}).get(k, (0, ''))[1] for r in runs if (got[(c, r)] or {}).get(k, (0, ''))[0] >= 2)
            print(f"  {k:5} {','.join(map(str, sc))}  {sent[k][:120]}\n        {why[:260]}")
