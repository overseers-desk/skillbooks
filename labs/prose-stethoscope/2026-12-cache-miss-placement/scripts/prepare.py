#!/usr/bin/env python3
"""Write each reader's prompts for the two placements of the cache-miss vector.
usage: prepare.py TEXTS.tsv OUT_DIR [--runs N]
TEXTS.tsv has a header and the columns name, draft (a path, relative to TEXTS.tsv's folder or absolute; a front-matter
block is dropped) and reader. Placement A asks flow with cache-miss added as its last vector, in one turn. Placement B
asks flow as it ships, then cache-miss as a module of its own in the same reader's next turn. Prints a line for each
text, placement and run: the prompt paths, TAB-separated, in the order the reader is sent them."""
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STETH = os.path.join(HERE, "../../../../skills/prose-stethoscope/stethoscope.py")
CAND = os.path.join(HERE, "../candidates")
ap = argparse.ArgumentParser()
ap.add_argument("texts"); ap.add_argument("out"); ap.add_argument("--runs", type=int, default=3)
a = ap.parse_args()
base, out = os.path.dirname(os.path.abspath(a.texts)), os.path.abspath(a.out)
lines = [l.rstrip("\n").split("\t") for l in open(a.texts)][1:]
for name, draft, reader in lines:
    d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
    text = open(os.path.join(base, draft)).read()
    if text.startswith("---\n"):
        text = text.split("\n---\n", 1)[1]
    open(os.path.join(d, "draft.md"), "w").write(text)
    for place, module, extra in (("A", "flow-with-cache-miss.md", ["--parallel"]), ("B", "cache-miss.md", [])):
        folder = os.path.join(d, place)
        got = subprocess.run([sys.executable, STETH, os.path.join(d, "draft.md"), "--prompts", folder, "--reader", reader, "--runs", str(a.runs),
                              "--modules", os.path.join(CAND, module) + ",-faults"] + extra, check=True, capture_output=True, text=True).stdout.split("\n")
        if place == "A":  # flow always runs; this placement keeps only the candidate's prompts
            for f in os.listdir(folder):
                if f.startswith("flow."):
                    os.remove(os.path.join(folder, f))
            got = [l for l in got if "flow-with-cache-miss" in l]
        for l in got:
            if l.strip():
                print(f"{name}\t{place}\t{l}")
