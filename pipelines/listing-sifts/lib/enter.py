#!/usr/bin/env python3
"""Match what a source's searches returned against a SIFTS campaign's registry, and enter the new finds.

Usage: enter.py <campaign-directory> add <address> [<source>]
       enter.py <campaign-directory> take <searches file>...
       enter.py <campaign-directory> leave "<why>" <searches file>...
       enter.py <campaign-directory> match <searches file>
       enter.py <campaign-directory> enter <finds file> [<condition-checker result file (JSON Lines)>]
       enter.py <campaign-directory> repeats [--dry-run]
`transition.py <campaign-directory> search` makes searches and enters what they returned; `add`, `take`, `leave` and `repeats` are for what it does not do.
`add` enters one listing a person names by its address, with <source> saying how it came (`applicant` where it is not given); one the
registry holds gains the source, and is named.
`take` does for a searches file that waits what `transition.py search` does for its own: it is matched, the condition checker is called on the new
finds, and they are entered.
`leave` marks searches files as not to be entered, and why. It takes any number of them, their reports among them, so that a whole
folder can be named; one that carries a mark keeps it, and one that a run has in hand is passed over.
A searches file carries its mark in its report, in the column `entered`: when it was entered, or `no: <why>`. One with none waits, and
one with a mark is not matched again, since that would bring back rows taken out as no listing.
`match` and `enter` are the first and last steps of `take`. `match` reads what `fetch.py search` wrote (specs/searches.md) and matches each line to the registry by the methodology's identity
rule: the url, then the posting id that the url, a row's route or its listing file's `Apply:` line carries on a site resources/fetch/<kind>.yaml knows, then publisher
with title and place compared as a reader would. A listing the registry holds gains its source and any value it lacks, through registry.py. The
new finds go to data/finds/<searches file's name>.tsv (specs/batches.md) for the condition checker, and the count of new finds of each search
goes into the run's report file as its `new` column (specs/searches.md). Printed: the counts, then a
line `unsettled<TAB>key<TAB>row<TAB>reason` for each pair it could not settle (the find stays new).
`enter` enters each find that has a line in the condition checker's result file as a row with an empty id, numbered by registry.py,
with that line's `removed_by`, in one write, and saves a find's page, where its line holds one, as data/pages/<id>.md.
A find with no line is not entered. Where no condition is settled by reading, every find is entered without a result file. Once the
registry holds every find of the file, its searches file is marked as entered.
`repeats` settles every repeat the registry already holds, whatever state its rows are in, as the reader's write-back settles those of a
row just read: each row removed is printed with the row it repeats and why that one stands, and the row that stands gains what it
lacked. With --dry-run it is printed and nothing is written.
Where the campaign's configuration names a `repository`, each call commits what it wrote and pushes it, and says whether the remote holds it.
"""
import fcntl, re, sys, time, unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
FETCH = HERE.parent / "resources" / "fetch"
sys.path.insert(0, str(HERE))
import registry as reg
import runlog
from conditions import REPEAT, conditions, reading

SIDE = ("search", "key", "page")                    # a searches file's columns that are no registry column
NOT_FILLED = ("id", "url", "source", "date_found", "submission", "removed_by", "route",   # what a row the registry holds does not gain from another sight of its listing
              "submission_at", "submission_session", "notes_submission", "status", "value", "fit", "notes_fit", "notes_target", "notes_sweep")
SUFFIX = {"inc", "incorporated", "ltd", "limited", "llc", "gmbh", "corp", "corporation", "co", "company", "sl", "sa", "plc", "pty", "ag", "bv", "srl", "the"}
NUMBER = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}|\d{5,}", re.I)   # a uuid, or a number: a shorter one is as often a year or a count
TRACKING = re.compile(r"(utm_|ref|trk|tracking|fbclid|gclid|gh_src|src$|source$|lever-|mc_)", re.I)


def tsv(path):
    """(header, rows as dicts), by column name; a short line is padded."""
    lines = Path(path).read_text().split("\n")
    header = lines[0].rstrip("\r").split("\t")
    return header, [dict(zip(header, l.rstrip("\r").split("\t") + [""] * len(header))) for l in lines[1:] if l.strip()]


