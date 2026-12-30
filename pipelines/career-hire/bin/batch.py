#!/usr/bin/env python3
"""batch.py <folder> [-j N | --jobs N] [--settings FILE] [--queue FILE] [--jobs-file FILE]

Runs HIRE once for each post of a queue, N runs at a time, and returns when every post's run has ended. N is 8 unless -j says otherwise;
a file holding a number (<folder>/jobs, or the one --jobs-file names) overrides it and is read on each pass, 0 letting the running ones
end and starting none. It can be stopped and started again: a post whose run has ended is passed over, and a run that was cut off starts
again from step 1 in a fresh room, twice at most, a cut by a usage limit not counted. BREAK runs failing close together stop the batch
from starting more. As it ends it names the posts whose run was stopped or cut off for good and those whose CV was left in its room, and
its exit status is 3 where the batch stopped before it was through, else 4 where it named any, else 0.

The settings file (<folder>/settings.json, or the one --settings names) holds what every run of the batch shares:
  candidate          the candidate's repository; where the file gives none, the repository the settings file is in
  commit             the commit for candidate and style files; where the file gives none, each run reads the repository's HEAD as its run starts
  candidate_file     the candidate file's path there; cut, the files it points to of which a room holds only the values pointed at
  page_style         the page style's folder; page_head, the file of it that finish puts at the top of a CV
  working_directory  optional base for registry, listings and applications on disk, relative to the settings file or absolute
                     (leading ~ expands). Omit to read these inputs from the same commit and place applications in the repository.
  registry           the table with a row for each post, the post's identifier first
  applications       application folders live here, relative to the working directory and to the room
  document_name      the name an ended run's document takes, with {date}, {time}, {post} and {slug} (the
                     folder's name after the post's identifier): the application's folder is then put under `applications`, in
                     one move, once the document and its PDF are made, without the programs in it and without copied repositories
  destination        where an ended run's folder is copied as it is, where no `document_name` is given
  renderings         the files examine.py takes as --renderings, which replace template markup in the copies readers and judges are
                     shown: a path in the repository, or an absolute path
  advert             section, a regular expression whose group is the advertisement in a listing file; remove, expressions taken out of it
  skill              prose-stethoscope's folder (relative to settings when working_directory is set); ~, $VARIABLES and * are read, and where several versions of it match, the one changed last is taken
  model              the model of a run's process, by its full name: an Opus, since its agents are started as "opus", which gives them
                     the version of the agent that starts them
  writer_type, reader_type  the agent types of the writer and of the judges and readers
  writer_model       optional: where it is given, a Codex model of that name writes, at medium effort, in place of the Claude agent writer_type
                     names; the judges, the readers and the relay stay Claude. It is copied into run.json. The writer's process is in a group of its own,
                     and the batch ends it with its run
  withheld           optional, {file: [dotted keys]}, applied only where writer_model is given, after `cut`: each such file of a room is without those keys
                     and without its comments. A key the file does not hold, or a file the room does not hold, stops the room's building
  open_check         a command, as a list, that opens a post's page: run with the post's identifier after it as the first act of a run. Where
                     the last line it prints is `closed`, the post gets no document and <folder>/runs/<post>/closed.txt; with any other
                     the run goes on. Without it, no page is opened
  rooms              the folder rooms are made in, outside any repository; ~/.local/state/hire/rooms where the file gives none
  ceremony           relay, writer, reader: lines this environment requires at the top of such an agent's first message; codex, the line for a
                     Codex writer, which the writer line is not sent to (required where writer_model is given)
  queue_columns      where the queue names its columns otherwise: this program's name for a column -> the queue's
The queue (<folder>/queue.tsv, or the one --queue names) has a header line and a row for each post. Its columns, in any order:
  post     the post's identifier
  listing  the post's listing file, relative to the working directory (by default the repository) or absolute
  title, party  the post's title and whose post it is
  folder   the application folder's name; where it is empty, the identifier, then the party and the title in lower case with hyphens
  held     the documents the employer already holds, separated by spaces: each a relative path with a slash from the same base as listing, or the
           identifier of a post whose application folder's newest document is meant
The queue is read again on each pass: a post added is taken up, and one taken out is not started.

It writes <folder>/status.tsv on each pass and <folder>/batch.log as things happen. The log gives the pipeline's commit as the batch starts
and as it ends, and names each document whose run ended at another commit than it began at. An attempt at a post is <folder>/runs/<post>/<n>/:
run.json, advert.txt, held-<n>.md, relay.txt, the process's process.json and process.err, next.log, writer/, and end.txt once the run
has ended, or cut.txt where it was cut off, by the batch or, where API errors kept ending an agent's turn, by `examine.py next`. A run is one
`claude -p` process in the pipeline's folder whose one agent, the relay, carries out what `examine.py next` prints. A run whose room,
attempt folder and transcripts show no change for STALL seconds, or that has run LONGEST seconds, is ended with its process group. A usage limit, Claude's or Codex's, with a stated reset pauses the batch until then; one without, a reset more than a day away,
or a refused account stops it, and the run it cut is cut as "usage limit", which counts as neither an attempt nor a failure. An ended run's folder is
filed in a thread, four at a time, while the loop goes on; the batch ends when the last filing has ended, and one that fails is said in the log.
"""
import argparse, contextlib, ctypes, errno, glob, hashlib, json, os, re, shlex, shutil, signal, subprocess, sys, threading, time, uuid
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

