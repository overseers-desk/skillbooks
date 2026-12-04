#!/usr/bin/env python3
"""Prompts for one wording of a module on the bench's texts. Each reader answers flow's questions first and the module
last, as the skill orders a session; faults is left out unless --faults is given.

usage: run.py <module.md> <out> [--sets targets,marks,r2,pool,dec,q232,email] [--runs N] [--faults]

The texts come from ../private/texts, checked against texts.tsv, and the emails from ../texts. The module is copied
into <out> under its own name, so score.py finds it there. One line is printed for each reader: the prompt paths in the
order the reader answers them, TAB-separated. <out> is a new folder for each wording, so no earlier run is scored with
it. A module that needs a fact, or names its questions in a questions: line, is not run here."""
import argparse, csv, hashlib, os, shutil, subprocess, sys

BENCH = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(BENCH)
PRIVATE = os.path.join(LAB, "private", "texts")
SCRIPT = os.path.join(LAB, "..", "..", "..", "skills", "prose-stethoscope", "stethoscope.py")


def table(name):
    with open(os.path.join(BENCH, name), newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def texts(sets):
    """-> [(name, path, reader line)] for the named sets."""
    readers = {r["reader"]: r["line"] for r in table("readers.tsv")}
    manifest = {r["text"]: r for r in table("texts.tsv")}
    named = {"targets": {r["text"] for r in table("targets.tsv")}, "marks": {r["text"] for r in table("marks.tsv")}}
    out, seen = [], set()
    for s in sets:
        if s == "email":
            for n in ("170-draft", "170-sent"):
                if n not in seen:
                    seen.add(n); out.append((n, os.path.join(LAB, "texts", n + ".md"), None))
            continue
        names = named[s] if s in named else {n for n, r in manifest.items() if r["set"] == s}
        if not names:
            sys.exit(f"no texts in set {s}")
        for n in sorted(names - seen):
            seen.add(n)
            p = os.path.join(PRIVATE, n + ".md")
            if not os.path.exists(p):
                sys.exit(f"{p} is missing: the bench's private texts are not on this machine")
            if hashlib.sha256(open(p, "rb").read()).hexdigest() != manifest[n]["sha256"]:
                sys.exit(f"{p} differs from the text the recorded results were read on")
            out.append((n, p, readers[manifest[n]["reader"]]))
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("module"); a.add_argument("out")
    a.add_argument("--sets", default="targets"); a.add_argument("--runs", type=int, default=1)
    a.add_argument("--faults", action="store_true")
    a = a.parse_args()
    if os.path.isdir(a.out) and os.listdir(a.out):
        sys.exit(f"{a.out} is not empty: give each wording a new folder")
    sys.path.insert(0, os.path.dirname(SCRIPT))
    import stethoscope
    if os.path.basename(a.module)[:-3] in {n for n, _ in stethoscope.base()}:
        sys.exit(f"{os.path.basename(a.module)} is the name of a module that runs by default, which would run in its place")
    os.makedirs(a.out, exist_ok=True)
    module = os.path.join(os.path.abspath(a.out), os.path.basename(a.module))
    shutil.copyfile(a.module, module)
    for name, path, reader in texts(a.sets.split(",")):
        draft = path
        if reader is None:  # an email: its reader line is in its front matter, which the reader must not see
            head, body = open(path).read()[4:].split("\n---\n", 1)
            reader = next(l[8:] for l in head.split("\n") if l.startswith("reader: "))
            draft = os.path.join(a.out, name + ".txt")
            open(draft, "w").write(body)
        mods = module if a.faults else "-faults," + module
        r = subprocess.run([sys.executable, SCRIPT, draft, "--reader", reader, "--prompts", os.path.join(a.out, name),
                            "--modules", mods, "--runs", str(a.runs)], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr)
        print(r.stdout, end="")


if __name__ == "__main__":
    main()
