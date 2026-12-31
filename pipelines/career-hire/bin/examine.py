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
  examine.py step <1|2|4|5|6> <application> [--advert <text>] [--party <name>] [--renderings <file>...]
             [--held <file>...] [--stands <file>...] [--sources <file or folder>...] [--skill <prose-stethoscope folder>]
             [--writer <model>] [--judge <model>] [--title <t>] [--where <w>] [--wait]
  examine.py version <application>
  examine.py finish <application> [--head <file>...] [--writer <model>]
  examine.py next <run>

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
step reads the numbered records and prints each dispatch due and the next writer message. --wait watches for replies.
--held compares each version to the named documents. Step 6 looks up the third draft's quotations under --sources.
version starts the next draft with just the preceding CV. Steps 4, 5 and 6 do this once the readers have replied.
finish puts the candidate's page style (--head) at the top of a document that lacks it, and typesets the document into the PDF of
the same name beside it, printing what the writer is to be sent where that fails. It then closes the document on a comment naming the version of HIRE, from methodology/hire.md, the model that wrote it where --writer gives one, and each version
of prose-stethoscope recorded on the drafts. copy, step and compare leave comments out, so no reader is shown it.
next is what the relay of a run started by batch.py runs: it reads the run folder's run.json, its next.log, the agents' transcripts and the
application's folder, waits while an agent it sent a message to is at work, and then prints each agent to start or send to, the writer's
messages included, running step and finish itself; a run that has ended has end.txt, and next says so. A message whose agent leaves
nothing is given again twice, and then the run stops. A message whose agent's turn was ended by an API error is given again too, after a pause
that grows (PAUSES), to the writer as a step that was cut off; when an error ends it after the last pause, next writes cut.txt, and the post is
batch.py's to take up again.
Where run.json names a writer_model, the writer is a Codex model: next starts its turn as a process of its own (bin/writer.py), reads its reply and its
errors from the run's writer/ folder, and treats a failed turn as an API error that ended an agent's turn.
"""
import contextlib, difflib, hashlib, html, io, json, os, re, shlex, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

import records as rec
import writer as cx  # a Codex writer: codex() and outcome()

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


def public(text):
    return rec.parts(text)[0] if rec.CV in text or rec.NOTES in text else text


def rendered(t, renderings):
    t = COMMENT.sub("", public(t))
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


def judges(round_dir, advert, party, x, y, selected=None):
    d, x, y = Path(round_dir), Path(x), Path(y)
    d.mkdir(parents=True, exist_ok=True)
    if selected is None:
        (d / "pair.txt").write_text(f"X = {x.name}\nY = {y.name}\n")
    jd = Path(advert).read_text()
    for w in "ab":
        brief = (BRIEFS / "judge-choice" / f"judges-{w}.md").read_text().replace("{party}", party).strip()
        for order, (one, two) in {"XY": (x, y), "YX": (y, x)}.items():
            if selected is not None and f"{w}-{order}" not in selected:
                continue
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
    t = COMMENT.sub("\n", public(t))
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


def handoffs(app):
    """The relay and the external skill exchange files outside the writer's view."""
    key = hashlib.sha256(str(app.resolve()).encode()).hexdigest()
    return Path.home() / ".local/state/hire/handoffs" / key


def provenance(app, author=None):
    hire = re.search(r"^Version (\S+)$", (BRIEFS.parent / "methodology" / "hire.md").read_text(), re.M).group(1)
    return dict(hire=hire, run=app.name[1:-8] if app.name.startswith(".") and app.name.endswith(".writing") else app.name,
                author=author)

CV_MODULES = "stance,impression,selection,detraction,construction"  # the modules prose-stethoscope's SKILL.md lists for a CV
FACTS = {"reader line": "reader-line", "reading-for": "reading-for", "taken-for": "taken-for", "must-not-conclude": "unwanted"}
WAIT = 100  # seconds --wait watches for replies: inside a shell command's default two minutes, and the five a session's cache lives
OPTIONS = ("--advert", "--party", "--renderings", "--held", "--stands", "--sources", "--skill", "--writer", "--judge", "--title", "--where")


def turn(n):
    parts = re.split(r"^## (\d+)\. .*\n", (BRIEFS / "writer" / "turns.md").read_text(), flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))[str(n)].strip()


def fill(text, about, found):
    """The turn with its line `<Where ... about ...: ...>` filled with what was found, or without that line where nothing was. What was found
    takes the place of <list> as a block of lines, and of <why> as it stands."""
    m = re.search(rf"^<Where [^:]*{about}[^:]*: (.*)>\n*", text, re.M)
    return text.replace(m.group(0), m.group(1).replace(" <list>. ", f"\n\n{found}\n\n").replace("<why>", found) + "\n\n" if found else "").strip()


