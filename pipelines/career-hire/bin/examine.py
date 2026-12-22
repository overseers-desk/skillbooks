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
  examine.py compare <document> <held document>... [--stands <file>...] [-o <file>]
  examine.py step <1|2|4|5|6> <application> [<document> | <top>...] [--advert <text>] [--party <name>] [--renderings <file>...]
             [--held <file>...] [--stands <file>...] [--skill <prose-stethoscope folder>] [--outline <file>] [--title <t>] [--where <w>] [--wait]
  examine.py finish <application> [<document>] [--head <file>...]

advert writes the text of a posting as it was saved: a page's HTML (its JobPosting description where it carries one), a JSON reply (the field at the dotted --field
path, or else its longest string, whose path it names), or text as it stands.
build writes <folder>/<YYYY-MM-DD-HHMM>-<name>.md, the time read from the clock: the head files (the candidate's
page style, then this document's own header), then the parts in order, the first paragraph wrapped in a block of the given id where --lead names one.
copy joins the parts in order and replaces template markup by the words the reader sees, by the renderings
file's lines (a Python regular expression, matched line by line unless it opens with (?s), a tab, its replacement). judges, comments and common-sense write briefs from the
wordings kept in confinement/, a folder a job; agents answer them, each into the brief's name with .reply.
tally reads the replies present, names those missing, and exits. readers summarises prose-stethoscope's table.
compare sets each sentence of the document against every sentence of each held document named; a shared run found
in a --stands file (a named source, or the record whose wording stands) is left out.
step does a step of methodology/hire.md outside the writer, in examine/<approaches|draft-1|version-2|version-3>/: it writes the inputs
once, prints each agent due (start, send, again) and logs it to that folder's commands.txt with each call's output, and once every reply
is in prints the writer's next step with its brackets filled and the command for the next step. The version read is <document>, or the one
dated document in the application's folder. --wait watches for replies until an agent is due or the step is done. Nothing here starts an agent.
finish puts the candidate's page style (--head) at the top of a document that lacks it, and typesets a document that holds Typst markup, printing what the
writer is to be sent where that fails. It then closes the document on a comment naming the version of HIRE, from methodology/hire.md, and each version
of prose-stethoscope that the application's commands.txt files show was run. copy, step and compare leave comments out, so no reader is shown it.
"""
import contextlib, difflib, html, io, json, re, shlex, subprocess, sys, time
from datetime import datetime
from pathlib import Path

BRIEFS = Path(__file__).resolve().parent.parent / "confinement"
RUN, NEAR = 7, 2
COMMENT = re.compile(r"<!--.*?-->", re.S)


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


def rendered(t, renderings):
    t = COMMENT.sub("", t)
    for f in renderings:
        for line in Path(f).read_text().splitlines():
            if "\t" in line and not line.startswith("#"):
                pattern, replacement = line.split("\t", 1)
                t = re.sub(pattern, replacement, t, flags=re.M)
    return t.strip() + "\n"


def copy(args):
    pos, opts = split_options(args, "--renderings")
    Path(pos[0]).write_text(rendered("\n\n".join(Path(p).read_text().strip() for p in pos[1:]), opts["--renderings"]))
    print(pos[0])


def judges(round_dir, advert, party, x, y):
    d, x, y = Path(round_dir), Path(x), Path(y)
    d.mkdir(parents=True, exist_ok=True)
    (d / "pair.txt").write_text(f"X = {x.name}\nY = {y.name}\n")
    jd = Path(advert).read_text()
    for w in "ab":
        brief = (BRIEFS / "judge-choice" / f"judges-{w}.md").read_text().replace("{party}", party).strip()
        for order, (one, two) in {"XY": (x, y), "YX": (y, x)}.items():
            p = d / f"{w}-{order}.prompt"
            p.write_text(f"{brief}\n\n=== THE ADVERTISEMENT ===\n\n{jd}\n\n=== VERSION 1 ===\n\n{one.read_text()}\n\n"
                         f"=== VERSION 2 ===\n\n{two.read_text()}\n\nWrite your answer as instructed above.\n")
            print(p)


def common_sense(out_dir, advert, copy_):
    d = Path(out_dir)
    d.mkdir(parents=True, exist_ok=True)
    p = d / "common-sense.prompt"
    p.write_text((BRIEFS / "common-sense-reader" / "common-sense.md").read_text().strip() + "\n\n=== THE ADVERTISEMENT ===\n\n"
                 + Path(advert).read_text() + "\n\n=== THE DOCUMENT ===\n\n" + Path(copy_).read_text())
    print(p)


def comments(round_dir, advert, document):
    d = Path(round_dir)
    d.mkdir(parents=True, exist_ok=True)
    brief, jd, text = ((BRIEFS / "judge-comments" / "comments.md").read_text().strip(), Path(advert).read_text(), Path(document).read_text())
    p = d / "comments.prompt"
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
    t = COMMENT.sub("\n", t)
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
    if len(pos) < 2:
        sys.exit(__doc__)
    mine, others = Path(pos[0]), [Path(p) for p in pos[1:]]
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
                    found.setdefault(r, set()).add(str(o))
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


FOLDER = {2: "approaches", 4: "draft-1", 5: "version-2", 6: "version-3"}
CV_MODULES = "stance,impression,selection,detraction,construction"  # the modules prose-stethoscope's SKILL.md lists for a CV
FACTS = {"reader line": "reader-line", "reading-for": "reading-for", "taken-for": "taken-for", "must-not-conclude": "unwanted"}
WAIT = 100  # seconds --wait watches for replies: inside a shell command's default two minutes, and the five a session's cache lives
OPTIONS = ("--advert", "--party", "--renderings", "--held", "--stands", "--skill", "--outline", "--title", "--where")


def turn(n):
    parts = re.split(r"^## (\d+)\. .*\n", (BRIEFS / "writer" / "turns.md").read_text(), flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))[str(n)].strip()


def captured(fn, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(*args)
    return buf.getvalue().rstrip()


def ask(due, prompt, verb="start", after=None):
    """True when the prompt's reply is in. Otherwise the prompt is due now, or awaited where the step's commands.txt
    (due["told"]) shows an earlier call asked for it."""
    if prompt.with_suffix(".reply").exists() and prompt.with_suffix(".reply").read_text().strip():
        return True
    due["awaited" if f"{verb}: {prompt}" in due["told"] else "now"].append((verb, prompt, after))
    return False


def again(due, prompt):
    """A reply that is in but incomplete: due to be asked again, unless it was asked again after the reply was written."""
    asked = [float(t) for t in re.findall(rf"^again: {re.escape(str(prompt))} @(\S+)", due["told"], re.M)]
    late = asked and prompt.with_suffix(".reply").stat().st_mtime <= max(asked)
    due["awaited" if late else "now"].append(("again", prompt, None))


def choice(due, prompt):
    if not ask(due, prompt):
        return None
    m = re.findall(r"CHOICE:\s*([12])", prompt.with_suffix(".reply").read_text())
    if not m:
        again(due, prompt)
        return None
    return prompt.stem.split("-")[1][int(m[-1]) - 1]


def approaches(d, o, due, notes):
    """Step 2: the approaches in pairs, the winner of each meeting the next. Returns the writer's next message once one has won."""
    tops, letters, outline = o["tops"], "abcdefghij"[:len(o["tops"])], o["--outline"][0]
    for letter, top in zip(letters, tops):
        c = d / f"{letter}.txt"
        if not c.exists():
            text = re.sub(r"(?s)<!--.*?-->\n*", "", Path(top).read_text()).strip() + "\n\n" + Path(outline).read_text().strip()
            c.write_text(rendered(text, o["--renderings"]))
            notes.append(f"{c}: {top} over {outline}, HTML comments and template markup taken out")
    win, level = letters[0], []
    for new in letters[1:]:
        pair = d / f"{win.upper()}-{new.upper()}"
        if not pair.exists():
            notes.append(captured(judges, pair, o["--advert"][0], " ".join(o["--party"]), d / f"{win}.txt", d / f"{new}.txt"))
        votes = [choice(due, pair / f"{s}.prompt") for s in ("a-XY", "b-YX")]
        if None not in votes and votes[0] != votes[1]:
            votes += [choice(due, pair / f"{s}.prompt") for s in ("a-YX", "b-XY")]
        if None in votes:
            return None
        captured(tally, pair)
        if votes.count("Y") > votes.count("X"):
            win = new
        elif votes.count("Y") == votes.count("X"):
            level.append(f"{pair.name} is level, so shows no preference: {win.upper()} went forward.")
    tallies = "\n".join(f"{t.parent.name}: " + t.read_text().strip().replace("\n", "; ") for t in sorted(d.glob("*/tally.txt")))
    replies = "\n".join(f"  {r}" for r in sorted(d.glob("*/*.reply")))
    return (f"Approach {win.upper()} has won.\n{tallies}\n" + "".join(x + "\n" for x in level) +
            f"Fill <what was said for it and against it> from the judges' replies, saying where a pair was level:\n{replies}",
            turn(3).replace("<approach>", f"{win.upper()}, `{tops[letters.index(win)]}`"))


def facts(app):
    """The brief's four closing sentences, a file each in examine/facts/, taken from brief.md unless they are there already."""
    d = app / "examine" / "facts"
    files = {v: d / f"{v}.txt" for v in FACTS.values()}
    if all(f.exists() for f in files.values()):
        return files
    brief = (app / "brief.md").read_text()
    for name, v in FACTS.items():
        m = re.search(rf"^\*\*{name}:?\*\*:?[ \t]*(\S.*)$", brief, re.M | re.I) or re.search(rf"^#+[ \t]*{name}[ \t]*\n+(\S.*)$", brief, re.M | re.I)
        if not m:
            sys.exit(f"brief.md has no sentence under the name {name}. Write each of {', '.join(map(str, files.values()))} from the brief's closing "
                     "sentences, one sentence a file, and run this again.")
        d.mkdir(parents=True, exist_ok=True)
        if not files[v].exists():
            files[v].write_text(m.group(1).strip() + "\n")
    return files


def sentence_readers(app, d, o, due, notes):
    """prose-stethoscope's prompts for the step's copy, one run; True when every module has its reply."""
    f, s = facts(app), d / "stethoscope"
    cmd = ["python3", str(Path(o["--skill"][0]) / "stethoscope.py"), str(d / "copy.txt"), "--reader", f["reader-line"].read_text().strip(),
           "--modules", f"{CV_MODULES},{BRIEFS / 'sentence-readers' / 'grain.md'}"] + \
        [x for k in ("taken-for", "unwanted", "reading-for") for x in ("--fact", f"{k}=@{f[k]}")]
    if not (s / "lines.txt").exists():
        r = subprocess.run(cmd + ["--prompts", str(s)], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stdout + r.stderr)
        (s / "lines.txt").write_text(r.stdout)
        notes.append(f"$ {shlex.join(cmd + ['--prompts', str(s)])}\n{r.stdout.strip()}")
    whole = True
    for line in (s / "lines.txt").read_text().split("\n"):
        ps = [Path(p) for p in line.split("\t") if p]
        for i, p in enumerate(ps):
            if not ask(due, p, "send" if i else "start", ps[i - 1].name if i else None):
                whole = False
                break
    if not whole:
        return False
    r = subprocess.run(cmd + ["--replies", str(s)], capture_output=True, text=True)
    (s / "table.tsv").write_text(r.stdout)
    (s / "table-notes.txt").write_text(r.stderr)
    captured(readers, [str(s / "table.tsv"), "-o", str(s / "readers.txt")])
    rows = [dict(zip(r.stdout.split("\n")[0].split("\t"), row.split("\t"))) for row in r.stdout.split("\n")[1:] if row.startswith("-\t")]
    for row in rows:
        for module, cell in row.items():
            if cell == "no complete reply":
                again(due, s / f"{module.split(':')[0]}.{row['run']}.prompt")
    return not rows


def shared(compare_txt):
    """The sentences compare found shared, with the shared words, and without the held documents' paths, which the writer is not handed."""
    out = []
    for sentence, runs in re.findall(r"^HERE: (.*)\n((?:  \[.*\n?)+)", compare_txt.read_text(), re.M):
        found = [re.sub(r"^  \[\d+\] (.*?)  <- .*$", r"\1", r) for r in runs.rstrip("\n").split("\n")]
        out.append(f"- {sentence}\n  shared: " + " | ".join(found))
    return "\n".join(out)


def document(app, named):
    """The document named, or the one dated document in the application's folder."""
    dated = [p for p in app.glob("*.md") if re.search(r"\d{4}-\d{2}-\d{2}", p.name)]
    if not named and len(dated) != 1:
        sys.exit(f"Name the document after the application's folder: the folder holds {len(dated)} dated documents.")
    return Path(named or dated[0])


def reading(n, app, d, o, due, notes):
    """Steps 4, 5 and 6: the version's copy and its readers or judges. Returns the writer's next message once every reply is in."""
    if not (d / "copy.txt").exists():
        doc = document(app, o["doc"])
        text = rendered(doc.read_text(), o["--renderings"])
        left = [line for line in text.split("\n") if re.search(r"\{=\w+\}|^:::|<[a-z][\w-]*>|^#\w+\[", line)]
        if left:
            sys.exit("The reader's copy would still hold template markup; give a renderings file for it with --renderings and run this again:\n" + "\n".join(left))
        (d / "copy.txt").write_text(text)
        notes.append(f"{d / 'copy.txt'}: the reader's copy of {doc}")
        if n == 4 and o["--held"]:
            captured(compare, [str(doc), *o["--held"], *(["--stands", *o["--stands"]] if o["--stands"] else []), "-o", str(d / "compare.txt")])
            notes.append(f"{d / 'compare.txt'}: {doc} against " + ", ".join(o["--held"]))
        elif n == 4:
            notes.append("No document this employer holds was named (--held), so compare was not run.")
    if n == 5:
        if not (d / "comments").exists():
            notes.append(captured(comments, d / "comments", o["--advert"][0], d / "copy.txt"))
        p = d / "comments" / "comments.prompt"
        return ask(due, p) and ("", turn(5).replace("<where>", f"`{p.with_suffix('.reply')}`"))
    whole = sentence_readers(app, d, o, due, notes)
    if n == 6:
        return whole and ("", turn(6).replace("<where>", f"`{d / 'stethoscope' / 'readers.txt'}`, with the table in `{d / 'stethoscope' / 'table.tsv'}`"))
    if not (d / "common-sense").exists():
        notes.append(captured(common_sense, d / "common-sense", o["--advert"][0], d / "copy.txt"))
    reply = d / "common-sense" / "common-sense.reply"
    chose = sorted((app / "examine" / FOLDER[2]).glob("*/a-XY.prompt"))[-1]  # the first judge of the last pair, who goes on to read the draft
    if not (ask(due, reply.with_suffix(".prompt"), "send", chose) and whole):
        return None
    text = turn(4).replace("<where>", f"`{d / 'stethoscope' / 'readers.txt'}` (the table is `{d / 'stethoscope' / 'table.tsv'}`) and `{reply}`")
    found = shared(d / "compare.txt") if (d / "compare.txt").exists() else ""
    m = re.search(r"^<Where the draft shares wording[^:]*: (.*)>\s*$", text, re.M)
    text = text.replace(m.group(0), m.group(1).replace("<list>. ", "\n\n" + found + "\n\n") if found else "").strip()
    one = re.search(r"(?ms)^\W*4\. ONE SENTENCE\W*\n+(.*?)(?=^\W*\d\. [A-Z]|\Z)", reply.read_text())
    return (f"The common-sense reader's ONE SENTENCE, in {reply}:\n\n" + (one.group(1).strip() if one else "(not found under that name: read the reply)"), text)


def step(args):
    wait = "--wait" in args
    pos, opts = split_options([a for a in args if a != "--wait"], *OPTIONS)
    if len(pos) < 2 or pos[0] not in ("1", "2", "4", "5", "6"):
        sys.exit(__doc__)
    n, app = int(pos[0]), Path(pos[1]).resolve()
    text_options = ("--party", "--title", "--where")
    o = {k: ([" ".join(v)] if v else []) if k in text_options else [str(Path(p).resolve()) for p in v] for k, v in opts.items()}
    common = [x for k in OPTIONS if o[k] and k not in ("--outline", "--title", "--where") for x in (k, *o[k])]
    me = ["python3", str(Path(__file__).resolve()), "step"]
    if n == 1:
        if not (o["--title"] and o["--where"]):
            sys.exit("step 1 takes --title <the post's title> and --where <where the advertisement and the research on file are>")
        print("The writer's first message is the text of prompt.md, then what its working place holds (confinement/writer/handed.md), then step 1. "
              "Send each later step by continuing the same agent.\n\n=== prompt.md ===\n\n" + (BRIEFS / "writer" / "prompt.md").read_text().strip() +
              "\n\n=== step 1 ===\n\n" + turn(1).replace("<title>", o["--title"][0]).replace("<where>", o["--where"][0]) +
              "\n\n=== step 2, once the writer has stopped ===\n\n" + turn(2) + "\n\n=== once it has named its files, run ===\n\n" +
              shlex.join(me + ["2", str(app)]) + " <each approach's top, in order> --outline <the outline they share> " + shlex.join(common))
        return
    need = {2: ("--advert", "--party", "--outline"), 4: ("--advert", "--skill"), 5: ("--advert",), 6: ("--skill",)}[n]
    if [k for k in need if not o[k]] or (n == 2 and len(pos) < 4):
        sys.exit(f"step {n} needs {', '.join(need)}" + (" and the approaches' top files" if n == 2 else ""))
    o["tops"], o["doc"] = [str(Path(p).resolve()) for p in pos[2:]], (str(Path(pos[2]).resolve()) if n > 2 and len(pos) > 2 else None)
    cmd = shlex.join(me + [str(n), str(app)] + (o["tops"] + ["--outline", *o["--outline"]] if n == 2 else [o["doc"]] if o["doc"] else []) + common)
    d = app / "examine" / FOLDER[n]
    d.mkdir(parents=True, exist_ok=True)
    log, notes, until = d / "commands.txt", [], time.time() + WAIT
    while True:
        due = {"told": log.read_text() if log.exists() else "", "now": [], "awaited": []}
        done = approaches(d, o, due, notes) if n == 2 else reading(n, app, d, o, due, notes)
        if done or due["now"] or not wait or not due["awaited"] or time.time() > until:
            break
        time.sleep(5)
    out = notes[:]
    if due["now"]:
        out += ["Due now. Each line names a prompt: start a fresh agent on it (start), continue the agent that answered the prompt named "
                "after it (send), or give it again to the agent that answered it (again). In each case the agent's whole message is: "
                "Read the file <the prompt> and write your whole answer to the file <the prompt with .reply in place of .prompt>."]
        out += [f"{v}: {p}" + (f" @{time.time():.0f}" if v == "again" else f" (after {after})" if after else "") for v, p, after in due["now"]]
        out += [f"Then, in the same message, run this in the foreground, where it returns within two minutes with what is due: {cmd} --wait"]
    elif not done:
        out += ["Awaiting the replies to:"] + [f"  {p}" for _, p, _ in due["awaited"]]
        out += ["An agent that has finished without writing its reply file is given the same message again."]
        out += [f"Run this in the foreground, where it returns within two minutes with what is due: {cmd} --wait"]
    else:
        head, message = done
        nxt = {2: 4, 4: 5, 5: 6}.get(n)
        out += [f"Step {n}: every reply is in.", head, "Send the writer this, by continuing the same agent:", "", message, ""]
        out += [f"When the writer has stopped, run: {shlex.join(me + [str(nxt), str(app)] + common)}" if nxt else
                f"When the writer has written the fourth version and its account, run: {shlex.join(me[:-1] + ['finish', str(app)])} --head <the candidate's page style, where there is one>"]
    text = "\n".join(x for x in out if x is not None)
    with log.open("a") as f:
        f.write(f"$ {cmd}{' --wait' if wait else ''}\n{text}\n\n")
    print(text)


def stethoscope_version(skill):
    """An installed plugin's folder is named by its commit; a checkout is asked for the last commit that changed the skill."""
    installed = skill.parents[1].name
    if re.fullmatch(r"[0-9a-f]{12}", installed):
        return installed
    return subprocess.run(["git", "-C", str(skill), "log", "-1", "--format=%h", "--abbrev=12", "--", "."], capture_output=True, text=True, check=True).stdout.strip()


def typeset(text):
    """What the typesetter said against the text, or nothing."""
    body = subprocess.run(["pandoc", "-f", "markdown", "-t", "typst"], input=text, capture_output=True, text=True, check=True).stdout
    rule = "#let horizontalrule = line(length: 100%)\n"  # pandoc writes the name and defines it only in its own template
    r = subprocess.run(["typst", "compile", "-", "-"], input=(rule + body).encode(), capture_output=True)
    return r.stderr.decode() if r.returncode else ""


def finish(args):
    pos, opts = split_options(args, "--head")
    app = Path(pos[0]).resolve()
    doc = document(app, pos[1] if len(pos) > 1 else None)
    hire = re.search(r"^Version (\S+)$", (BRIEFS.parent / "methodology" / "hire.md").read_text(), re.M).group(1)
    logs = "".join(p.read_text() for p in (app / "examine").glob("*/commands.txt"))
    skills = dict.fromkeys(re.findall(r"(/\S+)/stethoscope\.py", logs))
    if not skills:
        sys.exit(f"No commands.txt under {app / 'examine'} shows a run of prose-stethoscope.")
    heard = " and ".join(dict.fromkeys(stethoscope_version(Path(s)) for s in skills))
    text = re.sub(r"\n*<!-- Made with HIRE .*?-->\s*\Z", "", doc.read_text(), flags=re.S).rstrip()
    for head in (Path(h).read_text().rstrip() for h in opts["--head"]):
        if head.split("\n")[1] not in text:  # the line after the block's fence
            text = f"{head}\n\n{text}"
            print(f"{doc} lacked the page style, which is now at its top.")
    if "{=typst}" in text and (said := typeset(text)):
        doc.write_text(text + "\n")
        sys.exit("Send the writer this, by continuing the same agent, and run this again when it has stopped:\n\n" + turn(7).replace("<what it said>", said.strip()))
    doc.write_text(f"{text}\n\n<!-- Made with HIRE {hire}, prose-stethoscope {heard} -->\n")
    print(f"{doc}: HIRE {hire}, prose-stethoscope {heard}")


COMMANDS = {"advert": (advert, None), "build": (build, None), "copy": (copy, None), "judges": (judges, 5), "comments": (comments, 3), "common-sense": (common_sense, 3),
            "tally": (tally, 1), "readers": (readers, None), "compare": (compare, None), "step": (step, None), "finish": (finish, None)}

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