def page_files(directory, i):
    """The files a listing's saved page may be: data/pages/<id>.md, or <id>.json, a skill's answer as it came."""
    return [Path(directory) / "data" / "pages" / f"{i}.{e}" for e in ("md", "json")]


def saved(directory):
    """The ids of the listings with a page saved."""
    return {p.stem for p in (Path(directory) / "data" / "pages").glob("*.*") if p.suffix in (".md", ".json")}


# ---- identity

def words(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s).casefold() if not unicodedata.combining(c))
    return re.findall(r"[^\W_]+", s)


def publisher(name):
    return tuple(sorted(set(words(name)) - SUFFIX))


def url_key(u):
    p = urllib.parse.urlsplit(u.strip())
    q = sorted((k, v) for k, v in urllib.parse.parse_qsl(p.query) if not TRACKING.match(k))
    return host_of(u.strip()) + p.path.rstrip("/") + ("?" + urllib.parse.urlencode(q) if q else "")


def applied_at(text):
    """The address the `Apply:` line of a page or of a listing file gives (specs/listing-file.md); empty where there is none. The line is one
    of those the text opens with, up to its first empty line: further down the words are the publisher's, and may be of another listing."""
    opening = re.split(r"\n[ \t]*\n|\n---\n", text.split("## Listing description\n", 1)[-1].lstrip("\n"), maxsplit=1)[0]
    m = re.search(r"^Apply: *(https?://\S+)", opening, re.M)
    return m[1].rstrip(".,;:!?)]}>'\"*") if m else ""


def numbers(*texts):
    """The uuids and the numbers of five digits or more in some addresses, or parts of them."""
    return {n.lower() for t in texts for n in NUMBER.findall(t)}


def host_of(url):
    try:
        return (urllib.parse.urlsplit(url).hostname or "").lower().removeprefix("www.")
    except ValueError:   # a route holds a page's words where it gives no address
        return ""


def site_of(sites, url):
    """The site entry whose host is the url's host or a parent of it, the longest such host first."""
    h, best, size = host_of(url), None, 0
    for s in sites:
        for sh in s["hosts"]:
            if (h == sh or h.endswith("." + sh)) and len(sh) > size:
                best, size = s, len(sh)
    return best


def kind_yaml(cfg):
    """What resources/fetch/<kind>.yaml says of the configuration's kind of listing; None where there is no such file."""
    kind = str(cfg.get("kind") or "")
    path = FETCH / f"{kind}.yaml"
    return yaml.safe_load(path.read_text()) or {} if re.fullmatch(r"[\w-]+", kind) and path.exists() else None


def live(r):
    """Whether a row counts among those that hold a listing: its submission was sent, or it is neither removed nor closed."""
    return r["submission"] == "sent" or not r["removed_by"] and r["submission"] != "closed"


def standing(rows, written, drawn=()):
    """(the row that stands, why) of the live rows that hold one listing (the methodology, Listings and their identity). `written` holds
    the ids of the listings whose submission is written, and `drawn` those of the listings drawn for a submitter with no outcome recorded."""
    rank = lambda r: 0 if r["submission"] == "sent" else 1 if r["id"] in drawn else {"held": 2, "tried": 3}.get(r["submission"], 3 if r["id"] in written else 4)
    first = min(rows, key=lambda r: (rank(r), len(r["id"]), r["id"]))   # ids are numbered in the order rows were entered
    tied = sum(rank(r) == rank(first) for r in rows) > 1
    return first, ("it was sent", "it was drawn to be sent, with no outcome recorded", "it is held", "its submission is written", "it was entered first")[4 if tied else rank(first)]


def named_in(form, r):
    """The id of the row that the notes of a row removed as a repeat name: the first in what was recorded of its submission, else the last
    in what was found of it; empty where they name none. `form` is the campaign's `id_format`."""
    said = [[i for i in re.findall(rf"\b{re.escape(reg.id_parts(form)[0])}\d+\b", r[c]) if i != r["id"]] for c in ("notes_submission", "notes_sweep")]
    return said[0][0] if said[0] else said[1][-1] if said[1] else ""


