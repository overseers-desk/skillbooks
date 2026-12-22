#!/usr/bin/env python3
"""Write each reader's prompt for every candidate module on every text, each candidate asked alone by a reader of its own.
usage: prepare.py TEXTS.tsv CANDIDATES_DIR OUT_DIR [--runs N] [--only NAME,...]
TEXTS.tsv has a header and the columns name, draft (a path, relative to TEXTS.tsv's folder or absolute; a front-matter
block is dropped) and reader. Each module file in CANDIDATES_DIR is one candidate; --only asks just the named ones. Prints a line for each prompt:
text, candidate and path, TAB-separated."""
import argparse, glob, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STETH = os.path.join(HERE, "../../../../skills/prose-stethoscope/stethoscope.py")
ap = argparse.ArgumentParser()
ap.add_argument("texts"); ap.add_argument("candidates"); ap.add_argument("out"); ap.add_argument("--runs", type=int, default=2); ap.add_argument("--only", default="")
a = ap.parse_args()
base, out = os.path.dirname(os.path.abspath(a.texts)), os.path.abspath(a.out)
for name, draft, reader in ([l.rstrip("\n").split("\t") for l in open(a.texts)][1:]):
    d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
    text = open(os.path.join(base, draft)).read()
    if text.startswith("---\n"):
        text = text.split("\n---\n", 1)[1]
    open(os.path.join(d, "draft.md"), "w").write(text)
    for cand in sorted(glob.glob(os.path.join(os.path.abspath(a.candidates), "*.md"))):
        c = os.path.splitext(os.path.basename(cand))[0]; folder = os.path.join(d, c)
        if a.only and c not in a.only.split(","):
            continue
        subprocess.run([sys.executable, STETH, os.path.join(d, "draft.md"), "--prompts", folder, "--reader", reader, "--runs", str(a.runs),
                        "--modules", cand + ",-faults,-construction", "--parallel"], check=True, capture_output=True)
        for f in sorted(os.listdir(folder)):
            if f.startswith("flow."):  # flow always runs; this test asks the candidate alone
                os.remove(os.path.join(folder, f))
            elif f.endswith(".prompt"):
                print(f"{name}\t{c}\t{os.path.join(folder, f)}")
