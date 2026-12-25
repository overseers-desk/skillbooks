"""Do the work that waits in a SIFTS campaign's states, show how much waits and what is running, and say what became of the listings.

Usage: transition.py <campaign-directory>                 what is in each state, how much of it is ready, and how each run stands
       transition.py <campaign-directory> <name>...       work those until nothing is ready
       transition.py <campaign-directory> --auto [--every SECONDS]
                                                          work every state the campaign lets run unattended; with --every, look again
                                                          after that long when nothing is ready, until stopped
       transition.py <campaign-directory> report          what became of the listings
A name is a state whose work is done: readable (the page is opened and read), scorable (the publisher is researched, the listing scored
and its fit judged) or shortlisted (the submission is written, by the command the campaign gives as `submissions.command`). submittable
lists what may be sent, since a session with a browser sends. search is no state, since a find has no row yet, and runs only when named:
it makes the searches, matches what they returned, has the condition checker settle what reading settles on the result lines, and enters
the finds; the pairs matching could not settle are listed, for a person to decide. Names given together (`readable scorable`) are worked
side by side, each taking up what the one before it brings.

Use this for a state's work, however much waits. It calls the single commands (fetch.py, enter.py, batches.py, conditions.py) in their
order, calls the agents, and commits. Call one of them by hand for what this does not do: one listing a person names (enter.py add), a
searches file another run left (enter.py take), listings to open again before use (fetch.py check --ids), a condition judged again after its
wording changed (batches.py prepare condition-checker --again, then apply).

Narrowing a run:
  --source NAME     with search: that source alone
  --search 3,5-7    with search and --source: those searches of its list
  --open-only       with readable: open the pages and call no agent, whatever `at_once.readable` is
  --ids J1,J2       these listings only; or a file of ids, a line each, whose order is the order pages are opened in
  --limit N         at most N listings of each name, for a trial
  --dry-run         say what would be done; write nothing and call no agent
A run that goes on without the session:
  --detach          start it as a user service, which outlives the session and a logout, and return
  --until TIME      18:00, or an ISO date-time: from then on nothing new starts, and the run ends when what is running has ended
  --until now       tell a run under way the same (every one, or those working the names given)
  --wait            return when a run ends, or when an hour has passed with nothing finished, and print how it stands
A report:
  --since TIME      only what happened from that ISO date or date-time on
  --ids J1,J2       of those listings, whatever happened to them; for one, the columns of its row
  --top N           count what became of the first N of the shortlist
  --answers         instead: each question answered in sending them, with the answer, how it was reached and the entry of the record it
                    rests on, to be read for one that goes against the record; of the listings --ids names, or of all that were sent
  --searches        instead: what each search returned, what was new, and how many of those are wanted so far
  --fetching        instead: pages an hour by site and route, and the faults by kind

How many agents work a state at once, and for search how many condition checkers, is `at_once` in campaign.yaml and nowhere else.
It is read again on every pass, and 0, or no entry, stops that state, or search, for every run: nothing new starts, and what is running
finishes. One run works a state at a time; a second one says so and leaves it.
A run ends by itself, and says why, when nothing more is ready, at --until, when a site has refused it and the rest is done, when a usage limit
resets more than a day away or too late to leave an hour before --until (one that resets sooner is waited out), when the disk is nearly
full, when failures come one after another, and when an hour and a half passes with no submission written. It then reports what it did, what it left and what is not committed. Nothing starts it
again, and one a reboot cut off is shown as that. A listing cut off stays in its state.
Runs are told from their log, data/transition.log. To cut a run off at once: systemctl --user stop <its unit>, or kill <its pid>, both shown
with it; the agents at work are ended.
"""
import argparse, contextlib, copy, fcntl, importlib, os, re, shutil, signal, subprocess, sys, threading, time
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import yaml

import enter, pool, registry, runlog, shortlist, states
from batches import parse_input

LIB = Path(__file__).resolve().parent.parent
STOP = 600   # seconds a stopped child process is given to end by itself
NAMES = ("readable", "scorable", "shortlisted", "submittable", "search")
OPEN = "a rebase or merge is open in the campaign's repository"
UNATTENDED = ("readable", "scorable", "shortlisted")   # what runs with no name given, each while the campaign's `at_once` gives it a number above 0
FEEDS = ("search", "readable", "scorable", "shortlisted", "submittable")   # each brings listings to those after it
AGAIN = 120          # seconds after which a state with nothing ready is looked at again, while one that feeds it is being worked
HOUR = 3600
FAR = 24 * HOUR      # a usage limit that resets later than this is not waited out
SPARE = HOUR         # nor one whose reset leaves less than this before --until: about what one submission takes to write
AT_ONCE = re.compile(r"^at_once:.*\n(?:[ \t]+.*\n|\s*\n)*", re.M)   # the block of campaign.yaml that a run may commit
ROOM = 2 * 2 ** 30   # bytes free on the campaign's disk under which a run starts nothing new


