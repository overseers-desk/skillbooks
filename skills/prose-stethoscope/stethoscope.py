#!/usr/bin/env python3
"""Listen to a prose draft: readers the calling session launches answer its modules, one question at a time.
--prompts DIR writes a prompt file for each module and run and prints their paths; a reader writes its
reply beside its prompt. --replies DIR prints one table from the replies, a row for each sentence a
reader scored and a column for each module, holding its scores in the order its header names.
One reader answers a run's modules in turn, the first that can start a session opening: --prompts prints a line
a run: the opening prompt's path, then each later question's, to send that reader one at a time. With --parallel,
or when one module runs or none can start a session, each module gets a reader of its own and a line is one path.
usage: stethoscope.py <draft.md> --prompts DIR | --replies DIR [--reader "who reads it and what they have read"]
       [--modules M,-M,...] [--fact name="..." | name=@file ...] [--runs N] [--parallel]
A module is a file: front matter naming its columns, then the prompt, with {text} where the draft goes
and a {slot} for each thing the caller supplies. A score is flagged (*) at 4 or more, or at what the file's
cut-off line sets for one of its columns, as in "cut-off: long-winding=5". --modules is a comma-separated list: the name of a module
beside this script, or the path of one anywhere, runs it after those that run by default, and a minus before
a name leaves one of those out. flow always runs. --fact fills a module's slot with
a sentence, or with a file's text when the value starts with @; a slot left unfilled stops the run.
A first line starting with '#' is taken as the title and not read. Paragraphs are separated by blank lines;
each list item, table row and later heading is read as a unit of its own, and fenced blocks and ::: fence
lines are skipped."""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPLIT = re.compile(r'(?<=[.?!:])\s+(?=[A-Z"*“‘])')
BRIDGE = "A further question on the same text, scored by itself."
GONE = {  # modules that were removed and which module now asks their question, so a caller's old list stops with the new name
    "height": "stance, whose score it is", "footing": "stance, which asks the same question under its new name", "level": "impression, as one of its two scores",
    "must-not-conclude": "impression, as its score unwanted, whose fact is now --fact unwanted",
    "frame": "impression, as a clause of its score unwanted, which reads whom the author is to be taken for from --fact taken-for",
    "learning-path": "selection, as one of its two scores", "work": "selection, as one of its two scores",
    "infantilization": "faults, which runs by default: its score shouted, with explained-to and total",
}


def front(path):
    """A module file's front matter and prompt."""
    head, body = open(path).read()[4:].split("\n---\n", 1)
    return dict(line.split(": ", 1) for line in head.split("\n")), body


def base():
    """The modules beside this script that run unless turned off, as (name, whether it always runs), those that always run first."""
    runs = {f[:-3]: front(os.path.join(HERE, f))[0].get("runs") for f in sorted(os.listdir(HERE)) if f.endswith(".md") and f != "SKILL.md"}
    return [(n, True) for n, r in runs.items() if r == "always"] + [(n, False) for n, r in runs.items() if r == "by-default"]


def template(module, starts=False):
    """A module's name, columns and prompt, from a name beside this script or a path; with starts, also whether it can open a session."""
    path = module if os.sep in module or module.endswith(".md") else os.path.join(HERE, f"{module}.md")
    meta, body = front(path)
    out = os.path.splitext(os.path.basename(path))[0], [c.strip() for c in meta["columns"].split(",")], body.rstrip("\n")
    return out + (meta.get("can-start") == "yes",) if starts else out


def cuts(path, cols):
    """The score at which each column is flagged: 4, or what the file's cut-off line sets for a column its readers score high."""
    meta = front(path)[0]
    set_ = dict(p.strip().split("=", 1) for p in meta.get("cut-off", "").split(",") if p.strip())
    for c in set_:
        if c not in cols:
            sys.exit(f"{path}: cut-off names {c}, which the file does not score")
    return [int(set_.get(c, 4)) for c in cols]