class Identity:
    """The registry's rows (and the finds taken in since) indexed by each way a listing is known. `directory` is the campaign's, for the
    addresses its listing files hold; without it the rows' own are all that is known."""

    def __init__(self, cfg, rows, directory=None):
        self.directory = directory
        self.sites = (kind_yaml(cfg) or {}).get("sites", [])
        copying = {s.get("site") or s["name"] for s in cfg.get("sources") or [] if s.get("republishes")}
        self.copying = [s for s in self.sites if s["name"] in copying]
        self.by_url, self.by_post, self.by_name, self.of_party, self.by_number = {}, {}, {}, {}, {}
        for r in rows:
            self.add(r["id"], r)

    def post_id(self, url):
        """`<site>:<id>` where the url's site gives its postings an id in the url (the form a searches file's `key` takes)."""
        if not (s := site_of(self.sites, url)):
            return None
        if m := re.search((s.get("interface") or {}).get("match", "(?!)"), url):
            g = m.groupdict()
            return f"{s['name']}:{g.get('id') or '/'.join(g.values())}"
        m = re.search(s.get("skill_arg", "(?!)"), url)
        return f"{s['name']}:{m.group(1)}" if m else None

    def carried(self, at):
        """The posting ids an address carries: of the site it is at, or else of one whose id an address elsewhere shows."""
        own = self.post_id(at)
        return [own] if own else [f"{s['name']}:{m[1]}" for s in self.sites if (m := re.search(s.get("elsewhere", "(?!)"), at))]

    def given(self, r):
        """The address on the `Apply:` line of a read row's listing file, where it carries a posting id that the row's url and route lack;
        empty otherwise."""
        url, route = (set(self.carried(r.get(c) or "")) for c in ("url", "route"))
        if not self.directory or not r.get("route") or route - url:   # a route with an id of its own is that address already
            return ""
        p = Path(self.directory) / "listings" / f"{r['id']}.md"
        at = applied_at(p.read_text(errors="replace")) if p.exists() else ""
        return at if set(self.carried(at)) - url else ""

    def posts(self, r):
        """The posting ids a row carries in its url, in its route and in its listing file's `Apply:` line. Of a closed row the url's alone:
        a copy closes while its original is still open."""
        at = [r.get("url") or ""] + ([r.get("route") or "", self.given(r)] if r.get("submission") != "closed" else [])
        return list(dict.fromkeys(p for a in at for p in self.carried(a)))

    def same(self, r):
        """{row id: posting id} of the other rows that carry a posting id this row carries."""
        return {i: p for p in self.posts(r) for i in self.by_post.get(p, []) if i != r["id"]}

    def platforms(self, r):
        """The platforms whose posting ids a row carries in its route and on its `Apply:` line."""
        return {p.split(":")[0] for p in self.posts({**r, "url": ""})}

    def addresses(self, r):
        """A row's url, its route and the address on its listing file's `Apply:` line, but for those at a site that republishes, whose numbers are its own."""
        p = Path(self.directory or "") / "listings" / f"{r['id']}.md"
        at = (r["url"], r["route"], applied_at(p.read_text(errors="replace")) if self.directory and r["route"] and p.exists() else "")
        return [a for a in at if host_of(a) and not site_of(self.copying, a)]

    def apart(self, r, s):
        """Whether two rows that hold one number in an address are two postings: their routes carry posting ids of one platform, or each has an
        address at one host holding that number, with a number in its path that the other's path lacks."""
        sites = lambda x: [(host_of(a), numbers(a), numbers(urllib.parse.urlsplit(a).path)) for a in self.addresses(x)]
        return bool(self.platforms(r) & self.platforms(s)) or any(h == k and a & b and m - n and n - m for h, a, m in sites(r) for k, b, n in sites(s))

    def numbered(self, r):
        """{row id: number} of the other rows of a row's party that hold a uuid or a number of five digits or more that it holds, unless `apart`."""
        if not (own := publisher(r["on_behalf_of"])):
            return {}
        if own not in self.by_number:
            index = self.by_number[own] = {}
            for i, x in self.of_party.get(own, {}).items():
                for n in numbers(*self.addresses(x)):
                    index.setdefault(n, []).append(i)
        return {i: n for n in sorted(numbers(*self.addresses(r))) for i in self.by_number[own].get(n, []) if i != r["id"] and not self.apart(r, self.of_party[own][i])}

    def account(self, r):
        """`<site>:<account>` where the url's site gives each publisher an account that the url carries; `own:<host>` where the host bears the publisher's name; empty where neither."""
        url = r["url"]
        name = (self.post_id(url) or "").split(":")[0]
        match = next(((s.get("interface") or {}).get("match") for s in self.sites if s["name"] == name), None)
        own = [v for k, v in re.search(match, url).groupdict().items() if k not in ("id", "slug")] if match else []
        if own:
            return f"{name}:{own[0].lower()}"
        host = host_of(url)
        name = "".join(w for w in words(r["source_name"]) if w not in SUFFIX)
        return f"own:{host}" if len(name) > 2 and any(x.replace("-", "").startswith(name) for x in host.split(".")[:-1]) else ""

    def names(self, r):
        """(publisher, title) keys of a row or find, one for each of its two publisher names."""
        t = tuple(sorted(words(r.get("title", ""))))
        return [(publisher(r.get(c, "")), t) for c in ("source_name", "on_behalf_of") if r.get(c, "").strip()]

    def add(self, rid, r):
        if r.get("url"):
            self.by_url.setdefault(url_key(r["url"]), []).append(rid)
        for p in self.posts(r):
            self.by_post.setdefault(p, []).append(rid)
        for n in self.names(r):
            self.by_name.setdefault(n, []).append((rid, r.get("location", "")))
        own = publisher(r.get("on_behalf_of", ""))
        self.of_party.setdefault(own, {})[rid] = r
        self.by_number.pop(own, None)

    def find(self, f, but=None):
        """(row id, how) where a row other than `but` holds the find; (None, '') where it does not; (None, reason) where a pair is unsettled."""
        first = lambda ids: next((i for i in ids if i != but), None)
        if f.get("url") and (rid := first(self.by_url.get(url_key(f["url"]), []))):
            return rid, "url"
        for t in (*self.posts(f), f.get("key")):
            if rid := first(self.by_post.get(t, [])):
                return rid, "posting id"
        doubt = ""
        for rid, placed in self.named(f, but):
            if placed:
                return rid, "publisher, title and place"
            doubt = f"{rid} has the publisher and title; its place or the find's is empty"
        return None, doubt

    def named(self, f, but=None):
        """(row id, whether both name a place) of each row other than `but` that has the publisher and title of `f`, at a place that is the
        same, or that one of the two leaves empty."""
        mine = set(words(f.get("location", "")))
        for n in self.names(f):
            for rid, place in self.by_name.get(n, []):
                theirs = set(words(place))
                if rid != but and (mine <= theirs or theirs <= mine):
                    yield rid, bool(mine and theirs)