class Run:
    """One call of transition.py on a campaign: where it works, what narrows it, and what every transition does the same way."""

    def __init__(self, directory, limit=None, ids=None, dry_run=False, source=None, searches=None, open_only=False, until=None):
        self.directory = Path(directory).resolve()
        self.limit, self.ids, self.dry_run, self.source, self.searches, self.open_only, self.until = limit, ids, dry_run, source, searches, open_only, until
        self.stop = threading.Event()
        self.log = None         # data/transition.log, while main has a run under way
        self.over = ""          # why nothing new starts any more
        self.refused = []       # what the sites that refused it said
        self.waits = 0.0        # until when a usage limit is waited out
        self.settings = SimpleNamespace(at=0, cfg={}, broken=False)   # campaign.yaml as it last parsed, when it was changed then, and whether what it holds now does not parse
        self.asked = []         # when the account was asked whether it is at a limit
        self.failures = 0       # calls of agents that failed since one last came back
        self.did = Counter()
        self.kept_out = {}      # the first path of a commit git refused -> why
        self.unpushed = ""
        self.drawn = {}         # (job, id) -> how many batches of the job the listing has been in
        self.left = {}          # job -> its listings already reported as left for a person
        self.fresh()

    def fresh(self):
        """What one pass over the states keeps: `only`, the listings each state is narrowed to; `ended`, the states whose work stopped;
        `tried`, the listings an opening of pages has gone through; `shut`, the sites that refused one or failed it, which are not called again."""
        self.only, self.ended, self.tried, self.shut = {}, set(), set(), set()

    def note(self, kind, text):
        if self.log:
            runlog.write(self.log, kind, text)

    def say(self, text):
        print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}", flush=True)
        self.note("LOG", text)

    def done(self, what, n, seconds=None):
        """Record that n more of something were finished: listings back from a job's agent, pages opened, submissions written."""
        self.did[what] += n
        self.note("DONE", f"{what} {n}" + (f" in {seconds / 60:.1f} min" if seconds else ""))

    # ---- when a run ends

    def finish(self, why):
        """From here on this run starts nothing new, and it ends when what is running has ended."""
        if not self.over:
            self.over = why
            self.say(f"nothing new starts: {why}")

    def limited(self, at):
        """A usage limit that resets at `at`: the run waits it out, or ends where that is far off or leaves too little time."""
        when = f"{datetime.fromtimestamp(at):%Y-%m-%d %H:%M}"
        if at > time.time() + FAR:
            self.finish(f"the usage limit resets on {when}, more than a day away")
        elif self.until and at + SPARE > self.until:
            self.finish(f"the usage limit resets on {when}, too late for the work to end by {datetime.fromtimestamp(self.until):%Y-%m-%d %H:%M}")
        elif at > self.waits + 60:   # every agent at work says it
            self.waits = at
            self.say(f"usage limit, waiting until {when}")

    def look(self):
        """What ends a run from outside it, looked at while its states are worked: the time it was given, and the disk."""
        if self.until and time.time() >= self.until:
            self.finish(f"the time given, {datetime.fromtimestamp(self.until):%Y-%m-%d %H:%M}, has come")
        if (free := shutil.disk_usage(self.directory).free) < ROOM:
            self.finish(f"the disk is nearly full: {free / 2 ** 30:.1f} GB left where the campaign is")

    # ---- the campaign

    def cfg(self):
        """The configuration: as it last parsed, where what the file holds now does not, since somebody may have it half-changed."""
        s = self.settings
        try:
            if (at := (self.directory / "campaign.yaml").stat().st_mtime_ns) != s.at:
                if not (now := states.config(self.directory)):
                    raise yaml.YAMLError("it is empty")
                s.at, s.cfg, s.broken = at, now, False
        except (yaml.YAMLError, OSError) as e:
            if not s.cfg:
                raise
            if not s.broken:
                s.broken = True
                Run.say(self, f"campaign.yaml does not parse, and what it last held stands until it does: {' '.join(str(e).split())[:200]}")   # not to who asked what a method had to say (`heard`)
        return s.cfg

    def whole(self):
        """Wait until campaign.yaml parses, before a program is started that reads it itself; no longer than until the run is stopped."""
        while self.cfg() and self.settings.broken and self.log and not self.stop.wait(2):
            pass

    def at_once(self, state):
        """How many agents the campaign lets work a state's listings at once, read anew each time; 0 where it gives none, or this run starts nothing new."""
        if self.over:
            return 0
        if self.open_only:
            return 1
        try:
            return int((self.cfg().get("at_once") or {}).get(state) or 0)
        except ValueError:
            return 0

    def picture(self):
        return states.picture(self.directory, self.cfg())

    def narrowed(self, state, rows):
        """The rows of a state this run works: all of them, or those --ids and --limit leave, in the order --ids gave. One chosen stays chosen
        on later passes, and what another state brings is added until there are --limit of them."""
        if not self.ids and not self.limit:
            return rows
        at, mine = {i: n for n, i in enumerate(self.ids or [])}, self.only.setdefault(state, set())
        rows = sorted((r for r in rows if not at or r["id"] in at), key=lambda r: at.get(r["id"], 0))
        for r in rows:
            if not self.limit or len(mine) < self.limit:
                mine.add(r["id"])
        return [r for r in rows if r["id"] in mine]

    def end(self, child):
        """Stop a child process; one that has not ended after STOP seconds is killed."""
        child.terminate()
        try:
            child.wait(STOP)
        except subprocess.TimeoutExpired:
            child.kill()

    def lib(self, script, *args):
        self.whole()
        return subprocess.run([sys.executable, str(LIB / script), str(self.directory), *map(str, args)], capture_output=True, text=True, env=registry.kept())

    def logged(self, child):
        """What fetch.log holds of a child running fetch.py; None before it has written there."""
        return next((r for r in reversed(runlog.runs(self.directory / "data" / "fetch.log", "fetch.py")) if r.pid == child.pid), None)

    def follow(self, child, words, what, before):
        """How many lines of its log a child running fetch.py has written that match the words, those since `before` recorded as finished;
        and why it ended, empty while it goes on."""
        r = self.logged(child)
        n = sum(bool(re.search(words, text)) for _, _, text in r.lines) if r else 0
        if n > before:
            self.done(what, n - before)
        return n, r.why if r else ""

    # ---- the repository

    @contextlib.contextmanager
    def keep(self):
        """For a `with` around a write to the campaign's record. Where the configuration names a `repository`, what changed is then
        committed and pushed under the words the block adds to the list it is given, unless whoever started this program does it."""
        did = []
        yield did
        if os.environ.get(registry.KEPT) or not self.cfg().get("repository"):
            return
        self.kept_out.pop("campaign.yaml", None)
        paths, was = self.record(), self.git("show", "HEAD:./campaign.yaml")
        if not was.returncode and (now := self.cfg().get("at_once")) != (yaml.safe_load(was.stdout) or {}).get("at_once"):
            rest = lambda text: AT_ONCE.sub("", text, count=1).split()
            if not self.settings.broken and rest(was.stdout) == rest((self.directory / "campaign.yaml").read_text()):
                paths.append("campaign.yaml")   # a number changed while the run went on, which nobody may be there to commit
                did.append(f"at_once is now {', '.join(f'{k} {v}' for k, v in (now or {}).items())}")
            elif self.log:   # somebody is changing more of it, and may be in the middle
                self.kept_out["campaign.yaml"] = "more than at_once is changed in it, which is for whoever changed it to commit"
        self.commits([(paths, "; ".join(did) or "what a run of the campaign wrote")])

    def commits(self, pairs):
        """Commit each (paths, words) on its own, by the campaign's `repository`, and push where one was committed; a list of whether
        each was committed, empty where the configuration names no `repository`."""
        if not self.cfg().get("repository"):
            return []
        done, busy = [], ""
        for paths, words in pairs:
            ok, said = (False, []) if busy else self.heard("commit", paths, words)   # another session's git, waited for once, is not waited for again for each of the others
            done.append(ok)
            why = busy or (said[-1].partition("): ")[2] if said else "")
            if said and self.kept_out.get(paths[0]) != why:   # tried again on every pass, and said once
                self.say(said[-1])
            self.kept_out.pop(paths[0], None)
            if why:
                self.kept_out[paths[0]] = why
            busy = busy or why * (why == OPEN or "index.lock" in why)
        if any(done):
            said = self.heard("push")[1]
            self.unpushed = next((x for x in said if x.startswith("committed and not pushed")), "")
            for x in said:
                self.say(x)
        return done

    def heard(self, name, *args):
        """(what a method of this run gives, the lines it had to say), which are left to the caller to say."""
        apart, said = copy.copy(self), []
        apart.say = said.append
        return getattr(apart, name)(*args), said

    def git(self, *args, **env):
        return registry.git(self.directory, *args, env=env)

    def record(self):
        """The files and folders that are the campaign's record, those that are there."""
        return [p for p in ("registry.tsv", "listings", "publishers.jsonl", *(f.name for f in self.directory.glob("*-limits.tsv")))
                if (at := self.directory / p).is_file() or at.is_dir() and any(at.iterdir())]   # git refuses the whole command over an empty folder

    def opened(self):
        """Whether a rebase or a merge is open in the campaign's repository."""
        # REBASE_HEAD outlives a rebase a person settled with --continue; the sequencer's folders and MERGE_HEAD do not
        return any((self.directory / self.git("rev-parse", "--git-path", d).stdout.strip()).exists() for d in ("rebase-merge", "rebase-apply", "MERGE_HEAD"))

    def changed(self, paths):
        return bool(self.git("status", "--porcelain", "--", *paths).stdout.strip())

    # The methods below are for whoever holds the registry's lock; each gives why git refused, or None.

    def committed(self, paths, words):
        """Commit what changed under the paths, by the campaign's `repository`."""
        prefix = (self.cfg().get("repository") or {}).get("commit_prefix")
        done = self.git("add", "--", *paths)
        if not done.returncode:
            # --only: what a session has staged beside these paths is not swept in.
            done = self.git("commit", "-q", "--only", "-m", ": ".join(filter(None, [prefix, words])), "--", *paths)
        if done.returncode:
            # nothing of it stays staged for another session's commit to take
            return refusal(done) + ("; and it is still staged" if self.git("reset", "-q", "--", *paths).returncode else "")

    def recorded(self):
        """Commit what stands uncommitted of the campaign's record."""
        if self.changed(paths := self.record()):
            return self.committed(paths, "what the campaign's programs wrote")

    def rebased(self):
        """Put the branch's own commits after what was fetched, and bring into the checkout the files the remote changed. Git's own rebase
        takes every file back and puts it forward again; here no other file is touched, so nobody's unfinished change is set aside."""
        here, there = (self.git("rev-parse", x).stdout.strip() for x in ("HEAD", "@{upstream}"))
        if not there:   # someone's rebase, begun since `opened` looked, has no branch checked out
            return OPEN if self.git("symbolic-ref", "-q", "HEAD").returncode else "the campaign's branch follows none on a remote"
        if not self.git("merge-base", "--is-ancestor", there, here).returncode:
            return
        tip = there
        for own in self.git("rev-list", "--reverse", "--topo-order", "--no-merges", f"{there}..{here}").stdout.split():
            merged = self.git("merge-tree", "--write-tree", "--name-only", "--no-messages", f"--merge-base={own}^", tip, own)
            if merged.returncode:
                return "conflict in " + ", ".join(merged.stdout.split("\n")[1:6]).strip(", ") if merged.returncode == 1 else refusal(merged)
            tree = merged.stdout.strip()
            if tree != self.git("rev-parse", tip + "^{tree}").stdout.strip():   # else the remote has it already
                name, mail, when, words = self.git("log", "-1", "--date=raw", "--format=%an%x00%ae%x00%ad%x00%B", own).stdout.split("\0", 3)
                tip = self.git("commit-tree", tree, "-p", tip, "-m", words.strip("\n"), GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=mail, GIT_AUTHOR_DATE=when).stdout.strip()
        self.git("update-index", "-q", "--refresh")
        # The files first, which git refuses where one is changed and not committed; then the branch, which it refuses where someone committed meanwhile.
        for step in (("read-tree", "-m", "-u", here, tip), ("update-ref", "-m", "pull: the branch's own commits after the remote's", "HEAD", tip, here)):
            if (done := self.git(*step)).returncode:
                return refusal(done)

    def commit(self, paths, words):
        """Commit what changed under the paths; says so, and commits nothing, where git refuses."""
        if self.git("rev-parse", "--is-inside-work-tree").returncode:
            return False
        for wait in [5] * 12 + [0]:   # another session's commit or pull is over within seconds; a minute is waited before giving up
            with registry.locked(self.directory / "registry.tsv"):   # no commit between a run's reading of the branch and its moving it
                if not self.changed(paths):
                    return False
                why = OPEN if self.opened() else self.committed(paths, words)
            if not why:
                return True
            if why != OPEN and "index.lock" not in why and "still staged" not in why:
                break
            time.sleep(wait)
        self.say(f"not committed ({words}): {why}")
        return False

    def push(self):
        """Push what was committed, taking in first what others pushed meanwhile; says so where it is not pushed."""
        for left in (2, 1, 0):
            if not self.git("push", "-q").returncode:
                return
            if left:
                self.git("fetch", "-q")   # before the lock is taken: a network can keep it waiting
                if why := self.take_in():
                    return self.say(f"committed and not pushed: {why}")
        self.say("committed and not pushed; the next write-back pushes it")

    def take_in(self):
        """Take in what was fetched; why it could not be, or None. The registry's lock is held, since git replaces the registry's file where
        the remote changed it, and what stands uncommitted of the campaign's record is committed first, so that it is merged with what the remote changed."""
        end = time.monotonic() + 30   # seconds another session's git is waited for
        while True:
            with registry.locked(self.directory / "registry.tsv"):
                if self.opened():
                    why = OPEN
                else:
                    self.recorded()
                    why = self.rebased()
            if not why:
                return
            passing = why == OPEN or "index.lock" in why or "cannot lock ref" in why
            if not passing or time.monotonic() > end:
                return "what others pushed could not be taken in, and " + (f"the next write-back tries again ({why})" if passing else f"a person settles it ({why})")
            time.sleep(1)

    def carried(self):
        """Where the campaign's record is, in words: on the remote, where every commit made here has reached it."""
        if self.kept_out:
            return "NOT committed: " + "; ".join(self.kept_out.values())
        if self.git("rev-parse", "@{upstream}").returncode:
            return f"committed, and NOT on the remote: {OPEN}" if self.opened() else "committed, and on no remote, since the campaign's branch follows none"
        self.git("fetch", "-q")
        return "on the remote" if not self.git("merge-base", "--is-ancestor", "HEAD", "@{upstream}").returncode else self.unpushed or "committed, and NOT on the remote; the next call that writes pushes it"

    @contextlib.contextmanager
    def holding(self, state):
        """For a `with`: this run as the one that works a state of the campaign. Gives False where another run is working it."""
        path = self.directory / "data" / f"transition-{state}.lock"
        path.parent.mkdir(exist_ok=True)
        with open(path, "a+") as f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                f.seek(0)
                self.say(f"{state}: another run is working it ({f.read().strip()})")
                yield False
                return
            f.truncate(0)
            f.write(f"pid {os.getpid()}, since {datetime.now():%Y-%m-%d %H:%M}\n")
            f.flush()
            try:
                yield True
            finally:
                f.truncate(0)   # the pid stands in the file while the state is worked, and no longer

    # ---- agents

    def prepare(self, job, *args):
        """The batches batches.py prepares for a job, [(input file, model, how many listings)]; None, after saying so, where preparing fails."""
        with self.keep() as did:
            made = self.lib("batches.py", "prepare", job, *args)
            did.append(f"what preparing the {job}'s batches wrote")
        if made.returncode:
            return self.say(f"{job}: preparing failed: " + " ".join((made.stderr or made.stdout).split())[-300:])
        return [(Path(cells[0]), cells[1], int(cells[2].split()[0])) for line in made.stdout.split("\n") if line.startswith("/") and len(cells := line.split("\t")) == 3]

    def judged(self, state, job, rows):
        """One round of a job on rows of a state: its batches are prepared, an agent is called on each, and what came back is written
        back. Returns how many batches it prepared. A listing drawn into two batches of a job and still in the state is left to a later run."""
        ids = [r["id"] for r in rows if self.drawn.get((job, r["id"]), 0) < 2]
        if left := sorted({r["id"] for r in rows} - set(ids) - self.left.setdefault(job, set())):
            self.left[job] |= set(left)
            self.say(f"{job}: {len(left)} listings were in two batches and are where they were; this run leaves them: {' '.join(left[:40])}")
        if not ids:
            return 0
        only = self.directory / "data" / f"transition-{job}.ids"
        only.write_text("\n".join(ids) + "\n")
        if (batches := self.prepare(job, "--ids", only)) is None:
            self.ended.add(state)
        if not batches:
            return 0
        self.say(f"{job}: {len(batches)} batches, {self.at_once(state)} at once")
        back, why = pool.run(self, state, job, batches)
        if not why:   # a batch cut off by a limit or a stop was not the listing's doing
            for path, *_ in batches:
                for key in parse_input(path):
                    self.drawn[(job, key)] = self.drawn.get((job, key), 0) + 1
        if back:
            limits = {f: f.read_text().split("\n") for f in self.directory.glob("*-limits.tsv")}
            with self.keep() as did:
                wrote = self.lib("batches.py", "apply", job, *back)
                lines = wrote.stdout.split("\n")
                counts = [f"{n} {what}" for n, _, what in (line.partition("\t") for line in lines) if n.isdigit() and n != "0"]
                did.append(f"{job}: " + (", ".join(counts) or "nothing changed"))
            self.say(f"{job}: " + (", ".join(counts) or "nothing written" if not wrote.returncode else "writing back failed: " + " ".join(wrote.stderr.split())[-300:]))
            for line in [x for x in lines if x.startswith(("left\t", "note\t"))][:12]:
                self.say(f"{job}: {line[:240]}")
            for f, before in limits.items():   # a limit is read off a listing's words, and a person checks each new one
                for line in [x for x in f.read_text().split("\n") if x and x not in before]:
                    self.say(f"{job}: new in {f.name}: {line[:240]}")
        if why:
            self.say(f"{state}: {self.over or why}")
            self.ended.add(state)
        return len(batches)

    def stopped(self, state):
        return self.stop.is_set() or state in self.ended or self.at_once(state) < 1


