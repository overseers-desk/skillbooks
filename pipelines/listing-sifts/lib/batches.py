#!/usr/bin/env python3
"""Prepare the input of a SIFTS job's agents and write back what they return (specs/batches.md).

Usage: batches.py <campaign-directory> prepare condition-checker (--finds FILE | --again ID[,ID...]) [limits]
       batches.py <campaign-directory> prepare reader [limits]
       batches.py <campaign-directory> prepare researcher [--size N] [limits]
       batches.py <campaign-directory> prepare scorer [--fill | --redo] [--size N] [limits]
       batches.py <campaign-directory> prepare fit-judge [--redo] [--stars-from N] [--size N] [limits]
       batches.py <campaign-directory> prepare submitter --device ID [--ids J1[,J2]]
       batches.py <campaign-directory> apply JOB [--redo] RESULT-FILE...
limits: --ids FILE (draw only from the rows whose ids the file lists), --batches N (stop after N batches), and for the condition
checker, the reader and the fit judge --max-chars N, for the first two also --max-listings N.
--redo draws the rows the job has judged already too, and lets `apply` put the new judgement in place of the one a row holds.
--stars-from draws the rows from that many stars up, in place of those whose stars the shortlist's conditions let through.
--fill asks the scorer the empty places bin/states.sql's `fill` names.
For the submitter `prepare` draws one listing, the first on the ranking whose state is submittable and that is not drawn, for the browser on
the device named, and prints its row and what else of its party was sent, held or tried (the methodology, Submit). --ids, the ids or a file
of them, names what to send, each drawn where its state is submittable.
`prepare` draws the rows in random order, settles the `read` conditions on each saved page by program, writes an input file for each batch
(where: specs/batches.md) and prints its path, the model its job takes and its size. `apply` reads the result files and the input file beside each,
changes the registry through registry.py (one write for them all; each change restates the row as the batch held it, and a row that
changed meanwhile is left alone), publishing descriptions and Fit sections under that lock before their rows. It then runs conditions.py. For the condition checker it names each listing
whose condition changed, with the words that settled it. Where the configuration names a `repository`, what either wrote of the campaign's
record is committed and pushed, and `apply` says whether the remote holds it.
Written for the runs of transition.py, which calls both and the agents between them; by hand it is for a condition judged again
(--again), --fill, --redo, and the submitter.
"""
import argparse, functools, itertools, json, os, random, re, subprocess, sys, time
from pathlib import Path
from typing import Callable, NamedTuple, Optional

import yaml

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
MAX_LISTINGS = 50    # a batch of the condition checker or the reader: the reading batches of 7 December held 50 listings
CHARS = {"condition-checker": 100000, "reader": 170000, "fit-judge": 85000}   # where a job's batch ends when the runner names no limit; the figures a campaign's runs by hand used, which nothing measured sets
SIZE = 5             # a researcher's or scorer's batch, where the runner names none; a default
FIT_SIZE = 40        # a fit judge's batch, where the runner names no size; a default
sys.path.insert(0, str(HERE))
import enter
from conditions import REPEAT, conditions, reading, removable
import registry as reg
import states

PAGE_COLUMNS = ["title", "source_name", "on_behalf_of", "date_posted", "location", "route"]
CHANGED = "the row changed meanwhile; what was prepared for it is dropped"
UNSETTLED = "it repeats a listing, and is left as it was: it or the row that would stand changed meanwhile"
SCORED, FITTED = "> Scored by ", "> Fit judged "   # how the lines of a Fit section that say who judged begin
BACKGROUND = "## Source background"
AFTER = r"^## (Source background|Fit)\s*$"   # the sections that follow the listing description; the description itself may hold headings of its own
CLOSING = re.compile(r"(Removed by |Estimated |Reader's note: |Read as a (?:republished )?copy at )")
UNSPACED = "฀-໿က-႟ក-៿぀-ヿ㐀-䶿一-鿿豈-﫿"  # scripts that do not separate words by spaces
EDGE = f"(?!(?:[{UNSPACED}]))[^\\W_]"
today = time.strftime("%Y-%m-%d")


# ---- the registry, the configuration, the files

class Campaign:
    def __init__(self, directory):
        self.d, self.cfg, self.header, self.rows = enter.load(directory)
        self.kind = self.cfg.get("kind")
        self.ident, name = enter.Identity(self.cfg, []), enter.publisher
        both = [(set(name(r["source_name"])), set(name(r["on_behalf_of"]))) for r in self.rows if r["on_behalf_of"] not in ("", r["source_name"])]
        self.acting = {tuple(sorted(a)) for a, b in both if not a <= b and not b <= a}   # a longer spelling of a name is the same publisher
        self.copies = enter.republishers(self.cfg)
        self.conds = removable(self.cfg)
        self.gained = {}   # {id: what a row gained from its repeats earlier in this write}, which a later statement on it restates

    @functools.cached_property
    def withheld(self):
        return reg.withheld(self.d, self.cfg)

    @functools.cached_property
    def by(self):
        return {r["id"]: r for r in self.rows}

    @functools.cached_property
    def index(self):
        """The rows by each way a listing is known, without those that repeat another's listing."""
        return enter.Identity(self.cfg, [r for r in self.rows if r["removed_by"] != REPEAT], self.d)

    @functools.cached_property
    def live(self):
        """The live rows alone, by each way a listing is known."""
        return enter.Identity(self.cfg, [r for r in self.rows if enter.live(r)], self.d)

    @functools.cached_property
    def of(self):
        """Each listing's `rows` line of bin/states.sql (states.rows); asked once, and not while the registry's lock is held."""
        return states.rows(self.d)

    @functools.cached_property
    def written(self):
        """id -> text of each listing whose submission is written."""
        return {i: x["text"] for i, x in self.of.items() if x["text"]}

    @functools.cached_property
    def drawn(self):
        """The ids of the listings drawn for a submitter with no outcome recorded."""
        return {i for i, x in self.of.items() if x["drawn"] == "1"}

    def locked(self):
        """For a `with`: the registry's lock, which is that of every file of the campaign's record (registry.locked)."""
        return reg.locked(self.d / "registry.tsv")

    def is_copy(self, row):
        return enter.first_source(row["source"]) in self.copies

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


