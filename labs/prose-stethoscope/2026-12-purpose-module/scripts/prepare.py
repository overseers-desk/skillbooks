#!/usr/bin/env python3
"""Write a module's prompts for each listed text, or join the readers' replies into one table.
usage: prepare.py prompts|table LIST.tsv OUT_DIR [--module NAME_OR_PATH] [--session] [--runs N]
LIST.tsv has a header and a row for each text: name, path, reader (the line saying who reads it), and a further
column for each fact the module takes, headed by the fact's name.
OUT_DIR/<name>/ holds the text as its reader sees it, the prompts, and the replies beside them.
prompts prints a line for each reader: one path where the module is asked by itself, or with --session the paths of
flow, faults and the module in the order the same reader is sent them. table prints the rows of every text, led by its name."""
import argparse, csv, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../2026-12-density-and-relevance-in-cvs/scripts"))
sys.dont_write_bytecode = True
from cvtext import seen_words

SKILL = os.path.join(HERE, "../../../../skills/prose-stethoscope")

ap = argparse.ArgumentParser()
ap.add_argument("do", choices=["prompts", "table"])
ap.add_argument("list"); ap.add_argument("out")
ap.add_argument("--module", default="purpose")
ap.add_argument("--session", action="store_true")
ap.add_argument("--runs", type=int, default=2)
a = ap.parse_args()
name = os.path.splitext(os.path.basename(a.module))[0]
for i, t in enumerate(csv.DictReader(open(a.list), delimiter="\t", quoting=csv.QUOTE_NONE)):
    folder = os.path.join(os.path.abspath(a.out), t["name"])
    draft = os.path.join(folder, "draft.md")
    if a.do == "prompts":
        os.makedirs(folder, exist_ok=True)
        open(draft, "w").write(seen_words(open(t["path"]).read()))
    facts = [x for k, v in t.items() if k not in ("name", "path", "reader") for x in ("--fact", f"{k}={v}")]
    got = subprocess.run([sys.executable, os.path.join(SKILL, "stethoscope.py"), draft, "--prompts" if a.do == "prompts" else "--replies", folder,
                          "--runs", str(a.runs), "--reader", t["reader"], "--modules", a.module + ("" if a.session else ",-faults")]
                         + facts + ([] if a.session else ["--parallel"]),
                         check=True, capture_output=True, text=True).stdout.splitlines()
    if a.do == "prompts":
        for p in got:
            if a.session or os.path.basename(p).startswith(name + "."):
                print(p)
            else:  # flow always gets a prompt, and is not asked where the module is asked by itself
                os.remove(p)
        continue
    head = got[0].split("\t")
    keep = [n for n, h in enumerate(head) if a.session or ":" not in h or h.startswith(name + ":")]
    if not i:
        print("\t".join(["name"] + [head[n] for n in keep]))
    for row in (r.split("\t") for r in got[1:]):
        if a.session or row[next(n for n in keep if ":" in head[n])]:
            print("\t".join([t["name"]] + [row[n] for n in keep]))
