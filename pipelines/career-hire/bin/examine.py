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
             [--held <file>...] [--stands <file>...] [--sources <file or folder>...] [--skill <prose-stethoscope folder>] [--outline <file>]
             [--title <t>] [--where <w>] [--wait]
  examine.py version <application>
  examine.py finish <application> [<document>] [--head <file>...] [--writer <model>]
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
step does a step of methodology/hire.md outside the writer, in examine/<approaches|draft-1|version-2|version-3>/: it writes the inputs
once, prints each agent due (start, send, again) and logs it to that folder's commands.txt with each call's output, and once every reply
is in prints the writer's next step with its brackets filled and the command for the next step. The version read is <document>, or the one
dated document in the application's folder. --wait watches for replies until an agent is due or the step is done. Nothing here starts an agent.
With --held, each step tells the writer which sentences the version read shares with those documents. Step 6, which needs --sources (the writer's room, or
files in it), also looks up the words examine/claims.md quotes and names to the writer those it does not find. Steps 4, 5 and 6 each run version once every reply is in.
version begins the next version of the document: the one dated document moves to superseded/ with its PDF, and a copy of it, whose name it
prints, takes the name the clock gives.
finish puts the candidate's page style (--head) at the top of a document that lacks it, and typesets a document that holds Typst markup into the PDF of
the same name beside it, printing what the writer is to be sent where that fails. It then closes the document on a comment naming the version of HIRE, from methodology/hire.md, the model that wrote it where --writer gives one, and each version
of prose-stethoscope that the application's commands.txt files show was run. copy, step and compare leave comments out, so no reader is shown it.
next is what the relay of a run started by batch.py runs: it reads the run folder's run.json, its next.log, the agents' transcripts and the
application's folder, waits while an agent it sent a message to is at work, and then prints each agent to start or send to, the writer's
messages included, running step and finish itself; a run that has ended has end.txt, and next says so. A message whose agent leaves
nothing is given again twice, and then the run stops. A message whose agent's turn was ended by an API error is given again too, after a pause
that grows (PAUSES), to the writer as a step that was cut off; when an error ends it after the last pause, next writes cut.txt, and the post is
batch.py's to take up again.
Where run.json names a writer_model, the writer is a Codex model: next starts its turn as a process of its own (bin/writer.py), reads its reply and its
errors from the run's writer/ folder, and treats a failed turn as an API error that ended an agent's turn.
"""
import contextlib, difflib, html, io, json, os, re, shlex, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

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
OPTIONS = ("--advert", "--party", "--renderings", "--held", "--stands", "--sources", "--skill", "--outline", "--title", "--where")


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
    app = d.parent.parent
    top = {x: f"`{Path(t).relative_to(app)}`" for x, t in zip(letters, tops)}
    replies = []
    for pair in sorted(p for p in d.iterdir() if (p / "pair.txt").exists()):
        x, y = pair.name.lower().split("-")
        for r in sorted(pair.glob("*.reply")):
            one, two = (x, y) if r.stem.endswith("XY") else (y, x)
            replies.append(f"- `{r.relative_to(app)}`: Version 1 is {top[one]}, Version 2 is {top[two]}")
        if f"{pair.name} is level" in " ".join(level):
            replies.append(f"- The judges of {top[x]} against {top[y]} were split, so that pair shows no preference and {top[x]} went forward.")
    text = turn(3)
    if "<replies>" not in text:
        sys.exit("Step 3 of confinement/writer/turns.md has no <replies> for the judges' replies to go in.")
    return (f"Approach {win.upper()} has won.\n{tallies}\n" + "".join(x + "\n" for x in level),
            text.replace("<approach>", top[win]).replace("<replies>", "\n".join(replies)))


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


def facts(app):
    """The brief's closing sentences, a file each in examine/facts/, taken from brief.md unless they are there already."""
    d = app / "examine" / "facts"
    files = {v: d / f"{v}.txt" for v in FACTS.values()}
    if all(f.exists() for f in files.values()):
        return files
    found = closing((app / "brief.md").read_text())
    for name, v in FACTS.items():
        if not found[name]:
            sys.exit(f"brief.md has no sentence under the name {name}. Write each of {', '.join(map(str, files.values()))} from the brief's closing "
                     "sentences, one sentence a file, and run this again.")
        d.mkdir(parents=True, exist_ok=True)
        if not files[v].exists():
            files[v].write_text(found[name] + "\n")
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
    """The words examine/claims.md quotes in its table's second column that were not found, each with the source its row names, and, where
    nothing was looked up, why. They are searched in the sources outside the application's folder and in any file the row names. What lies on
    the writer's bench is searched for a row that names it or gives an address, and for no other, since the bench may hold trial copies of the
    CV, in which its own words would be found. Case, punctuation and line breaks do not count."""
    claims = app / "examine" / "claims.md"
    try:
        lines = claims.read_text(errors="replace").split("\n")
    except OSError:
        return "", "there is no `examine/claims.md` that can be read"
    rows = [r for r in (re.split(r"(?<!\\)\|", line.strip())[1:-1] for line in lines) if len(r) > 2]
    parts = [(p.strip(), r[2].strip()) for r in rows for q in re.findall(r'["“]([^"“”]+)["”]', r[1]) for p in re.split(r"\.\.\.|…|\[[^\]]*\]", q)]
    if not parts:
        return "", "no row of `examine/claims.md` has words in double quotes in its second column"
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


