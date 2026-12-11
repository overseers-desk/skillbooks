#!/usr/bin/env python3
"""Several rounds' tables as one, an arm named for the candidate files it asked, so that runs of one wording add up.
usage: merge.py ROUND... > private/all.tsv
Reads private/<round>/table.tsv (run.py table) and rounds/<round>.tsv; an arm becomes the name of its candidates/ folder
(shipped for none), and a run becomes <round>.<run>."""
import os, sys
LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for rnd in sys.argv[1:]:
    head, *lines = open(os.path.join(LAB, "rounds", rnd + ".tsv")).read().splitlines()
    name = {r[0]: ("shipped" if r[1] == "-" else r[1]) for r in (l.split("\t") for l in lines)}
    for line in open(os.path.join(LAB, "private", rnd, "table.tsv")):
        c = line.rstrip("\n").split("\t")
        if c[0] != "arm":
            c[0], c[3] = name[c[0]], f"{rnd}.{c[3]}"
        sys.stdout.write("\t".join(c) + "\n")
