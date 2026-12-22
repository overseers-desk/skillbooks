#!/usr/bin/env python3
"""Prepare the input of a SIFTS job's agents and write back what they return (specs/batches.md).

Usage: batches.py <campaign-directory> prepare condition-checker (--finds FILE | --opened | --again ID[,ID...]) [limits]
       batches.py <campaign-directory> prepare reader [--after RESULT-FILE ...] [limits]
       batches.py <campaign-directory> prepare researcher|scorer [--fill] [--size N] [limits]
       batches.py <campaign-directory> apply JOB RESULT-FILE
limits: --ids FILE (draw only from the rows whose ids the file lists), --batches N (stop after N batches), and for the condition
checker and the reader --max-listings N, --max-chars N.
`prepare` draws the rows in random order, settles the `read` conditions on each saved page by program, writes data/batches/<job>-<stamp>-<n>.md
for each batch and prints its path, the model its job takes and its size. `apply` reads the result file and the input file beside it,
changes the registry through registry.py (one write for the file; each change restates the row as the batch held it, and a row that
changed meanwhile is left alone), writes the listing files, then runs conditions.py.
"""
import argparse, fcntl, json, os, random, re, subprocess, sys, time
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
MAX_LISTINGS = 50    # a batch of the condition checker or the reader: the reading batches of 7 December held 50 posts
MAX_CHARS = 260000   # a default for the same batch; nothing measured sets it
SIZE = 5             # a researcher's or scorer's batch, where the runner names none; a default
sys.path.insert(0, str(HERE))
import enter
import registry as reg

SEVEN = ["title", "source_name", "on_behalf_of", "date_posted", "location", "submission_route", "submission_notes"]
CHANCE = ("chance_base", "chance_tags", "unmet_requirements")   # what `chance` stands for in a listing's `judge` line
BACKGROUND = "## Source background"
AFTER = r"^## (Source background|Fit)\s*$"   # the sections that follow the listing description; the description itself may hold headings of its own
CLOSING = re.compile(r"(Removed by |Estimated |Reader's note: |Read as a (?:republished )?copy at )")
UNSPACED = "฀-໿က-႟ក-៿぀-ヿ㐀-䶿一-鿿豈-﫿"  # scripts that do not separate words by spaces
EDGE = f"(?!(?:[{UNSPACED}]))[^\\W_]"
today = time.strftime("%Y-%m-%d")


# ---- the registry, the configuration, the files

