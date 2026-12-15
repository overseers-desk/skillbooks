#!/usr/bin/env python3
"""The computed parts of HIRE's E: the advertisement's text, copies for readers, briefs for agents, tallies, and the comparison.

Usage:
  examine.py advert <saved-posting> [--field <path>] [-o <file>]
  examine.py build <folder> <name> <part>... --head <file>... [--lead <id>]
  examine.py copy <out> <part>... [--renderings <file>]
  examine.py judges <round-dir> <advertisement> <party> <X> <Y>
  examine.py comments <round-dir> <advertisement> <document>
  examine.py common-sense <out-dir> <advertisement> <copy>
  examine.py tally <round-dir>
  examine.py readers <table.tsv> [-o <file>]
  examine.py compare <document> <search-dir> [<more documents>...] [--stands <file>...] [-o <file>]

advert writes the text of a posting as it was saved: a page's HTML (its JobPosting description where it carries one), a JSON reply (the field at the dotted --field
path, or else its longest string, whose path it names), or text as it stands.
build writes <folder>/<YYYY-MM-DD-HHMM>-<name>.md, the time read from the clock: the head files (the candidate's
page style, then this document's own header), then the parts in order, the first paragraph wrapped in a block of the given id where --lead names one.
copy joins the parts in order and replaces template markup by the words the reader sees, by the renderings
file's lines (a Python regular expression, matched line by line unless it opens with (?s), a tab, its replacement). judges, comments and common-sense write briefs from the
wordings kept under briefs/ beside this program; agents answer them, each into the brief's name with .reply.
tally reads the replies present, names those missing, and exits. readers summarises prose-stethoscope's table.
compare sets each sentence of the document against every sentence of the newest document of the same kind in
each other folder of the search, and of any more documents named; a shared run found in a --stands file (a named
source, or the record whose wording stands) is left out. Nothing here starts an agent or waits for one.
"""
import difflib, html, json, re, sys
from datetime import datetime
from pathlib import Path

BRIEFS = Path(__file__).resolve().parent / "briefs"
RUN, NEAR = 7, 2


def split_options(args, *names):
    """Positional arguments, and each named option's values (an option takes the arguments up to the next one)."""
    pos, opts, cur = [], {n: [] for n in names}, None
    for a in args:
        if a in names:
            cur = a
        elif cur:
            opts[cur].append(a)
        else:
            pos.append(a)
    return pos, opts


def emit(text, out):
    print(text)
    if out:
        Path(out[0]).write_text(text + "\n")


def build(args):
    pos, opts = split_options(args, "--head", "--lead")
    if len(pos) < 3 or not opts["--head"]:
        sys.exit(__doc__)
    out = Path(pos[0]) / f"{datetime.now():%Y-%m-%d-%H%M}-{pos[1]}.md"
    if out.exists():
        sys.exit(f"{out} exists: wait for the clock to turn")
    parts = "\n\n".join(Path(p).read_text().strip() for p in pos[2:])
    if opts["--lead"]:
        lead, _, rest = parts.partition("\n\n")
        parts = f"::: {{#{opts['--lead'][0]}}}\n{lead}\n:::\n\n{rest}"
    head = "\n".join(Path(h).read_text().rstrip() for h in opts["--head"])
    out.write_text(head + "\n\n" + parts.strip() + "\n")
    print(out)


def copy(args):
    pos, opts = split_options(args, "--renderings")
    t = "\n\n".join(Path(p).read_text().strip() for p in pos[1:])
    for f in opts["--renderings"]:
        for line in Path(f).read_text().splitlines():
            if "\t" in line and not line.startswith("#"):
                pattern, replacement = line.split("\t", 1)
                t = re.sub(pattern, replacement, t, flags=re.M)
    Path(pos[0]).write_text(t.strip() + "\n")
    print(pos[0])


def judges(round_dir, advert, party, x, y):
    d, x, y = Path(round_dir), Path(x), Path(y)
    d.mkdir(parents=True, exist_ok=True)
    (d / "pair.txt").write_text(f"X = {x.name}\nY = {y.name}\n")
    jd = Path(advert).read_text()
    for w in "ab":
        brief = (BRIEFS / f"judges-{w}.md").read_text().replace("{party}", party).strip()
        for order, (one, two) in {"XY": (x, y), "YX": (y, x)}.items():
            p = d / f"{w}-{order}.prompt"
            p.write_text(f"{brief}\n\n=== THE ADVERTISEMENT ===\n\n{jd}\n\n=== VERSION 1 ===\n\n{one.read_text()}\n\n"
                         f"=== VERSION 2 ===\n\n{two.read_text()}\n\nWrite your answer as instructed above.\n")
            print(p)