def turns(prompts, text, folder, run):
    """One run's files for a single reader, in the order it is sent them, as (path, content): the first module's whole
    prompt, then each later module's question alone."""
    return [(os.path.join(os.path.abspath(folder), f"{name}.{run}.prompt"), p if not i else BRIDGE + "\n\n" + p.split(text, 1)[1].strip())
            for i, (name, p) in enumerate(prompts)]


def units(lines):
    """Paragraphs of prose, with each list item, table row and heading as a unit of its own."""
    out, cur, fenced = [], [], False
    def flush():
        if cur:
            out.append(" ".join(cur)); cur.clear()
    for raw in lines:
        line = raw.strip()
        if re.match(r"^(```|~~~)", line):
            flush(); fenced = not fenced; continue
        if fenced:
            continue
        if not line or line.startswith(":::"):
            flush(); continue
        if re.match(r"^\|?\s*:?-{3,}", line):
            continue
        if line.startswith("|"):
            flush(); out.append("; ".join(c.strip() for c in line.strip("|").split("|") if c.strip())); continue
        if re.match(r"^#+\s", line):
            flush(); out.append(re.sub(r"^#+\s+", "", line)); continue
        if re.match(r"^([-*+]\s|\d+[.)]\s)", line):
            flush(); cur.append(re.sub(r"^([-*+]|\d+[.)])\s+", "", line)); continue
        cur.append(line)
    flush()
    return [u for u in out if u]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("--reader", default="The intended reader comes to this text fresh and has read nothing before it.")
    ap.add_argument("--modules", action="append", default=[])
    ap.add_argument("--fact", action="append", default=[])
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--parallel", action="store_true")
    where = ap.add_mutually_exclusive_group(required=True)
    where.add_argument("--prompts")
    where.add_argument("--replies")
    args, argv = sys.argv[1:], []
    while args:  # a list that starts with a minus is still --modules' value
        x = args.pop(0)
        argv.append(x + "=" + args.pop(0) if x == "--modules" and args else x)
    a = ap.parse_args(argv)
    lines = open(a.draft).read().strip().split("\n")
    if lines and lines[0].startswith("#"):
        lines = lines[1:]
    paras = units(lines)
    text = "\n\n".join(f"[P{n}] {p}" for n, p in enumerate(paras, 1))
    sents = {(pi, si): s for pi, p in enumerate(paras, 1) for si, s in enumerate(SPLIT.split(p), 1)}

    facts = {"reader": a.reader}
    for f in a.fact:
        k, v = f.split("=", 1)
        if v.startswith("@"):
            try:
                v = open(v[1:]).read().strip()
            except OSError:
                sys.exit(f"--fact {k}: cannot read {v[1:]}")
        facts[k] = v
    named = base()
    asked = [m.strip() for v in a.modules for m in v.split(",") if m.strip()]
    for m in asked:
        if m.lstrip("-") in GONE:
            sys.exit(f"--modules {m}: no such module now; its question is asked by {GONE[m.lstrip('-')]}")
    off = [m[1:] for m in asked if m.startswith("-")]
    for m in off:
        if (m, False) not in named:
            sys.exit(f"--modules -{m}: " + ("it always runs" if (m, True) in named else "it does not run by default"))
    names = [n for n, _ in named if n not in off]
    names += [m for m in asked if m[0] != "-" and os.path.splitext(os.path.basename(m))[0] not in names]
    # asked in the order the module files give, whatever order they were named in; a module without one, such as a
    # caller's own, after them in the order named
    seat = lambda m: int(front(m if os.sep in m or m.endswith(".md") else os.path.join(HERE, f"{m}.md"))[0].get("order", 999))
    names = sorted(names, key=lambda m: (seat(m), names.index(m)))
    mods = []  # one entry a question: its file's name, columns, prompt, whether it can open, its module, its place in the module
    for module in names:
        path = module if os.sep in module or module.endswith(".md") else os.path.join(HERE, f"{module}.md")
        mname = os.path.splitext(os.path.basename(path))[0]
        meta = front(path)[0]
        # a module whose scores are heard better apart names its questions; the report still gives it one cell
        qs = [os.path.join(os.path.dirname(path), q.strip()) for q in meta["questions"].split(",")] if "questions" in meta else [path]
        for qi, q in enumerate(qs):
            name, cols, body, starts = template(q, starts=True)
            for k, v in facts.items():
                body = body.replace("{" + k + "}", v)
            unfilled = sorted(set(re.findall(r"\{([a-z][a-z-]*)\}", body)) - {"text"})
            if unfilled:
                sys.exit(f"the {mname} module needs " + " ".join(f'--fact {k}="..."' for k in unfilled))
            mods.append((mname if len(qs) == 1 else f"{mname}-{name}", cols, body.replace("{text}", text), starts, mname, qi,
                         cuts(q, cols)))
    folder = a.prompts or a.replies
    first = next((m for m in mods if m[3]), None) if not a.parallel and len(mods) > 1 else None
    if not a.parallel and not first:
        print("a reader for each module: " + ("one module runs" if len(mods) < 2 else "none can start a session"), file=sys.stderr)
    mods.sort(key=lambda m: m is not first)  # the opening module to the front, the rest as named
    jobs, files, lines = [], [], []
    for r in range(1, a.runs + 1):
        prompts = [(m[0], m[2]) for m in mods]
        mine = turns(prompts, text, folder, r) if first else [(os.path.join(folder, f"{n}.{r}.prompt"), p) for n, p in prompts]
        files += mine
        lines += ["\t".join(p for p, _ in mine)] if first else [p for p, _ in mine]
        jobs += [(m[0], m[1], m[4], m[5], r, m[6]) for m in mods]
    if a.prompts:
        os.makedirs(a.prompts, exist_ok=True)
        for path, body in files:
            open(path, "w").write(body + "\n")
            if os.path.exists(path[:-6] + "reply"):
                os.remove(path[:-6] + "reply")
        print("\n".join(lines))
        return
    replies = [open(q).read() if os.path.exists(q) else "no reply file" for q in (p[:-6] + "reply" for p, _ in files)]

    heads, rows = {}, {}  # each module's columns, question by question
    for _, cols, module, qi, _, _ in jobs:
        heads.setdefault(module, {})[qi] = cols
    heads = {m: [qs[i] for i in sorted(qs)] for m, qs in heads.items()}
    print("sentence\trun\t" + "\t".join(f"{m}:{','.join(c for q in qs for c in q)}" for m, qs in heads.items()) + "\twhy\ttext")
    for (_, cols, module, qi, r, cut), reply in zip(jobs, replies):
        if "END" not in reply or "API Error" in reply:
            print(f"-\t{r}\t" + "\t".join("no complete reply" if m == module else "" for m in heads) + "\t" + " ".join(reply.split())[:200] + "\t")
            continue
        # a reader sometimes puts a comma where the TAB before the reason belongs, so either ends the scores; a module
        # that asks a reason only at 4 or more gets rows of 2s and 3s with nothing after the scores
        for p, s, sc, why in re.findall(rf"^\s*P?(\d+)\.(\d+)\t((?:\d[ ,]*){{{len(cols) - 1}}}\d) *(?:[\t,](.*))?$", reply, re.M):
            cell = ",".join(x + "*" * (int(x) >= c) for x, c in zip(re.findall(r"\d", sc), cut))
            rows.setdefault((int(p), int(s), r), {}).setdefault(module, {})[qi] = (cell, " ".join((why or "").split()).replace("|", "/"))
    for (p, s, r), row in sorted(rows.items()):
        # a question of a module that did not report this sentence scored it below 2, shown as 0
        cells = ["" if m not in row else ",".join(row[m][i][0] if i in row[m] else ",".join("0" for _ in q) for i, q in enumerate(qs))
                 for m, qs in heads.items()]
        why = " | ".join(f"{m}: {w}" for m, got in row.items() for _, (_, w) in sorted(got.items()) if w)
        print(f"{p}.{s}\t{r}\t" + "\t".join(cells) + f"\t{why}\t{sents.get((p, s), '(no sentence at this position)')}")


if __name__ == "__main__":
    sys.exit(main())