def sql(d, text):
    p = subprocess.run([sys.executable, str(HERE / "registry.py"), str(d)], input=text.encode(), capture_output=True)
    if p.returncode:
        sys.exit(f"registry.py: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode().split("\n")[:-1]


def lit(s):
    return " || char(13) || ".join("'" + part.replace("'", "''") + "'" for part in s.split("\r"))


def write_rows(d, stmts):
    """Run the statements in one write; for each, whether it changed its row."""
    if not stmts:
        return []
    said = sql(d, "\n".join(s for _, s in stmts))
    if len(said) != len(stmts):
        sys.exit(f"registry.py answered {len(said)} lines to {len(stmts)} statements: {said[:3]}")
    return [(k, line == "1 rows changed") for (k, _), line in zip(stmts, said)]


def update(row, sets, also=()):
    """UPDATE restating the row as the batch held it: alive, removed_by, each column it changes and those named in `also`."""
    where = "".join(f" AND {k} = {lit(row.get(k, ''))}" for k in dict.fromkeys(["alive", "removed_by", *sets, *also]))
    body = ("UPDATE registry SET " + ", ".join(f"{k} = {lit(v)}" for k, v in sets.items())) if sets else "DELETE FROM registry"
    return (row["id"], f"{body} WHERE id = {lit(row['id'])}{where};")


class Campaign:
    def __init__(self, directory):
        self.d = Path(directory).resolve()
        self.cfg = yaml.safe_load((self.d / "campaign.yaml").read_text()) or {}
        self.kind = self.cfg.get("kind")
        self.header, cells, _ = reg.read(self.d / "registry.tsv")
        self.rows = [dict(zip(self.header, c)) for c in cells]
        self.ident, name = enter.Identity(self.cfg, []), enter.publisher
        both = [(set(name(r["source_name"])), set(name(r["on_behalf_of"]))) for r in self.rows if r["on_behalf_of"] not in ("", r["source_name"])]
        self.acting = {tuple(sorted(a)) for a, b in both if not a <= b and not b <= a}   # a longer spelling of a name is the same publisher
        self.copies = {s["name"] for s in self.cfg.get("sources") or [] if s.get("republishes")}
        self.conds = [(st, c) for st in ("read", "score") for c in (self.cfg.get(st) or {}).get("conditions") or [] if c and c.get("id")]
        pre = (self.cfg.get("score") or {}).get("pre_reading")
        self.pre = None if str(pre or "none").lower() == "none" else str(pre)

    def is_copy(self, row):
        return row["source"].split(",")[0].strip() in self.copies

    def reading(self, stage="score"):
        """The conditions of a stage that reading settles: every `read` condition (a program reads it), the `score` ones with no `field`."""
        return [c for st, c in self.conds if st == stage and (stage == "read" or not c.get("field"))]

    def listing_path(self, i):
        return self.d / "listings" / f"{i}.md"

    def has_page(self, i):
        return any((self.d / "data" / "pages" / f"{i}.{e}").exists() for e in ("md", "json"))

    def written_by(self, *phases):
        """The registry's columns, the id apart, that their spec says one of the phases is the first to write, in the registry's order."""
        text = (PIPE / "specs" / "registry.md").read_text()
        spec = PIPE / "specs" / f"{self.kind}.md"
        by = tables(text + "\n" + spec.read_text()) if spec.exists() else {**tables(text), **{c["name"]: c.get("written_by", "") for c in self.cfg.get("columns") or []}}
        return [c for c in self.header if c != "id" and by.get(c, "").startswith(phases)]

    def sweep_columns(self):
        """The columns Sweep writes, and the columns that follow the core ones."""
        return self.written_by("Sweep"), self.header[self.header.index("notes_target") + 1:]


def tables(text):
    """{field: written by} for every markdown table that has a Field and a Written by column."""
    out, head = {}, None
    for line in text.split("\n"):
        if not line.startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        low = [c.lower() for c in cells]
        if "field" in low and "written by" in low:
            head = (low.index("field"), low.index("written by"))
        elif head and not set(line) <= set("|-: "):
            out[cells[head[0]].strip("`")] = cells[head[1]]
    return out


def esc(v):
    return v.replace("\\", "\\\\").replace("\r", "\\r")


def unesc(v):
    return re.sub(r"\\([\\r])", lambda m: "\r" if m[1] == "r" else "\\", v)


def read_tsv(path):
    lines = Path(path).read_text().split("\n")
    header = lines[0].rstrip("\r").split("\t")
    return header, [dict(zip(header, l.rstrip("\r").split("\t") + [""] * len(header))) for l in lines[1:] if l.strip()]


# ---- pages and listing files

def page(c, i):
    """The saved page as numbered text: {lines, start (index of the first line after the head), fetched, by}, or None. A page saved as
    JSON is written out first, each field under its name."""
    md, js = (c.d / "data" / "pages" / f"{i}.{e}" for e in ("md", "json"))
    if md.exists():
        lines = md.read_text().split("\n")
    elif js.exists():
        obj = json.loads(js.read_text())
        lines = [f"fetched: {obj.get('fetched') or time.strftime('%Y-%m-%d', time.localtime(js.stat().st_mtime))}", f"fetched_by: {obj.get('fetched_by') or 'skill'}"]

        def flat(name, v):
            if isinstance(v, dict):
                for k, x in v.items():
                    flat(f"{name}.{k}" if name else k, x)
            elif isinstance(v, list):
                for n, x in enumerate(v):
                    flat(f"{name}[{n}]", x)
            elif v not in (None, ""):
                first, *rest = str(v).split("\n")
                lines.extend([f"{name}: {first}", *rest])
        if isinstance(obj.get("result"), str):
            lines += obj["result"].split("\n")
        else:
            flat("", obj["result"] if isinstance(obj.get("result"), dict) else {k: v for k, v in obj.items() if k not in ("cursor", "hasMore", "fault", "fetched", "fetched_by")})
    else:
        return None
    if lines and lines[-1] == "":
        lines.pop()
    head = {}
    for n, l in enumerate(lines):
        m = re.fullmatch(r"(fetched|fetched_by): (.*)", l)
        if not m:
            break
        head[m[1]] = m[2].strip()
    return {"lines": lines, "start": len(head), "fetched": head.get("fetched", ""), "by": head.get("fetched_by", "")}


def numbered(pg):
    return "\n".join(f"{n}| {l}" for n, l in enumerate(pg["lines"], 1))


def pick(spec, pg):
    """The text of the page lines a `lines` value names, as ranges; the whole page after its head where it is empty."""
    n = len(pg["lines"])
    if not spec.strip():
        return "\n".join(pg["lines"][pg["start"]:])
    runs = []
    for part in spec.split(","):
        m = re.fullmatch(r"\s*(\d+)(?:\s*-\s*(\d+))?\s*", part)
        if not m or not 1 <= int(m[1]) <= int(m[2] or m[1]) <= n:
            raise ValueError(f"lines {spec!r} is no range of the page's {n} lines")
        runs.append("\n".join(pg["lines"][int(m[1]) - 1:int(m[2] or m[1])]))
    return "\n\n".join(runs)


def read_listing(c, i):
    p = c.listing_path(i)
    return p.read_text() if p.exists() else None


def rewrite(p, text):
    tmp = p.with_name(f".{p.name}.{os.getpid()}")
    tmp.write_text(text)
    tmp.replace(p)


def parts(text):
    """A listing file's text cut before its source background and its Fit section: the front matter with the description, then those it has."""
    return [x.strip("\n") for x in re.split(r"^(?=## (?:Source background|Fit)\s*$)", text, flags=re.M)]


def put_section(c, i, title, body, **front):
    """Write a section of a listing file, in place of the one of that title where there is one, and the lines given of its front matter."""
    p = c.listing_path(i)
    first, *rest = parts(p.read_text())
    _, head, desc = first.split("---\n", 2)
    for k, v in front.items():
        if v:
            head = re.sub(rf"^{k}:.*\n", "", head, flags=re.M) + f"{k}: {v}\n"
    rest = [x for x in rest if not x.startswith(f"## {title}")]
    rest.insert(0 if title == "Source background" else len(rest), f"## {title}\n\n{body.strip()}")
    rewrite(p, "\n\n".join([f"---\n{head}---\n{desc}", *rest]) + "\n")


def description(text):
    """(the listing description's lines, its closing lines) of a listing file's text."""
    m = re.search(r"^## Listing description\n", text, re.M)
    if not m:
        return [], []
    body = text[m.end():]
    nxt = re.search(AFTER, body, re.M)
    lines = body[:nxt.start() if nxt else len(body)].strip("\n").split("\n")
    closing = []
    while lines and CLOSING.match(lines[-1]):
        closing.insert(0, lines.pop())
    return lines, closing


def account(c, r):
    """The account a row's publisher lists under; empty for a copy and for a publisher that acts for others, whose record may not fit the row."""
    own = enter.publisher(r["source_name"])
    return "" if c.is_copy(r) or own in c.acting or own != enter.publisher(r["on_behalf_of"]) else c.ident.account(r)


def held(records, r, acc):
    """What publishers.jsonl holds of a row's publisher: the newest line of its account, else of its name; None where there is none."""
    own = enter.publisher(r["source_name"])
    same = [p for p in reversed(records) if own and enter.publisher(p["name"]) == own]
    return max(same, key=lambda p: (p["account"] == acc != "", p["researched"]), default=None)


def hold(c, r, public, acc, batch):
    """Add what research found of a row's publisher to publishers.jsonl, or, where it says `held`, that the text its batch showed serves this account too."""
    with open(c.d / "publishers.jsonl", "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        records = [json.loads(l) for l in f]
        p = held(records, r, acc) if public == "held" else {"researched": today, "public": public}
        if not p or p["public"] not in batch and public == "held":
            raise ValueError("it says `held`, and its batch showed no research, or other than is held now")
        p = {"name": r["source_name"], "account": acc, "researched": p["researched"], "public": p["public"]}
        if p not in records and (acc or public != "held"):
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    return p


def background(p, notes=""):
    return f"### Public\n\nResearched {p['researched']}.\n\n{p['public']}" + (f"\n\n### Researcher notes\n\n{notes}" if notes else "")


def edit_description(c, i, change):
    """Rewrite a listing file's closing lines through change(list) -> list; the rest of the file as it was."""
    p = c.listing_path(i)
    text = p.read_text()
    m = re.search(r"^## Listing description\n", text, re.M)
    nxt = re.search(AFTER, text[m.end():], re.M)
    end = m.end() + (nxt.start() if nxt else len(text) - m.end())
    desc, closing = description(text)
    new = "\n".join(desc).rstrip("\n") + "\n" + ("\n" + "\n".join(change(closing)) + "\n" if change(closing) else "") + ("\n" if nxt else "")
    rewrite(p, text[:m.end()] + "\n" + new + text[end:])


def closing_lines(c, row, removed=None, estimated="", values=None, note=""):
    out = [f"Removed by {removed[0]}: {removed[1]}"] if removed else []
    for item in filter(None, (x.strip() for x in estimated.split(" ; "))):
        col, _, basis = item.partition(": ")
        out.append(f"Estimated {col} {(values or {}).get(col) or row.get(col, '')}: {basis}")
    if note.strip():
        out.append(f"Reader's note: {note.strip()}")
    if c.is_copy(row):
        out.append(f"Read as a copy at {row['url']}.")
    return out


def write_listing(c, row, pg, text, closing):
    """The listing file, with the page's text as its listing description; none is written over one that exists."""
    q = lambda v: json.dumps(v, ensure_ascii=False)
    head = f"---\nid: {row['id']}\nsource_name: {q(row['source_name'])}\ntitle: {q(row['title'])}\nurl: {q(row['url'])}\nfetched: {pg['fetched']}\nfetch_method: {pg['by']}\n---\n"
    body = f"{head}\n## Listing description\n\n{text}\n" + "".join(f"\n{l}" for l in closing) + ("\n" if closing else "")
    p = c.listing_path(row["id"])
    p.parent.mkdir(exist_ok=True)
    tmp = p.with_name(f".{p.name}.{os.getpid()}")
    tmp.write_text(body)
    try:
        os.link(tmp, p)
        return True
    except FileExistsError:
        return False
    finally:
        tmp.unlink()


# ---- the read conditions, by program

_res = {}


def holds_one_of(cond, text):
    """Whether the text holds one of the condition's words, as the methodology says words are matched."""
    if cond["id"] not in _res:
        terms = [str(t) for t in cond["text_holds_one_of"]]
        _res[cond["id"]] = [re.compile(f"(?<!{EDGE})(?:" + "|".join(r"[\s-]+".join(re.escape(w) for w in t.split(" ")) for t in g) + f")(?!{EDGE})", f)
                            for g, f in ((sorted(t for t in terms if t != t.lower()), 0), (sorted(t for t in terms if t == t.lower()), re.I)) if g]
    return any(r.search(text) for r in _res[cond["id"]])


def failing_read(c, text):
    return next((x for x in c.reading("read") if x.get("text_holds_one_of") is not None and not holds_one_of(x, text)), None)


def settle_read(c, rows):
    """Remove by program every row (Found, with a page saved) that fails a `read` condition; the rows left."""
    left, stmts, plan = [], [], {}
    for r in rows:
        pg = page(c, r["id"])
        text = "\n".join(pg["lines"][pg["start"]:])
        cond = failing_read(c, text)
        if cond:
            stmts.append(update(r, {"removed_by": cond["id"]}))
            plan[r["id"]] = (r, pg, text, cond)
        else:
            left.append(r)
    done = 0
    for i, ok in write_rows(c.d, stmts):
        r, pg, text, cond = plan[i]
        if ok:
            reason = f"the text holds none of the {len(cond['text_holds_one_of'])} words the condition lists"
            write_listing(c, {**r, "removed_by": cond["id"]}, pg, text, closing_lines(c, r, (cond["id"], reason)))
            done += 1
        else:
            print(f"{i}: the row changed meanwhile; its read condition is not applied and it is left out of the batches", file=sys.stderr)
    if plan:
        print(f"read conditions: {done} of {len(plan)} failing pages removed by program", file=sys.stderr)
    return left


# ---- the input file

def entries(c, texts):
    """The configuration's `other` entries and the applicant profile's entries that the texts name: from a YAML profile the mappings with an `id`, as YAML; from a Markdown one the sections whose heading the texts name."""
    word = lambda n, t: re.search(rf"(?<!\w){re.escape(str(n))}(?!\w)", t)
    other = {k: v for k, v in (c.cfg.get("other") or {}).items() if word(k, texts)}
    texts += yaml.safe_dump(other, allow_unicode=True)
    out = []

    def walk(node, name):
        if isinstance(node, dict) and isinstance(node.get("id"), str) and word(node["id"], texts):
            out.append(f"### {name}: {node['id']}\n\n{yml(node)}")
        elif isinstance(node, dict):
            for v in node.values():
                walk(v, name)
        elif isinstance(node, list):
            for v in node:
                walk(v, name)
    for rel in c.cfg.get("applicant_profile") or []:
        p = (c.d / rel)
        if p.suffix in (".yaml", ".yml") and p.exists():
            walk(yaml.safe_load(p.read_text()), rel)
        elif p.suffix == ".md" and p.exists():
            out += [f"### {rel}: {h}\n\n{body}" for h, body in md_sections(p.read_text(), lambda h: word(h, texts))]
    return other, out


def md_sections(text, named):
    """(heading, text) of each section of a Markdown profile whose heading `named` accepts, from its heading to the next heading of the
    same or a higher level; a section inside one already taken is not taken again."""
    lines, out, end, fence = text.split("\n"), [], -1, False
    for n, l in enumerate(lines):
        fence ^= l.startswith("```")
        m = None if fence else re.match(r"(#+)\s+(.*?)\s*#*$", l)
        if m and n >= end and named(m[2]):
            end = next((k for k in range(n + 1, len(lines)) if (h := re.match(r"(#+)\s", lines[k])) and len(h[1]) <= len(m[1])), len(lines))
            out.append((m[2], "\n".join(lines[n:end]).rstrip()))
    return out


def yml(x):
    return "```yaml\n" + yaml.safe_dump(x, allow_unicode=True, sort_keys=False, width=100).rstrip() + "\n```"


def section(title, body):
    return f"## {title}\n\n{body.strip()}\n"


def known(c):
    f = PIPE / "knowledge" / f"{c.kind}.md"
    return [section("What is known of this kind of listing", f.read_text())] if f.exists() else []


def settling():
    t = (PIPE / "confinement" / "shared" / "settling-conditions.md").read_text()
    return section(t.split("\n")[0].lstrip("# "), "\n".join(t.split("\n")[1:]))


def columns_item(c):
    core = (PIPE / "specs" / "registry.md").read_text()
    core = core[core.index("## Core columns"):core.index("## The kind's columns")].replace("## Core columns", "").strip()
    spec = PIPE / "specs" / f"{c.kind}.md"
    return section("The core columns", core) + "\n" + section("The kind's columns", spec.read_text() if spec.exists() else yml(c.cfg.get("columns")))


def conditions_items(c, handed):
    texts = yaml.safe_dump(handed, allow_unicode=True)
    other, prof = entries(c, texts)
    out = [section("The conditions to settle", yml(handed))]
    if other:
        out.append(section("Entries of the configuration's `other` that the conditions name", yml(other)))
    if prof:
        out.append(section("Applicant profile entries that the conditions name", "\n\n".join(prof)))
    return out


def block(key, kind, row, cols, body=None, copy=False):
    lines = [f"### {key}", f"Text: {kind}"] + (["Copy: found at a source that republishes listings published elsewhere"] if copy else [])
    lines += [f"{k}: {esc(row[k])}" for k in cols if row.get(k, "").strip()]
    return "\n".join(lines + ([""] + [body] if body is not None else []))


def emit(c, job, model, preface, blocks, header, max_n, max_c, limit):
    """Write the batches of `blocks` [(key, text)] and print each one's path; max_n is None where the characters alone end a batch."""
    prompt = (PIPE / "confinement" / job / "prompt.md").read_text().rstrip("\n").split("\n")
    made, cur, size, stamp = 0, [], 0, time.strftime("%Y%m%d-%H%M%S")
    groups = []
    for b in blocks:
        if cur and ((max_n and len(cur) >= max_n) or size + len(b[1]) > max_c):
            groups.append(cur)
            cur, size = [], 0
        cur.append(b)
        size += len(b[1])
    groups += [cur] * bool(cur)
    for g in groups[:limit or None]:
        n = 1
        while True:
            path = c.d / "data" / "batches" / f"{job}-{stamp}-{n}.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                open(path, "x").close()
                break
            except FileExistsError:
                n += 1
        result = path.with_suffix(".jsonl")
        text = "\n".join(prompt[:-1]).rstrip() + "\n\n" + "\n".join(preface) + "\n## The listings\n\n" + "\n\n".join(t for _, t in g) + "\n"
        if header:
            text += f"\n## Your result file\n\n{", ".join(header)}\n"
        path.write_text(text + "\n" + prompt[-1].replace("{RESULT}", str(result)) + "\n")
        print(f"{path}\t{model}\t{len(g)} listings")
        made += 1
    print(f"{len(blocks)} listings drawn into {len(groups)} batches; {made} written" + ("" if made == len(groups) else ", the rest left to be drawn again"))


# ---- prepare

def prepare(c, a):
    job, (sweep, kind) = a.job, c.sweep_columns()
    max_n, max_c = a.max_listings or MAX_LISTINGS, a.max_chars or MAX_CHARS
    cols = sweep + ["removed_by"]
    if job == "condition-checker":
        if sum([bool(a.finds), a.opened, bool(a.again)]) != 1:
            sys.exit("condition-checker takes one of --finds FILE, --opened, --again IDS")
        header = ["key", "removed_by", "words", "lines", "note"]
        pre = [settling()] + conditions_items(c, c.reading()) + known(c)
        if a.finds:
            fh, finds = read_tsv(a.finds)
            random.shuffle(finds)
            show = [x for x in fh if x not in ("search", "key", "page")]
            items = [(f["key"], block(f["key"], "result line", f, show, copy=f.get("source", "").split(",")[0].strip() in c.copies)) for f in finds]
            emit(c, job, "opus", pre, items, header, None, max_c, a.batches)
        elif a.opened:
            rows = settle_read(c, found_with_page(c))
            items = [(r["id"], block(r["id"], "opened listing", r, cols, numbered(page(c, r["id"])), c.is_copy(r))) for r in rows]
            emit(c, job, c.pre or "(score.pre_reading names none)", pre, items, header, max_n, max_c, a.batches)
        else:
            again(c, a, cols, header, max_n, max_c)
    elif job == "reader":
        if c.pre and not a.after:
            sys.exit(f"score.pre_reading names {c.pre}: give the first reading's result file with --after FILE")
        rows = found_with_page(c)
        if a.after:
            stood = {l["key"] for f in a.after for l in reg.read_jsonl(f)[0] if not l.get("removed_by", "").strip()}
            rows = [r for r in rows if r["id"] in stood]
        rows = settle_read(c, rows)
        header = ["key", "page", "lines", *SEVEN, *[x for x in kind if x in sweep], "limit", "removed_by", "words", "estimated", "note"]
        field = [x for st, x in c.conds if st == "score" and x.get("field")]
        pre = ([settling()] + conditions_items(c, c.reading()) + [section("Conditions a program settles", yml(field)), columns_item(c),
               section("Values, currency and units", yml({k: c.cfg[k] for k in ("values", "currency", "units") if k in c.cfg}))] + known(c))
        items = [(r["id"], block(r["id"], "opened listing", r, cols, numbered(page(c, r["id"])), c.is_copy(r))) for r in rows]
        emit(c, job, "sonnet", pre, items, header, max_n, max_c, a.batches)
    else:
        rows = [r for r in c.rows if r["alive"] != "no" and not r["removed_by"] and r["submission_route"].strip() and c.listing_path(r["id"]).exists()]
        random.shuffle(rows)
        researched = lambda r: BACKGROUND in read_listing(c, r["id"])
        shown = lambda r: "\n\n".join(x for x in parts(read_listing(c, r["id"]).split("---\n", 2)[-1]) if not x.startswith("## Fit"))
        if job == "researcher":
            header = ["key", "row", "source_account", "public", "notes", "removed_by", "words", "others", "note"]
            cols = c.written_by("Sweep", "Investigate")
            by, items, drawn, count, file = {}, [], set(), {"filled": 0, "waiting": 0}, c.d / "publishers.jsonl"
            for p in map(json.loads, open(file) if file.exists() else []):
                by.setdefault(enter.publisher(p["name"]), []).append(p)
            for r in (r for r in rows if not researched(r)):
                own, acc = enter.publisher(r["source_name"]), account(c, r)
                p = held(by.get(own, []), r, acc)
                if p and p["account"] == acc != "":
                    put_section(c, r["id"], "Source background", background(p))
                    count["filled"] += 1
                elif (key := acc if p else own) and key in drawn:
                    count["waiting"] += 1
                else:
                    drawn.add(key)
                    items.append((r["id"], block(r["id"], "listing file", r, cols, shown(r) + (f"\n\n{BACKGROUND}\n\n{background(p)}" if p else ""), c.is_copy(r))))
            print("{filled} listings given what is held of their publisher; {waiting} wait for the research of another listing of theirs".format(**count), file=sys.stderr)
            srcs = yml([{"name": s["name"], **({"republishes": True} if s.get("republishes") else {})} for s in c.cfg.get("sources") or []])
            pre = ([settling()] + conditions_items(c, [x for st, x in c.conds if st == "score"]) + [section("The sources", srcs), columns_item(c)] + known(c))
        else:
            header, cols = ["key", "judged", "notes", "model", "note"], c.written_by("Sweep", "Investigate") + ["value", "judge"]
            items = [(r["id"], block(r["id"], "listing file", {**r, "judge": ", ".join(j)}, cols, shown(r), c.is_copy(r))) for r in rows if (j := to_judge(c, r, a.fill)) and researched(r)]
            weighs, tags, other = (c.cfg.get("value") or {}).get("weighs"), (c.cfg.get("chance") or {}).get("tags"), c.cfg.get("other") or {}
            prof = entries(c, yaml.safe_dump([weighs, tags, other], allow_unicode=True))[1]
            paths = "\n".join(f"- {(c.d / p).resolve()}" for p in c.cfg.get("applicant_profile") or [])
            pre = [section("What the applicant weighs", yml(weighs)), section("The chance tags", yml(tags)), section("Other choices of the configuration", yml(other)),
                   section("Currency, rates and units", yml({k: c.cfg[k] for k in ("currency", "rates", "units") if k in c.cfg})),
                   section("Applicant profile", paths + ("\n\n" + "\n\n".join(prof) if prof else ""))]
        emit(c, job, "sonnet", pre, items, header, a.size or SIZE, 10 ** 9, a.batches)


def to_judge(c, r, fill):
    """What there is to judge of a researched row: each thing weighed whose place is empty, and `chance` where `chance_base` is. Of a row
    judged already, only with `fill`, and where it could still be shortlisted: the empty places of the things the applicant has agreed to."""
    places, weighs = r["value"].split(","), (c.cfg.get("value") or {}).get("weighs") or []
    empty = [w["name"] for n, w in enumerate(weighs) if not w.get("retired") and not "".join(places[n:n + 1]).strip()]
    if not r["chance_base"].strip():
        return empty + ["chance"]
    agreed = [x for x in empty if x not in (c.cfg.get("unconfirmed") or [])]
    if not fill or not agreed:
        return []
    try:
        chance = min(95, int(float(r["chance_base"]) * (c.cfg.get("chance") or {}).get("factor", 1) ** len([t for t in r["chance_tags"].split(",") if t.strip()]) + 0.5))
    except ValueError:
        return []
    floors = [x["floor"] for x in (c.cfg.get("shortlist") or {}).get("conditions") or [] if x.get("field") == "chance" and isinstance(x.get("floor"), (int, float))]
    return agreed if all(chance >= f for f in floors) else []


def found_with_page(c):
    rows = [r for r in c.rows if not r["removed_by"] and r["alive"] != "no" and c.has_page(r["id"]) and not r["submission_route"].strip()]
    random.shuffle(rows)
    return rows


def again(c, a, cols, header, max_n, max_c):
    """Settle conditions again: the named `read` ones by program on the listing descriptions; the rows that stand go to the condition
    checker with the reading conditions from the first named one on."""
    named = [x.strip() for x in a.again.split(",") if x.strip()]
    if bad := [n for n in named if n not in [x["id"] for _, x in c.conds]]:
        sys.exit(f"no condition of the configuration is named {', '.join(bad)}")
    order = [x["id"] for st, x in c.conds if st == "read" or not x.get("field")]
    if not (named := [n for n in named if n in order]):
        sys.exit("a condition on a column's value is settled by conditions.py, not by reading")
    handed = [x for x in c.reading() if x["id"] in order[min(order.index(n) for n in named):]]
    read_named = [x for x in c.reading("read") if x["id"] in named]
    live = [r for r in c.rows if r["alive"] != "no" and (not r["removed_by"] or r["removed_by"] in named)]
    random.shuffle(live)
    desc, lines, stmts, plan = [], [], [], {}
    for r in live:
        text = read_listing(c, r["id"])
        if text is None:
            lines.append(r)
            continue
        fails = next((x for x in read_named if not holds_one_of(x, "\n".join(description(text)[0]))), None)
        if fails and not r["removed_by"]:
            stmts.append(update(r, {"removed_by": fails["id"]}))
            plan[r["id"]] = (fails, "the text holds none of the words the condition lists")
        elif not fails:
            desc.append(r)
    for i, ok in write_rows(c.d, stmts):
        if ok:
            edit_description(c, i, lambda cl, f=plan[i]: [f"Removed by {f[0]['id']}: {f[1]}"] + [x for x in cl if not x.startswith("Removed by ")])
    print(f"read conditions: {len(plan)} descriptions fail one and were removed by program", file=sys.stderr)
    pre = [settling()] + conditions_items(c, handed) + known(c)
    mk = lambda r, kind, body: (r["id"], block(r["id"], kind, r, cols, body, c.is_copy(r)))
    emit(c, "condition-checker", "sonnet", pre, [mk(r, "listing description", "\n".join(description(read_listing(c, r["id"]))[0]).rstrip()) for r in desc], header, max_n, max_c, a.batches)
    emit(c, "condition-checker", "opus", pre, [mk(r, "result line", None) for r in lines], header, None, max_c, a.batches)


# ---- apply

def parse_input(path):
    """{key: {text, copy, row}} of an input file: the text kind, whether it is a copy, and the columns the batch showed."""
    lines = Path(path).read_text().split("\n")
    end = max((n for n, l in enumerate(lines) if l == "## Your result file"), default=len(lines))
    out, i = {}, lines.index("## The listings") + 1
    while i < end:
        if lines[i].startswith("### ") and lines[i + 1].startswith("Text: "):
            key, b, i = lines[i][4:], {"text": lines[i + 1][6:], "copy": False, "row": {}}, i + 2
            while i < end and lines[i] != "":
                if lines[i].startswith("Copy: "):
                    b["copy"] = True
                else:
                    k, _, v = lines[i].partition(": ")
                    b["row"][k] = unesc(v)
                i += 1
            out[key] = b
        i += 1
    return out


def drop_page(c, i):
    for e in ("md", "json"):
        (c.d / "data" / "pages" / f"{i}.{e}").unlink(missing_ok=True)


def apply(c, a):
    inp = Path(a.result).with_suffix(".md")
    if not inp.exists():
        sys.exit(f"apply takes a result file with its input file beside it; there is no {inp}")
    blocks, (got, bad) = parse_input(inp), reg.read_jsonl(a.result)
    sweep, kind = c.sweep_columns()
    fill = SEVEN + [x for x in kind if x in sweep]
    now, count, left, notes, stmts, after = {r["id"]: r for r in c.rows}, {}, [], [], [], {}
    for l in got:
        key = l["key"]
        if key not in blocks:
            count["ignored: key not in the batch"] = count.get("ignored: key not in the batch", 0) + 1
            continue
        b = blocks[key]
        row = {"id": key, **b["row"]}
        if l.get("note", "").strip():
            notes.append(f"{key}\t{l['note'].strip()}")
        pg = page(c, key) if b["text"] == "opened listing" else None
        try:
            if key not in now:
                label, sets, then = "find: entered by enter.py, which reads this file", None, None
            elif b["text"] == "opened listing" and pg is None:
                raise ValueError("its page is no longer saved")
            elif a.job == "condition-checker":
                label, sets, then = checker(c, row, b, l, pg)
            elif a.job == "reader":
                label, sets, then = reader(c, row, b, l, fill, pg)
            elif a.job == "researcher":
                notes += [f"{key}\tanother open listing of its publisher: " + " | ".join(one_line(x.get(k, "")) for k in ("url", "title", "source_name")) for x in json.loads(l.get("others") or "[]")]
                label, sets, then = researcher(c, row, l, notes, inp.read_text())
            else:
                label, sets, then = scorer(c, row, now[key], l)
        except (ValueError, AttributeError, KeyError, TypeError) as e:
            left.append(f"{key}: {e}")
            continue
        count[label] = count.get(label, 0) + 1
        if sets is not None:
            stmts.append(update(row, sets, also=() if sets else ("url", "source", "notes_sweep")))
            after[key] = (label, then)
    for key, ok in write_rows(c.d, stmts):
        label, then = after[key]
        if ok:
            then and then()
        else:
            count[label] -= 1
            left.append(f"{key}: the row changed meanwhile; what was prepared for it is dropped")
    if missing := [k for k in blocks if k not in {l["key"] for l in got}]:
        count["no line: left as it was"] = len(missing)
        left.append("no line in the result file for: " + ", ".join(missing))
    left += bad
    for k, v in sorted(count.items()):
        print(f"{v}\t{k}")
    for kind_, items in (("left", left), ("note", notes)):
        for x in items:
            print(f"{kind_}\t{x}")
    out = subprocess.run([sys.executable, str(HERE / "conditions.py"), str(c.d)], capture_output=True, text=True)
    print("conditions.py:", out.stdout.strip().split("\n")[-1], out.stderr.strip())


def one_line(v):
    return re.sub(r"[\t\r\n]+", " ", str(v).strip())


def removal(c, l):
    """The condition a result line removes its listing by, or none."""
    removed = l.get("removed_by", "").strip()
    if removed and removed not in [x["id"] for _, x in c.conds]:
        raise ValueError(f"removed_by {removed!r} is no condition of the configuration")
    return removed


def close(c, i, removed, words):
    """Make a listing file's closing line name the condition that removes the listing, or drop the line where none does."""
    edit_description(c, i, lambda cl: ([f"Removed by {removed}: {words}"] if removed else []) + [x for x in cl if not x.startswith("Removed by ")])


def checker(c, row, b, l, pg):
    removed, words, old = removal(c, l), l.get("words", "").strip(), row.get("removed_by", "")
    if b["text"] == "opened listing":
        if not removed:
            return "stands", None, None
        text = pick(l.get("lines", ""), pg)
        return "removed", {"removed_by": removed}, lambda: write_listing(c, {**row, "removed_by": removed}, pg, text, closing_lines(c, row, (removed, words)))
    if removed == old:
        return "unchanged", None, None
    sets, path = {"removed_by": removed}, c.listing_path(row["id"])
    if removed and not path.exists():   # a row with no listing file keeps the words in its own notes
        sets["notes_sweep"] = "; ".join(x for x in (row.get("notes_sweep"), f"{today} removed by {removed}: {words}") if x)
    return ("removed" if removed else "cleared"), sets, lambda: path.exists() and close(c, row["id"], removed, words)


def reader(c, row, b, l, fill, pg):
    verdict = l.get("page", "").strip()
    if verdict == "closed":
        return "closed", {"alive": "no"}, None
    if verdict == "not a listing":
        return "not a listing: row taken out, page deleted", {}, lambda: drop_page(c, row["id"])
    if verdict == "not the listing":
        words = one_line(l.get("words", ""))
        return "not the listing: page deleted", {"notes_sweep": "; ".join(x for x in (row.get("notes_sweep"), f"{today} page was not the listing: {words}") if x)}, lambda: drop_page(c, row["id"])
    if verdict != "listing":
        raise ValueError(f"page is {verdict!r}, none of listing, closed, not a listing, not the listing")
    sets = {"submission_route": "other", **{k: one_line(l[k]) for k in fill if l.get(k, "").strip()}}   # filled, it marks the listing as read
    sets["alive"] = "unverified" if b["copy"] else "yes"
    removed = removal(c, l)
    if removed:
        sets["removed_by"] = removed
    text, lim = pick(l.get("lines", ""), pg), l.get("limit", "").strip()
    m = re.fullmatch(r'(\d+)/(\d+) (".*")', lim)
    if lim and not m:
        raise ValueError(f"limit {lim!r} is not `number/days \"words\"`")

    def then():
        now = {**row, **sets}
        c.listing_path(row["id"]).unlink(missing_ok=True)   # one left by a condition that removed the listing unread
        write_listing(c, now, pg, text, closing_lines(c, now, (removed, l.get("words", "").strip()) if removed else None, l.get("estimated", ""), l, l.get("note", "")))
        if m:
            add_limit(c, now, m[1], m[2], f"{m[3]} (listing {row['id']}, {row['url']}; read {today})")
    return "listing read", sets, then


def researcher(c, row, l, notes, batch):
    changes, removed, public = {k: one_line(v) for k, v in json.loads(l.get("row") or "{}").items()}, removal(c, l), l.get("public", "").strip()
    if BACKGROUND in read_listing(c, row["id"]):
        raise ValueError("another run has researched it meanwhile")
    if wrong := [k for k in changes if k not in c.written_by("Sweep", "Investigate")]:
        raise ValueError(f"research writes no column {', '.join(wrong)}")
    now = {**row, **changes}
    p = hold(c, now, public, "" if removed else account(c, now), batch) if public else None
    if changes.get("url", row["url"]) != row["url"]:
        other, doubt = enter.Identity(c.cfg, [r for r in c.rows if r["id"] != row["id"]]).find({**row, **changes})
        if other:
            raise ValueError(f"its original is the listing row {other} holds; the runner makes the two rows one")
        if doubt:
            notes.append(f"{row['id']}\tits original may be a listing the registry holds: {doubt}")
    sets = {"alive": row.get("alive", ""), **changes, **({"removed_by": removed} if removed else {})}
    if removed:
        return "removed", sets, lambda: close(c, row["id"], removed, l.get("words", "").strip())
    if sets["alive"] == "no":
        return "closed", sets, None
    if not public:
        raise ValueError("its line says nothing of the publisher")
    return "researched", sets, lambda: put_section(c, row["id"], "Source background", background(p, l.get("notes", "").strip()), source_account=one_line(l.get("source_account", "")))


def scorer(c, row, now, l):
    """The judgements as the row's columns. The Fit section is written here, ahead of the row, since `chance_base` puts the row in its next state."""
    weighs, tags = (c.cfg.get("value") or {}).get("weighs") or [], (c.cfg.get("chance") or {}).get("tags") or {}
    asked = [x for j in row["judge"].split(", ") for x in (CHANCE if j == "chance" else [j])]
    got, chance = json.loads(l.get("judged") or "{}"), "chance_base" in asked
    if any(now[k] != row.get(k, "") for k in ("alive", "removed_by", "value")) or (chance and now["chance_base"].strip()):
        raise ValueError("the row changed meanwhile; what was prepared for it is dropped")
    if absent := [x for x in asked if x not in got]:
        raise ValueError(f"no judgement given on {', '.join(absent)}")
    figure = {x: "" if str(got[x]["figure"]).strip().lower() == "none" else one_line(got[x]["figure"]) for x in asked}
    places = (now["value"].split(",") + [""] * len(weighs))[:len(weighs)]
    for n, w in enumerate(weighs):
        if w["name"] in asked:
            on = [str(k) for k in w["scale"] if float(k) == float(figure[w["name"]])]
            if not on:
                raise ValueError(f"{w['name']} {figure[w['name']]} is not on its scale")
            places[n] = figure[w["name"]] = on[0]
    sets = {"value": ",".join(places)}
    if chance:
        given = [t.strip() for t in figure["chance_tags"].split(",") if t.strip()]
        if not 0 <= int(figure["chance_base"]) <= 100 or any(t not in tags for t in given):
            raise ValueError(f"chance_base {figure['chance_base']} is not from 0 to 100, or one of the tags {given} is not the campaign's")
        sets |= {"chance_base": figure["chance_base"], "chance_tags": ",".join(given), "unmet_requirements": figure["unmet_requirements"], "notes_fit": one_line(l.get("notes", ""))}
    old = next((x for x in parts(read_listing(c, row["id"])) if x.startswith("## Fit")), "")
    kept = {cells[1].strip(" `"): line for line in old.split("\n") if len(cells := line.split("|")) > 4}
    names, cell = [w["name"] for w in weighs] + list(CHANCE), lambda v: one_line(v).replace("|", "\\|")
    held = {w["name"]: p for w, p in zip(weighs, places)}
    table = [f"| {x} | {cell(figure[x]) or 'none'} | {cell(got[x].get('why', ''))} |" if x in asked else kept.get(x) or (held.get(x) and f"| {x} | {held[x]} | |") for x in names]
    by = [x for x in old.split("\n") if x.startswith("> ") and any(x not in asked and x in kept for x in names)] + [f"> Scored by {one_line(l.get('model', ''))} ({today}). Subject to audit."]
    notes = [] if chance else [old.partition("### Notes")[2].strip()]
    put_section(c, row["id"], "Fit", "\n".join([*by, "", "| Judged | Figure | Rationale |", "|---|---|---|", *filter(None, table), "", "### Notes", ""]) + "\n\n".join([*filter(None, notes), l.get("notes", "").strip()]), scored_by=one_line(l.get("model", "")))
    row |= {k: now[k] for k in sets}
    return "judged", sets, None


def add_limit(c, row, n, days, stated):
    """One row of the kind's limits file, by column name, under the file's lock; none where the party already has that limit."""
    spec = PIPE / "specs" / f"{c.kind}.md"
    name = re.search(r"`([\w-]*limits\.tsv)`", spec.read_text()) if spec.exists() else None
    if not name:
        print(f"{row['id']}: the kind's spec names no limits file; the limit {n}/{days} is not recorded", file=sys.stderr)
        return
    path = c.d / name[1]
    path.touch()
    with open(path, "r+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        text = f.read()
        head = text.split("\n")[0].split("\t") if text else ["on_behalf_of", "limit", "days", "stated"]
        party, new = row["on_behalf_of"].strip(), None
        have = [dict(zip(head, x.split("\t"))) for x in text.split("\n")[1:] if x]
        if not any(h.get("on_behalf_of", "").lower() == party.lower() and h.get("limit") == n and h.get("days") == days for h in have):
            new = dict(on_behalf_of=party, limit=n, days=days, stated=stated)
            f.write(("" if text else "\t".join(head) + "\n") + ("\n" * (text != "" and not text.endswith("\n"))) + "\t".join(new.get(h, "") for h in head) + "\n")


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("campaign")
    sub = p.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("prepare")
    pr.add_argument("job", choices=["condition-checker", "reader", "researcher", "scorer"])
    pr.add_argument("--ids")
    pr.add_argument("--finds")
    pr.add_argument("--opened", action="store_true")
    pr.add_argument("--again")
    pr.add_argument("--after", action="append")
    pr.add_argument("--fill", action="store_true")
    pr.add_argument("--size", type=int)
    pr.add_argument("--batches", type=int)
    pr.add_argument("--max-listings", type=int)
    pr.add_argument("--max-chars", type=int)
    ap = sub.add_parser("apply")
    ap.add_argument("job", choices=["condition-checker", "reader", "researcher", "scorer"])
    ap.add_argument("result")
    a = p.parse_args()
    c = Campaign(a.campaign)
    if a.cmd == "prepare" and a.ids:
        named = set(Path(a.ids).read_text().split())
        c.rows = [r for r in c.rows if r["id"] in named]
    prepare(c, a) if a.cmd == "prepare" else apply(c, a)


if __name__ == "__main__":
    main()
