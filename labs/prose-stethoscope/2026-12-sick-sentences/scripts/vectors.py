#!/usr/bin/env python3
"""Compare whole modules asked side by side: each vector's flags a run in each arm, the watched sentences' flags by vector,
and every sentence a named vector flagged in one arm, beside what the other arms gave it.
usage: vectors.py OUT_DIR CANDIDATES_DIR WATCH.tsv [VECTOR,...]
OUT_DIR is what prepare.py wrote, with each reader's reply beside its prompt; each module file in CANDIDATES_DIR names
its vectors in front matter. The listed vectors (by default those only some arms ask, and total) get the sentence list."""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../skills/prose-stethoscope"))
import stethoscope as st

out, cdir, watch = sys.argv[1], sys.argv[2], [l.rstrip("\n").split("\t") for l in open(sys.argv[3])][1:]
arms = {os.path.splitext(os.path.basename(p))[0]: [v.strip() for v in st.front(p)[0]["vectors"].split(",")] for p in sorted(glob.glob(os.path.join(cdir, "*.md")))}
every = sorted({v for vs in arms.values() for v in vs}, key=lambda v: min(vs.index(v) for vs in arms.values() if v in vs))
some = [v for v in every if not all(v in vs for vs in arms.values())]
pick = sys.argv[4].split(",") if len(sys.argv) > 4 else some + ["total"]
for d in sorted(glob.glob(os.path.join(out, "*", ""))):
    name = os.path.basename(d.rstrip("/"))
    lines = open(os.path.join(d, "draft.md")).read().split("\n")
    if lines and lines[0].startswith("#"):
        lines = lines[1:]
    sent = {f"{pi}.{si}": t for pi, u in enumerate(st.units(lines), 1) for si, t in enumerate(st.SPLIT.split(u), 1)}
    got = {}
    for arm, vs in arms.items():
        for p in sorted(glob.glob(os.path.join(d, arm, "*.reply"))):
            r, run = open(p).read(), int(p.rsplit(".", 2)[-2])
            rows = {f"{a}.{b}": ([int(x) for x in re.split(r"[ ,]+", s.strip())], w or "") for a, b, s, w in
                    re.findall(r"^\s*P?(\d+)\.(\d+)\t([\d ,]*\d)[ \t]*(?:\t(.*))?$", r, re.M)}
            got[(arm, run)] = ({k: (dict(zip(vs, v)), w) for k, (v, w) in rows.items() if len(v) == len(vs)} if "END" in r else None)
    runs = lambda arm: sorted(r for (a, r) in got if a == arm)
    score = lambda arm, r, k, v: ((got[(arm, r)] or {}).get(k, ({}, ""))[0]).get(v, 0)
    print(f"\n== {name}: {len(sent)} sentences; flags a run (4 or more), by vector")
    print(f"  {'vector':16}" + "".join(f"{arm:>26}" for arm in arms))
    for v in every:
        print(f"  {v:16}" + "".join(f"{str([sum(score(arm, r, k, v) >= 4 for k in sent) for r in runs(arm)]) if v in arms[arm] else '-':>26}" for arm in arms))
    for _, k, expect, why in [x for x in watch if x[0] == name]:
        print(f"  watched {k} ({expect}): {sent.get(k, '?')[:90]}")
        for arm in arms:
            cells = [", ".join(f"{v} {score(arm, r, k, v)}" for v in arms[arm] if score(arm, r, k, v) >= 2) or "-" for r in runs(arm)]
            print(f"      {arm:20} " + " | ".join(cells))
    for v in pick:
        for arm in [a for a in arms if v in arms[a]]:
            hit = [k for k in sent if any(score(arm, r, k, v) >= 4 for r in runs(arm))]
            if not hit:
                continue
            print(f"  {v} flagged in {arm} ({len(hit)} sentences); the other arms' {v} beside it where they ask it")
            for k in hit:
                mine = ",".join(str(score(arm, r, k, v)) for r in runs(arm))
                others = "  ".join(f"{a} " + ",".join(str(score(a, r, k, v)) for r in runs(a)) for a in arms if a != arm and v in arms[a])
                why = " / ".join((got[(arm, r)] or {}).get(k, ({}, ""))[1] for r in runs(arm) if score(arm, r, k, v) >= 2)
                print(f"    {k:5} {mine:7} {others}\n          {sent[k][:110]}\n          {why[:240]}")