def common_sense(out_dir, advert, copy_):
    d = Path(out_dir)
    d.mkdir(parents=True, exist_ok=True)
    p = d / "common-sense.prompt"
    p.write_text((BRIEFS / "common-sense.md").read_text().strip() + "\n\n=== THE ADVERTISEMENT ===\n\n"
                 + Path(advert).read_text() + "\n\n=== THE DOCUMENT ===\n\n" + Path(copy_).read_text())
    print(p)


def comments(round_dir, advert, document):
    d = Path(round_dir)
    d.mkdir(parents=True, exist_ok=True)
    jd, text = Path(advert).read_text(), Path(document).read_text()
    for w in "ab":
        brief = (BRIEFS / f"comments-{w}.md").read_text().strip()
        for k in "12":
            p = d / f"comments-{w}-{k}.prompt"
            p.write_text(f"{brief}\n\n=== THE ADVERTISEMENT ===\n\n{jd}\n\n=== THE DOCUMENT ===\n\n{text}\n")
            print(p)


def tally(round_dir):
    d = Path(round_dir)
    rows, wins, first, missing = [], {"X": 0, "Y": 0}, 0, []
    for p in sorted(d.glob("*.prompt")):
        r = p.with_suffix(".reply")
        if not r.exists():
            missing.append(r.name)
            continue
        m = re.findall(r"CHOICE:\s*([12])", r.read_text())
        if not m:
            rows.append(f"{p.stem}: no choice")
            continue
        c = int(m[-1])
        won = p.stem.split("-")[1][c - 1]
        wins[won] += 1
        first += c == 1
        rows.append(f"{p.stem}: chose {c} = {won}")
    out = (d / "pair.txt").read_text().strip() + "\n" + "\n".join(rows) + \
        f"\nX {wins['X']}, Y {wins['Y']}; the version read first chosen {first} of {sum(wins.values())}\n"
    if missing:
        out += "missing: " + ", ".join(missing) + "\n"
    (d / "tally.txt").write_text(out)
    print(out, end="")


def readers(args):
    pos, opts = split_options(args, "-o")
    lines = Path(pos[0]).read_text().split("\n")
    head = lines[0].split("\t")
    seen = {}
    for line in lines[1:]:
        if not line.strip():
            continue
        row = dict(zip(head, line.split("\t")))
        flags = [c.split(":")[0] + "." + n for c in head if ":" in c and "*" in row.get(c, "")
                 for n, v in zip(c.split(":")[1].split(","), row[c].split(",")) if "*" in v]
        why = " | ".join(w for w in row.get("why", "").split(" | ") if any(w.startswith(f.split(".")[0] + ":") for f in flags))
        if row["sentence"] == "-":  # a module with no complete reply: its prompt is sent again, not read as clean
            flags, why = [c.split(":")[0] + " NO COMPLETE REPLY" for c in head if row.get(c) == "no complete reply"], row.get("why", "")
        if flags:
            s = seen.setdefault(row["sentence"], {"text": row.get("text", "")[:100], "runs": {}, "why": []})
            s["runs"].setdefault(row["run"], []).extend(flags)
            s["why"].append(f"r{row['run']}: {why}")
    out = []
    for sentence, s in seen.items():
        both = set.intersection(*(set(f) for f in s["runs"].values())) if len(s["runs"]) > 1 else set()
        runs = " | ".join(f"r{r}: {','.join(f)}" for r, f in sorted(s["runs"].items()))
        out.append(f"{sentence} {'BOTH: ' + ','.join(sorted(both)) if both else '-'} | {runs} | {s['text']}")
        out += ["      " + w for w in s["why"]]
    emit("\n".join(out) or "no row flagged", opts["-o"])


def words(s):
    return re.findall(r"[a-z0-9][a-z0-9'’%+-]*", s.lower())


def sentences(t):
    t = re.sub(r"```.*?```", "\n", t, flags=re.S)
    t = re.sub(r"`#\w+\[([^\]]*)\]\[([^\]]*)\]`\{=\w+\}", r"\n\1\n\2\n", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"^:::.*$", "\n", t, flags=re.M)
    t = re.sub(r"[*_#>|`]", " ", t)
    out = []
    for line in t.split("\n"):
        for s in re.split(r"(?<=[.!?;:])\s+", re.sub(r"^\s*[-–•]\s*", "", line)):
            if words(s):
                out.append((s.strip(), words(s)))
    return out


