#!/usr/bin/env python3
"""flow's eleventh vector as each wording scores it: every sentence some run flags, then the counts.
usage: table.py RUNS WATCH.tsv [WORDING ...]
RUNS holds <text>/draft.md and <text>/<wording>/<wording>.<run>.reply, as ../2026-12-sick-sentences/scripts/prepare.py
lays them out. WATCH.tsv has the columns text, sentence, expect and why. A sentence with no row scored below 2."""
import glob, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../skills/prose-stethoscope"))
import stethoscope as st
runs, watch, only = sys.argv[1], [l.rstrip("\n").split("\t") for l in open(sys.argv[2])][1:], sys.argv[3:]
total = {}
for d in sorted(glob.glob(os.path.join(runs, "*", ""))):
    text = os.path.basename(d.rstrip("/")); lines = open(d + "draft.md").read().split("\n")
    lines = lines[1:] if lines[0].startswith("#") else lines
    sent = {f"{p}.{i}": s for p, u in enumerate(st.units(lines), 1) for i, s in enumerate(st.SPLIT.split(u), 1)}
    got = {}
    for f in sorted(glob.glob(d + "*/*.reply")):
        w = f.split("/")[-2]
        if not only or w in only:
            got.setdefault(w, []).append({k: [int(x) for x in s.split(",")] for k, s in re.findall(r"^P?(\d+\.\d+)\t(\d(?:, *\d){12})", open(f).read(), re.M)})
    score = lambda g, k: g.get(k, [0] * 13)[10]
    expect = {w[1]: w[2] for w in watch if w[0] == text}
    print(f"\n== {text}, {len(sent)} sentences")
    for w, gs in got.items():
        print(f"  {w:15} {len(gs)} runs, flags a run {[sum(v[10] > 3 for v in g.values()) for g in gs]}, the other twelve {[sum(x > 3 for v in g.values() for i, x in enumerate(v) if i != 10) for g in gs]}")
    for k in sent:
        e = expect.get(k, "")
        for w, gs in got.items():
            t = total.setdefault((w, e), [0, 0]); t[0] += sum(score(g, k) > 3 for g in gs); t[1] += len(gs)
        if any(score(g, k) > 3 for gs in got.values() for g in gs):
            print(f"  {k:5}{e:8}" + "  ".join(f"{w} " + (f"{sum(score(g, k) > 3 for g in gs)}/{len(gs)}" if len(gs) > 2 else ",".join(str(score(g, k)) for g in gs)) for w, gs in got.items()) + f" | {sent[k][:90]}")
print("\nflagged, of readings, by the expect column")
for (w, e), (a, b) in sorted(total.items()):
    if e: print(f"  {w:15} {e:8} {a} of {b}")