# ---- pages and listing files

def listing_path(d, i):
    return Path(d) / "listings" / f"{i}.md"


def page(c, i):
    """The saved page as numbered text: {lines, start (index of the first line after the head), fetched, by}, or None. A page saved as
    JSON is written out first, each field under its name."""
    saved = next((p for p in enter.page_files(c.d, i) if p.is_file()), None)
    if saved is None:
        return None
    if ".md" in saved.suffixes:
        lines = enter.capture(saved).split("\n")
    else:
        obj = json.loads(enter.capture(saved))
        lines = [f"fetched: {obj.get('fetched') or time.strftime('%Y-%m-%d', time.localtime(saved.stat().st_mtime))}", f"fetched_by: {obj.get('fetched_by') or 'skill'}"]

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


def researched(text):
    """Whether a listing file's text holds its publisher's research."""
    return BACKGROUND in text


def read_listing(c, i):
    p = listing_path(c.d, i)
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
    with c.locked():
        write_section(c, i, title, body, **front)


def write_section(c, i, title, body, **front):
    """Replace a section while the caller holds the registry lock."""
    p = listing_path(c.d, i)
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
    path = c.d / "publishers.jsonl"
    with c.locked():
        text = path.read_text() if path.exists() else ""
        records = [json.loads(line) for line in text.splitlines()]
        p = held(records, r, acc) if public == "held" else {"researched": today, "public": public}
        if not p or p["public"] not in batch and public == "held":
            raise ValueError("it says `held`, and its batch showed no research, or other than is held now")
        p = {"name": r["source_name"], "account": acc, "researched": p["researched"], "public": p["public"]}
        if p not in records and (acc or public != "held"):
            tmp = path.with_suffix(".new")
            tmp.write_text(text + json.dumps(p, ensure_ascii=False) + "\n")
            tmp.replace(path)
    return p


def background(p, notes=""):
    return f"### Public\n\nResearched {p['researched']}.\n\n{p['public']}" + (f"\n\n### Researcher notes\n\n{notes}" if notes else "")


def edit_description(c, i, change):
    """Rewrite a listing file's closing lines through change(list) -> list; the rest of the file as it was."""
    p = listing_path(c.d, i)
    with c.locked():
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
    """Publish a description under the registry lock, replacing any left by a read condition or interrupted read."""
    q = lambda v: json.dumps(v, ensure_ascii=False)
    head = f"---\nid: {row['id']}\nsource_name: {q(row['source_name'])}\ntitle: {q(row['title'])}\nurl: {q(row['url'])}\nfetched: {pg['fetched']}\nfetch_method: {pg['by']}\n---\n"
    body = f"{head}\n## Listing description\n\n{text}\n" + "".join(f"\n{l}" for l in closing) + ("\n" if closing else "")
    p = listing_path(c.d, row["id"])
    p.parent.mkdir(exist_ok=True)
    rewrite(p, body)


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
    return next((x for x in reading(c.cfg, "read") if x.get("text_holds_one_of") is not None and not holds_one_of(x, text)), None)


def settle_read(c, rows):
    """Remove by program every readable row that fails a `read` condition; the rows left."""
    left, stmts, evidence = [], [], []
    for r in rows:
        pg = page(c, r["id"])
        text = "\n".join(pg["lines"][pg["start"]:])
        cond = failing_read(c, text)
        if cond:
            sets = {"removed_by": cond["id"], "route": ""}
            stmts.append(reg.update(r, sets))
            reason = f"the text holds none of the {len(cond['text_holds_one_of'])} words the condition lists"
            evidence.append(functools.partial(write_listing, c, {**r, **sets}, pg, text, closing_lines(c, r, (cond["id"], reason))))
        else:
            left.append(r)
    done = 0
    for i, ok in reg.write_rows(c.d, stmts, before=evidence):
        if ok:
            done += 1
        else:
            print(f"{i}: the row changed meanwhile; its read condition is not applied and it is left out of the batches", file=sys.stderr)
    if stmts:
        print(f"read conditions: {done} of {len(stmts)} failing pages removed by program", file=sys.stderr)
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
            out.append(f"### {name}: {node['id']}\n\n{yml(node, settings=False)}")
        elif isinstance(node, dict):
            for v in node.values():
                walk(v, name)
        elif isinstance(node, list):
            for v in node:
                walk(v, name)
    for rel in c.cfg.get("applicant_profile") or []:
        p = (reg.configuration(c.d) / rel)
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


def yml(x, settings=True):
    """x as YAML, fenced. Of what is taken from the settings, a key that is a figure ("0.25") and a value that is a date, which
    campaign.json5 can hold only as strings, are shown as YAML shows a number and a date."""
    return "```yaml\n" + yaml.safe_dump(as_yaml(x) if settings else x, allow_unicode=True, sort_keys=False, width=100).rstrip() + "\n```"


