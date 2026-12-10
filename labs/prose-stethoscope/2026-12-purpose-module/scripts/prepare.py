#!/usr/bin/env python3
"""Write the module's prompts for each listed text, or join the readers' replies into one table.
usage: prepare.py prompts|table LIST.tsv OUT_DIR [--runs N]
LIST.tsv has a header and a row for each text: name, path, reader (the line saying who reads it).
OUT_DIR/<name>/ holds the text as its reader sees it, the prompts, and the replies beside them.
prompts prints the path of each prompt, one for each reader; table prints the rows of every text, led by its name."""
import argparse, csv, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../2026-12-density-and-relevance-in-cvs/scripts"))
sys.dont_write_bytecode = True
from cvtext import seen_words

SKILL = os.path.join(HERE, "../../../../skills/prose-stethoscope")

ap = argparse.ArgumentParser()
ap.add_argument("do", choices=["prompts", "table"])
ap.add_argument("list"); ap.add_argument("out")
ap.add_argument("--runs", type=int, default=2)
a = ap.parse_args()
for i, t in enumerate(csv.DictReader(open(a.list), delimiter="\t", quoting=csv.QUOTE_NONE)):
    folder = os.path.join(os.path.abspath(a.out), t["name"])
    draft = os.path.join(folder, "draft.md")
    if a.do == "prompts":
        os.makedirs(folder, exist_ok=True)
        open(draft, "w").write(seen_words(open(t["path"]).read()))
    got = subprocess.run([sys.executable, os.path.join(SKILL, "stethoscope.py"), draft, "--prompts" if a.do == "prompts" else "--replies", folder,
                          "--parallel", "--runs", str(a.runs), "--reader", t["reader"], "--modules", "purpose,-faults"],
                         check=True, capture_output=True, text=True).stdout.splitlines()
    if a.do == "prompts":  # flow always gets a prompt; this experiment asks the one module alone
        for p in got:
            if os.path.basename(p).startswith("purpose."):
                print(p)
            else:
                os.remove(p)
        continue
    head = got[0].split("\t")
    col = next(n for n, h in enumerate(head) if h.startswith("purpose:"))
    if not i:
        print("\t".join(["name", "sentence", "run", head[col], "why", "text"]))
    for row in (r.split("\t") for r in got[1:]):
        if row[col]:
            print("\t".join([t["name"], row[0], row[1], row[col], row[-2], row[-1]]))