PIPE = Path(__file__).resolve().parent.parent
STALL, LONGEST, PASS, ATTEMPTS, FILINGS = 20 * 60, 2 * 3600, 30, 2, 2
WAITS = (5, 10, 20, 40, 60)  # seconds before each new try of a filing's operation that failed with an input/output error
BREAK = (4, 15 * 60)  # this many runs failing within this many seconds stop the batch: at a limit no reset names, every run fails at once
COLUMNS = ("post", "folder", "title", "party", "listing", "held")
DOCUMENTS = {".md", ".txt", ".tsv", ".csv", ".prompt", ".reply", ".pdf", ".docx", ".tex", ".typ", ".typst", ".html", ".htm", ".xml", ".json", ".yaml", ".yml", ".xlsx",
             ".log", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}

# The usage-limit wording is coachman's (_credit_wait_secs, _classify_usage_limit, _usage_window_marker and _is_api_access_wall in
# questlog's coachman 1.17), ported so the two can be compared when the CLI's wording drifts.
RESET = re.compile(r"(?:resets|reinicia|restablece|try again at)\s+(?:([A-Z][a-z]{2})[a-z]* (\d{1,2})(?:st|nd|rd|th)?,?\s+(?:(\d{4}),?\s+)?(?:at\s+)?)?(\d{1,2}(?::\d{2})?\s*[ap]\.?\s*m\.?|\d{1,2}:\d{2}(?::\d{2})?)", re.I)
WINDOW = re.compile(r"usage limit|session limit|weekly limit|monthly limit|spend limit|fast limit|hour limit|límite de", re.I)


class Unbuilt(Exception):
    pass


def reset_secs(text):
    """Seconds until the reset a limit message states, two minutes over; None where it states none that reads."""
    m = RESET.search(text)
    if not m:
        return None
    t = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?(?::\d{2})?([ap]m)?", re.sub(r"[.\s]", "", m.group(4).lower()))
    zone = re.search(r"\(([^)]+)\)", text[m.end():])
    try:
        now = datetime.now(ZoneInfo(zone.group(1))) if zone else datetime.now().astimezone()
    except (KeyError, ValueError):
        return None
    if not t:
        return None
    h, minute = int(t.group(1)), int(t.group(2) or 0)
    if t.group(3):
        h = h % 12 + (12 if t.group(3) == "pm" else 0)
    if h > 23 or minute > 59:
        return None
    at = now.replace(hour=h, minute=minute, second=0, microsecond=0)
    if m.group(1):
        try:
            at = at.replace(month=datetime.strptime(m.group(1), "%b").month, day=int(m.group(2)), **({"year": int(m.group(3))} if m.group(3) else {}))
        except ValueError:
            return None
        if not m.group(3) and at < now - timedelta(days=1):  # a date in January, read in December
            at = at.replace(year=at.year + 1)
    else:
        at += timedelta(days=1) if at <= now else timedelta()
    return max(60, int((at - now).total_seconds()) + 120)


def limit(att):
    """What a cut-off attempt's process, or the error that cut it off, said of the account: ("wait", seconds), ("halt", why), or None."""
    try:
        d = json.loads((att / "process.json").read_text())
    except (OSError, ValueError):
        d = {}
    if d.get("terminal_reason") == "api_error" and str(d.get("api_error_status")) in ("401", "403"):
        return "halt", f"the account was refused (HTTP {d.get('api_error_status')})"
    text = " ".join([str(d.get("result", ""))] + [(att / f).read_text(errors="replace") for f in ("process.err", "cut.txt") if (att / f).exists()])
    secs = reset_secs(text)
    if secs and re.search(r"limit|límite", text, re.I):
        if secs > 24 * 3600:   # a limit that far off ends the batch, for Claude's account as for Codex's
            return "halt", f"a usage limit that resets in {secs / 3600:.0f} hours: " + " ".join(text.split())[:300]
        return "wait", secs
    if WINDOW.search(text):
        return "halt", "a usage limit with no reset time that reads: " + " ".join(text.split())[:300]
    return None


def git(s, *args):
    r = subprocess.run(["git", "-C", s["candidate"], *args], capture_output=True)
    if r.returncode:
        raise Unbuilt(f"git {' '.join(args)}: {r.stderr.decode().strip()}")
    return r.stdout


def show(s, path):
    return git(s, "show", f"{s['commit']}:{path}")


def tree(s, path=""):
    return [p for p in git(s, "ls-tree", "-r", "--name-only", s["commit"], *([path.rstrip("/") + "/"] if path else [])).decode().split("\n") if p]


def pointers(candidate, known):
    """Each file of the repository the candidate file names, with the dotted paths its `from: <file> <dotted.path>` lines point at in it."""
    found = {}
    for m in re.finditer(r"([A-Za-z0-9_./-]+\.(?:yaml|md))(?:[ \t]+([A-Za-z0-9_.]+))?", candidate):
        if m.group(1) not in known:
            continue
        found.setdefault(m.group(1), [])
        line = candidate[candidate.rfind("\n", 0, m.start()) + 1:candidate.find("\n", m.end())]
        if m.group(2) and re.match(r"^\s*from:\s*\S", line) and "." in m.group(2):
            found[m.group(1)].append(m.group(2))
    return found


