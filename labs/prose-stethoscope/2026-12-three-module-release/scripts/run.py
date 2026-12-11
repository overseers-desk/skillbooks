#!/usr/bin/env python3
"""The shipped skill and the candidate, each asked of every listed text by one reader a run, module by module.
usage: run.py prompts   build both skill trees, write the prompts, print a line for each reader: arm, text, run,
                        then the prompt paths in the order that reader is sent them, the two arms interleaved
       run.py table     every reply joined into one TSV per arm, each row led by arm and text
       run.py compare   for each sentence and vector, how many runs of each arm flag it, where the arms differ
The shipped tree is skills/prose-stethoscope at the commit in SHIPPED; the candidate is that tree with the files of
candidates/ in place of the modules of the same name. Texts come from texts.tsv and, when it exists, private/texts.tsv,
whose further columns are facts and whose texts are also asked impression. Everything written goes under private/."""
import collections, os, re, shutil, subprocess, sys

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = subprocess.run(["git", "-C", LAB, "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
SHIPPED = "30aa197c"
PRIVATE = os.path.join(LAB, "private")
ARMS = ["shipped", "candidate"]
RUNS = 3
sys.path.insert(0, os.path.join(LAB, "../2026-12-density-and-relevance-in-cvs/scripts"))
sys.dont_write_bytecode = True
from cvtext import seen_words


def tree(arm):
    d = os.path.join(PRIVATE, f"skill-{arm}")
    if not os.path.isdir(d):
        os.makedirs(d)
        subprocess.run(f"git -C '{REPO}' archive {SHIPPED} skills/prose-stethoscope | tar -x --strip-components=2 --exclude=__pycache__ -C '{d}'",
                       shell=True, check=True)
        if arm == "candidate":
            for f in os.listdir(os.path.join(LAB, "candidates")):
                shutil.copy(os.path.join(LAB, "candidates", f), os.path.join(d, f))
    return d


def texts():
    for listing in ("texts.tsv", "private/texts.tsv"):
        p = os.path.join(LAB, listing)
        if not os.path.exists(p):
            continue
        head, *lines = open(p).read().splitlines()
        head = head.split("\t")
        for line in lines:
            row = dict(zip(head, line.split("\t")))
            path = os.path.join(LAB, row["path"])
            reader = row["reader"]
            if reader == "front":
                reader = re.search(r"^reader: (.*)$", open(path).read(), re.M).group(1)
            elif reader.startswith("@"):
                reader = open(os.path.join(LAB, reader[1:])).read().strip()
            facts = {k: v for k, v in row.items() if k not in ("name", "path", "reader")}
            yield row["name"], path, reader, facts


def stethoscope(arm, name, path, reader, facts, how):
    folder = os.path.join(PRIVATE, "runs", arm, name)
    draft = os.path.join(folder, "draft.md")
    if how == "--prompts":
        os.makedirs(folder, exist_ok=True)
        open(draft, "w").write(seen_words(open(path).read()))
    argv = [sys.executable, os.path.join(tree(arm), "stethoscope.py"), draft, how, folder, "--reader", reader, "--runs", str(RUNS)]
    if facts:  # a text read to size up its author is also asked impression, with the facts it needs
        argv += ["--modules", "impression"] + [x for k, v in facts.items() for x in ("--fact", f"{k}={v}")]
    return subprocess.run(argv, check=True, capture_output=True, text=True).stdout.splitlines()


def prompts():
    lines = collections.defaultdict(list)
    for name, path, reader, facts in texts():
        for arm in ARMS:
            for run, line in enumerate(stethoscope(arm, name, path, reader, facts, "--prompts"), 1):
                lines[(name, run)].append(f"{arm}\t{name}\t{run}\t{line}")
    for key in sorted(lines, key=lambda k: (k[1], k[0])):  # each text's arms side by side, run by run
        print("\n".join(lines[key]))


def rows():
    for arm in ARMS:
        for name, path, reader, facts in texts():
            got = stethoscope(arm, name, path, reader, facts, "--replies")
            head = ["arm", "draft"] + got[0].split("\t")
            yield from (dict(zip(head, [arm, name] + r.split("\t"))) for r in got[1:])


def table():
    head = None
    for r in rows():
        if list(r) != head:
            head = list(r)
            print("\t".join(head))
        print("\t".join(r.values()))


def compare():
    flags, text = collections.defaultdict(lambda: collections.Counter()), {}
    for r in rows():
        for col, cell in r.items():
            if ":" not in col or not cell or not cell[0].isdigit():
                continue
            for vector, score in zip(col.split(":")[1].split(","), cell.split(",")):
                if "*" in score:
                    flags[(r["draft"], r["sentence"], vector)][r["arm"]] += 1
        text[(r["draft"], r["sentence"])] = r["text"]
    print("draft\tsentence\tvector\t" + "\t".join(ARMS) + "\ttext")
    for (d, s, v), c in sorted(flags.items()):
        if len({c[a] for a in ARMS}) > 1:
            print(f"{d}\t{s}\t{v}\t" + "\t".join(str(c[a]) for a in ARMS) + f"\t{text.get((d, s), '')[:160]}")


{"prompts": prompts, "table": table, "compare": compare}[sys.argv[1]]()