def version(app, named=None):
    """The document goes to superseded/, with every file of its name, and a copy of it takes the name the clock gives."""
    app = Path(app).resolve()
    old, kept = document(app, named), app / "superseded"
    kept.mkdir(exist_ok=True)
    for f in app.glob(f"{old.stem}.*"):
        f.rename(kept / f.name)
    names = [app / f"{datetime.now():{form}}.md" for form in ("%Y-%m-%d-%H%M", "%Y-%m-%d-%H%M%S")]
    new = next(p for p in names if not p.exists() and not (kept / p.name).exists())
    shutil.copy(kept / old.name, new)
    print(new)


def document(app, named):
    """The document named, or the one dated document in the application's folder."""
    found = dated(app)
    if not named and len(found) != 1:
        sys.exit(f"Name the document after the application's folder: the folder holds {len(found)} dated documents.")
    return Path(named or found[0])


def reading(n, app, d, o, due, notes):
    """Steps 4, 5 and 6: the version's copy and its readers or judges. Returns the writer's next message once every reply is in."""
    held = lambda doc: [str(doc), *o["--held"], *(["--stands", *o["--stands"]] if o["--stands"] else [])]
    if not (d / "copy.txt").exists():
        doc = document(app, o["doc"])
        text = rendered(doc.read_text(), o["--renderings"])
        left = [line for line in text.split("\n") if re.search(r"\{=\w+\}|^:::|<[a-z][\w-]*>|^#\w+\[", line)]
        if left:
            sys.exit("The reader's copy would still hold template markup; give a renderings file for it with --renderings and run this again:\n" + "\n".join(left))
        (d / "copy.txt").write_text(text)
        notes.append(f"{d / 'copy.txt'}: the reader's copy of {doc}")
        if n == 4 and o["--held"]:
            captured(compare, [*held(doc), "-o", str(d / "compare.txt")])
            notes.append(f"{d / 'compare.txt'}: {doc} against " + ", ".join(o["--held"]))
        elif n == 4:
            notes.append("No document this employer holds was named (--held), so compare was not run.")
    if n == 5:
        if not (d / "comments").exists():
            notes.append(captured(comments, d / "comments", o["--advert"][0], d / "copy.txt"))
        p = d / "comments" / "comments.prompt"
        whole, where = ask(due, p), f"`{p.with_suffix('.reply')}`"
    else:
        whole, where = sentence_readers(app, d, o, due, notes), f"`{d / 'stethoscope' / 'readers.txt'}`, with the table in `{d / 'stethoscope' / 'table.tsv'}`"
    if n > 4:
        if not whole:
            return None
        text = fill(turn(n).replace("<where>", where), "shares wording", o["--held"] and shared(captured(compare, held(document(app, o["doc"])))))
        if n == 6:
            missing, why = look_up(app, o["--sources"])
            text = fill(fill(text, "not found", missing), "not looked up", why)
        return "", text
    if not (d / "common-sense").exists():
        notes.append(captured(common_sense, d / "common-sense", o["--advert"][0], d / "copy.txt"))
    reply = d / "common-sense" / "common-sense.reply"
    chose = sorted((app / "examine" / FOLDER[2]).glob("*/a-XY.prompt"))[-1]  # the first judge of the last pair, who goes on to read the draft
    if not (ask(due, reply.with_suffix(".prompt"), "send", chose) and whole):
        return None
    text = turn(4).replace("<where>", f"`{d / 'stethoscope' / 'readers.txt'}` (the table is `{d / 'stethoscope' / 'table.tsv'}`) and `{reply}`")
    text = fill(text, "shares wording", (d / "compare.txt").exists() and shared((d / "compare.txt").read_text()))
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
    need = {2: ("--advert", "--party", "--outline"), 4: ("--advert", "--skill"), 5: ("--advert",), 6: ("--skill", "--sources")}[n]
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
    if done and n > 2:
        if not (begun := re.search(r"^version: (.+)$", due["told"], re.M)):
            notes.append(f"version: {captured(version, app, o['doc'])}")
        done = done[0], done[1].replace("<version>", Path(begun.group(1) if begun else notes[-1]).name)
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
    return due, done


def stethoscope_version(skill):
    """An installed plugin's folder is named by its commit; a checkout is asked for the last commit that changed the skill."""
    installed = skill.parents[1].name
    if re.fullmatch(r"[0-9a-f]{12}", installed):
        return installed
    return subprocess.run(["git", "-C", str(skill), "log", "-1", "--format=%h", "--abbrev=12", "--", "."], capture_output=True, text=True, check=True).stdout.strip()


