#!/usr/bin/env python3
"""The shipped skill and the candidate, each asked of every listed text by one reader a run, module by module.
usage: run.py prompts|table|compare [ROUND]
  prompts   build each arm's skill tree, write the prompts, print a line for each reader: arm, text, run, then the
            prompt paths in the order that reader is sent them, the arms interleaved
  table     every reply joined into one TSV per arm, each row led by arm and text
  compare   for each sentence and vector, how many runs of each arm flag it, where the arms differ
The shipped tree is skills/prose-stethoscope at the commit in SHIPPED. Without ROUND, the arms are shipped and candidate,
the candidate being that tree with the files of candidates/ in place of the modules of the same name. With ROUND, the arms
are the rows of rounds/ROUND.tsv: an arm's name, the folder of candidates/ whose files replace the shipped ones (- for
none), the texts it reads (all for every listed text), and the modules named beside the default ones. Texts come from
texts.tsv and, when it exists, private/texts.tsv, whose further columns are facts and whose texts are also asked
impression. Everything written goes under private/, a round's under private/ROUND/."""
import collections, os, re, shutil, subprocess, sys

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = subprocess.run(["git", "-C", LAB, "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
SHIPPED = "30aa197c"
PRIVATE = os.path.join(LAB, "private")
ARMS = {"shipped": ("-", "all", ""), "candidate": (".", "all", "")}
ROUND = sys.argv[2] if len(sys.argv) > 2 else ""
if ROUND:
    head, *lines = open(os.path.join(LAB, "rounds", ROUND + ".tsv")).read().splitlines()
    ARMS = {r[0]: tuple(r[1:4]) for r in (line.split("\t") for line in lines)}
    PRIVATE = os.path.join(PRIVATE, ROUND)
RUNS = 3
sys.path.insert(0, os.path.join(LAB, "../2026-12-density-and-relevance-in-cvs/scripts"))
sys.dont_write_bytecode = True
from cvtext import seen_words


def tree(arm):
    d = os.path.join(PRIVATE, f"skill-{arm}")
    files = ARMS[arm][0]
    if not os.path.isdir(d):
        os.makedirs(d)
        subprocess.run(f"git -C '{REPO}' archive {SHIPPED} skills/prose-stethoscope | tar -x --strip-components=2 --exclude=__pycache__ -C '{d}'",
                       shell=True, check=True)
        if files != "-":
            src = os.path.join(LAB, "candidates", files)
            for f in os.listdir(src):
                if os.path.isfile(os.path.join(src, f)):
                    shutil.copy(os.path.join(src, f), os.path.join(d, f))
    return d


def texts(arm=None):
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
            if arm and ARMS[arm][1] != "all" and row["name"] not in ARMS[arm][1].split(","):
                continue
            yield row["name"], path, reader, facts


def stethoscope(arm, name, path, reader, facts, how):
    folder = os.path.join(PRIVATE, "runs", arm, name)
    draft = os.path.join(folder, "draft.md")
    if how == "--prompts":
        os.makedirs(folder, exist_ok=True)
        open(draft, "w").write(seen_words(open(path).read()))
    argv = [sys.executable, os.path.join(tree(arm), "stethoscope.py"), draft, how, folder, "--reader", reader, "--runs", str(RUNS)]
    named = [m for m in ARMS[arm][2].split(",") if m] + (["impression"] if facts else [])
    if named:  # a text read to size up its author is also asked impression, with the facts it needs
        argv += ["--modules", ",".join(named)] + [x for k, v in facts.items() for x in ("--fact", f"{k}={v}")]
    return subprocess.run(argv, check=True, capture_output=True, text=True).stdout.splitlines()


def prompts():
    lines = collections.defaultdict(list)
    for arm in ARMS:
        for name, path, reader, facts in texts(arm):
            for run, line in enumerate(stethoscope(arm, name, path, reader, facts, "--prompts"), 1):
                lines[(name, run)].append(f"{arm}\t{name}\t{run}\t{line}")
    for key in sorted(lines, key=lambda k: (k[1], k[0])):  # each text's arms side by side, run by run
        print("\n".join(lines[key]))


def rows():
    for arm in ARMS:
        for name, path, reader, facts in texts(arm):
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