def key_lines(lines):
    """Each line of a block-mapping YAML text that opens a key: (its index, its indent, its name)."""
    keyed = []
    for i, line in enumerate(lines):
        m = re.match(r"^( *)([A-Za-z_][A-Za-z0-9_-]*):(\s|$)", line)
        if m:
            keyed.append((i, len(m.group(1)), m.group(2)))
    return keyed


def locate(lines, keyed, path, name, what):
    """The lines of the key at the dotted path: the lines of the keys above it, then its own first line and the line its block ends before."""
    lo, hi, above = 0, len(lines), []
    keys = path.split(".")
    for depth, key in enumerate(keys):
        inside = [(i, n, k) for i, n, k in keyed if lo <= i < hi]
        level = min((n for _, n, _ in inside), default=None)
        found = [(i, n) for i, n, k in inside if n == level and k == key]
        if len(found) != 1:
            raise Unbuilt(f"{name}: {what} {path} does not resolve (at {key})")
        i, n = found[0]
        end = min([hi] + [j for j, m, _ in keyed if j > i and m <= n])
        if depth < len(keys) - 1:
            above.append(i)
        lo, hi = i + 1, end
    return above, i, end


def uncomment(line):
    """The line without its trailing comment, a # after a space outside quotes; a quote opens only where a value does, so that an apostrophe in a word hides nothing."""
    quote = None
    for i, c in enumerate(line):
        if quote:
            quote = None if c == quote else quote
        elif c in "'\"" and (not line[:i].strip() or line[:i].rstrip().endswith((":", "-", "[", "{", ","))):
            quote = c
        elif c == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i].rstrip()
    return line


def withhold_yaml(text, paths, name):
    """The text of a block-mapping YAML file without the keys at the dotted paths and without its comments."""
    lines = text.split("\n")
    keyed = key_lines(lines)
    gone = set()
    for path in paths:
        _, i, end = locate(lines, keyed, path, name, "the withheld key")
        gone.update(range(i, end))
    kept, block = [], None
    for i, line in enumerate(lines):
        if i in gone:
            continue
        indent = len(line) - len(line.lstrip())
        if block is not None and (not line.strip() or indent > block):   # a block scalar's lines are text, whatever they start with
            kept.append(line)
            continue
        block = None
        plain = uncomment(line)
        if line.strip() and not plain.strip():
            continue
        if re.search(r"[:-]\s+[|>][+-]?\d*$", plain):
            block = indent
        kept.append(plain)
    return "\n".join(kept)


def cut_yaml(text, paths, name):
    """The lines of a block-mapping YAML text that hold the values at the dotted paths, under their keys' names alone."""
    lines = text.split("\n")
    keyed = key_lines(lines)
    ancestors, leaves = set(), set()
    for path in paths:
        above, i, end = locate(lines, keyed, path, name, "the candidate file's pointer")
        ancestors.update(above)
        leaves.update(j for j in range(i, end) if lines[j].strip() and not lines[j].lstrip().startswith("#"))
    out = []
    for i in sorted(ancestors | leaves):
        if i in leaves:
            out.append(lines[i])
        else:
            m = re.match(r"^( *)([A-Za-z_][A-Za-z0-9_-]*):", lines[i])
            out.append(f"{m.group(1)}{m.group(2)}:")
    return "\n".join(out) + "\n"


def pipeline():
    """HIRE's version, and the commit that last changed the pipeline's folder, marked where its files differ from it. git runs with
    --no-optional-locks, so that the status does not take the index lock another session's commit holds."""
    ask = lambda *args: subprocess.run(["git", "--no-optional-locks", "-C", str(PIPE), *args, "--", "."], capture_output=True, text=True).stdout.strip()
    try:
        return (re.search(r"^Version (\S+)$", (PIPE / "methodology" / "hire.md").read_text(), re.M).group(1),
                (ask("log", "-1", "--format=%H") or "no commit") + (" with changes not committed" if ask("status", "--porcelain") else ""))
    except Exception as e:
        return "unread", f"a commit that could not be read ({e})"


def record(s, path):
    if "working_directory" in s:
        try:
            return (s["working_directory"] / path).read_bytes()
        except OSError as error:
            raise Unbuilt(str(error)) from error
    return show(s, path)