def typeset(text, pdf):
    """What the typesetter said against the text, or nothing once it has written the PDF."""
    body = subprocess.run(["pandoc", "-f", "markdown", "-t", "typst"], input=text, capture_output=True, text=True, check=True).stdout
    rule = "#let horizontalrule = line(length: 100%)\n"  # pandoc writes the name and defines it only in its own template
    r = subprocess.run(["typst", "compile", "-", "-"], input=(rule + body).encode(), capture_output=True)
    if r.returncode:
        return r.stderr.decode()
    pdf.write_bytes(r.stdout)
    return ""


def finish(args):
    pos, opts = split_options(args, "--head", "--writer")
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
    if "{=typst}" in text and (said := typeset(text, doc.with_suffix(".pdf"))):
        doc.write_text(text + "\n")
        sys.exit("Send the writer this, by continuing the same agent, and run this again when it has stopped:\n\n" + turn(7).replace("<what it said>", said.strip()))
    by = f", written by {opts['--writer'][0]}" if opts["--writer"] else ""
    doc.write_text(f"{text}\n\n<!-- Made with HIRE {hire}{by}, prose-stethoscope {heard} -->\n")
    print(f"{doc}: HIRE {hire}{by}, prose-stethoscope {heard}")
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


def dated(app):
    return [p for p in app.glob("*.md") if re.search(r"\d{4}-?\d{2}-?\d{2}", p.name)]  # a version is named by its date, with hyphens or without


def approach_files(app):
    """The approaches' tops, in order, and the outline they share; or what is wrong with the folder."""
    files = sorted(p for p in (app / "approaches").glob("*.md") if p.name != "notes.md")
    outline = [p for p in files if re.search(r"outline|body", p.name.lower())]
    tops = [p for p in files if p not in outline]
    if len(outline) != 1 or len(tops) < 2:
        return None, f"approaches/ holds {len(tops)} tops and {len(outline)} outlines (a file whose name holds 'outline')"
    return (tops, outline[0]), None


def made(app, s, since):
    """What the writer's step s should have left, where it is there and newer than the message; else what is missing."""
    if s == 1:
        f = app / "brief.md"
        return None if f.exists() and f.stat().st_mtime > since else "brief.md"
    if s == 2:
        found, wrong = approach_files(app)
        return wrong or (None if max(p.stat().st_mtime for p in [*found[0], found[1]]) > since else "approaches newer than the message")
    docs = dated(app)
    if len(docs) != 1:
        return f"single dated document (the folder holds {len(docs)})"
    # every version after the first draft is begun by the program, and the writer may find nothing to change in it
    return None if s > 3 or docs[0].stat().st_mtime > since else "dated document newer than the message"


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
        except SystemExit as e:
            acts = finished(run, f"stopped: {e.code}")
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
    subprocess.Popen(["bash", "-c", cx.codex(record, Path(r["room"]), r["writer_model"], "medium", n)], cwd=r["room"],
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
        listing = r["listing"]
        place = (BRIEFS / "writer" / "working-place.md").read_text().strip()
        for k in ("room", "listing", "registry", "candidate_file", "page_style", "app_in_room"):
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
        if is_codex(r):
            return codex(key, text)
        if k == 1 and aid is None:
            return [("START", f"{r['writer_type']} model opus effort medium", text.strip(), key)]
        return [("SEND", holder(agents, fragment(run, "writer:1:1"))[0], text.strip(), key)]
    (run / "writer" / f"{k}.reply").write_text(words + "\n")
    common = ["--advert", str(run / "advert.txt"), "--party", r["party"], "--renderings", *r["renderings"], "--skill", r["skill"]]
    common += ["--sources", r["room"]] + (["--held", *r["held"]] if r["held"] else [])
    if s == 1:
        brief = (app / "brief.md").read_text()
        found = closing(brief)
        if not all(found.values()):
            return finished(run, "stopped: brief.md does not give " + ", ".join(n for n, v in found.items() if not v) +
                            " under its name in a form the step command reads")
        return writer(k + 1, 2, turn(2))
    if s in (2, 3, 4, 5):
        n = {2: 2, 3: 4, 4: 5, 5: 6}[s]
        if s == 2:
            (tops, outline), _ = approach_files(app)
            args = ["2", str(app), *map(str, tops), "--outline", str(outline)]
        else:
            args = [str(n), str(app)]
        with contextlib.redirect_stdout(io.StringIO()):
            due, done = step(args + common)
        if done:
            return writer(k + 1, {2: 3, 4: 4, 5: 5, 6: 6}[n], done[1])
        return readers_due(r, due, agents, tries, errors)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            doc = finish([str(app), "--head", r["page_head"], "--writer", r.get("writer_model") or r["model"]])
    except SystemExit as e:
        said = str(e.code)
        if not said.startswith("Send the writer this") or len({x[2] for x in writes if x[2].endswith(":7")}) >= TRY:
            raise
        return writer(k + 1, 7, said.split("\n\n", 1)[1])
    account = (run / "writer" / f"{max(int(x[2].split(':')[1]) for x in writes if x[2].endswith(':6'))}.reply").read_text()
    return finished(run, f"done: {doc}\n\n{account}")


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
