#!/usr/bin/env python3
"""Each watched sentence's scores in a module asked after flow, one column a vector, and every other sentence a new vector flagged.
usage: session-table.py OUT_DIR WATCH.tsv [--shipped N]
OUT_DIR holds <text>/draft.md and <text>/<candidate>/<candidate>.<run>.reply. A candidate's vectors after the first N
(2 unless given) are the ones under test. A sentence with no row scored below 2 and shows as 0."""
import argparse, glob, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../skills/prose-stethoscope"))
import stethoscope as st
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("watch"); ap.add_argument("--shipped", type=int, default=2); a = ap.parse_args()
watch = [l.rstrip("\n").split("\t") for l in open(a.watch)][1:]
for d in sorted(glob.glob(os.path.join(a.out, "*", ""))):
    name = os.path.basename(d.rstrip("/"))
    sent = {f"{p}.{i}": s for p, u in enumerate(st.units(open(d + "draft.md").read().split("\n")), 1) for i, s in enumerate(st.SPLIT.split(u), 1)}
    print(f"\n== {name}, {len(sent)} sentences")
    for c in sorted(x for x in os.listdir(d) if os.path.isdir(d + x)):
        runs = []
        for f in sorted(glob.glob(f"{d}{c}/{c}.*.reply")):
            r = open(f).read()
            runs.append({k: ([int(x) for x in s.split(",")], w) for k, s, w in re.findall(r"^P?(\d+\.\d+)\t(\d(?:,\s*\d)*)\t?(.*)$", r, re.M)} if "END" in r else {})
        names = [v.strip() for v in re.search(r"^vectors: (.*)$", open(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../candidates/*", c + ".md"))[0]).read(), re.M)[1].split(",")]
        n = len(names); z = ([0] * n, "")
        print(f"\n {c}: flags a run " + ", ".join(f"{v} {[sum(g[k][0][i] > 3 for k in g) for g in runs]}" for i, v in enumerate(names)))
        cell = lambda k: "  ".join(f"{v} {','.join(str(g.get(k, z)[0][i]) for g in runs)}" for i, v in enumerate(names))
        seen = {w[1] for w in watch if w[0] == name}
        for w in watch:
            if w[0] == name: print(f"  {w[1]:5}{w[2]:8}{cell(w[1])} | {sent[w[1]][:56]}")
        for k in sent:
            if k not in seen and any(x > 3 for g in runs for x in g.get(k, z)[0][a.shipped:]):
                print(f"  {k:5}{'':8}{cell(k)} | {sent[k][:90]}")
