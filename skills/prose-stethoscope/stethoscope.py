#!/usr/bin/env python3
"""Listen to a prose draft, each module a pass of its own by a reader the calling session launches.
--prompts DIR writes a prompt file for each module and run and prints their paths; a reader writes its
reply beside its prompt. --replies DIR prints one table from the replies, a row for each sentence a
reader scored and a column for each module, holding its scores in the order its header names.
usage: stethoscope.py <draft.md> --prompts DIR | --replies DIR [--reader "who reads it and what they have read"]
       [--module M ...] [--fact name="..." | name=@file ...] [--runs N]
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


def template(module):
    """A module's name, columns and prompt, from a name beside this script or a path."""
    path = module if os.sep in module or module.endswith(".md") else os.path.join(HERE, f"{module}.md")
    head, body = open(path).read()[4:].split("\n---\n", 1)
    meta = dict(line.split(": ", 1) for line in head.split("\n"))
    return os.path.splitext(os.path.basename(path))[0], [c.strip() for c in meta["columns"].split(",")], body.rstrip("\n")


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
    jobs = []
    for module in a.module or ["flow", "faults"]:
        name, cols, body = template(module)
        for k, v in facts.items():
            body = body.replace("{" + k + "}", v)
        unfilled = sorted(set(re.findall(r"\{([a-z][a-z-]*)\}", body)) - {"text"})
        if unfilled:
            sys.exit(f"the {name} module needs " + " ".join(f'--fact {k}="..."' for k in unfilled))
        jobs += [(name, cols, body.replace("{text}", text), r) for r in range(1, a.runs + 1)]
    paths = [os.path.join(a.prompts or a.replies, f"{name}.{r}.prompt") for name, _, _, r in jobs]
    if a.prompts:
        os.makedirs(a.prompts, exist_ok=True)
        for path, job in zip(paths, jobs):
            open(path, "w").write(job[2] + "\n")
            print(path)
        return
    replies = [open(q).read() if os.path.exists(q) else "no reply file" for q in (p[:-6] + "reply" for p in paths)]

    heads, rows = {name: cols for name, cols, _, _ in jobs}, {}
    print("sentence\trun\t" + "\t".join(f"{n}:{','.join(c)}" for n, c in heads.items()) + "\twhy\ttext")
    for (name, cols, _, r), reply in zip(jobs, replies):
        if "END" not in reply or "API Error" in reply:
            print(f"-\t{r}\t" + "\t".join("no complete reply" if n == name else "" for n in heads) + "\t" + " ".join(reply.split())[:200] + "\t")
            continue
        for p, s, sc, why in re.findall(r"^\s*P?(\d+)\.(\d+)\t([\d ,]+)\t(.*)$", reply, re.M):
            cell = ",".join(x + "*" * (x >= "4") for x in re.findall(r"\d", sc)[:len(cols)])
            rows.setdefault((int(p), int(s), r), {})[name] = (cell, f"{name}: {' '.join(why.split()).replace('|', '/')}")
    for (p, s, r), row in sorted(rows.items()):
        print(f"{p}.{s}\t{r}\t" + "\t".join(row.get(n, ("",))[0] for n in heads) + "\t" + " | ".join(w for _, w in row.values()) + f"\t{sents.get((p, s), '(no sentence at this position)')}")


if __name__ == "__main__":
    sys.exit(main())