def build(folder, s, row, n, known):
    """The room and the attempt folder of attempt n at a post."""
    post = row["post"]
    if not s.get("commit"):
        s = dict(s, commit=git(s, "rev-parse", "HEAD").decode().strip())
        known = set(tree(s))
    att = folder / "runs" / post / str(n)
    room = Path(s["rooms"]) / ("place-" + hashlib.sha256(f"{folder}/{post}/{n}".encode()).hexdigest()[:8])
    if room.exists() or att.exists():
        raise Unbuilt(f"{room if room.exists() else att} exists already")
    files = {"genre-definition-cv.md": (PIPE / "confinement" / "writer" / "genre-definition-cv.md").read_bytes()}
    cand = show(s, s["candidate_file"])
    files[s["candidate_file"]] = cand
    for ref, paths in sorted(pointers(cand.decode(), known).items()):
        if ref in s.get("cut", []):
            if not paths:
                raise Unbuilt(f"the candidate file names {ref} but points at no value in it")
            files[ref] = cut_yaml(show(s, ref).decode(), paths, ref).encode()
        else:
            files[ref] = show(s, ref)
    files.update({p: show(s, p) for p in tree(s, s["page_style"])})
    if s.get("writer_model"):   # a writer that is another company's is not shown what the candidate keeps private
        if "codex" not in s["ceremony"]:
            raise Unbuilt("the settings name a writer_model and no ceremony.codex")
        for ref, paths in s.get("withheld", {}).items():
            if ref not in files:
                raise Unbuilt(f"withheld names {ref}, which the room does not hold")
            files[ref] = withhold_yaml(files[ref].decode(), paths, ref).encode()
    listing_path = row["listing"]
    registry_path = s["registry"]
    if "working_directory" in s:
        # An absolute source path would put the copy outside the room.
        listing_path = "listing/" + Path(listing_path).name
        registry_path = "registry.tsv"
    files[listing_path] = record(s, row["listing"])
    reg = record(s, s["registry"]).decode().split("\n")
    rows = [line for line in reg[1:] if line.split("\t")[0] == post]
    if not rows:
        raise Unbuilt(f"no row for {post} in {s['registry']}")
    files[registry_path] = ("\n".join([reg[0], *rows]) + "\n").encode()
    held = [record(s, p if "/" in p else newest_document(s, known, p)) for p in row["held"].split()]
    listing = files[listing_path].decode()
    m = re.search(s["advert"]["section"], listing, re.S | re.M)
    advert = m.group(1) if m else listing
    for x in s["advert"].get("remove", []):
        advert = re.sub(x, "", advert, flags=re.M)
    advert = re.sub(r"\n{3,}", "\n\n", "\n".join(line.rstrip() for line in advert.split("\n"))).strip() + "\n"

    for p, data in files.items():
        (room / p).parent.mkdir(parents=True, exist_ok=True)
        (room / p).write_bytes(data)
    app = room / s["applications"] / row["folder"]
    app.mkdir(parents=True)
    (room / "bench").mkdir(exist_ok=True)
    att.mkdir(parents=True)
    (att / "advert.txt").write_text(advert)
    for i, data in enumerate(held, 1):
        (att / f"held-{i}.md").write_bytes(data)
    session = str(uuid.uuid4())
    hire, commit = pipeline()
    home = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
    run = {"post": post, "title": row["title"], "party": row["party"], "room": str(room), "app": str(app),
           "app_in_room": str(app.relative_to(room)), "listing": listing_path, "registry": registry_path,
           "candidate_file": s["candidate_file"], "page_style": s["page_style"], "page_head": str(room / s["page_head"]),
           "renderings": [x if os.path.isabs(x) else str(room / x) for x in s["renderings"]],
           "held": [str(att / f"held-{i}.md") for i in range(1, len(held) + 1)], "skill": s["skill"],
           "writer_type": s["writer_type"], "reader_type": s["reader_type"], "ceremony": s["ceremony"], "model": s["model"],
           "commit": s["commit"], "hire": hire, "pipeline": commit,
           "session": session, **({"writer_model": s["writer_model"]} if s.get("writer_model") else {}), "subagents": str(home / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(PIPE)) / session / "subagents")}
    (att / "run.json").write_text(json.dumps(run, indent=1, ensure_ascii=False) + "\n")
    command = shlex.join(["python3", str(PIPE / "bin" / "examine.py"), "next", str(att)])
    (att / "relay.txt").write_text(s["ceremony"]["relay"].strip() + "\n\n" + (PIPE / "confinement" / "relay" / "prompt.md").read_text().replace("{command}", command))
    return att


def newest_document(s, known, post):
    """The path of the newest dated document in a post's application folder."""
    if "working_directory" in s:
        base = s["working_directory"]
        known = (str(p.relative_to(base)) for p in (base / s["applications"]).glob(f"{glob.escape(post)}-*/*.md"))
    docs = sorted(p for p in known if re.fullmatch(re.escape(s["applications"]) + "/" + re.escape(post) + r"-[^/]*/\d{4}-?\d{2}-?\d{2}[^/]*\.md", p))
    if not docs:
        raise Unbuilt(f"no dated document in an application folder of {post}, which the queue names as held")
    return docs[-1]


def die_with_parent():
    try:
        ctypes.CDLL(None, use_errno=True).prctl(1, signal.SIGTERM)  # PR_SET_PDEATHSIG: the process ends when the batch does
    except AttributeError:  # no prctl outside Linux; the batch's signal handler still ends its runs
        pass


def launch(att, s):
    r = json.loads((att / "run.json").read_text())
    prompt = (PIPE / "confinement" / "relay" / "start.md").read_text()
    for f in ("relay", "end", "cut"):
        prompt = prompt.replace("{" + f + "}", str(att / f"{f}.txt"))
    # claude -p stops its agents ten minutes after its own last turn unless the ceiling is raised; a run's agents work for longer
    env = dict(os.environ, CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS="1", CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=str(LONGEST * 1000))
    cmd = [shutil.which("claude") or sys.exit("claude is not on the PATH"), "-p", "--model", s["model"], "--permission-mode", "bypassPermissions",
           "--output-format", "json", "--session-id", r["session"]]
    with (att / "process.json").open("w") as out, (att / "process.err").open("w") as err:
        p = subprocess.Popen(cmd, cwd=PIPE, env=env, stdin=subprocess.PIPE, stdout=out, stderr=err, text=True,
                             start_new_session=True, preexec_fn=die_with_parent)
    p.stdin.write(prompt)
    p.stdin.close()
    (att / "started").write_text(f"{time.time():.0f}\t{p.pid}\n")
    return p


