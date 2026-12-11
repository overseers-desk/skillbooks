#!/usr/bin/env python3
"""The shipped skill and the candidate, on every text of texts.tsv, asked flow then faults by one reader a run.
usage: run.py prompts [--runs N]   build both skill trees from git and the candidates, write the prompts, print a line
                                   for each reader: arm, text, then the prompt paths in the order the reader is sent them
       run.py table [--runs N]     every reply joined into one TSV, each row led by arm and text
       run.py compare [--runs N]   for each sentence and score, how many runs of each arm flag it, where the arms differ
--runs on table and compare is the most runs any text was asked; a run without a reply is left out of the counts.
--arms (default shipped,candidate) and --texts (default all of texts.tsv) narrow any of the three.
The shipped tree is skills/prose-stethoscope at the commit named in SHIPPED; the candidate is that tree with every file
of candidates/ put in place of the module of the same name, and any other arm, such as v2, is that tree with the files of
candidates/<arm>/. Everything written goes under private/."""
import argparse, collections, os, re, shutil, subprocess, sys

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = subprocess.run(["git", "-C", LAB, "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
SHIPPED = "8410b075"
PRIVATE = os.path.join(LAB, "private")
ARMS = ["shipped", "candidate"]
ONLY = set()
sys.path.insert(0, os.path.join(LAB, "../2026-12-density-and-relevance-in-cvs/scripts"))
sys.dont_write_bytecode = True
from cvtext import seen_words


def tree(arm):
    d = os.path.join(PRIVATE, f"skill-{arm}")
    if not os.path.isdir(d):
        os.makedirs(d)
        subprocess.run(f"git -C '{REPO}' archive {SHIPPED} skills/prose-stethoscope | tar -x --strip-components=2 --exclude=__pycache__ -C '{d}'",
                       shell=True, check=True)
        if arm != "shipped":
            src = os.path.join(LAB, "candidates", "" if arm == "candidate" else arm)
            for f in os.listdir(src):
                if os.path.isfile(os.path.join(src, f)):
                    shutil.copy(os.path.join(src, f), os.path.join(d, f))
    return d


def texts():
    lines = open(os.path.join(LAB, "texts.tsv")).read().splitlines()
    for line in lines[1:]:
        name, path, reader = line.split("\t")
        if ONLY and name not in ONLY:
            continue
        path = os.path.join(LAB, path)
        if reader == "front":
            reader = re.search(r"^reader: (.*)$", open(path).read(), re.M).group(1)
        elif reader.startswith("@"):
            reader = open(os.path.join(LAB, reader[1:])).read().strip()
        yield name, path, reader


def stethoscope(arm, name, path, reader, how, runs=3):
    folder = os.path.join(PRIVATE, "runs", arm, name)
    draft = os.path.join(folder, "draft.md")
    if how == "--prompts":
        os.makedirs(folder, exist_ok=True)
        open(draft, "w").write(seen_words(open(path).read()))
    argv = [sys.executable, os.path.join(tree(arm), "stethoscope.py"), draft, how, folder, "--reader", reader]
    return subprocess.run(argv + ["--runs", str(runs)], check=True, capture_output=True, text=True).stdout.splitlines()


def rows(runs=3):
    """Every reply row as a dict, read under its own arm's header, which names that arm's scores. A run with no reply
    comes back as the script's no-complete-reply row, so the highest run count asked of any text can be given."""
    for arm in ARMS:
        for name, path, reader in texts():
            got = stethoscope(arm, name, path, reader, "--replies", runs)
            head = ["arm", "draft"] + got[0].split("\t")
            yield from (dict(zip(head, [arm, name] + r.split("\t"))) for r in got[1:])


def table(runs=3):
    """One TSV per arm, each under its own header."""
    head = None
    for r in rows(runs):
        if list(r) != head:
            head = list(r)
            yield head
        yield list(r.values())


def compare(runs=3):
    """Rows: draft, sentence, score, runs of the first two arms flagging it, the sentence's words. Only where they differ."""
    flags = collections.Counter()
    words = {}
    for r in rows(runs):
        if r["sentence"] == "-":
            print("no complete reply:", r["arm"], r["draft"], r["run"], file=sys.stderr)
            continue
        words[r["draft"], r["sentence"]] = r["text"]
        for col, cell in r.items():
            if ":" not in col or not cell:
                continue
            module, names = col.split(":", 1)
            for score_name, v in zip(names.split(","), cell.split(",")):
                if v.rstrip("*").isdigit() and int(v.rstrip("*")) >= 4:
                    flags[r["arm"], r["draft"], r["sentence"], f"{module}:{score_name}"] += 1
    keys = sorted({k[1:] for k in flags})
    print(f"draft\tsentence\tscore\t{ARMS[0]}\t{ARMS[1]}\ttext")
    for k in keys:
        s, c = flags[ARMS[0], *k], flags[ARMS[1], *k]
        if s != c:
            print("\t".join(k) + f"\t{s}\t{c}\t" + words[k[0], k[1]])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("do", choices=["prompts", "table", "compare"])
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--arms", default="shipped,candidate")
    ap.add_argument("--texts", default="")
    a = ap.parse_args()
    ARMS[:] = a.arms.split(",")
    ONLY.update(t for t in a.texts.split(",") if t)
    if a.do == "prompts":
        for arm in ARMS:
            for name, path, reader in texts():
                for line in stethoscope(arm, name, path, reader, "--prompts", a.runs):
                    print(f"{arm}\t{name}\t{line}")
    elif a.do == "table":
        for r in table(a.runs):
            print("\t".join(r))
    else:
        compare(a.runs)