def refusal(done):
    """What a git command that failed says of why, on one line and without git's hints."""
    return " ".join(" ".join(l for l in (done.stderr or done.stdout).split("\n") if not l.startswith("hint:")).split())[:300]


@contextlib.contextmanager
def by_hand(directory):
    """For a `with` around what a command called by hand writes: committed and pushed as a run's write-back is, under the words the block adds
    to the list it is given, and said whether the remote then holds it. Does nothing where whoever started the command does that."""
    run = Run(directory)
    with run.keep() as did:
        yield did
    if did and not os.environ.get(registry.KEPT) and run.cfg().get("repository"):
        print("the campaign's record:", run.carried())


def module(name):
    return importlib.import_module(f"transitions.{name}")


# ---- how things stand

def stopped_for(directory, state):
    """What campaign.yaml says beside a state's 0 under `at_once`."""
    block = AT_ONCE.search((directory / "campaign.yaml").read_text() + "\n")
    m = re.search(rf"^\s+{state}:\s*0\s*#\s*(.+)$", block[0], re.M) if block else None
    return f" ({m[1].strip()})" if m else ""


def overview(run):
    """The campaign's states, a line each: how many listings are in it, how many of them its work could take now, and how many agents
    the campaign lets work it at once; then the runs, those under way and those of the last day, and what waits for a person."""
    pic = run.picture()
    count = {s: sum(1 for v in pic.state.values() if v == s) for s in states.ORDER}
    lines = [f"{'state':<12}{'listings':>9}{'ready':>8}{'at once':>9}"]
    for state in states.ORDER[:6]:
        ready, number, note = "", "", ""
        if state in NAMES:
            rows, note = module(state).ready(run, pic)
            ready = f"{len(rows):,}"
            if state in UNATTENDED:
                number = str(run.at_once(state))
                if number == "0":
                    note = f"stopped: at_once.{state} is 0" + stopped_for(run.directory, state) + ("; " + note if note else "")
        elif state == "held":
            note = "each waits on someone; notes_submission says on whom"
        lines.append(f"{state:<12}{count[state]:>9,}{ready:>8}{number:>9}   {note}".rstrip())
    lines.append(" · ".join(f"{s} {count[s]:,}" for s in states.ORDER[6:]))
    apart = module("runs")
    all_ = apart.all_of(run.directory)
    shown = [r for r in all_ if r.state == "working" or datetime.now() - r.last < timedelta(days=1)] or all_[-1:]
    lines += ["", "runs:" if shown else "runs: none yet", *(apart.standing(r) for r in sorted(shown, key=lambda r: (r.state == "working", r.last)))]
    if files := enter.waiting(run.directory):
        lines += ["", f"{len(files)} searches files wait to be entered (enter.py {run.directory.name} take <file>, or leave \"<why>\" <file>): " + " ".join(f.name for f in files[:8]) + " …" * (len(files) > 8)]
    return "\n".join(lines)


