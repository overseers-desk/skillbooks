#!/usr/bin/env python3
"""Write a material file for arrange.py: one text as its modules' prompts, each as the skill's script sends it.
usage: material.py corpus <archive> <unit> <out.json>
       material.py lab <lab-dir> <texts-root> <text-id> <out.json> <module>=<prompt>+<format> ...
corpus takes the prompts a past listen sent, from the corpus archive beside the lab folders, so each keeps the wording and
facts of that listen. lab assembles them from the reader-stumble-scores lab's prompts, formats and criteria
for a text under texts-root, and keeps the text's expectations, how its sentences are numbered, and the
lab cell each module's recorded runs sit in."""
import json, os, sys, tarfile

ORDER = ["flow", "faults", "height", "level", "frame", "learning-path", "work", "must-not-conclude", "restate", "grain"]


def corpus(archive, unit, out):
    mods = {}
    with tarfile.open(archive, "r:zst") as tf:
        for m in sorted((m for m in tf if m.isfile() and m.name.startswith(unit + "/")), key=lambda m: m.name):
            r = json.load(tf.extractfile(m))
            mods.setdefault(r["module"], {"columns": r["criteria"], "prompt": r["prompt"]})
    json.dump({"source": f"corpus {unit}", "modules": {n: mods[n] for n in ORDER if n in mods}}, open(out, "w"), indent=1, ensure_ascii=False)


def lab(lab_dir, root, text, out, pairs):
    sys.path.insert(0, os.path.join(lab_dir, "scripts"))
    import run
    run.DATA = os.path.abspath(root)
    mods, cells = {}, {}
    for pair in pairs:
        name, pf = pair.split("=")
        cells[name] = pf
        p, f = pf.split("+")
        ids = [c.strip() for c in run.load(f"{run.ROOT}/formats/{f}.md")[0]["criteria"][0].split(",")]
        mods[name] = {"columns": [run.load(f"{run.ROOT}/criteria/{c}.md")[0]["offence"][0] for c in ids], "prompt": run.render(p, f, text)}
    meta = run.load(f"{run.DATA}/texts/{text}.md")[0]
    where, k = {}, 0
    for pi, x in enumerate(run.paragraphs(text), 1):
        for si, _ in enumerate(run.SPLIT.split(x), 1):
            k += 1
            where[f"{pi}.{si}"] = k
    json.dump({"source": f"lab text {text}", "modules": mods, "cells": cells, "where": where,
               "expectations": {kind: meta.get(kind, []) for kind in ("flag", "quiet", "contested")}}, open(out, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    if sys.argv[1] == "corpus":
        corpus(*sys.argv[2:5])
    else:
        lab(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6:])