def captured(fn, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(*args)
    return buf.getvalue().rstrip()


def ask(due, prompt, verb="start", after=None):
    """Ask once, then wait for the reply."""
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


def approaches(app, d, o, due):
    path = app / rec.OPENINGS
    options = rec.openings(path.read_text())
    for letter in "ABC":
        top = COMMENT.sub("", options[letter]).strip()
        content = rendered(top + "\n\n" + options["Outline"], o["--renderings"])
        if not (d / letter).exists():
            (d / letter).write_text(content)
        elif (d / letter).read_text() != content:
            sys.exit("An approach changed during the vote.")
    win, tally_lines, replies = "A", [], []
    for new in "BC":
        pair = d / f"{win}-{new}"
        votes = []
        for batch in (("a-XY", "b-YX"), ("a-YX", "b-XY")):
            if votes and votes[0] == votes[1]:
                break
            missing = [key for key in batch if not (pair / (key + ".prompt")).exists()]
            if missing:
                captured(judges, pair, o["--advert"][0], " ".join(o["--party"]), d / win, d / new, missing)
            for key in batch:
                prompt = pair / (key + ".prompt")
                target = path.parent / f"{len(replies)+2:02}-judge-{pair.name}-{key}.md"
                one, two = (win, new) if key.endswith("XY") else (new, win)
                vote = choice(due, prompt)
                votes.append(vote)
                if vote and not target.exists():
                    target.write_text(rec.record(prompt.with_suffix(".reply").read_text(), **o["reader"],
                                                 versions=[one, two], choice=win if vote == "X" else new))
                replies.append(f"- `{target.relative_to(app)}`: Version 1 is {one}, Version 2 is {two}")
            if None in votes:
                return None
        x, y = votes.count("X"), votes.count("Y")
        line = f"{win} {x}, {new} {y}."
        if x == y:
            line += f" No preference. {win} went forward."
        if y > x:
            win = new
        tally_lines.append(line)
    decision = f"Approach {win} has won.\n" + "\n".join(tally_lines)
    if "Decision" not in options:
        with path.open("a") as out:
            out.write("\n\n## Decision\n\n" + decision + "\n")
    elif options["Decision"] != decision:
        sys.exit("The recorded decision differs from the tally.")
    return decision, turn(3).replace("<approach>", win).replace("<replies>", "\n".join(replies))


def closing(brief):
    """Each of the brief's closing sentences found under its name, or None; where a list is nested under the name, its items joined."""
    found = {}
    for name in FACTS:
        bold = rf"^(?:[-*+][ \t]+)?\*\*{name}:?\*\*:?[ \t]*"
        if m := re.search(bold + r"(\S.*)$", brief, re.M | re.I) or re.search(rf"^#+[ \t]*{name}[ \t]*\n+(\S.*)$", brief, re.M | re.I):
            found[name] = m.group(1).strip()
        elif m := re.search(bold + r"\n(?:[ \t]*\n)?((?:[ \t]*[-*+][ \t]+(?!\*\*)\S.*\n?)+)", brief, re.M | re.I):
            found[name] = " ".join(re.sub(r"^\s*[-*+]\s+", "", x).strip() for x in m.group(1).splitlines() if x.strip())
        elif m := re.search(bold + r"\n(?:[ \t]*\n)*([ \t]*[^-*+#\s].*)$", brief, re.M | re.I):  # the name alone on its line, its sentence on the next
            found[name] = m.group(1).strip()
        else:
            found[name] = None
    return found


def sentence_readers(app, n, d, o, due):
    """The skill exchanges temporary files. Its validated stdout is the stored table."""
    table, draft = app / rec.TABLES[n], app / rec.DRAFTS[n-4]
    if table.exists():
        return True
    s = d / "skill"
    facts = {FACTS[key]: value for key, value in closing((app / rec.BRIEF).read_text()).items()}
    if not all(facts.values()):
        sys.exit("The brief lacks one or more reader sentences.")
    skill = Path(o["--skill"][0])
    cmd = ["python3", str(skill / "stethoscope.py"), str(d / "copy.txt"), "--reader", facts["reader-line"],
           "--modules", f"{CV_MODULES},{BRIEFS / 'sentence-readers' / 'grain.md'}"]
    for k in ("taken-for", "unwanted", "reading-for"):
        cmd += ["--fact", f"{k}={facts[k]}"]
    if not (s / "lines.txt").exists():
        r = subprocess.run(cmd + ["--prompts", str(s)], capture_output=True, text=True)
        if r.returncode or not r.stdout.strip():
            sys.exit(r.stderr or "The skill returned no prompts.")
        modules = [Path(p).name.split(".")[0] for line in r.stdout.splitlines() for p in line.split("\t")]
        rec.stamp(draft, stethoscope=stethoscope_version(skill), modules=modules, reader=o["reader"]["author"],
                  facts=facts, runs=1)
        (s / "lines.txt").write_text(r.stdout)
    whole = True
    for line in (s / "lines.txt").read_text().splitlines():
        ps = [Path(p) for p in line.split("\t") if p]
        for i, p in enumerate(ps):
            if not ask(due, p, "send" if i else "start", ps[i-1] if i else None):
                whole = False
                break
    if not whole:
        return False
    r = subprocess.run(cmd + ["--replies", str(s)], capture_output=True)
    lines = r.stdout.decode().splitlines()
    if not lines or not lines[0].startswith("sentence\trun\t") or not lines[0].endswith("\twhy\ttext"):
        sys.exit(r.stderr.decode() or "Invalid sentence table.")
    missing = [line for line in lines[1:] if line.startswith("-\t")]
    for line in missing:
        row = dict(zip(lines[0].split("\t"), line.split("\t")))
        for module, cell in row.items():
            if cell == "no complete reply":
                again(due, s / f"{module.split(':')[0]}.{row['run']}.prompt")
    if missing and (due["now"] or due["awaited"]):
        return False
    if r.returncode or missing:
        sys.exit(r.stderr.decode() or "Incomplete sentence table.")
    table.write_bytes(r.stdout)
    return True


def shared(compared):
    """The sentences compare found shared, with the shared words, and without the held documents' paths, which the writer is not handed."""
    out = []
    for sentence, runs in re.findall(r"^HERE: (.*)\n((?:  \[.*\n?)+)", compared, re.M):
        found = [re.sub(r"^  \[\d+\] (.*?)  <- .*$", r"\1", r) for r in runs.rstrip("\n").split("\n")]
        out.append(f"- {sentence}\n  shared: " + " | ".join(found))
    return "\n".join(out)


def flat(s):
    return " " + " ".join(re.findall(r"\w+", s.lower())) + " "


def flat_file(f):
    """A file's words, or nothing where it cannot be read or is no text, as git tells it: by a null byte near its start."""
    try:
        data = f.read_bytes()
    except OSError:
        return ""
    t = "" if b"\0" in data[:8000] else data.decode(errors="replace")
    return flat(page_text(t) if f.suffix.lower() in (".html", ".htm") else t)


def look_up(app, sources):
    """The words quoted in the second column of the third draft’s source table that were not found, each with the source its row names, and, where
    nothing was looked up, why. They are searched in the sources outside the application's folder and in any file the row names. What lies on
    the writer's bench is searched for a row that names it or gives an address, and for no other, since the bench may hold trial copies of the
    CV, in which its own words would be found. Case, punctuation and line breaks do not count."""
    claims = app / rec.DRAFTS[2]
    try:
        lines = rec.parts(claims.read_text())[1].splitlines()
    except OSError:
        return "", "the third draft’s notes could not be read"
    rows = [r for r in (re.split(r"(?<!\\)\|", line.strip())[1:-1] for line in lines) if len(r) > 2]
    parts = [(p.strip(), r[2].strip()) for r in rows for q in re.findall(r'["“]([^"“”]+)["”]', r[1]) for p in re.split(r"\.\.\.|…|\[[^\]]*\]", q)]
    if not parts:
        return "", "no row in the third draft’s notes has words in double quotes in its second column"
    given, bench = [], []
    for s in map(Path, sources):
        for f in s.rglob("*") if s.is_dir() else [s]:
            if f.is_file() and app not in f.parents:
                (bench if s / "bench" in f.parents else given).append(flat_file(f))

    def found(words, source):
        named = [base / name for name in re.findall(r"[\w./-]+\.\w+", source) for base in (*map(Path, sources), app, claims.parent)]
        texts = given + [flat_file(f) for f in named if f.is_file()] + (bench if "://" in source else [])
        return any(flat(words) in t for t in texts)

    return "\n".join(f'- "{p}" ({source})' for p, source in parts if flat(p).strip() and not found(p, source)), ""


def version(app, index=None, writer=None):
    """Seed each revision once. Keep the notes and private metadata with the version they concern."""
    app = Path(app)
    if index is None:
        index = next((i for i in range(1, 4) if not (app / rec.DRAFTS[i]).exists()), None)
        if index is None:
            sys.exit("All four versions are present.")
    target = app / rec.DRAFTS[index]
    if not target.exists():
        cv, _ = rec.parts((app / rec.DRAFTS[index - 1]).read_text())
        target.write_text(rec.record(rec.draft(cv, ""), **provenance(app, writer)))
    print(target.relative_to(app))


def reading(n, app, d, o, due):
    doc = app / rec.DRAFTS[n-4]
    text = rendered(doc.read_text(), o["--renderings"])
    left = [line for line in text.splitlines() if re.search(r"\{=\w+\}|^:::|<[a-z][\w-]*>|^#\w+\[", line)]
    if left:
        sys.exit("Reader copy still contains template markup:\n" + "\n".join(left))
    copy_path = d / "copy.txt"
    if not copy_path.exists():
        copy_path.write_text(text)
    elif copy_path.read_text() != text:
        sys.exit("The draft changed during its reading.")
    whole = n == 5 or sentence_readers(app, n, d, o, due)
    where = []
    if n in rec.TABLES and whole:
        table = rec.TABLES[n]
        summary = captured(readers, [str(app / table)])
        where.append(f"`{table}` (flagged sentences follow)\n\n{summary}\n")
    head = ""
    if n in rec.COMMENTS:
        report = app / rec.COMMENTS[n]
        if not report.exists():
            folder = d / "review"
            if n == 4:
                p = folder / "common-sense.prompt"
                chosen = sorted((handoffs(app) / "2").glob("*/a-XY.prompt"))[-1]
                if not p.exists():
                    captured(common_sense, folder, o["--advert"][0], copy_path)
                ready = ask(due, p, "send", chosen)
            else:
                p = folder / "comments.prompt"
                if not p.exists():
                    captured(comments, folder, o["--advert"][0], copy_path)
                ready = ask(due, p)
            if not ready:
                return None
            report.write_text(rec.record(p.with_suffix(".reply").read_text(), **o["reader"]))
        where.append(f"`{report.relative_to(app)}`")
        if n == 4:
            one = re.search(r"(?ms)^\W*4\. ONE SENTENCE\W*\n+(.*?)(?=^\W*\d\. [A-Z]|\Z)", report.read_text())
            head = one.group(1).strip() if one else "Read the common-sense report."
    if not whole:
        return None
    held = [str(doc), *o["--held"], *(["--stands", *o["--stands"]] if o["--stands"] else [])]
    text = fill(turn(n).replace("<where>", " and ".join(where)), "shares wording", o["--held"] and shared(captured(compare, held)))
    if n == 6:
        missing, why = look_up(app, o["--sources"])
        text = fill(fill(text, "not found", missing), "not looked up", why)
    return head, text


def step(args):
    wait = "--wait" in args
    pos, opts = split_options([a for a in args if a != "--wait"], *OPTIONS)
    if len(pos) < 2 or pos[0] not in ("1", "2", "4", "5", "6"):
        sys.exit(__doc__)
    n, app = int(pos[0]), Path(pos[1]).resolve()
    text_options = ("--party", "--title", "--where", "--writer", "--judge")
    o = {k: ([" ".join(v)] if v else []) if k in text_options else [str(Path(p).resolve()) for p in v] for k, v in opts.items()}
    common = [x for k in OPTIONS if o[k] and k not in ("--title", "--where") for x in (k, *o[k])]
    me = ["python3", str(Path(__file__).resolve()), "step"]
    if n == 1:
        for stage in (rec.BRIEF.parent, rec.OPENINGS.parent, rec.DRAFTING):
            (app / stage).mkdir(parents=True, exist_ok=True)
        if not (o["--title"] and o["--where"]):
            sys.exit("step 1 takes --title <the post's title> and --where <where the advertisement and the research on file are>")
        print("The writer's first message is the text of prompt.md, then what its working place holds (confinement/writer/handed.md), then step 1. "
              "Send each later step by continuing the same agent.\n\n=== prompt.md ===\n\n" + (BRIEFS / "writer" / "prompt.md").read_text().strip() +
              "\n\n=== step 1 ===\n\n" + turn(1).replace("<title>", o["--title"][0]).replace("<where>", o["--where"][0]) +
              "\n\n=== step 2, once the writer has stopped ===\n\n" + turn(2) + "\n\n=== once it has written the approaches, run ===\n\n" +
              shlex.join(me + ["2", str(app)]) + " " + shlex.join(common))
        return
    need = {2: ("--advert", "--party"), 4: ("--advert", "--skill"), 5: ("--advert",), 6: ("--skill", "--sources")}[n]
    if len(pos) != 2 or any(not o[k] for k in need):
        sys.exit(f"step {n} needs the application and {', '.join(need)}")
    writer = next(iter(o["--writer"]), None)
    o["reader"] = provenance(app, next(iter(o["--judge"]), None))
    cmd = shlex.join(me + [str(n), str(app), *common])
    work = handoffs(app)
    d = work / str(n)
    d.mkdir(mode=0o700, parents=True, exist_ok=True)
    log, until = d / "dispatch", time.time() + WAIT
    if n == 2:
        for path in (rec.BRIEF, rec.OPENINGS):
            rec.stamp(app / path, **provenance(app, writer))
        (app / rec.DRAFTING).mkdir(exist_ok=True)
    else:
        rec.stamp(app / rec.DRAFTS[n-4], **provenance(app, writer))
    while True:
        due = {"told": log.read_text() if log.exists() else "", "now": [], "awaited": []}
        done = approaches(app, d, o, due) if n == 2 else reading(n, app, d, o, due)
        if done or due["now"] or not wait or not due["awaited"] or time.time() > until:
            break
        time.sleep(5)
    if done and n > 2:
        new = captured(version, app, n-3, writer)
        done = done[0], done[1].replace("<version>", new)
    out = []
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
        last = shlex.join(me[:-1] + ["finish", str(app)] + (["--writer", writer] if writer else []))
        out += [f"When the writer has stopped, run: {shlex.join(me + [str(nxt), str(app)] + common)}" if nxt else
                f"When the writer has written the fourth version and its account, run: {last} (add --head and the page style’s path where there is one)"]
    text = "\n".join(x for x in out if x is not None)
    if due["now"]:
        with log.open("a") as f:
            for verb, prompt, _ in due["now"]:
                f.write(f"{verb}: {prompt} @{time.time()}\n")
    if done and n > 2:
        shutil.rmtree(d)
        if n == 4 and (work / "2").exists():
            shutil.rmtree(work / "2")
        if not any(work.iterdir()):
            work.rmdir()
    print(text)
    return due, done


def stethoscope_version(skill):
    """An installed plugin's folder is named by its commit; a checkout is asked for the last commit that changed the skill."""
    installed = skill.resolve().parents[1].name
    if re.fullmatch(r"[0-9a-f]{12}", installed):
        return installed
    return subprocess.run(["git", "-C", str(skill), "log", "-1", "--format=%h", "--abbrev=12", "--", "."], capture_output=True, text=True).stdout.strip() or None


def typeset(text, pdf):
    """What the typesetter said against the text, or nothing once it has written the PDF."""
    body = subprocess.run(["pandoc", "-f", "markdown", "-t", "typst"], input=text, capture_output=True, text=True, check=True).stdout
    rule = "#let horizontalrule = line(length: 100%)\n"  # pandoc writes the name and defines it only in its own template
    r = subprocess.run(["typst", "compile", "-", "-"], input=(rule + body).encode(), capture_output=True)
    if r.returncode:
        return r.stderr.decode()
    pdf.write_bytes(r.stdout)
    return ""


def finish(args, run=None):
    pos, opts = split_options(args, "--head", "--writer")
    app = Path(pos[0]).resolve()
    writer = next(iter(opts["--writer"]), None)
    last = app / rec.DRAFTS[-1]
    writer = writer or rec.metadata(last.read_text())[0].get("author")
    rec.stamp(last, **provenance(app, writer))
    text, _ = rec.parts(last.read_text())
    text = text.rstrip()
    versions = [rec.metadata((app / rec.DRAFTS[i]).read_text())[0].get("stethoscope") for i in (0, 2)]
    heard = " and ".join(dict.fromkeys(v or "unknown" for v in versions))
    hire = provenance(app)["hire"]
    fmt = (run or {}).get("document_name") or "{date}-{time}"
    at = datetime.fromtimestamp(last.stat().st_mtime)
    stem = fmt.format(date=at.strftime("%Y-%m-%d"), time=at.strftime("%H%M"),
                      post=(run or {}).get("post", app.name), slug=(run or {}).get("slug", "cv"))
    if Path(stem).name != stem or not stem:
        sys.exit("document_name must produce a single filename")
    doc = app / (stem + ".md")
    for head in (Path(h).read_text().rstrip() for h in opts["--head"]):
        if (head.split("\n", 2)[1] if "\n" in head else head) not in text:  # the line after the block's fence
            text = f"{head}\n\n{text}"
            print(f"{doc} lacked the page style, which is now at its top.")
    if said := typeset(text, doc.with_suffix(".pdf")):
        sys.exit("Send the writer this, by continuing the same agent, and run this again when it has stopped:\n\n" + turn(7).replace("<what it said>", said.strip()))
    by = f", written by {writer}" if writer else ""
    doc.write_text(f"{text}\n\n<!-- Made with HIRE {hire}{by}, prose-stethoscope {heard} -->\n")
    print(f"{doc} and {doc.with_suffix('.pdf')}: HIRE {hire}{by}, prose-stethoscope {heard}")
    print(f"Review the notes in {last} for outstanding concerns and any form answers.")
    return doc


TRY = 2  # times an instruction is given again, where its agent left nothing, before the run stops
PAUSES = (60, 240)  # seconds before a message is given again after the first error to end its agent's turn, and after the second; the error after the last pause cuts the run off
AFTER = "after an error"  # closes the line in next.log of a message given again because an error ended its agent's turn
SEEN = 60  # seconds a message sent may take to reach its agent


def transcript(f):
    """What next reads of an agent's transcript: each message given it (entry, time, text), each end of a turn with an answer (entry, its
    words, a list), and the error's words where the last thing in it is an API error, else None. An agent can go on by itself after an error."""
    given, ends, words, error = [], [], {}, None
    for i, line in enumerate(f.read_text(errors="replace").split("\n")):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        m, kind = e.get("message") or {}, e.get("type")
        c = m.get("content")
        if kind in ("user", "assistant", "api-request"):
            error = None
        if kind == "user":
            t = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text")
            if t.strip() and not t.lstrip().startswith("<system-reminder>"):
                given.append((i, e.get("timestamp", ""), " ".join(t.split())))
        elif kind == "assistant":
            said = words.setdefault(e.get("requestId") or i, [])
            said += [x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text"] if isinstance(c, list) else []
            if e.get("isApiErrorMessage"):
                error = " ".join(" ".join(said).split())
            elif m.get("stop_reason") == "end_turn":
                ends.append((i, said))
    return given, ends, error


def holder(agents, fragment):
    """The agent most recently given a message holding the fragment, the entry at which it was, and how many times any agent was given it."""
    frag, found = " ".join(fragment.split()), []
    for aid, (given, _, _) in agents.items():
        found += [(t, aid, i) for i, t, text in given if frag in text]
    if not found:
        return None, None, 0
    t, aid, i = max(found)
    return aid, i, len(found)


def answer(agents, aid, at):
    """The last words of the agent's first turn to end with an answer after entry `at`; None where none has."""
    return next(("\n".join(said).strip() for i, said in agents[aid][1] if i > at), None) if aid else None


def made(app, s, since):
    """Check that the requested work is present before advancing the same writer."""
    path = rec.BRIEF if s == 1 else rec.OPENINGS if s == 2 else rec.DRAFTS[min(s, 6)-3]
    f = app / path
    if not f.is_file() or s <= 3 and f.stat().st_mtime <= since:
        return str(path)
    try:
        if s == 2:
            rec.openings(f.read_text())
        if s >= 3 and not rec.parts(f.read_text())[1]:
            return f"notes in {path}"
    except ValueError as exc:
        return f"{path}: {exc}"
    return None


def next_(args):
    """Prints what the relay of a run does next, from what is on disk: the run's next.log, the agents' transcripts and the application's folder."""
    if len(args) != 1:
        sys.exit(__doc__)
    run = Path(args[0]).resolve()
    r = json.loads((run / "run.json").read_text())
    log, cut, until = run / "next.log", run / "cut.txt", time.time() + WAIT
    over = lambda: next((f for f in (run / "end.txt", cut) if f.exists()), None)
    again = lambda key: sum(x[2] == key and x[-1] == AFTER for x in sent)
    while not over():
        sent = [line.split("\t") for line in log.read_text().split("\n") if line] if log.exists() else []
        agents = {f.stem[6:]: transcript(f) for f in sorted(Path(r["subagents"]).glob("agent-*.jsonl"))}
        busy, unseen, errors = [], [], {}
        for key in dict.fromkeys(x[2] for x in sent):
            times = [float(x[0]) for x in sent if x[2] == key]
            if key.startswith("writer:") and is_codex(r):   # its turns are read from the record: only the last message can be at work
                if key == [x[2] for x in sent if x[2].startswith("writer:")][-1]:
                    n = sum(x[2].startswith("writer:") for x in sent)
                    over_turn = run / "writer" / f"exit-{n}"
                    if not over_turn.exists():
                        busy.append(key)
                    elif (wrong := cx.outcome(run / "writer", n)[1]) is not None:
                        if again(key) < len(PAUSES) and time.time() < over_turn.stat().st_mtime + PAUSES[again(key)]:
                            busy.append(key)
                        else:
                            errors[key] = wrong
                continue
            aid, at, count = holder(agents, fragment(run, key))
            if count < len(times):
                unseen.append(time.time() - times[-1])
            elif answer(agents, aid, at) is None:
                ended = (Path(r["subagents"]) / f"agent-{aid}.jsonl").stat().st_mtime
                if agents[aid][2] is None or again(key) < len(PAUSES) and time.time() < ended + PAUSES[again(key)]:
                    busy.append(key)
                else:
                    errors[key] = agents[aid][2]
        if not busy and all(age > SEEN for age in unseen) or time.time() > until:
            break
        time.sleep(5)
    if not over() and busy:
        print("Nothing is due yet. Run the command again now.")
        return
    if not over():
        try:
            acts = decide(run, r, sent, agents, errors)
        except (SystemExit, ValueError) as e:
            acts = finished(run, f"stopped: {e}")
        spent = [k for *_, k in acts if k in errors and again(k) >= len(PAUSES)]
        if spent:
            what = f"the writer's step {spent[0].split(':')[2]}" if spent[0].startswith("writer:") else f"the agent on {spent[0]}"
            cut.write_text(f"{len(PAUSES) + 1} errors in a row ended {what}: {errors[spent[0]]}\n")
            acts = []
        with log.open("a") as f:
            f.writelines("\t".join([f"{time.time():.0f}", a[0], a[-1], a[1], *([AFTER] if a[-1] in errors else [])]) + "\n" for a in acts)
        if any(a[0] == "CODEX" for a in acts):
            start_codex(run, r, sum(line.split("\t")[2].startswith("writer:") for line in log.read_text().split("\n") if line))
            print("Nothing is due yet. Run the command again now.")
            return
        if acts:
            out = [f"<<< {a[0]} {a[1]}\n{a[2]}\n>>>" for a in sorted(acts, key=lambda a: a[0] != "SEND")]
            starts = any(a[0] == "START" for a in acts)
            print("\n".join(out) + "\n" + ("Send each SEND block with SendMessage and start an agent for each START block, all in one message, each agent with "
                                           "run_in_background false. When the agents have returned, run the command again." if starts else
                                           "Send each SEND block with SendMessage, then run the command again at once."))
            return
    print(f"The run is over: {over().read_text().split(chr(10))[0]}\nReturn that line and nothing else.")


def is_codex(r):
    """Whether the writer is a Codex model, which run.json's writer_model then names."""
    return bool(r.get("writer_model"))


def start_codex(run, r, n):
    """Starts the Codex writer's turn on message n, whose file decide has written, in a session and a process group of its own."""
    record = run / "writer"
    (record / "tmp").mkdir(parents=True, exist_ok=True)
    env = {k: os.environ[k] for k in ("HOME", "USER", "LANG", "PATH", "CODEX_HOME") if k in os.environ}
    subprocess.Popen(["bash", "-c", cx.codex(record, Path(r["room"]), r["writer_model"], "medium", n, Path(r["app"]))], cwd=r["room"],
                     env=env | {"TMPDIR": str(record / "tmp")}, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def fragment(run, key):
    """The words by which a message is found in a transcript: a reader's sentence naming its prompt, or the close of a message to the writer."""
    if key.startswith("writer:"):
        return " ".join((run / "writer" / f"{key.split(':')[1]}.txt").read_text().split())[-120:]
    return f"Read the file {key} and write"


def finished(run, line):
    (run / "end.txt").write_text(line.rstrip() + "\n")
    return []


def decide(run, r, sent, agents, errors):
    """The actions due, each (verb, agent type or id, message, key); [] once the run has ended. errors holds the messages an error ended."""
    app = Path(r["app"])
    tries = lambda key: sum(x[2] == key and x[-1] != AFTER for x in sent)
    writes = [x for x in sent if x[2].startswith("writer:")]

    def codex(key, text):
        """The message to the Codex writer, in a file of its own, since a message given again is a new one."""
        (run / "writer" / f"message-{len(writes) + 1}.txt").write_text(text.strip() + "\n")
        return [("CODEX", r["writer_model"], text.strip(), key)]

    def writer(k, s, text):
        (run / "writer").mkdir(exist_ok=True)
        (run / "writer" / f"{k}.txt").write_text(text.strip() + "\n")
        key = f"writer:{k}:{s}"
        if is_codex(r):
            return codex(key, text)
        if k == 1:
            return [("START", f"{r['writer_type']} model opus effort medium", text.strip(), key)]
        return [("SEND", holder(agents, fragment(run, "writer:1:1"))[0], text.strip(), key)]

    if not writes:
        for stage in (rec.BRIEF.parent, rec.OPENINGS.parent, rec.DRAFTING):
            (app / stage).mkdir(exist_ok=True)
        listing = r["listing"]
        place = (BRIEFS / "writer" / "working-place.md").read_text().strip()
        for k in ("room", "listing", "registry", "candidate_file", "page_style", "app"):
            place = place.replace("{" + k + "}", r[k])
        return writer(1, 1, "\n\n".join([r["ceremony"]["codex" if is_codex(r) else "writer"], (BRIEFS / "writer" / "prompt.md").read_text().strip(), place,
                                          turn(1).replace("<title>", r["title"]).replace("<where>", str(Path(r["room"]) / listing))]))
    key = writes[-1][2]
    k, s = int(key.split(":")[1]), int(key.split(":")[2])
    since = max(float(x[0]) for x in writes if x[2] == key and x[-1] != AFTER)  # a message given again after an error does not count: the step cut off may already have left what made() looks for
    aid, at, _ = holder(agents, fragment(run, key))
    words = answer(agents, aid, at)
    if is_codex(r):
        words = cx.outcome(run / "writer", len(writes))[0] if (run / "writer" / f"exit-{len(writes)}").exists() else None
    missing = made(app, s, since) if words is not None else "reply"
    if missing:
        if tries(key) > TRY and key not in errors:
            return finished(run, f"stopped: the writer's step {s} left no {missing} after {tries(key)} messages")
        text = (run / "writer" / f"{k}.txt").read_text()
        if key in errors:
            text = turn(8).replace("<the step>", text)
        elif words is not None:
            text += f"\n\nThe step is missing {missing}."
        if is_codex(r):
            return codex(key, text)
        if k == 1 and aid is None:
            return [("START", f"{r['writer_type']} model opus effort medium", text.strip(), key)]
        return [("SEND", holder(agents, fragment(run, "writer:1:1"))[0], text.strip(), key)]
    (run / "writer" / f"{k}.reply").write_text(words + "\n")
    common = ["--advert", str(run / "advert.txt"), "--party", r["party"], "--renderings", *r["renderings"], "--skill", r["skill"]]
    common += ["--sources", r["room"]] + (["--held", *r["held"]] if r["held"] else [])
    common += ["--writer", r.get("writer_model") or r["model"], "--judge", r["model"]]
    if s == 1:
        rec.stamp(app / rec.BRIEF, **provenance(app, r.get("writer_model") or r["model"]))
        brief = (app / rec.BRIEF).read_text()
        found = closing(brief)
        if not all(found.values()):
            return finished(run, "stopped: the brief does not give " + ", ".join(n for n, v in found.items() if not v) +
                            " under its name in a form the step command reads")
        return writer(k + 1, 2, turn(2))
    if s in (2, 3, 4, 5):
        n = {2: 2, 3: 4, 4: 5, 5: 6}[s]
        args = [str(n), str(app)]
        with contextlib.redirect_stdout(io.StringIO()):
            due, done = step(args + common)
        if done:
            return writer(k + 1, {2: 3, 4: 4, 5: 5, 6: 6}[n], done[1])
        return readers_due(r, due, agents, tries, errors)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            doc = finish([str(app), "--head", r["page_head"], "--writer", r.get("writer_model") or r["model"]], r)
    except SystemExit as e:
        said = str(e.code)
        if not said.startswith("Send the writer this") or len({x[2] for x in writes if x[2].endswith(":7")}) >= TRY:
            raise
        return writer(k + 1, 7, said.split("\n\n", 1)[1])
    account = (run / "writer" / f"{max(int(x[2].split(':')[1]) for x in writes if x[2].endswith(':6'))}.reply").read_text()
    return finished(run, f"done: {Path(r['target']) / doc.name}\n\n{account}")


def readers_due(r, due, agents, tries, errors):
    """A reader or judge for each prompt due: started, sent to the agent that answered the prompt before it, or given its prompt again."""
    acts = []
    for verb, p, after in due["now"] + due["awaited"]:
        p = Path(p)
        if tries(str(p)) > TRY and str(p) not in errors:
            sys.exit(f"{p} was given {tries(str(p))} times and has no complete reply")
        text = f"{r['ceremony']['reader']}\n\nRead the file {p} and write your whole answer to the file {p.with_suffix('.reply')}."
        aid = holder(agents, f"Read the file {p} and write")[0]
        if not aid and verb == "send":
            first = Path(after) if Path(str(after)).is_absolute() else p.parent / str(after)
            aid = holder(agents, f"Read the file {first} and write")[0]
            if not aid:
                sys.exit(f"{p} goes to the agent that answered {first}, and no agent did")
        acts.append(("SEND", aid, text, str(p)) if aid else ("START", f"{r['reader_type']} model opus", text, str(p)))
    return acts


COMMANDS = {"advert": (advert, None), "build": (build, None), "copy": (copy, None), "judges": (judges, 5), "comments": (comments, 3), "common-sense": (common_sense, 3),
            "tally": (tally, 1), "readers": (readers, None), "compare": (compare, None), "step": (step, None), "version": (version, 1), "finish": (finish, None),
            "next": (next_, None)}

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