# ---- working the states

def work(run, name, fed=lambda: False):
    """Do the work of one state until nothing of it is ready, or say why this is not done here. `fed` says whether a state whose work brings
    listings to this one is still being worked by this run: then it is looked at again."""
    try:
        mod = module(name)
        if run.dry_run:
            if not hasattr(mod, "ready"):   # search, which starts from no listing: it lists the searches it would make
                return mod.run(run)
            rows, note = mod.ready(run, run.picture())
            return run.say(f"{name}: {len(run.narrowed(name, rows)):,} listings would be worked" + (f" ({note})" if note else ""))
        if not hasattr(mod, "run"):
            print(mod.listing(run, run.picture()))
            return run.say(f"{name}: {mod.WHY_NOT}")
        if run.at_once(name) < 1:
            return None if run.over else run.say(f"{name}: stopped, at_once.{name} is 0 in campaign.yaml")
        with run.holding("open" if run.open_only else name) as mine:
            said = more = mine
            while more:
                more = fed()   # asked before the work is looked for, so that what came last is not missed
                said = mod.run(run)
                if more and run.stopped(name) or more and run.stop.wait(AGAIN):
                    break
            # A transition that could do nothing has said why itself; search says what it did.
            if mine and not said and name in UNATTENDED:
                run.say(f"{name}: " + ("stopped" if run.stop.is_set() or run.over or name in run.ended else f"stopped, at_once.{name} is 0 in campaign.yaml"
                                       if run.at_once(name) < 1 else "nothing more is ready"))
    except (shortlist.Fault, SystemExit) as e:   # the libraries exit on a file they cannot read
        run.finish(f"{name}: {e}")
    except Exception as e:   # said in the log, where a run nobody watches is read
        run.finish(f"{name}: a fault of the program, {type(e).__name__}: {e}")
        raise