def compare(args):
    pos, opts = split_options(args, "--stands", "-o")
    mine, search = Path(pos[0]).resolve(), Path(pos[1]).resolve()
    own = mine.parent.parent if mine.parent.name == "superseded" else mine.parent
    m = re.match(r"\d{4}-\d{2}-\d{2}-\d{4}-([a-z]+)-.*?(\.\w+)?\.md$", mine.name)
    if not m:
        sys.exit(f"{mine.name}: not a stamped document (YYYY-MM-DD-HHMM-<kind>-…md)")
    kind, lang = m.group(1), m.group(2) or ""
    others = [Path(p) for p in pos[2:]]
    for d in sorted(p for p in search.iterdir() if p.is_dir() and p != own):
        docs = sorted(p for p in d.glob(f"*-{kind}-*{lang}.md") if re.match(r"\d{4}-\d{2}-\d{2}-\d{4}-", p.name))
        if docs:
            others.append(docs[-1])
    stands = " ".join(words(" ".join(Path(f).read_text() for f in opts["--stands"])))
    theirs = [(o, sentences(o.read_text())) for o in others]
    out = ["compared with:"] + [f"  {o}" for o in others]
    for s, w in sentences(mine.read_text()):
        found = {}
        for o, ss in theirs:
            for s2, w2 in ss:
                sm = difflib.SequenceMatcher(None, w, w2, autojunk=False)
                blocks = sm.get_matching_blocks()
                runs = [" ".join(w[b.a:b.a + b.size]) for b in blocks if b.size >= RUN]
                runs = [r for r in runs if not stands or " ".join(x for x in r.split() if x not in
                        ("i", "my", "me", "we", "our", "he", "his", "him")) not in stands]
                near = len(w) >= 8 and max(len(w), len(w2)) - sum(b.size for b in blocks) <= NEAR
                for r in runs or (["(near: differs by two words or fewer)"] if near else []):
                    found.setdefault(r, set()).add(o.parent.name)
        if found:
            out.append(f"\nHERE: {s}")
            out += [f"  [{len(wh)}] {r}  <- {', '.join(sorted(wh))}" for r, wh in found.items()]
    emit("\n".join(out), opts["-o"])


def page_text(s):
    if s.count("&lt;") > s.count("<"):
        s = html.unescape(s)
    s = re.sub(r"(?is)<(script|style)\b.*?</\1\s*>", "", s)
    s = re.sub(r"(?i)<li\b[^>]*>", "\n- ", s)
    s = re.sub(r"(?i)</?(p|div|br|ul|ol|tr|section|article|h[1-6])\b[^>]*>", "\n", s)
    s = html.unescape(re.sub(r"<[^>]+>", "", s))
    lines = [re.sub(r"\s+", " ", line).strip() for line in s.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def job_posting(page):
    for block in re.findall(r"(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>", page):
        try:
            d = json.loads(block)
        except ValueError:
            continue
        for item in d if isinstance(d, list) else d.get("@graph", [d]):
            if isinstance(item, dict) and item.get("@type") == "JobPosting" and item.get("description"):
                return item["description"]


def strings(o, path=""):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from strings(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from strings(v, f"{path}.{i}" if path else str(i))


def advert(args):
    pos, opts = split_options(args, "--field", "-o")
    if len(pos) != 1:
        sys.exit(__doc__)
    s = Path(pos[0]).read_text()
    try:
        found = dict(strings(json.loads(s)))
    except ValueError:
        found = None
    if found is not None:
        path = opts["--field"][0] if opts["--field"] else max(found, key=lambda k: len(found[k]))
        if path not in found:
            sys.exit(f"{pos[0]}: no string at {path}")
        print(f"[{pos[0]}: {path}]", file=sys.stderr)
        s = found[path]
    elif job_posting(s):
        print(f"[{pos[0]}: JobPosting description]", file=sys.stderr)
        s = job_posting(s)
    if re.search(r"<(p|div|br|li|h[1-6]|body)\b|&lt;(p|div|br|li)\b", s, re.I):
        s = page_text(s)
    emit(s.strip(), opts["-o"])


COMMANDS = {"advert": (advert, None), "build": (build, None), "copy": (copy, None), "judges": (judges, 5), "comments": (comments, 3), "common-sense": (common_sense, 3),
            "tally": (tally, 1), "readers": (readers, None), "compare": (compare, None)}

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    fn, n = COMMANDS[sys.argv[1]]
    if n is None:
        fn(sys.argv[2:])
    elif len(sys.argv) - 2 != n:
        sys.exit(__doc__)
    else:
        fn(*sys.argv[2:])
