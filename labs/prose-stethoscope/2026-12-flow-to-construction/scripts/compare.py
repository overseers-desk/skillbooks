#!/usr/bin/env python3
"""How many readers flag each sentence on each vector, before and after two vectors change module.
usage: compare.py RUNS CANDIDATES
RUNS holds <text>/draft.md and <text>/<before|after>/<module>.<run>.reply; CANDIDATES holds <before|after>/<module>.md.
Prints a line for each vector, then each sentence whose count moved by two readers or more."""
import glob, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../skills/prose-stethoscope"))
import stethoscope as st
runs, cands = sys.argv[1:3]
tot, moved, anyf = {}, [], {}
for d in sorted(glob.glob(os.path.join(runs, "*", ""))):
    text = os.path.basename(d.rstrip("/")); lines = open(d + "draft.md").read().split("\n")
    lines = lines[1:] if lines[0].startswith("#") else lines
    sent = {f"{p}.{i}": s for p, u in enumerate(st.units(lines), 1) for i, s in enumerate(st.SPLIT.split(u), 1)}
    n = {}
    for a in ("before", "after"):
        for m in ("flow", "construction"):
            vs = [v.strip() for v in re.search(r"^vectors: (.*)$", open(f"{cands}/{a}/{m}.md").read(), re.M)[1].split(",")]
            for f in glob.glob(f"{d}{a}/{m}.*.reply"):
                r = open(f).read(); rows = re.findall(r"^P?(\d+\.\d+)\t(\d(?:, *\d)*)(?=\t|$)", r, re.M)
                if "END" not in r or any(len(s.split(",")) != len(vs) for _, s in rows): print("BAD REPLY", f)
                for k, s in rows:
                    for v, x in zip(vs, s.split(",")):
                        if int(x) > 3:
                            n.setdefault((v, k), {"before": 0, "after": 0})[a] += 1
                            anyf.setdefault((text, k), {"before": set(), "after": set()})[a].add(f.split(".")[-2])
    for (v, k), c in n.items():
        t = tot.setdefault(v, [0, 0, 0, 0, 0]); b, a = c["before"], c["after"]
        t[0] += b; t[1] += a; t[2] += b > 1; t[3] += b > 1 and a > 1; t[4] += a > 1 and b < 2
        if abs(a - b) > 1: moved.append((v, text, k, b, a, sent.get(k, "(no such sentence)")))
print(f"{'vector':26}{'flags':>12}   sentences flagged by most readers: before, of those kept after, new after")
for v, t in tot.items(): print(f"{v:26}{t[0]:5} ->{t[1]:4}   {t[2]:3} {t[3]:3} {t[4]:3}")
steady = [c for c in anyf.values() if len(c["before"]) > 1]
print(f"\nsentences most readers flag on any vector: {len(steady)} before, {sum(len(c['after']) > 1 for c in steady)} of them after, {sum(len(c['after']) == 0 for c in steady)} of them by none")
for v, t, k, b, a, s in sorted(moved): print(f"{v:24}{t:9}{k:6}{b}->{a} {s[:95]}")
