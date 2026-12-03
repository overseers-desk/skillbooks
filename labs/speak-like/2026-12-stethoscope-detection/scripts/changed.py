#!/usr/bin/env python3
"""Which sentences of a draft a rewrite changed.

usage: changed.py <draft> <rewrite> [--kept-in <person's version>]

A sentence of the draft is unchanged when it stands word for word, spacing aside, somewhere in the
rewrite. Sentences are cut as prose-stethoscope's stethoscope.py cuts them. With --kept-in, the count
is limited to the draft's sentences that the person's version also kept word for word: the lines the
person kept. Prints the counts, then each changed sentence.
"""
import argparse, importlib.util, os, re, sys

sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
spec = importlib.util.spec_from_file_location("stethoscope", os.path.join(ROOT, "skills", "prose-stethoscope", "stethoscope.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def sentences(path):
    with open(path) as f:
        lines = f.read().splitlines()
    return [norm(s) for u in st.units(lines) for s in st.SPLIT.split(u) if norm(s)]


def flat(path):
    with open(path) as f:
        return norm(f.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("rewrite")
    ap.add_argument("--kept-in")
    a = ap.parse_args()
    sents = sentences(a.draft)
    if a.kept_in:
        person = flat(a.kept_in)
        sents = [s for s in sents if s in person]
    rewrite = flat(a.rewrite)
    changed = [s for s in sents if s not in rewrite]
    label = "kept by the person" if a.kept_in else "of the draft"
    print(f"{len(changed)} of {len(sents)} sentences {label} changed")
    for s in changed:
        print(f"  {s}")


if __name__ == "__main__":
    main()