def check_open(folder, s, post):
    """The process that opens a post's page before its run is built."""
    (folder / "runs" / post).mkdir(parents=True, exist_ok=True)
    with (folder / "runs" / post / "open-check.txt").open("w") as out:
        return subprocess.Popen([*s["open_check"], post], stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True, preexec_fn=die_with_parent)


def end_group(pid):
    """Ends the process group a run's process leads: TERM, then KILL after ten seconds."""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(pid, sig)
        except ProcessLookupError:
            return
        for _ in range(20):
            try:
                os.waitpid(pid, os.WNOHANG)  # a run that has exited stays in its group until reaped
            except ChildProcessError:
                pass
            try:
                os.killpg(pid, 0)
            except ProcessLookupError:
                return
            time.sleep(0.5)


def end_writer(att):
    """Ends the Codex process of a run's writer, which has a session of its own and so outlives the run's process group."""
    try:
        pid = int((att / "writer" / "pid").read_text())
        mine = str(att / "writer") in Path(f"/proc/{pid}/cmdline").read_text()   # the pid may be another process's by now
    except (OSError, ValueError):
        return
    if mine:
        end_group(pid)


def newest(att, r):
    """The last time anything of the run changed: its room, its attempt folder, its transcripts."""
    t = 0
    sub = Path(r["subagents"])
    for base in (Path(r["room"]), att, sub, sub.parent.with_suffix(".jsonl")):
        for f in ([base] if base.is_file() else base.rglob("*") if base.exists() else []):
            try:
                t = max(t, f.stat().st_mtime)
            except OSError:
                pass
    return t


def attempts(folder, post):
    d = folder / "runs" / post
    return sorted((p for p in d.iterdir() if p.name.isdigit()), key=lambda p: int(p.name)) if d.exists() else []


def cut(att, why):
    (att / "cut.txt").write_text(why.rstrip() + "\n")


def failed_run(att):
    """Whether an attempt was cut off other than by a usage limit."""
    return (att / "cut.txt").exists() and not WINDOW.search((att / "cut.txt").read_text())


def final(folder, post):
    """Why a post needs no further run, or None."""
    if (folder / "runs" / post / "closed.txt").exists():
        return "closed"
    atts = attempts(folder, post)
    if atts and (atts[-1] / "end.txt").exists():
        return (atts[-1] / "end.txt").read_text().split("\n")[0]
    if sum(failed_run(a) for a in atts) >= ATTEMPTS:
        return f"cut off {ATTEMPTS} times"
    return None


@contextlib.contextmanager
def whole(folder):
    """Removes a folder that an exception kept from being written whole."""
    try:
        yield
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise


def stays(p):
    """Whether a file or a folder of an ended run stays in its room: a file unless it is a document (a name ending in DOCUMENTS, no
    interpreter on its first line), a folder where the run built it to look at its own pages or where it is a copy of another project's
    repository. The writer has its bench for such things, and this is the last guard. A folder with a .git or a .gitignore and no README or
    licence is taken for the writer's own, and is placed."""
    if p.is_dir():
        held = {x.name for x in p.iterdir()}
        return (p.name in ("bench", "render", "preview", ".git") or {"HEAD", "objects", "refs"} <= held
                or bool(held & {".git", ".gitignore"}) and any(n.upper().startswith(("README", "LICEN")) for n in held))
    if not p.is_file():  # a pipe, which would never be read to its end, or a link to nothing
        return True
    with p.open("rb") as f:
        return p.suffix.lower() not in DOCUMENTS or f.read(2) == b"#!"


def again(fn, *args):
    """fn(*args), tried again after each of WAITS where it fails with an input/output error, which a drive mounted over the network gives now and then."""
    for wait in (*WAITS, None):
        try:
            return fn(*args)
        except OSError as e:
            if e.errno != errno.EIO or wait is None:
                raise
            time.sleep(wait)


def copy_tree(src, dst, ignore=lambda folder, names: []):
    """shutil.copytree, each folder made and each file copied by a step that is tried again as `again` says."""
    again(os.makedirs, dst, 0o777, True)
    names = os.listdir(src)
    skip = set(ignore(src, names))
    for n in names:
        if n not in skip and os.path.isdir(os.path.join(src, n)):
            copy_tree(os.path.join(src, n), os.path.join(dst, n), ignore)
        elif n not in skip:
            again(shutil.copy2, os.path.join(src, n), os.path.join(dst, n))