def stands_for(cfg, by, ident, i):
    """The id of the row that stands for a listing whose row was removed as a repeat: a live row that carries a posting id of it, else the
    live row its notes name. The id given where the row is no repeat, or none is found. `by` holds the rows by id, `ident` their index."""
    if by[i]["removed_by"] != REPEAT:
        return i
    return next((x for x in (*ident.same(by[i]), named_in(cfg["id_format"], by[i])) if x in by and live(by[x])), i)


def load(directory):
    d = Path(directory).resolve()
    cfg = yaml.safe_load((d / "campaign.yaml").read_text()) or {}
    header, cells, _ = reg.read(d / "registry.tsv")
    return d, cfg, header, [dict(zip(header, c)) for c in cells]


def republishers(cfg):
    return {s["name"] for s in cfg.get("sources") or [] if s.get("republishes")}


def first_source(cell):
    """The source a listing was first found at: the first of its `source` cell's names."""
    return cell.split(",")[0].strip()


def gains(row, seen, copies):
    """What a row gains from another sight of its listing, a find or a row that repeats it: the sources it did not have and each value it
    lacks. `copies` are the sources that republish."""
    split = lambda cell: [x.strip() for x in cell.split(",") if x.strip()]
    have = split(row["source"])
    more = [x for x in split(seen.get("source", "")) if x not in have]
    out = {"source": ",".join(have + more)} if more else {}
    if not (first_source(seen.get("source", "")) in copies and first_source(row["source"]) not in copies):   # a copy's values are the copier's
        out |= {c: v for c, v in seen.items() if c in row and c not in SIDE + NOT_FILLED and v.strip() and not row[c].strip()}
    return out


# ---- match

