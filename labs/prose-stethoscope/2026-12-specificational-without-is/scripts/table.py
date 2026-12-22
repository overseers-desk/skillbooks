#!/usr/bin/env python3
"""Vector 11's scores where a candidate is flow with that vector reworded, and how many flags the other twelve raised.
usage: table.py OUT_DIR WATCH.tsv
OUT_DIR is what ../2026-12-sick-sentences/scripts/prepare.py wrote, with each reply beside its prompt. WATCH.tsv has the
columns text, sentence, expect and why. A sentence with no row scored below 2 and shows as 0."""
import glob, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../skills/prose-stethoscope"))
import stethoscope as st
out, watch = sys.argv[1], [l.rstrip("\n").split("\t") for l in open(sys.argv[2])][1:]
for d in sorted(glob.glob(os.path.join(out, "*", ""))):
    name = os.path.basename(d.rstrip("/"))
    sent = {f"{p}.{i}": s for p, u in enumerate(st.units(open(d + "draft.md").read().split("\n")), 1) for i, s in enumerate(st.SPLIT.split(u), 1)}
    got = {}
    for f in sorted(glob.glob(d + "*/*.reply")):
        c, run = f.split("/")[-2], f.rsplit(".", 2)[-2]; r = open(f).read()
        got.setdefault(c, {})[run] = {k: ([int(x) for x in s.split(",")], w) for k, s, w in re.findall(r"^P?(\d+\.\d+)\t(\d(?:,\s*\d){12})\t?(.*)$", r, re.M)} if "END" in r else {}
    print(f"\n== {name}")
    for c, runs in got.items():
        print(f"  {c:18} vector 11 flags a run {[sum(v[10] > 3 for v, _ in g.values()) for g in runs.values()]}, the other twelve {[sum(x > 3 for v, _ in g.values() for i, x in enumerate(v) if i != 10) for g in runs.values()]}")
    seen = {w[1] for w in watch if w[0] == name}
    rows = [(w[1], w[2]) for w in watch if w[0] == name] + [(k, "") for k in sent if k not in seen and any(g.get(k, ([0] * 13, ""))[0][10] > 3 for r in got.values() for g in r.values())]
    for k, e in rows:
        print(f"  {k:5}{e:8}" + "  ".join(f"{c.replace('in-flow-', '')} {','.join(str(g.get(k, ([0] * 13, ''))[0][10]) for g in r.values())}" for c, r in got.items()) + f" | {sent[k][:70]}")