def place(app, s, row):
    """Publish the application folder in one move and report what stays in the room."""
    dest = Path(s.get("working_directory", s["candidate"])) / s["applications"] / row["folder"]
    docs = [p for p in app.glob("*.md") if re.match(r"\d{4}-?\d{2}-?\d{2}", p.name)]
    m = re.match(r"(\d{4})-?(\d{2})-?(\d{2})[T_-]?(\d{2}):?(\d{2})", docs[0].name) if len(docs) == 1 else None
    if dest.exists():
        return f"left in the room: {dest} exists"
    if not m or not docs[0].with_suffix(".pdf").exists():
        return "left in the room: it has no one dated document with its PDF"
    name = s["document_name"].format(date="-".join(m.groups()[:3]), time="".join(m.groups()[3:]), post=row["post"], slug=row["folder"].removeprefix(row["post"] + "-"))
    stage = dest.with_name(f".{dest.name}.being-placed")   # beside its place, so that the last step is one rename
    shutil.rmtree(stage, ignore_errors=True)
    left = []

    def ignore(folder, names):
        here = [Path(folder) / n for n in sorted(names) if stays(Path(folder) / n)]
        left.extend(str(p.relative_to(app)) for p in here)
        return [p.name for p in here]

    with whole(stage):
        copy_tree(app, stage, ignore)
        for suffix in (".md", ".pdf"):
            again((stage / docs[0].with_suffix(suffix).name).rename, stage / (name + suffix))
        again(stage.rename, dest)
    return f"placed at {dest}" + (f"; left in the room: {', '.join(left)}" if left else "")


def copy_out(att, s, row, say):
    """An ended run's application folder, placed under applications or copied to the batch's destination, unless something is
    there already. One that cannot be filed is left in its room, and the batch goes on."""
    if (att / "copy.txt").exists() or not (att / "end.txt").read_text().startswith("done"):
        return
    try:
        app = Path(json.loads((att / "run.json").read_text())["app"])
        if s.get("document_name"):
            did = place(app, s, row)
        elif (dest := Path(s["destination"]) / row["folder"]).exists():
            did = f"left in the room: {dest} exists"
        else:
            with whole(dest):
                copy_tree(app, dest)
            did = f"copied to {dest}"
    except Exception as e:
        did = f"left in the room: {type(e).__name__}: {str(e)[:500]}"
    did = " ".join(did.encode(errors="replace").decode().split())
    (att / "copy.txt").write_text(did + "\n")
    say(f"{row['post']}: {did}")


def status(folder, queue, unbuilt, paused_until, halted):
    rows = ["post\tattempt\tstate\tstep\tminutes\tdollars\tmodels\thire\tpipeline\tnote"]
    for row in queue:
        post, atts = row["post"], attempts(folder, row["post"])
        if not atts:
            rows.append(f"{post}\t\t{'not built' if post in unbuilt else 'closed' if (folder / 'runs' / post / 'closed.txt').exists() else 'queued'}\t\t\t\t\t\t\t{unbuilt.get(post, '')}")
            continue
        att = atts[-1]
        made = json.loads((att / "run.json").read_text())
        log = (att / "next.log").read_text().split("\n") if (att / "next.log").exists() else []
        steps = [line.split("\t")[2].split(":")[2] for line in log if "\twriter:" in line]
        try:
            d = json.loads((att / "process.json").read_text())
        except (OSError, ValueError):
            d = {}
        started = float((att / "started").read_text().split("\t")[0]) if (att / "started").exists() else time.time()
        ended = [f for f in ("end.txt", "cut.txt") if (att / f).exists()]
        stop = (att / ended[0]).stat().st_mtime if ended else time.time()
        state = ("ended" if ended[0] == "end.txt" else "cut off") if ended else "running"
        note = " ".join(((att / ended[0]).read_text().split("\n")[0] if ended else "",
                         (att / "copy.txt").read_text().strip() if (att / "copy.txt").exists() else ""))
        rows.append("\t".join([post, att.name, state, f"step {steps[-1]}" if steps else "", f"{(stop - started) / 60:.0f}",
                               f"{d['total_cost_usd']:.2f}" if d.get("total_cost_usd") else "", " ".join(d.get("modelUsage", {})),
                               made["hire"], made.get("pipeline", ""), " ".join(note.split())[:300]]))
    if halted:
        rows.append(f"# stopped: {halted}")
    elif paused_until > time.time():
        rows.append(f"# paused by a usage limit until {datetime.fromtimestamp(paused_until):%Y-%m-%d %H:%M}")
    (folder / "status.tsv").write_text("\n".join(rows) + "\n")


def slug(text):
    words = re.sub(r"\([^)]*\)", " ", text).replace("&", " and ").lower()
    return re.sub(r"[^a-z0-9]+", "-", words).strip("-")[:90].rstrip("-")