def report_of(path):
    return Path(path).with_name(Path(path).stem + ".report.tsv")


def report_column(path, name, value):
    """Fill a column of the searches file's report, by column name, under the file's lock: `value` gives it from a search's line, and what a
    line holds already stays. A search with results and no line, because its run was cut off, or no report was kept, is given one."""
    with open(report_of(path), "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        head, *lines = [l.split("\t") for l in f.read().split("\n") if l.strip()] or [["search", "returned", "stopped"]]
        rows = [dict(zip(head, l)) for l in lines]
        found = Counter(x.get("search", "") for x in tsv(path)[1])
        rows += [{"search": n, "returned": str(k), "stopped": "cut off"} for n, k in found.items() if n not in {r.get("search") for r in rows}]
        head += [name] * (name not in head)
        for r in rows or (rows := [{}]):
            r[name] = r.get(name) or str(value(r))
        f.truncate(0)
        f.write("\n".join("\t".join(r.get(c, "") for c in head) for r in [dict(zip(head, head)), *rows]) + "\n")


def marked(path):
    """The mark a searches file carries: when it was entered, or `no: <why>`; empty where it waits."""
    report = report_of(path)
    return next((x["entered"] for x in tsv(report)[1] if x.get("entered")), "") if report.exists() else ""


def searches_files(directory):
    return sorted(p for p in (Path(directory) / "data" / "searches").glob("*.tsv") if not p.name.endswith(".report.tsv"))


def in_hand(directory):
    """The names, less their ending, of the searches files a run is still writing, or has written and is yet to enter."""
    from transitions import runs   # here, since it imports this file
    data = Path(directory) / "data"
    pid = re.match(r"pid (\d+)", lock.read_text()) if (lock := data / "transition-search.lock").exists() else None
    began = next((r.since for r in runs.under_way(directory, ["search"]) if pid and r.pid == int(pid[1])), None)
    return {m[1] for r in runlog.runs(data / "fetch.log", "fetch.py") if r.state == "working" or began and r.since >= began
            for *_, text in r.lines if (m := re.search(r" searches into (\S+)$", text))}


def waiting(directory):
    """The campaign's searches files that carry no mark and are in no run's hands."""
    held = in_hand(directory)
    return [p for p in searches_files(directory) if p.stem not in held and not marked(p)]


def match(directory, path):
    if said := marked(path):
        sys.exit(f"{Path(path).name} carries the mark `{said}`: nothing is matched")
    d, cfg, header, rows = load(directory)
    held = {r["id"]: r for r in rows}
    ident, copies = Identity(cfg, rows, d), republishers(cfg)
    fh, finds = tsv(path)
    new, plans, unsettled, repeats = [], {}, [], 0
    for f in finds:
        if not f.get("url", "").strip():
            unsettled.append((f["key"], "", "no url: not entered"))
            continue
        rid, how = ident.find(f)
        if rid is None:
            if how:
                unsettled.append((f["key"], how.split()[0], how))
            new.append(f)
            ident.add("find:" + f["key"], f)
        elif rid.startswith("find:"):
            repeats += 1
        else:
            rid = stands_for(cfg, held, ident, rid)
            sets = plans.setdefault(rid, {})
            sets |= gains({**held[rid], **sets}, f, copies)
    stmts = [reg.update(held[rid], sets, adds=("source",)) for rid, sets in plans.items() if sets]
    said = reg.write_rows(d, stmts)
    stamp = Path(path).stem
    out = d / "data" / "finds" / f"{stamp}.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join("\t".join(r) for r in [fh] + [[f[c] for c in fh] for f in new]) + "\n")
    counts = {}
    for f in new:
        counts[f.get("search", "")] = counts.get(f.get("search", ""), 0) + 1
    report_column(path, "new", lambda line: counts.get(line.get("search", ""), 0))
    if not new:
        mark(path)
    changed = sum(ok for _, ok in said)
    words = f"{len(new)} of {len(finds)} listings new" + (f", {changed} rows gained a source or value" if changed else "")
    print(f"returned {len(finds)}, held {len(plans)}, new {len(new)}, unsettled {len(unsettled)}"
          + (f"; {repeats} lines repeat a find above" if repeats else "") + f"; {changed} held rows gained a source or value"
          + (f", {len(said) - changed} changed meanwhile and were left" if len(said) > changed else ""))
    for k, row, why in unsettled:
        print(f"unsettled\t{k}\t{row}\t{why}")
    print("finds file:", out)
    return words


def mark(path, words=None):
    report_column(path, "entered", lambda _: words or time.strftime("%Y-%m-%d %H:%M"))


def leave(directory, why, paths):
    """Mark the searches files among the paths as not to be entered."""
    named = {p.name.removesuffix(".report.tsv") + ".tsv" if p.name.endswith(".report.tsv") else p.name for p in map(Path, paths)}
    files = [p for p in searches_files(directory) if p.name in named]
    if lost := named - {p.name for p in files} - {Path(p).name for p in paths if Path(p).is_dir()}:
        print(f"no searches file of the campaign: {', '.join(sorted(lost))}")
    held = in_hand(directory)
    for p in [p for p in files if not marked(p)]:
        if p.stem in held:
            print(f"{p.name}: a run is writing it or entering it; not marked")
            continue
        mark(p, "no: " + reg.cell(why))
        print(f"{p.name}: not to be entered")
    if kept := sum(marked(p) not in ("", "no: " + reg.cell(why)) for p in files):
        print(f"{kept} carried a mark already and keep it")


# ---- enter

def insert(directory, rows):
    """Enter the rows, {column: value}, each with an empty id that registry.py numbers; {url: id} of the rows the registry gained."""
    before = {r["id"] for r in load(directory)[3]}
    rows = [{c: reg.cell(v) for c, v in r.items()} for r in rows]
    reg.sql(directory, "\n".join("INSERT INTO registry (id, " + ", ".join(r) + ") VALUES ('', " + ", ".join(reg.lit(v) for v in r.values()) + ");" for r in rows))
    out = {}
    for r in load(directory)[3]:
        if r["id"] not in before:
            out.setdefault(r["url"], r["id"])
    return out


def add(directory, address, source="applicant"):
    """Enter one listing by its address alone. Nothing shows yet whether a condition removes it, so it is opened and read like any other."""
    d, cfg, header, rows = load(directory)
    if not host_of(address):
        sys.exit(f"{address} is no web address; nothing entered")
    find, by, ident = {"key": "", "url": address, "source": source}, {r["id"]: r for r in rows}, Identity(cfg, rows, d)
    rid, _ = ident.find(find)
    if not rid:
        rid = insert(d, [{"url": address, "source": source, "date_found": time.strftime("%Y-%m-%d")}])[address]
        print(f"{rid} entered; `transition.py {directory} readable --ids {rid}` opens and reads it")
        return f"{rid} entered, by its address"
    row = by[rid := stands_for(cfg, by, ident, rid)]
    print(f"{rid} holds it: {', '.join(filter(None, (row['title'], row['on_behalf_of']))) or row['url']}; `transition.py {directory} report --ids {rid}` says how it stands")
    if (more := gains(row, find, republishers(cfg))) and reg.write_rows(d, [reg.update(row, more, adds=("source",))])[0][1]:
        return f"{rid} was found again: {source}"


def take(directory, paths):
    """Take searches files another run left through match, check and enter."""
    from transitions import Run, in_git, search   # here, since they import this file
    of = {p.resolve() for p in searches_files(directory)}
    if missing := [p for p in paths if Path(p).resolve() not in of]:
        sys.exit(f"no searches file of the campaign: {', '.join(missing)}")
    run, taken = Run(directory), False
    if run.at_once("search") < 1:
        sys.exit("at_once.search is 0 in campaign.yaml, and no condition checker is called")
    with run.holding("search") as mine:
        if not mine:
            sys.exit(1)   # `holding` has said which run works it
        for p in map(Path, paths):
            if said := marked(p):
                print(f"{p.name} carries the mark `{said}`: nothing is taken")
            elif p.resolve() not in {x.resolve() for x in waiting(directory)}:
                print(f"{p.name}: a run is still writing it")
            else:
                search.take(run, p.resolve())
                taken = True
        if taken:
            search.settle(run)
            if repo := in_git(run.cfg()):
                print("the campaign's record:", repo.carried(run))



def enter(directory, finds_path, result_path=None):
    d, cfg, header, rows = load(directory)
    fh, finds = tsv(finds_path)
    if not result_path and reading(cfg):
        sys.exit("the configuration has `score` conditions that reading settles: give the condition checker's result file, so that no find is entered with its title unchecked")
    lines, bad = reg.read_jsonl(result_path) if result_path else ([{"key": f["key"]} for f in finds], [])
    for b in bad:
        print(b)
    result = {l["key"]: l for l in lines}
    known = conditions(cfg, ("read", "score"))
    if bad := [c for c in fh if c not in SIDE and c not in header]:
        sys.exit(f"the finds file has columns the registry lacks: {', '.join(bad)}")
    ident, today = Identity(cfg, rows, d), time.strftime("%Y-%m-%d")
    entered, skipped = [], {"no line": 0, "now held": 0, "unknown condition": 0}
    for f in finds:
        r = result.get(f["key"])
        if r is None:
            skipped["no line"] += 1
        elif ident.find(f)[0]:
            skipped["now held"] += 1
            print(f"{f['key']}: the registry now holds it as {ident.find(f)[0]}; not entered, and a later search that returns it adds its source")
        elif r.get("removed_by", "").strip() and r["removed_by"].strip() not in known:
            skipped["unknown condition"] += 1
            print(f"{f['key']}: removed_by {r['removed_by']!r} is no condition of the configuration; not entered")
        else:
            row = {c: f[c].strip() for c in fh if c not in SIDE + ("route",) and f[c].strip()}   # that column shows a listing was read
            row.setdefault("date_found", today)
            if r.get("removed_by", "").strip():
                row["removed_by"] = r["removed_by"].strip()
                why = f"{today} removed by {row['removed_by']}: {r.get('words', '').strip()}"
                row["notes_sweep"] = "; ".join(x for x in (row.get("notes_sweep"), why) if x)
            entered.append((f, row))
            ident.add("find:" + f["key"], f)
    ids = insert(d, [row for _, row in entered]) if entered else {}
    saved = 0
    for f, row in entered:
        rid = ids.get(reg.cell(row["url"]))
        if rid is None:
            print(f"{f['key']}: no new row with its url after the write")
        elif f.get("page", "").strip() and (d / "data" / f["page"]).exists():
            body = [l for l in (d / "data" / f["page"]).read_text().split("\n")]
            date = next((l[8:].strip() for l in body if l.startswith("fetched: ")), today)
            body = [l for l in body if not re.match(r"fetched(_by)?: ", l)]
            md = page_files(d, rid)[0]
            md.parent.mkdir(parents=True, exist_ok=True)
            try:
                with open(md, "x") as out:
                    out.write(f"fetched: {date}\nfetched_by: results\n" + "\n".join(body))
                saved += 1
            except FileExistsError:
                print(f"{rid}: a page is already saved; the find's text is not written over it")
    removed = sum(1 for _, r in entered if r.get("removed_by"))
    left = ", ".join(f"{n} {k}" for k, n in skipped.items() if n) or "none"
    searches = d / "data" / "searches" / f"{Path(finds_path).stem}.tsv"
    if searches.exists() and not marked(searches) and all(ident.find(f)[0] for f in finds):
        mark(searches)
    print(f"entered {len(entered)} ({removed} removed by the checker's line, {saved} pages saved); not entered: {left}")
    return f"{len(entered)} finds entered, {removed} of them removed by a condition"


def main():
    campaign, verb, *rest = sys.argv[1:] if len(sys.argv) > 2 else sys.exit(__doc__)
    if verb == "repeats" and rest in ([], ["--dry-run"]):
        import batches   # here, since batches imports this file
        return batches.repeats(campaign, dry=bool(rest))
    from transitions import by_hand   # here, since it imports this file
    if verb == "take" and rest:
        return take(campaign, rest)
    if verb == "leave" and rest[1:]:
        return leave(campaign, rest[0], rest[1:])
    if verb not in ("add", "match", "enter") or not 0 < len(rest) < (2 if verb == "match" else 3):
        sys.exit(__doc__)
    with by_hand(campaign) as did:
        did.extend(filter(None, [match(campaign, *rest) if verb == "match" else enter(campaign, *rest) if verb == "enter" else add(campaign, *rest)]))


if __name__ == "__main__":
    main()