def as_yaml(x):
    if isinstance(x, dict):
        return {yaml.safe_load(k) if isinstance(k, str) and re.fullmatch(r"-?(?:0|[1-9]\d*)(?:\.\d+)?", k) else k: as_yaml(v) for k, v in x.items()}
    if isinstance(x, list):
        return [as_yaml(v) for v in x]
    return yaml.safe_load(x) if isinstance(x, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", x) else x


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


def put(c, job, preface, texts, header=None, record="", prompt=None, result=None):
    """Write one input file of a job and give its path. Its last line names the result file: `result`, or the file of the same name
    ending .jsonl. The other arguments are as `emit` says."""
    prompt = Path(prompt or PIPE / "confinement" / job / "prompt.md").read_text().replace("{RECORD}", record).rstrip("\n").split("\n")
    stamp = time.strftime("%Y%m%d-%H%M%S")
    for n in itertools.count(1):
        base = c.d / "data" if job.startswith("submitter-") else reg.run_directory(c.d)   # a draw is evidence of a sending, so it stays with the records
        path = base / "batches" / f"{job}-{stamp}-{n}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            open(path, "x").close()
            break
        except FileExistsError:
            continue
    text = "\n".join(prompt[:-1]).rstrip() + "\n\n" + "\n".join(preface) + "\n## The listings\n\n" + "\n\n".join(texts) + "\n"
    if header:
        text += f"\n## Your result file\n\n{", ".join(header)}\n"
    path.write_text(text + "\n" + prompt[-1].replace("{RESULT}", str(result or path.with_suffix(".jsonl"))) + "\n")
    return path


def emit(c, job, model, preface, blocks, header, max_n, max_c, limit, record="", prompt=None):
    """Write the batches of `blocks` [(key, text)] and print each one's path; max_n is None where the characters alone end a batch.
    `record` stands where the prompt has {RECORD}; `prompt` is the path of a prompt other than the job's own."""
    made, cur, size, groups = 0, [], 0, []
    for b in blocks:
        if cur and ((max_n and len(cur) >= max_n) or size + len(b[1]) > max_c):
            groups.append(cur)
            cur, size = [], 0
        cur.append(b)
        size += len(b[1])
    groups += [cur] * bool(cur)
    for g in groups[:limit or None]:
        print(f"{put(c, job, preface, [t for _, t in g], header, record, prompt)}\t{model}\t{len(g)} listings")
        made += 1
    print(f"{len(blocks)} listings drawn into {len(groups)} batches; {made} written" + ("" if made == len(groups) else ", the rest left to be drawn again"))


# ---- prepare

def prepare(c, a):
    if a.job == "submitter":
        import sending   # here, since sending imports this file
        return sending.prepare(c, a.device, reg.ids(a.ids) if a.ids else [])
    job, (sweep, kind) = a.job, c.sweep_columns()
    max_n, max_c = a.max_listings or MAX_LISTINGS, a.max_chars or CHARS.get(job)
    cols = sweep + ["submission", "removed_by"]
    if job == "condition-checker":
        if bool(a.finds) == bool(a.again):
            sys.exit("condition-checker takes one of --finds FILE, --again IDS")
        header = ["key", "removed_by", "words", "note"]
        pre = [settling()] + conditions_items(c, reading(c.cfg)) + known(c)
        if a.finds:
            fh, finds = enter.tsv(a.finds)
            random.shuffle(finds)
            show = [x for x in fh if x not in ("search", "key", "page")]
            items = [(f["key"], block(f["key"], "result line", f, show, copy=enter.first_source(f.get("source", "")) in c.copies)) for f in finds]
            emit(c, job, "opus", pre, items, header, None, max_c, a.batches)
        else:
            again(c, a, cols, header, max_n, max_c)
    elif job == "reader":
        rows = [r for r in c.rows if (c.of.get(r["id"]) or {}).get("state") == "readable"]
        random.shuffle(rows)
        rows = settle_read(c, rows)
        header = ["key", "page", "lines", *PAGE_COLUMNS, *[x for x in kind if x in sweep], "limit", "removed_by", "words", "estimated", "note"]
        field = [x for x in conditions(c.cfg, ("score",)).values() if x.get("field")]
        pre = ([settling()] + conditions_items(c, reading(c.cfg)) + [section("Conditions a program settles", yml(field)), columns_item(c),
               section("Values, currency and units", yml({k: c.cfg[k] for k in ("values", "currency", "units") if k in c.cfg}))] + known(c))
        items = [(r["id"], block(r["id"], "opened listing", r, cols, numbered(page(c, r["id"])), c.is_copy(r))) for r in rows]
        emit(c, job, "sonnet", pre, items, header, max_n, max_c, a.batches)
    else:
        rows = [r for r in c.rows if r["submission"] not in ("closed", "sent") and not r["removed_by"]
                and r["route"].strip() and listing_path(c.d, r["id"]).exists()]
        random.shuffle(rows)
        shown = lambda r: "\n\n".join(x for x in parts(read_listing(c, r["id"]).split("---\n", 2)[-1]) if not x.startswith("## Fit"))
        if job == "researcher":
            header = ["key", "row", "source_account", "public", "notes", "removed_by", "words", "others", "note"]
            cols = c.written_by("Sweep", "Investigate") + ["submission"]
            by, items, drawn, count, file = {}, [], set(), {"filled": 0, "waiting": 0}, c.d / "publishers.jsonl"
            for p in map(json.loads, open(file) if file.exists() else []):
                by.setdefault(enter.publisher(p["name"]), []).append(p)
            for r in (r for r in rows if not researched(read_listing(c, r["id"]))):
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
            pre = ([settling()] + conditions_items(c, list(conditions(c.cfg, ("score",)).values())) + [section("The sources", srcs), columns_item(c)] + known(c))
            emit(c, job, "sonnet", pre, items, header, a.size or SIZE, 10 ** 9, a.batches)
        elif job == "scorer":
            header, cols = ["key", "judged", "notes", "model", "note"], c.written_by("Sweep", "Investigate") + ["submission"] + ["value"] * (not a.redo) + ["judge"]
            fill = states.output(c.d, "fill") if a.fill else []
            fill = {x["id"]: x["ask"].split(",") for x in fill}
            items = [(r["id"], block(r["id"], "listing file", {**r, "judge": ", ".join(j)}, cols, shown(r), c.is_copy(r))) for r in rows if (j := to_judge(c, r, fill, a.redo)) and researched(read_listing(c, r["id"]))]
            weighs, other = [w for w in (c.cfg.get("value") or {}).get("weighs") or [] if not w.get("field")], c.cfg.get("other") or {}
            prof = entries(c, yaml.safe_dump([weighs, other], allow_unicode=True))[1]
            pre = [section("What the applicant weighs", yml(weighs)), section("Other choices of the configuration", yml(other)),
                   section("Currency, rates and units", yml({k: c.cfg[k] for k in ("currency", "rates", "units") if k in c.cfg})),
                   section("Applicant profile", profile_paths(c) + ("\n\n" + "\n\n".join(prof) if prof else ""))]
            emit(c, job, "sonnet", pre, items, header, a.size or SIZE, 10 ** 9, a.batches)
        else:
            fit_batches(c, [r for r in rows if to_fit(c, r, a.redo, a.stars_from)], a.size or FIT_SIZE, max_c, a.batches)


def profile_paths(c):
    return "\n".join(f"- {(reg.configuration(c.d) / p).resolve()}" for p in c.cfg.get("applicant_profile") or [])


def fit_batches(c, rows, size=FIT_SIZE, max_c=CHARS["fit-judge"], limit=None, job="fit-judge", prompt=None):
    """Write the fit judge's batches for the rows, in the order given; under another name and with another prompt where they are given."""
    text = lambda r: "\n".join(description(read_listing(c, r["id"]))[0]).strip()
    items = [(r["id"], block(r["id"], "listing description", r, ["title", "on_behalf_of", "location"], text(r))) for r in rows]
    emit(c, job, "sonnet", [], items, None, size, max_c, limit, record=profile_paths(c), prompt=prompt)


def judged(c):
    """The things weighed that the scorer judges: neither retired nor computed from a column."""
    return [w for w in (c.cfg.get("value") or {}).get("weighs") or [] if not w.get("retired") and not w.get("field")]


def to_judge(c, r, fill, redo):
    """The things weighed that the scorer is asked of a researched row: all it judges where the row is not scored yet, and with `redo` whether it
    is or not; of a row scored already, what `fill` (bin/states.sql's `fill`, by id) names for it."""
    if redo or not r["value"].strip():
        return [w["name"] for w in judged(c)]
    return fill.get(r["id"], [])


def to_fit(c, r, redo, stars_from):
    """Whether the fit judge takes a row: one that waits for it (bin/states.sql's `waits`); with `redo` or `stars_from`, a person's choice,
    one with stars that meet the `shortlist` conditions resting on them alone (`starsok`), or are `stars_from` or more where that is
    given, and with no `fit` unless `redo` is given."""
    x = c.of.get(r["id"]) or {}
    if not redo and stars_from is None:
        return x.get("waits") == "1"
    meets = x.get("starsok") == "1" if stars_from is None else bool(x.get("stars")) and float(x["stars"]) >= stars_from
    return bool(r["value"].strip()) and bool(x.get("stars")) and (redo or not x["fit"]) and meets


def fit_of(cell):
    """A listing's fit, 0 to 100, from its `fit` cell, "subject,role", as bin/states.sql reads it; None where the cell does not hold the two."""
    m = re.fullmatch(r"(\d{1,3}),(\d{1,3})", cell.strip())
    two = [int(x) for x in m.groups()] if m else []
    return (two[0] * two[1]) ** 0.5 if two and max(two) <= 100 else None


def fit_from(line):
    """The `fit` cell a fit judge's result line gives, "subject,role"."""
    return ",".join(line.get(x, "").strip() for x in ("subject", "role"))


def again(c, a, cols, header, max_n, max_c):
    """Settle conditions again: the named `read` ones by program on the listing descriptions; the rows that stand go to the condition
    checker with the reading conditions from the first named one on."""
    named = [x.strip() for x in a.again.split(",") if x.strip()]
    if bad := [n for n in named if n not in c.conds]:
        sys.exit(f"no condition of the configuration is named {', '.join(bad)}")
    order = [x["id"] for x in reading(c.cfg, "read") + reading(c.cfg)]
    if not (named := [n for n in named if n in order]):
        sys.exit("a condition on a column's value is settled by conditions.py, not by reading")
    handed = [x for x in reading(c.cfg) if x["id"] in order[min(order.index(n) for n in named):]]
    read_named = [x for x in reading(c.cfg, "read") if x["id"] in named]
    live = [r for r in c.rows if r["submission"] != "closed" and (not r["removed_by"] or r["removed_by"] in named)]
    random.shuffle(live)
    desc, lines, stmts, plan = [], [], [], {}
    for r in live:
        text = read_listing(c, r["id"])
        if text is None:
            lines.append(r)
            continue
        fails = next((x for x in read_named if not holds_one_of(x, "\n".join(description(text)[0]))), None)
        if fails and not r["removed_by"]:
            stmts.append(reg.update(r, {"removed_by": fails["id"]}))
            plan[r["id"]] = (fails, "the text holds none of the words the condition lists")
        elif not fails:
            desc.append(r)
    for i, ok in reg.write_rows(c.d, stmts):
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
    for p in enter.page_files(c.d, i):
        p.unlink(missing_ok=True)


class Evidence(NamedTuple):
    """Write under the registry lock after the row matches, then do any follow-up outside the lock."""
    publish: Callable
    after: Optional[Callable] = None


def apply(c, a):
    files = [(Path(f), Path(f).with_suffix(".md")) for f in a.results]
    if none := [str(inp) for _, inp in files if not inp.exists()]:
        sys.exit(f"apply takes result files, each with its input file beside it; there is no {', '.join(none)}")
    sweep, kind = c.sweep_columns()
    fill = PAGE_COLUMNS + [x for x in kind if x in sweep]
    now, count, left, notes, plain, last, given, taken = c.by, {}, [], [], [], [], set(), set()
    stands = {}   # {id: the id of the row that stands} of the rows read that repeat another's listing
    lines, settled = [], []
    for result, inp in files:
        blocks, (got, bad) = parse_input(inp), reg.read_jsonl(result, c.withheld)
        given |= set(blocks)
        left += bad
        lines += [(l, blocks, inp) for l in got]
    for l, blocks, inp in lines:
        key = l["key"]
        if key not in blocks:
            count["ignored: key not in the batch"] = count.get("ignored: key not in the batch", 0) + 1
            continue
        if key in taken:
            left.append(f"{key}: an earlier line was taken for it")
            continue
        b = blocks[key]
        row = {"id": key, **b["row"], **c.gained.get(key, {})}
        if l.get("note", "").strip():
            notes.append(f"{key}\t{l['note'].strip()}")
        pg, others = page(c, key) if b["text"] == "opened listing" else None, []
        try:
            if odd := [k for k in b["row"] if k not in c.header and k != "judge"]:
                raise ValueError(f"its batch shows {', '.join(odd)}, no column of the registry: it was prepared before the columns changed")
            if key not in now:
                label, sets, then = "find: entered by enter.py, which reads this file", None, None
            elif b["text"] == "opened listing" and pg is None:
                raise ValueError("its page is no longer saved")
            elif a.job == "condition-checker":
                label, sets, then = checker(c, row, l)
            elif a.job == "reader":
                label, sets, then = reader(c, row, b, l, fill, pg, others, stands)
            elif a.job == "researcher":
                notes += [f"{key}\tanother open listing of its publisher: " + " | ".join(reg.cell(x.get(k, "")) for k in ("url", "title", "source_name")) for x in json.loads(l.get("others") or "[]")]
                label, sets, then = researcher(c, row, l, notes, inp.read_text())
            elif a.job == "scorer":
                label, sets, then = scorer(c, row, now[key], l, a.redo)
            else:
                label, sets, then = fit_judge(c, row, now[key], l, a.redo)
        except (ValueError, AttributeError, KeyError, TypeError) as e:
            left.append(f"{key}: {e}")
            continue
        taken.add(key)
        if a.job == "condition-checker" and sets:
            settled.append(f"{key}\t{sets['removed_by'] or 'cleared'}\t{l.get('words', '').strip()}")
        for r, sets, then, label, first in [(row, sets, then, label, stands.get(key)), *others]:
            count[label] = count.get(label, 0) + 1
            if sets is not None:
                (last if first else plain).append((r, sets, then, label, first))
    # A repeat is removed by the statements that come last, each of which looks whether the row that stands does after all the others.
    guard = ("value", "fit") if a.job in ("scorer", "fit-judge") else ()
    stmts = [reg.update(r, sets, also=("url", "source", "notes_sweep", "route") if sets is reg.DELETE else guard, adds=("source",) if a.job == "reader" else (),
                        stands=c.by[first] if first else None) for r, sets, _, _, first in plain + last]
    evidence = [then.publish if isinstance(then, Evidence) else None for _, _, then, _, _ in plain + last]
    for (key, ok), (_, _, then, label, first) in zip(reg.write_rows(c.d, stmts, before=evidence), plain + last):
        if ok:
            after = then.after if isinstance(then, Evidence) else then
            if after:
                after()
        else:
            count[label] -= 1
            left.append(f"{key}: {UNSETTLED if first else CHANGED}")
    if missing := sorted(given - {l["key"] for l, _, _ in lines}):
        count["no line: left as it was"] = len(missing)
        left.append("no line in the result files for: " + ", ".join(missing))
    for k, v in sorted(count.items()):
        print(f"{v}\t{k}")
    for kind_, items in (("settled", settled), ("left", left), ("note", notes)):
        for x in items:
            print(f"{kind_}\t{x}")
    out = subprocess.run([sys.executable, str(HERE / "conditions.py"), str(reg.configuration(c.d))], capture_output=True, text=True, env=reg.kept())
    print("conditions.py:", out.stdout.strip().split("\n")[-1], out.stderr.strip())
    return f"{a.job}: " + (", ".join(f"{v} {k}" for k, v in sorted(count.items()) if v) or "nothing changed")


def noted(row, text):
    """The row's `notes_sweep` with a dated line added to it."""
    return {"notes_sweep": "; ".join(x for x in (row.get("notes_sweep"), f"{today} {reg.cell(text)}") if x)}


def removal(c, l):
    """The condition a result line removes its listing by, or none."""
    removed = l.get("removed_by", "").strip()
    if removed and removed not in c.conds:
        raise ValueError(f"removed_by {removed!r} is no condition of the configuration")
    return removed


def close(c, i, removed, words):
    """Make a listing file's closing line name the condition that removes the listing, or drop the line where none does."""
    edit_description(c, i, lambda cl: ([f"Removed by {removed}: {words}"] if removed else []) + [x for x in cl if not x.startswith("Removed by ")])


def checker(c, row, l):
    removed, words, old = removal(c, l), l.get("words", "").strip(), row.get("removed_by", "")
    if removed == old:
        return "unchanged", None, None
    sets, path = {"removed_by": removed}, listing_path(c.d, row["id"])
    if removed and not path.exists():   # a row with no listing file keeps the words in its own notes
        sets |= noted(row, f"removed by {removed}: {words}")
    return ("removed" if removed else "cleared"), sets, lambda: path.exists() and close(c, row["id"], removed, words)


def settle(c, now, by):
    """Settle a row, as it now is, with the live rows `by` that hold its listing, {id: the posting id they share}: (the row that stands,
    {id: (the words that remove it, its changes)} of its repeats, what the row that stands gains). A row that was sent, or drawn with no
    outcome recorded, is not removed. `c.by` is brought up to date."""
    others = [c.by[i] for i in by]
    first, why = enter.standing(others + [now] * enter.live(now), c.written, c.drawn)
    gone, more = {}, {}
    for r in [now, *others]:
        if r["id"] == first["id"] or r["submission"] == "sent" or r["id"] in c.drawn:
            continue
        words = f"repeats {first['id']} ({by.get(r['id']) or by[first['id']]}), which stands: {why}"
        gone[r["id"]] = words, {"removed_by": REPEAT, **noted(r, words)}
        c.by[r["id"]] = {**r, "removed_by": REPEAT}
        more |= enter.gains({**first, **more}, r, c.copies)
    c.by[first["id"]] = {**first, **more}
    return first, gone, more


def repeat(c, now, others):
    """Settle a row just read, as it now is, with the live rows that carry a posting id it carries: (the words that remove it as a repeat, or
    None; what of it changes; the id of the row that stands). What of the other rows changes goes into `others`, (row, its changes, what
    follows, the change's name, the id of the row that stands, for a row that is removed)."""
    by = {i: p for i, p in c.live.same(now).items() if enter.live(c.by[i])}   # a row read just before this one may have been removed
    was, c.by[now["id"]] = {i: c.by[i] for i in by}, now
    c.live.add(now["id"], now)
    if not by:
        return None, {}, None
    first, gone, more = settle(c, now, by)
    if first["id"] != now["id"] and more:
        c.gained[first["id"]] = {**c.gained.get(first["id"], {}), **more}
        others.append((first, more, None, "a row that stands gained what its repeat shows", None))
        more = {}
    words, sets = gone.pop(now["id"], (None, more))
    others += [(was[i], changes, removed_file(c, i, said), "a row that repeats a listing read: removed", first["id"]) for i, (said, changes) in gone.items()]
    return words, sets, first["id"]


def removed_file(c, i, words):
    """What follows the removal of a repeat: its listing file, where it has one, closes with the words."""
    return lambda: read_listing(c, i) and close(c, i, REPEAT, words)


def repeats(directory, dry=False):
    """Settle every repeat the registry holds, whatever state its rows are in, and print each."""
    from transitions import by_hand   # here, since it imports this file
    c, gains, removals, left = Campaign(directory), [], [], 0
    title = lambda r: f"{r['id']} ({r['on_behalf_of']}, {r['title']})"
    for i in list(c.by):
        by = {j: p for j, p in c.live.same(c.by[i]).items() if enter.live(c.by[j])} if enter.live(c.by[i]) else {}
        if not by:
            continue
        was = {j: c.by[j] for j in (i, *by)}
        first, gone, more = settle(c, was[i], by)
        for j, (words, changes) in gone.items():
            removals.append((was[j], changes, removed_file(c, j, words), first["id"]))
            print(f"{title(was[j])} {words}")
        if more:
            gains.append(reg.update(first, more, adds=("source",)))
            print(f"{title(first)} gains " + ", ".join(f"{k} {v}" for k, v in more.items()))
        for r in was.values() if i == first["id"] else ():
            if r["id"] != i and r["id"] not in gone:
                left += 1
                print(f"{title(r)} repeats {i} and is left: " + ("both were sent" if r["submission"] == "sent" else "it was drawn to be sent, and no outcome of it is recorded"))
    if dry or not removals:
        return print(f"{len(removals)} repeats {'would be ' * dry}removed, {left} left")
    with by_hand(directory) as did:
        done = reg.write_rows(c.d, gains + [reg.update(r, sets, stands=c.by[first]) for r, sets, _, first in removals])[len(gains):]
        for (key, ok), (_, _, then, _) in zip(done, removals):
            then() if ok else print(f"{key}: {UNSETTLED}")
        did.append(f"{sum(ok for _, ok in done)} repeats removed")
        settled = subprocess.run([sys.executable, str(HERE / "conditions.py"), str(reg.configuration(c.d))], capture_output=True, text=True, env=reg.kept())
        print(f"{sum(ok for _, ok in done)} repeats removed, {left} left\nconditions.py:", settled.stdout.strip().split("\n")[-1], settled.stderr.strip())


def reader(c, row, b, l, fill, pg, others, stands):
    verdict = l.get("page", "").strip()
    if verdict == "closed":
        return "closed", reg.submission("closed", l.get("words", "")), None
    if verdict == "not a listing":
        return "not a listing: row taken out, page deleted", reg.DELETE, lambda: drop_page(c, row["id"])
    if verdict == "not the listing":
        return "not the listing: page deleted", noted(row, f"page was not the listing: {l.get('words', '')}"), lambda: drop_page(c, row["id"])
    if verdict != "listing":
        raise ValueError(f"page is {verdict!r}, none of listing, closed, not a listing, not the listing")
    sets = {"route": "none stated", **{k: reg.cell(l[k]) for k in fill if l.get(k, "").strip()}}   # filled, it marks the listing as read
    removed, words, label = removal(c, l), l.get("words", "").strip(), "listing read"
    text, lim = pick(l.get("lines", ""), pg), l.get("limit", "").strip()
    m = re.fullmatch(r'(\d+)/(\d+) (".*")', lim)
    if lim and not m:
        raise ValueError(f"limit {lim!r} is not `number/days \"words\"`")
    ids = lambda at: set(c.ident.carried(at))
    if ids(at := enter.applied_at("\n".join(pg["lines"][pg["start"]:]))) - ids(sets["route"]) and not ids(sets["route"]) - ids(row["url"]):
        sets["route"] = at   # the site's own field for it names the listing at its publisher's; the reader's names it nowhere, or on this copy's page
    same, more, first = repeat(c, {**c.by[row["id"]], **sets, "removed_by": removed}, others)
    if same:
        removed, words, label, stands[row["id"]] = REPEAT, same, "listing read: it repeats another row's and is removed", first
    elif removed:
        sets["removed_by"] = removed
    sets |= more

    now = {**row, **sets}
    closing = closing_lines(c, now, (removed, words) if removed else None, l.get("estimated", ""), l, l.get("note", ""))
    publish = functools.partial(write_listing, c, now, pg, text, closing)
    limit = functools.partial(set_limit, c, now, m[1], m[2], f"{m[3]} (listing {row['id']}, {row['url']}; read {today})", replace=False) if m else None
    return label, sets, Evidence(publish, limit)


def researcher(c, row, l, notes, batch):
    changes, removed, public = {k: reg.cell(v) for k, v in json.loads(l.get("row") or "{}").items()}, removal(c, l), l.get("public", "").strip()
    if researched(read_listing(c, row["id"])):
        raise ValueError("another run has researched it meanwhile")
    if wrong := [k for k in changes if k not in c.written_by("Sweep", "Investigate")]:
        raise ValueError(f"research writes no column {', '.join(wrong)}")
    now = {**row, **changes}
    p = hold(c, now, public, "" if removed else account(c, now), batch) if public else None
    if changes.get("url", row["url"]) != row["url"]:
        other, doubt = c.index.find({**row, **changes}, but=row["id"])
        if other:
            raise ValueError(f"its original is the listing row {other} holds; the runner rules which of the two repeats the other")
        if doubt:
            notes.append(f"{row['id']}\tits original may be a listing the registry holds: {doubt}")
    shut = l.get("closed", "").strip()
    sets = {**changes, **({"removed_by": removed} if removed else {}), **(reg.submission("closed", shut) if shut else {})}
    if removed:
        return "removed", sets, lambda: close(c, row["id"], removed, l.get("words", "").strip())
    if shut:
        return "closed", sets, None
    if not public:
        raise ValueError("its line says nothing of the publisher")
    return "researched", sets, lambda: put_section(c, row["id"], "Source background", background(p, l.get("notes", "").strip()), source_account=reg.cell(l.get("source_account", "")))


def fit_section(c, i):
    """What a listing file's Fit section holds: (the lines saying who judged, {thing judged: its line}, the notes); empty where there is none.
    A thing computed from a column is not judged, and its line goes."""
    return fit_lines(c.cfg, read_listing(c, i))


def fit_lines(cfg, text):
    computed = {w["name"] for w in (cfg.get("value") or {}).get("weighs") or [] if w.get("field")}
    head, _, notes = next((x for x in parts(text) if x.startswith("## Fit")), "").partition("### Notes")
    lines = head.split("\n")
    return [x for x in lines if x.startswith("> ")], {k: x for x in lines if len(cells := x.split("|")) > 4 and (k := cells[1].strip(" `")) not in computed}, notes.strip()


def put_fit(c, i, figures, judged, kept, by, notes, **front):
    """Write a listing file's Fit section, a line for each thing of `figures`, {name: figure}: from `judged`, {name: its reason}, else the
    line kept, else the figure alone where there is one."""
    cell = lambda v: reg.cell(v).replace("|", "\\|")
    table = [f"| {x} | {f} | {cell(judged[x])} |" if x in judged else kept.get(x) or (f and f"| {x} | {f} | |") for x, f in figures.items()]
    write_section(c, i, "Fit", "\n".join([*sorted(by, key=lambda x: x.startswith(FITTED)), "", "| Judged | Figure | Rationale |", "|---|---|---|",
                                        *filter(None, table), "", "### Notes", "", "\n\n".join(filter(None, notes))]), **front)


def scorer(c, row, now, l, redo):
    """The judgements as the row's columns. The Fit section is written ahead of the row, since `value` puts the row in its next state."""
    weighs = (c.cfg.get("value") or {}).get("weighs") or []
    asked, got = row["judge"].split(", "), json.loads(l.get("judged") or "{}")
    if any(now[k] != row.get(k, "") for k in ("submission", "removed_by", *["value"] * (not redo))):
        raise ValueError(CHANGED)
    if absent := [x for x in asked if x not in got]:
        raise ValueError(f"no judgement given on {', '.join(absent)}")
    figures = dict(zip((w["name"] for w in weighs), (now["value"].split(",") + [""] * len(weighs))))
    for w in weighs:
        if (name := w["name"]) in asked:
            figure = reg.cell(got[name]["figure"])
            on = [str(k) for k in w["scale"] if float(k) == float(figure)]
            if not on:
                raise ValueError(f"{name} {figure} is not on its scale")
            figures[name] = on[0]
    by, kept, notes = fit_section(c, row["id"])
    whole, new = all(w["name"] in asked for w in judged(c)), l.get("notes", "").strip()
    sets = {"value": ",".join(figures.values()), **({"notes_fit": reg.cell(new)} if whole else {})}
    others = any(x in kept and x not in asked for x in figures)   # judged by whoever an earlier line names
    model = reg.cell(l.get("model", ""))
    publish = functools.partial(put_fit, c, row["id"], {**figures, "fit": now["fit"]}, {x: got[x].get("why", "") for x in asked}, kept,
            [x for x in by if others or not x.startswith(SCORED)] + [f"{SCORED}{model} ({today}). Subject to audit."], [new] if whole else [notes, new], scored_by=model)
    row |= {k: now[k] for k in (*sets, "fit")}
    return "judged", sets, Evidence(publish)


def fit_judge(c, row, now, l, redo):
    """The two judgements as the row's `fit`, "subject,role". The Fit section is written ahead of the row, since `fit` puts the row in its next state."""
    if now["submission"] == "closed" or now["removed_by"] or not now["value"].strip():
        raise ValueError(CHANGED)
    if fit_of(now["fit"]) is not None and not redo:
        raise ValueError("it has a fit already, which --redo replaces")
    figure = fit_from(l)
    if fit_of(figure) is None:
        raise ValueError(f"subject and role {figure!r} are not two whole numbers from 0 to 100")
    by, kept, notes = fit_section(c, row["id"])
    names = [w["name"] for w in (c.cfg.get("value") or {}).get("weighs") or []]
    publish = functools.partial(put_fit, c, row["id"], {**dict(itertools.zip_longest(names, now["value"].split(","), fillvalue="")), "fit": figure}, {"fit": l.get("why", "")}, kept,
            [x for x in by if not x.startswith(FITTED)] + [f"{FITTED}{today}. Subject to audit."], [notes])
    row |= {k: now[k] for k in ("submission", "removed_by", "value", "fit")}
    return "judged", {"fit": figure}, Evidence(publish)


def limits_file(kind):
    """The name of the kind's limits file, as its spec gives it (the one in backquotes before ", in the form `registry.md` gives a limits
    file", as bin/states.sql reads it); None where the kind has none."""
    spec = PIPE / "specs" / f"{kind}.md"
    name = re.search(r"`([^`]+)`, in the form `registry.md` gives a limits file", spec.read_text()) if spec.exists() else None
    return name and name[1]


def set_limit(c, row, cap, days, stated=None, replace=True):
    """Set the limit of the row's party in the kind's limits file, under the registry's lock: the file is rewritten whole. The party is the
    `party` of the listing's line of bin/states.sql, asked before the lock is taken. Its row, where `names` is the party, gets `cap`, `days`
    and `stated` (where given); else a row is added whose `names` is the listing's `on_behalf_of`. Empty `cap` and `days` take the limit
    out; no row is added for that. Where the party has another limit and `replace` is false, it is said and not written. Gives (the file's
    name, the party's line now, the row it had before or None); None where the kind has no such file."""
    if not (name := limits_file(c.kind)):
        print(f"{row['id']}: the kind's spec names no limits file; the limit {cap}/{days} is not recorded", file=sys.stderr)
        return
    party = states.rows(c.d).get(row["id"], {}).get("party") or row["on_behalf_of"].strip().lower()
    with c.locked():
        p = c.d / name
        head, *lines = (p.read_text() if p.exists() else "names\tcap\tdays\tstated\n").rstrip("\n").split("\n")
        rows = [dict(zip(head.split("\t"), x.split("\t"))) for x in lines]
        mine = next((x for x in rows if x.get("names") == party), None)
        was = mine and dict(mine)
        if mine and mine.get("cap") and (mine["cap"], mine["days"]) != (cap, days) and not replace:
            print(f"{row['id']}: {row['on_behalf_of']} has {mine['cap']}/{mine['days']} in {name}, and the page says {cap}/{days}: not written; `submission.py … limit` replaces it")
            return name, "\t".join(mine.get(k, "") for k in head.split("\t")), was
        if mine is None and cap:
            rows.append(mine := {"names": row["on_behalf_of"].strip()})
        if mine is not None:
            mine |= {"cap": cap, "days": days, **({} if stated is None else {"stated": reg.cell(stated)})}
        text = "\n".join([head, *("\t".join(x.get(k, "") for k in head.split("\t")) for x in rows)]) + "\n"
        if not p.exists() or p.read_text() != text:
            rewrite(p, text)
        return name, "\t".join((mine or {}).get(k, "") for k in head.split("\t")), was


JOBS = ["condition-checker", "reader", "researcher", "scorer", "fit-judge"]


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("campaign")
    sub = p.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("prepare")
    pr.add_argument("job", choices=[*JOBS, "submitter"])
    pr.add_argument("--ids")
    pr.add_argument("--finds")
    pr.add_argument("--again")
    back = pr.add_mutually_exclusive_group()
    back.add_argument("--fill", action="store_true")
    back.add_argument("--redo", action="store_true")
    pr.add_argument("--stars-from", type=float)
    pr.add_argument("--size", type=int)
    pr.add_argument("--batches", type=int)
    pr.add_argument("--max-listings", type=int)
    pr.add_argument("--max-chars", type=int)
    pr.add_argument("--device")
    ap = sub.add_parser("apply")
    ap.add_argument("job", choices=JOBS)
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("results", nargs="+")
    a = p.parse_args()
    a.campaign = reg.working_directory(a.campaign)
    if a.redo and a.job not in ("scorer", "fit-judge"):
        p.error("--redo is for the scorer and the fit judge")
    if a.cmd == "prepare" and (a.job == "submitter") != bool(a.device):
        p.error("the submitter, and no other job, takes --device: the browser its listing is sent from")
    import transitions   # here, since it imports this file
    c = Campaign(a.campaign)
    if a.cmd == "prepare" and a.ids and a.job != "submitter":
        named = set(Path(a.ids).read_text().split())
        c.rows = [r for r in c.rows if r["id"] in named]
    try:
        if a.job == "submitter":   # what it writes is under data/, which is not committed
            return prepare(c, a)
        with transitions.by_hand(a.campaign) as did:
            did.append(apply(c, a) if a.cmd == "apply" else prepare(c, a) or f"what preparing the {a.job}'s batches wrote")
    except reg.Fault as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