def read_settings(path):
    s = json.loads(path.read_text())
    if not s.get("candidate"):
        top = subprocess.run(["git", "-C", str(path.resolve().parent), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode:
            sys.exit(f"{path} names no candidate's repository and is in none")
        s["candidate"] = top.stdout.strip()
    if "working_directory" in s:
        base = (path.resolve().parent / Path(s["working_directory"]).expanduser()).resolve(strict=True)
        if not base.is_dir():
            sys.exit(f"{base} is not a directory")
        s["working_directory"] = base
    if Path(s["applications"]).is_absolute() or ".." in Path(s["applications"]).parts:
        sys.exit("applications must stay inside its base directory")
    s.setdefault("rooms", str(Path.home() / ".local" / "state" / "hire" / "rooms"))
    pattern = Path(os.path.expandvars(os.path.expanduser(s["skill"])))
    if "working_directory" in s:
        pattern = path.resolve().parent / pattern
    found = glob.glob(str(pattern))
    if not found:
        sys.exit(f"no folder is found for the settings' skill, {s['skill']}")
    s["skill"] = str(Path(max(found, key=os.path.getmtime)).resolve())
    return s


def read_queue(path, s):
    """The queue's rows, by this program's names for its columns; it is read again on each pass, so that rows added while the batch runs are taken up."""
    lines = [line.split("\t") for line in path.read_text().split("\n") if line.strip()]
    mine = {theirs: name for name, theirs in (s.get("queue_columns") or {}).items()}
    head = [mine.get(h, h) for h in lines[0]] if lines else []
    if not {"post", "listing"} <= set(head):
        raise ValueError(f"{path.name}'s header needs the columns post and listing")
    queue = []
    for line in lines[1:]:
        r = {**dict.fromkeys(COLUMNS, ""), **{k: v for k, v in zip(head, line) if k in COLUMNS}}
        if "working_directory" not in s and os.path.isabs(r["listing"]):
            r["listing"] = os.path.relpath(r["listing"], s["candidate"])
        r["folder"] = r["folder"] or f"{r['post']}-{slug(r['party'] + ' ' + r['title'])}"
        if any(Path(r[k]).name != r[k] or r[k] in ("", "..") for k in ("post", "folder")):
            raise ValueError("post and folder must be single path components")
        queue.append(r)
    if len({r["post"] for r in queue}) != len(queue):
        raise ValueError(f"{path.name} names a post twice")
    return queue


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("folder")
    ap.add_argument("-j", "--jobs", type=int, default=8)
    ap.add_argument("--settings")
    ap.add_argument("--queue")
    ap.add_argument("--jobs-file")
    a = ap.parse_args()
    folder = Path(a.folder).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    s = read_settings(Path(a.settings) if a.settings else folder / "settings.json")
    queue_file, jobs_file = Path(a.queue) if a.queue else folder / "queue.tsv", Path(a.jobs_file) if a.jobs_file else folder / "jobs"
    try:
        queue = read_queue(queue_file, s)
    except ValueError as e:
        sys.exit(str(e))
    rows = {r["post"]: r for r in queue}
    rooms = Path(s["rooms"])
    rooms.mkdir(parents=True, exist_ok=True)
    if subprocess.run(["git", "-C", str(rooms), "rev-parse", "--git-dir"], capture_output=True).returncode == 0:
        sys.exit(f"{rooms} is inside a git repository")
    if rooms in folder.parents or folder == rooms:
        sys.exit("the batch's folder is inside the rooms' folder, where a writer could read it")
    known = set(tree(s)) if s.get("commit") else None   # without a commit named, each run looks at the repository as its run starts
    logf = (folder / "batch.log").open("a")

    lock = threading.RLock()   # re-entered where the signal handler runs while the loop is saying something

    def say(text):
        with lock:
            line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}"
            print(line, flush=True)
            logf.write(line + "\n")
            logf.flush()

    procs, checks, unbuilt, paused_until, halted, failed, straddled, filings = {}, {}, {}, 0.0, None, [], [], []
    places = threading.BoundedSemaphore(FILINGS)

    def table():
        with lock:
            status(folder, queue, unbuilt, paused_until, halted)

    def file_away(att, row):
        """Files an ended run's folder in a thread, so that the loop goes on starting and watching runs; FILINGS at once."""
        def work():
            with places:
                try:
                    copy_out(att, s, row, say)
                except Exception as e:
                    say(f"{row['post']}: filing failed: {type(e).__name__}: {str(e)[:500]}")
            table()
        filings.append(threading.Thread(target=work, daemon=True))   # a stopped batch does not wait for the copies; the next batch files them again
        filings[-1].start()

    def close():
        """The log's last lines; returns the posts that got no document and will get none."""
        lost = [r["post"] for r in queue if (final(folder, r["post"]) or "").startswith(("stopped", "cut off"))]
        if lost:
            say("stopped or cut off for good: " + " ".join(lost))
        hire, commit = pipeline()
        say(f"HIRE {hire} at {commit}" + (f"; made while the pipeline changed: {' '.join(straddled)}" if straddled else ""))
        return lost

    def stop(signum, _):
        for p, _ in checks.values():
            end_group(p.pid)
        for post, (att, p) in procs.items():
            end_group(p.pid)
            end_writer(att)
            cut(att, "the batch was stopped while it ran")
        table()
        say(f"stopped by signal {signum}; {len(procs)} runs cut off")
        close()
        sys.exit(130)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    for row in queue:  # an attempt left neither ended nor cut by an earlier batch was cut off when that batch ended
        for att in attempts(folder, row["post"]):
            if not (att / "end.txt").exists() and not (att / "cut.txt").exists():
                pid = int((att / "started").read_text().split("\t")[1]) if (att / "started").exists() else 0
                try:
                    mine = json.loads((att / "run.json").read_text())["session"] in Path(f"/proc/{pid}/cmdline").read_text()
                except (OSError, ValueError, KeyError):
                    mine = False
                if mine:
                    end_group(pid)
                end_writer(att)
                cut(att, "the batch ended while it ran")
            elif (att / "end.txt").exists():
                if (att / "copy.txt").exists() and "[Errno 5]" in (att / "copy.txt").read_text():   # left in its room by an input/output error: filed again
                    (att / "copy.txt").unlink()
                file_away(att, row)
    hire, commit = pipeline()
    say(f"batch of {len(queue)} posts, {a.jobs} at a time: HIRE {hire} from {PIPE} at {commit}, {s['model']}, "
        f"the candidate's repository at {s['commit'][:9] if s.get('commit') else 'its HEAD as each run starts'}")
    while True:
        try:
            if (fresh := read_queue(queue_file, s)) != queue:
                say(f"the queue now holds {len(fresh)} posts")
                queue = fresh
                rows.update((r["post"], r) for r in queue)
                for post in [p for p in checks if p not in {r["post"] for r in queue}]:   # taken out while its page was being opened
                    end_group(checks.pop(post)[0].pid)
        except (OSError, ValueError) as e:
            say(f"the queue was not read again, the batch keeps the one it had: {e}")
        for post, (att, p) in list(procs.items()):
            if p.poll() is None:
                r = json.loads((att / "run.json").read_text())
                idle, age = time.time() - newest(att, r), time.time() - float((att / "started").read_text().split("\t")[0])
                if idle > STALL or age > LONGEST:
                    end_group(p.pid)
                    end_writer(att)
                    cut(att, f"stalled: nothing changed for {idle / 60:.0f} minutes" if idle > STALL else f"ran {age / 60:.0f} minutes")
                continue
            end_group(p.pid)
            end_writer(att)
            del procs[post]
            row = rows[post]
            if (att / "end.txt").exists():
                line = (att / "end.txt").read_text().split("\n")[0]
                say(f"{post}: {line}")
                file_away(att, row)
                if not line.startswith("done"):
                    failed.append((time.time(), f"{post} {line}"))
                elif (was := json.loads((att / "run.json").read_text())["pipeline"]) != (now := pipeline()[1]):
                    straddled.append(post)
                    say(f"{post}: made while the pipeline went from {was} to {now}")
            else:
                why = limit(att)
                if why and why[0] == "wait":
                    paused_until = max(paused_until, time.time() + why[1])
                    cut(att, f"usage limit, the batch paused until {datetime.fromtimestamp(paused_until):%H:%M}")
                elif why:
                    halted = why[1]
                    cut(att, f"usage limit or refusal: {why[1]}")
                elif not (att / "cut.txt").exists():
                    cut(att, f"the process ended, exit code {p.returncode}, without the run ending")
                say(f"{post}: {(att / 'cut.txt').read_text().strip()}")
            if failed_run(att):
                failed.append((time.time(), f"{post} {(att / 'cut.txt').read_text().strip()}"))
            recent = [f for t, f in failed if t > time.time() - BREAK[1]]
            if len(recent) >= BREAK[0] and not halted:
                halted = f"{len(recent)} runs failed within {BREAK[1] // 60} minutes, the last: {recent[-1]}"
                say(f"stopping: {halted}")
        jobs = a.jobs
        try:
            jobs = int(jobs_file.read_text())
        except (OSError, ValueError):
            pass
        if not halted and time.time() >= paused_until:
            for row in queue:
                post = row["post"]
                if post in procs or post in unbuilt or final(folder, post):
                    continue
                if not s.get("open_check"):
                    if len(procs) >= jobs:
                        break
                else:
                    if post not in checks:
                        if len(procs) + len(checks) < jobs:
                            checks[post] = (check_open(folder, s, post), time.time())
                        continue
                    p, since = checks[post]
                    if p.poll() is None and time.time() - since < STALL:
                        continue
                    end_group(p.pid)
                    del checks[post]
                    seen = (folder / "runs" / post / "open-check.txt").read_text().strip().split("\n")[-1]
                    if seen == "closed":
                        (folder / "runs" / post / "closed.txt").write_text(f"{datetime.now():%Y-%m-%d %H:%M}\n")
                        say(f"{post}: closed, no document written")
                        continue
                    say(f"{post}: the page's check says: {seen[:200]}")
                atts = attempts(folder, post)
                try:
                    att = build(folder, s, row, int(atts[-1].name) + 1 if atts else 1, known)
                except Unbuilt as e:
                    unbuilt[post] = str(e)
                    say(f"{post}: not built: {e}")
                    continue
                procs[post] = (att, launch(att, s))
                say(f"{post}: attempt {att.name} started, room {json.loads((att / 'run.json').read_text())['room']}")
        table()
        if not procs and not any(f.is_alive() for f in filings) and (halted or not checks and all(r["post"] in unbuilt or final(folder, r["post"]) for r in queue)):
            break
        time.sleep(PASS)
    table()   # the filings have all ended, and the table says what they did
    say("stopped: " + halted if halted else "every post's run has ended")
    left = [r["post"] for r in queue if (a := attempts(folder, r["post"])) and (a[-1] / "copy.txt").exists()
            and (a[-1] / "copy.txt").read_text().startswith("left in the room")]
    if left:
        say("left in their rooms: " + " ".join(left))
    lost = close()
    sys.exit(3 if halted else 4 if left or lost else 0)


if __name__ == "__main__":
    main()