def go(run, names=None, every=None):
    """Work the states named, side by side, until nothing is ready; with no names, every state the campaign lets run unattended. With
    `every`, look again after that many seconds, until the run is stopped or is to start nothing new, or a site has refused it."""
    while True:
        run.look()
        threads = {}
        for n in sorted(names or [n for n in UNATTENDED if run.at_once(n) > 0], key=FEEDS.index):
            before = [*threads.values()]
            threads[n] = threading.Thread(target=work, args=(run, n, lambda before=before: any(t.is_alive() for t in before)))
        for t in threads.values():
            t.start()
        while any(t.is_alive() for t in threads.values()):   # joined in short waits, so that a signal is heard
            for t in threads.values():
                t.join(1)
            run.look()
        if not every or run.over or run.refused:
            return
        run.fresh()
        again = time.time() + every
        while time.time() < again and not run.over:
            time.sleep(1)
            if run.stop.is_set():
                return
            run.look()


def account_for(run, names):
    """What a run did, what it left and what of it is not committed, a line each."""
    lines = ["did: " + (", ".join(f"{what} {n:,}" for what, n in run.did.items()) or "nothing finished")]
    try:
        with run.keep():   # what opening pages wrote, and what git refused earlier
            pass
        pic = run.picture()
        left = [f"{len(module(n).ready(run, pic)[0]):,} {n}" for n in names if hasattr(module(n), "ready")]
        lines += ["left: " + ", ".join(left)] if left else []
    except (Exception, SystemExit) as e:
        lines.append(f"left: not counted ({e})")
    if run.unpushed:
        lines.append(run.unpushed)
    for by_hook, words in ((False, "not committed"), (True, "not committed, refused by the repository's own hook and refused again on every pass")):
        # git's own refusals open so, or are Run.commit's and Run.keep's; a hook's words are its own
        some = {"the campaign's record" if path == "registry.tsv" else Path(path).name: why for path, why in run.kept_out.items()
                if by_hook != bool(re.search(r"\b(?:fatal|error): |a rebase or merge is open|more than at_once", why))}
        for why in dict.fromkeys(some.values()):
            lines.append(f"{words}: {', '.join(p for p, w in some.items() if w == why)} ({why})")
    return lines


