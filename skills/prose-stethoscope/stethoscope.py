#!/usr/bin/env python3
"""Listen to a prose draft: readers the calling session launches answer its modules, one turn each.
--prompts DIR writes a prompt file for each module and run and prints their paths; a reader writes its
reply beside its prompt. --replies DIR prints one table from the replies, a row for each sentence a
reader scored and a column for each module, holding its comma-separated vectors in the order its header names.
One reader answers a run's modules in turn, the first that can start a session opening: --prompts prints a line
a run: the opening prompt's path, then each later module's, to send that reader one at a time. With --parallel,
or when one module runs or none can start a session, each module gets a reader of its own and a line is one path.
A golden-snitch module (its file says golden-snitch: yes, or ! precedes its name) gets a line of its own after the
run's line: a reader asked nothing else.
usage: stethoscope.py <draft.md> --prompts DIR | --replies DIR [--reader "who reads it and what they have read"]
       [--modules M,-M,!M,-M:V,...] [--fact name="..." | name=@file ...] [--runs N] [--parallel]
A module is a file: front matter naming its vectors, then the prompt, with {text} where the draft goes
and a {slot} for each thing the caller supplies. A vector is flagged (*) where a reader scores it 4 or more, or
what the file's cut-off line sets for it, as in "cut-off: long-winding=5". After the table, each vector a reader scored 2 or more
brings the note its file's note-<vector> line holds, on stderr. --modules is a comma-separated list: the name of a module
beside this script, or the path of one anywhere, runs it after those that run by default, and a minus before
a name leaves one of those out. A minus before module:vector leaves that vector out of the module's prompt, and
its place in the module's cell empty. flow always runs. --fact fills a module's slot with
a sentence, or with a file's text when the value starts with @; a slot left unfilled stops the run.
A first line starting with '#' is taken as the title and not read. Paragraphs are separated by blank lines;
each list item, table row and later heading is read as a unit of its own, and fenced blocks and ::: fence
lines are skipped."""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPLIT = re.compile(r'(?<=[.?!:])\s+(?=[A-Z"*“‘])')
BRIDGE = "A further question on the same text, scored by itself."
GONE = {  # modules that were removed and which module now asks their question, so a caller's old list stops with the new name
    "height": "stance, whose vector it is", "footing": "stance, which asks the same question under its new name", "level": "impression, as one of its two vectors",
    "must-not-conclude": "impression, as its vector unwanted, whose fact is now --fact unwanted",
    "frame": "impression, as a clause of its vector unwanted, which reads whom the author is to be taken for from --fact taken-for",
    "learning-path": "selection, as one of its two vectors", "work": "selection, as one of its two vectors",
    "infantilization": "faults, which runs by default: its vector shouted, with explained-to and total",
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
    """A module's name, vectors and prompt, from a name beside this script or a path; with starts, also whether it can open a session."""
    path = module if os.sep in module or module.endswith(".md") else os.path.join(HERE, f"{module}.md")
    meta, body = front(path)
    if "vectors" not in meta:
        sys.exit(f"{path}: name its vectors in a vectors: line")
    out = os.path.splitext(os.path.basename(path))[0], [v.strip() for v in meta["vectors"].split(",")], body.rstrip("\n")
    return out + (meta.get("can-start") == "yes",) if starts else out


def cuts(path, vectors):
    """Where each vector is flagged: 4, or what the file's cut-off line sets for a vector its readers score high."""
    meta = front(path)[0]
    set_ = dict(p.strip().split("=", 1) for p in meta.get("cut-off", "").split(",") if p.strip())
    for v in set_:
        if v not in vectors:
            sys.exit(f"{path}: cut-off names {v}, which is not one of its vectors")
    return [int(set_.get(v, 4)) for v in vectors]


def notes(path, vectors):
    """What the file's note-<vector> lines tell a caller reading that vector's rows, by vector."""
    out = {k[5:]: t for k, t in front(path)[0].items() if k.startswith("note-")}
    for v in out:
        if v not in vectors:
            sys.exit(f"{path}: note-{v} names {v}, which is not one of its vectors")
    return out


def unask(path, body, vectors, out):
    """The prompt with each vector in out not asked: its numbered line keeps its label and asks for its place among the
    scores to be left empty, so the count, numbers and references the rest of the prompt gives still hold."""
    lines = body.split("\n")
    at = [i for i, line in enumerate(lines) if re.match(r"\d+\. [^:]+:", line)]
    if [lines[i].split(".", 1)[0] for i in at] != [str(n) for n in range(1, len(vectors) + 1)]:
        sys.exit(f"{path}: to leave a vector out, the prompt gives each vector a line of its own, numbered 1 to {len(vectors)} in the order of its vectors: line")
    for i, v in zip(at, vectors):
        if v in out:
            lines[i] = lines[i].split(":", 1)[0] + ": not asked; leave its place among the scores empty."
    return "\n".join(lines)


def turns(prompts, text, folder, run):
    """One run's files for a single reader, in the order it is sent them, as (path, content): the first module's whole
    prompt, then each later module's prompt without the draft."""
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
    marked = {os.path.splitext(os.path.basename(m[1:]))[0] for m in asked if m[0] == "!"}
    asked = [m.lstrip("!") for m in asked]
    unasked = {}  # a module's name: the vectors left out of its prompt
    for m in [m for m in asked if m.startswith("-") and ":" in m]:
        mod, v = m[1:].split(":", 1)
        unasked.setdefault(os.path.splitext(os.path.basename(mod))[0], set()).add(v)
    asked = [m for m in asked if not (m.startswith("-") and ":" in m)]
    for m in [m.lstrip("-") for m in asked] + list(unasked):
        if m in GONE:
            sys.exit(f"--modules {m}: no such module now; its question is asked by {GONE[m]}")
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
    mods = []  # one entry a module: its name, vectors, prompt, whether it can open a session, where each vector flags, the
    # notes on its vectors, whether it is a golden snitch, whether each vector is asked
    for module in names:
        path = module if os.sep in module or module.endswith(".md") else os.path.join(HERE, f"{module}.md")
        name, vectors, body, starts = template(path, starts=True)
        out = unasked.pop(name, set())
        if out - set(vectors):
            sys.exit(f"--modules -{name}:{min(out - set(vectors))}: the vectors of {name} are {', '.join(vectors)}")
        if out >= set(vectors):
            sys.exit(f"--modules: leaving out every vector of {name} leaves it nothing to ask")
        if out:
            body = unask(path, body, vectors, out)
        for k, v in facts.items():
            body = body.replace("{" + k + "}", v)
        unfilled = sorted(set(re.findall(r"\{([a-z][a-z-]*)\}", body)) - {"text"})
        if unfilled:
            sys.exit(f"the {name} module needs " + " ".join(f'--fact {k}="..."' for k in unfilled))
        snitch = name in marked or front(path)[0].get("golden-snitch") == "yes"
        mods.append((name, vectors, body.replace("{text}", text), starts, cuts(path, vectors), notes(path, vectors), snitch,
                     [v not in out for v in vectors]))
    for m in unasked:
        sys.exit(f"--modules -{m}:{min(unasked[m])}: {m} does not run")
    folder = a.prompts or a.replies
    apart, mods = [m for m in mods if m[6]], [m for m in mods if not m[6]]  # golden-snitch modules are not among the one reader's turns
    first = next((m for m in mods if m[3]), None) if not a.parallel and len(mods) > 1 else None
    if not a.parallel and not first:
        print("a reader for each module: " + ("one module runs" if len(mods) < 2 else "none can start a session"), file=sys.stderr)
    mods.sort(key=lambda m: m is not first)  # the opening module to the front, the rest as named
    jobs, files, lines = [], [], []
    for r in range(1, a.runs + 1):
        prompts = [(m[0], m[2]) for m in mods]
        mine = turns(prompts, text, folder, r) if first else [(os.path.join(folder, f"{n}.{r}.prompt"), p) for n, p in prompts]
        own = [(os.path.join(os.path.abspath(folder), f"{m[0]}.{r}.prompt"), m[2]) for m in apart]
        files += mine + own
        lines += (["\t".join(p for p, _ in mine)] if first else [p for p, _ in mine]) + [p for p, _ in own]
        jobs += [(m[0], m[1], r, m[4], m[7]) for m in mods + apart]
    if a.prompts:
        os.makedirs(a.prompts, exist_ok=True)
        for path, body in files:
            open(path, "w").write(body + "\n")
            if os.path.exists(path[:-6] + "reply"):
                os.remove(path[:-6] + "reply")
        print("\n".join(lines))
        return
    replies = [open(q).read() if os.path.exists(q) else "no reply file" for q in (p[:-6] + "reply" for p, _ in files)]

    heads, rows, heard = {}, {}, set()  # each module's vectors; the (module, vector) pairs a reader scored 2 or more
    for module, vectors, *_ in jobs:
        heads.setdefault(module, vectors)
    print("sentence\trun\t" + "\t".join(f"{m}:{','.join(vectors)}" for m, vectors in heads.items()) + "\twhy\ttext")
    for (module, vectors, r, cut, asks), reply in zip(jobs, replies):
        if "END" not in reply or "API Error" in reply:
            print(f"-\t{r}\t" + "\t".join("no complete reply" if m == module else "" for m in heads) + "\t" + " ".join(reply.split())[:200] + "\t")
            continue
        # a reader sometimes puts a comma where the TAB before the reason belongs, so either ends the comma-separated
        # vectors; a module that asks a reason only at 4 or more gets rows of 2s and 3s with nothing after them; a vector
        # left out is an empty place among them
        for p, s, sc, why in re.findall(rf"^\s*P?(\d+)\.(\d+)\t[ ,]*((?:\d[ ,]*){{{sum(asks) - 1}}}\d)[ ,]*(?:[\t,](.*))?$", reply, re.M):
            xs = iter(re.findall(r"\d", sc))
            got = [next(xs) if a else "" for a in asks]
            cell = ",".join(x and x + "*" * (int(x) >= c) for x, c in zip(got, cut))
            heard |= {(module, v) for v, x in zip(vectors, got) if x and int(x) >= 2}
            rows.setdefault((int(p), int(s), r), {})[module] = (cell, " ".join((why or "").split()).replace("|", "/"))
    for (p, s, r), row in sorted(rows.items()):
        cells = [row[m][0] if m in row else "" for m in heads]
        why = " | ".join(f"{m}: {w}" for m, (_, w) in row.items() if w)
        print(f"{p}.{s}\t{r}\t" + "\t".join(cells) + f"\t{why}\t{sents.get((p, s), '(no sentence at this position)')}")
    sys.stdout.flush()  # the notes follow the table wherever the two streams meet
    noted = {m[0]: m[5] for m in mods + apart}
    for m, vectors in heads.items():
        for v in vectors:
            if (m, v) in heard and v in noted[m]:
                print(f"{m}:{v}: {noted[m][v]}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
