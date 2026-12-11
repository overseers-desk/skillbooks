#!/usr/bin/env python3
"""Each listed text's sentences, numbered paragraph.sentence as the stethoscope numbers them, one a line.
usage: sentences.py OUT_DIR
Reads private/texts.tsv and writes OUT_DIR/<name>.txt, the input the labelling brief (scripts/label.md) points to."""
import importlib.util, os, sys
LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(LAB, "../2026-12-density-and-relevance-in-cvs/scripts"))
sys.dont_write_bytecode = True
from cvtext import seen_words
spec = importlib.util.spec_from_file_location("stethoscope", os.path.join(LAB, "../../../skills/prose-stethoscope/stethoscope.py"))
steth = importlib.util.module_from_spec(spec); spec.loader.exec_module(steth)
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
head, *lines = open(os.path.join(LAB, "private/texts.tsv")).read().splitlines()
for line in lines:
    name, path, _ = line.split("\t")
    text = seen_words(open(os.path.join(LAB, path)).read()).split("\n")
    if text and text[0].startswith("#"):
        text = text[1:]
    with open(os.path.join(out, name + ".txt"), "w") as f:
        for p, unit in enumerate(steth.units(text), 1):
            for s, sent in enumerate(steth.SPLIT.split(unit), 1):
                f.write(f"{p}.{s}\t{sent.strip()}\n")