# ---- the command

def iso_time(text):
    return datetime.fromisoformat(text).astimezone()


def moment(text):
    """The time --until gives, in seconds since the epoch: HH:MM, the next one, or an ISO date-time to come."""
    now = datetime.now().astimezone()
    if re.fullmatch(r"\d{1,2}:\d\d", text):
        at = datetime.fromisoformat(f"{now:%Y-%m-%d}T{text:0>5}").astimezone()
        return (at if at > now else at + timedelta(days=1)).timestamp()
    if (at := iso_time(text)) <= now:
        raise ValueError(f"{text} has passed")
    return at.timestamp()


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("campaign")
    ap.add_argument("names", nargs="*", choices=[[], *NAMES, "report"], metavar="name")
    for flag in ("--auto", "--detach", "--wait", "--open-only", "--answers", "--searches", "--fetching", "--dry-run"):
        ap.add_argument(flag, action="store_true")
    for flag in ("--every", "--limit", "--top"):
        ap.add_argument(flag, type=int)
    for flag in ("--ids", "--source", "--search", "--until"):
        ap.add_argument(flag)
    ap.add_argument("--since", type=iso_time)
    a = ap.parse_args()
    report, apart = a.names == ["report"], module("runs")
    if a.auto and a.names or a.every and not a.auto or (a.source or a.search) and "search" not in a.names or a.search and not a.source:
        ap.error("--auto takes no name, --every goes with --auto, --source with search, and --search with --source")
    if "report" in a.names and not report or (a.since or a.top or a.answers or a.searches or a.fetching) and not report:
        ap.error("report is asked for alone, and --since, --top, --answers, --searches and --fetching go with it")
    if a.open_only and a.names != ["readable"]:
        ap.error("--open-only goes with readable alone")
    if a.until == "now":
        return apart.let_end(a.campaign, a.names)
    if a.wait and a.detach:
        ap.error("--wait is a call of its own, once --detach has started the run")
    if a.wait:
        return apart.wait(a.campaign, a.names)
    if (a.detach or a.until) and (report or a.dry_run or not a.names and not a.auto):
        ap.error("--detach and --until go with the names of what to work, or --auto")
    try:
        until = moment(a.until) if a.until else None
    except ValueError as e:
        ap.error(f"--until {a.until}: {e}; a time is 18:00, or an ISO date-time")
    run = Run(a.campaign, a.limit, registry.ids(a.ids) if a.ids else None, a.dry_run, a.source, a.search, a.open_only, until)
    try:
        run.cfg()
    except (yaml.YAMLError, OSError) as e:
        sys.exit(f"campaign.yaml cannot be read: {e}")
    if report or not a.names and not a.auto:
        try:
            for part in ("answers", "searches", "fetching"):
                if getattr(a, part):
                    return print(getattr(module("report"), part)(run, a.since))
            return print(module("report").text(run, a.since, a.top) if report else overview(run))
        except shortlist.Fault as e:
            sys.exit(str(e))
    if a.detach:
        at = f"{datetime.fromtimestamp(until):%Y-%m-%dT%H:%M:%S}" if until else ""   # 18:00 means the same day once the run has begun
        return apart.detach(run, a.names, [at if x == a.until else f"--until={at}" if x == f"--until={a.until}" else x for x in sys.argv[1:] if x != "--detach"])
    signalled = []
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda s, _: (signalled.append(signal.Signals(s).name), run.stop.set()))
    if a.dry_run or a.names == ["submittable"]:
        return go(run, a.names, a.every)
    signal.signal(signal.SIGUSR1, lambda *_: setattr(run, "until", time.time()))   # what --until now sends
    (run.directory / "data").mkdir(exist_ok=True)
    run.log = run.directory / "data" / "transition.log"
    runlog.start(run.log, " ".join(sys.argv))
    if unit := apart.unit():
        run.note("UNIT", unit)
    try:
        if not run.open_only:
            run.say(f"the account it spends: {pool.account()}")
        go(run, a.names, a.every)
        if signalled and apart.going_down():
            return run.note("END", f"{runlog.REBOOT}: the machine was going down")
        for line in account_for(run, a.names or UNATTENDED):
            print(line, flush=True)
            run.note("REPORT", line)
    except BaseException as e:
        run.note("END", f"a fault of the program, {type(e).__name__}: {e}")
        raise
    why = "; ".join([f"stopped by {s}" for s in signalled[:1]] + [run.over] * bool(run.over) + run.refused) or "nothing more is ready"
    run.note("END", why)
    print(f"ended: {why}", flush=True)
