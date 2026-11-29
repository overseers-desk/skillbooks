#!/usr/bin/env python3
"""Listen to a prose draft, each module a pass of its own by a reader the calling session launches.
--prompts DIR writes a prompt file for each module and run and prints their paths; a reader writes its
reply beside its prompt. --replies DIR prints one table from the replies, a row for each sentence a
reader scored and a column for each module, holding its scores in the order its header names.
With --rounds one reader answers a run's modules in turn, the first that can start a session opening:
--prompts then prints one path a run, and each later question waits in a .turn file the reader is sent to.
usage: stethoscope.py <draft.md> --prompts DIR | --replies DIR [--reader "who reads it and what they have read"]
       [--module M ...] [--fact name="..." | name=@file ...] [--runs N] [--rounds]
A module is a file: front matter naming its columns, then the prompt, with {text} where the draft goes
and a {slot} for each thing the caller supplies. --module takes the name of one beside this script or
the path of one anywhere; without it the flow and faults modules run. --fact fills a module's slot with
a sentence, or with a file's text when the value starts with @; a slot left unfilled stops the run.
A first line starting with '#' is taken as the title and not read. Paragraphs are separated by blank lines;
each list item, table row and later heading is read as a unit of its own, and fenced blocks and ::: fence
lines are skipped."""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPLIT = re.compile(r'(?<=[.?!:])\s+(?=[A-Z"*“‘])')
BRIDGE = "A further question on the same text, scored by itself."
NEXT = "When this reply is written, read {path} and answer it the same way, writing to that path with `.reply` in place of `.turn`. Open it only then: a reader who has seen the next question answers this one differently."


def template(module, starts=False):
    """A module's name, columns and prompt, from a name beside this script or a path; with starts, also whether it can open a session."""
    path = module if os.sep in module or module.endswith(".md") else os.path.join(HERE, f"{module}.md")
    head, body = open(path).read()[4:].split("\n---\n", 1)
    meta = dict(line.split(": ", 1) for line in head.split("\n"))
    out = os.path.splitext(os.path.basename(path))[0], [c.strip() for c in meta["columns"].split(",")], body.rstrip("\n")
    return out + (meta.get("can-start") == "yes",) if starts else out


def chain(prompts, text, folder, run):
    """One run's files for a single reader, in the order it takes them, as (path, content): the first module's whole
    prompt, then each later module's question alone, each file but the last naming the one to read next."""
    paths = [os.path.join(os.path.abspath(folder), f"{name}.{run}" + (".turn" if i else ".prompt")) for i, (name, _) in enumerate(prompts)]
    out = []
    for i, (name, prompt) in enumerate(prompts):
        body = prompt if not i else BRIDGE + "\n\n" + prompt.split(text, 1)[1].strip()
        out.append((paths[i], body + ("\n\n" + NEXT.format(path=paths[i + 1]) if i + 1 < len(paths) else "")))
    return out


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
    ap.add_argument("--module", action="append")
    ap.add_argument("--fact", action="append", default=[])
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--rounds", action="store_true")
    where = ap.add_mutually_exclusive_group(required=True)
    where.add_argument("--prompts")
    where.add_argument("--replies")
    a = ap.parse_args()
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
    mods = []
    for module in a.module or ["flow", "faults"]:
        name, cols, body, starts = template(module, starts=True)
        for k, v in facts.items():
            body = body.replace("{" + k + "}", v)
        unfilled = sorted(set(re.findall(r"\{([a-z][a-z-]*)\}", body)) - {"text"})
        if unfilled:
            sys.exit(f"the {name} module needs " + " ".join(f'--fact {k}="..."' for k in unfilled))
        mods.append((name, cols, body.replace("{text}", text), starts))
    folder = a.prompts or a.replies
    first = next((m for m in mods if m[3]), None) if a.rounds and len(mods) > 1 else None
    if a.rounds and not first:
        print("a reader for each module: " + ("one module is named" if len(mods) < 2 else "none named can start a session"), file=sys.stderr)
    mods.sort(key=lambda m: m is not first)  # the opening module to the front, the rest as named
    jobs, files = [], []
    for r in range(1, a.runs + 1):
        prompts = [(m[0], m[2]) for m in mods]
        files += chain(prompts, text, folder, r) if first else [(os.path.join(folder, f"{n}.{r}.prompt"), p) for n, p in prompts]
        jobs += [(m[0], m[1], None, r) for m in mods]
    if a.prompts:
        os.makedirs(a.prompts, exist_ok=True)
        for path, body in files:
            open(path, "w").write(body + "\n")
            if os.path.exists(path.rsplit(".", 1)[0] + ".reply"):
                os.remove(path.rsplit(".", 1)[0] + ".reply")
            if path.endswith(".prompt"):
                print(path)
        return
    replies = [open(q).read() if os.path.exists(q) else "no reply file" for q in (p.rsplit(".", 1)[0] + ".reply" for p, _ in files)]

    heads, rows = {name: cols for name, cols, _, _ in jobs}, {}
    print("sentence\trun\t" + "\t".join(f"{n}:{','.join(c)}" for n, c in heads.items()) + "\twhy\ttext")
    for (name, cols, _, r), reply in zip(jobs, replies):
        if "END" not in reply or "API Error" in reply:
            print(f"-\t{r}\t" + "\t".join("no complete reply" if n == name else "" for n in heads) + "\t" + " ".join(reply.split())[:200] + "\t")
            continue
        # a reader sometimes puts a comma where the TAB before the reason belongs, so either ends the scores
        for p, s, sc, why in re.findall(rf"^\s*P?(\d+)\.(\d+)\t((?:\d[ ,]*){{{len(cols) - 1}}}\d) *[\t,](.*)$", reply, re.M):
            cell = ",".join(x + "*" * (x >= "4") for x in re.findall(r"\d", sc))
            rows.setdefault((int(p), int(s), r), {})[name] = (cell, f"{name}: {' '.join(why.split()).replace('|', '/')}")
    for (p, s, r), row in sorted(rows.items()):
        print(f"{p}.{s}\t{r}\t" + "\t".join(row.get(n, ("",))[0] for n in heads) + "\t" + " | ".join(w for _, w in row.values()) + f"\t{sents.get((p, s), '(no sentence at this position)')}")


if __name__ == "__main__":
    sys.exit(main())
