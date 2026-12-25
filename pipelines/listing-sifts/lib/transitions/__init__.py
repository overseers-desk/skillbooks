"""Do the work that waits in a SIFTS campaign's states, or show how much waits.

Usage: transition.py <campaign-directory>                 what is in each state, and how much of it is ready
       transition.py <campaign-directory> report          what became of the listings
       transition.py <campaign-directory> <name>...       work those until nothing is ready
       transition.py <campaign-directory> search          make the sources' searches and enter the new finds
       transition.py <campaign-directory> --auto          the same for every state the campaign lets run unattended
  --every SECONDS   with --auto: when nothing is ready, look again after this long, until stopped
  --limit N         at most N listings of each name, for a trial
  --ids J1,J2       these listings only; or a file of ids, a line each, whose order is the order pages are opened in
  --since TIME      with report: only what happened from that ISO date or date-time on
  --source NAME     with search: that source alone
  --dry-run         say what would be done; write nothing and call no agent
A name is the state whose work is done: readable (the page is opened and read), scorable (the publisher is researched, the listing
scored and its fit judged) or shortlisted (the submission is written, by the command the campaign gives as `submissions.command`).
For submittable it lists what may be sent, since a session with a browser sends.
search is no state, since a find has no row yet, and runs only when it is named. It makes the searches the sources list, as
fetch.py search does, matches what this run's searches returned against the registry, has the condition checker settle the
conditions reading settles on the new finds' result lines, enters the finds, settles the conditions their values decide and
checks the registry. A searches file it did not write is not matched by it. The pairs matching could not settle are listed, for
a person to decide.
report counts the listings to whose submission something happened by what it was, and names them: the sent with their `status`, the
held by what kind of thing they wait for with their route and note, and the ruled out with the condition or the row they repeat. With
--ids it is of those listings, whatever happened to them, and for one id it prints the row's columns by name.
How many agents work a state at once, and for search how many condition checkers, is `at_once` in campaign.yaml and nowhere else.
It is read again on every pass, and 0, or no entry, stops that state, or search, for every run: nothing new starts, and what is running finishes. One run works a state at a time; a second one says so
and leaves it. A usage limit with a stated reset is waited out.
Unattended, with no session:  systemd-run --user --unit=sifts -p TimeoutStopSec=660 -E PATH -E CLAUDE_CODE_OAUTH_TOKEN bin/transition.py <campaign> --auto --every 3600
                              (PATH as a session has it, so that the command that opens pages in a browser is found)
Stop it with:                 systemctl --user stop sifts      (or Ctrl-C; a listing cut off stays in its state)
"""
import argparse, contextlib, fcntl, importlib, os, signal, subprocess, sys, threading, time
from datetime import datetime
from pathlib import Path

import yaml

import fetch, pool, registry, shortlist, states
from batches import parse_input

LIB = Path(__file__).resolve().parent.parent
STOP = 600   # seconds a stopped child process is given to end by itself
NAMES = ("readable", "scorable", "shortlisted", "submittable", "search")
OPEN = "a rebase or merge is open in the campaign's repository"
UNATTENDED = ("readable", "scorable", "shortlisted")   # what runs with no name given, each while the campaign's `at_once` gives it a number above 0


class Run:
    """One call of transition.py on a campaign: where it works, what narrows it, and what every transition does the same way."""

    def __init__(self, directory, limit=None, ids=None, dry_run=False, source=None):
        self.directory = Path(directory).resolve()
        self.limit, self.ids, self.dry_run, self.source = limit, ids, dry_run, source
        self.stop = threading.Event()
        self.fresh()

    def fresh(self):
        """What one pass over the states keeps: `only`, the listings each state is narrowed to; `drawn`, how many batches of a job each
        listing has been in; `left`, the listings of a job already reported as left for a person; `ended`, the states whose work stopped."""
        self.only, self.drawn, self.left, self.ended = {}, {}, {}, set()

    def say(self, text):
        print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}", flush=True)

    def cfg(self):
        return states.config(self.directory)

    def at_once(self, state):
        """How many agents the campaign lets work a state's listings at once, read anew each time; 0 where it gives none."""
        try:
            return int((self.cfg().get("at_once") or {}).get(state) or 0)
        except (ValueError, yaml.YAMLError):
            return 0

    def picture(self):
        return states.picture(self.directory)

    def narrowed(self, state, rows):
        """The rows of a state this run works: all of them, or those --ids and --limit leave, in the order --ids gave. They are chosen
        once, so that later passes keep to them."""
        if state not in self.only:
            at = {i: n for n, i in enumerate(self.ids or [])}
            pick = sorted((r["id"] for r in rows if not at or r["id"] in at), key=lambda i: at.get(i, 0))
            self.only[state] = pick[:self.limit] if self.ids or self.limit else None
        if self.only[state] is None:
            return rows
        by = {r["id"]: r for r in rows}
        return [by[i] for i in self.only[state] if i in by]

    def opening(self, state, what):
        """Whether another run of fetch.py is opening pages on the campaign; says so, and that `what` is not done beside it."""
        if others := [r.pid for r in fetch.under_way(self.directory, "open")]:
            self.say(f"{state}: pages are being opened by another run (pid {', '.join(map(str, others))}); {what} beside it")
        return bool(others)

    def end(self, child):
        """Stop a child process; one that has not ended after STOP seconds is killed."""
        child.terminate()
        try:
            child.wait(STOP)
        except subprocess.TimeoutExpired:
            child.kill()

    def lib(self, script, *args):
        return subprocess.run([sys.executable, str(LIB / script), str(self.directory), *map(str, args)], capture_output=True, text=True)

    @contextlib.contextmanager
    def keep(self):
        """For a `with` around a write to the campaign's record. Where the configuration names a `repository`, what changed is then
        committed and pushed under the words the block adds to the list it is given."""
        repo, did = self.cfg().get("repository") or {}, []
        yield did
        if repo:
            self.commits([(self.record(), "; ".join(did) or "what a run of the campaign wrote")])

    def commits(self, pairs):
        """Commit each (paths, words) on its own, by the campaign's `repository`, and push where one was committed; a list of whether
        each was committed, empty where the configuration names no `repository`."""
        if not self.cfg().get("repository"):
            return []
        done = [self.commit(paths, words) for paths, words in pairs]
        if any(done):
            self.push()
        return done

    def git(self, *args, **env):
        return registry.git(self.directory, *args, env=env)

    def record(self):
        """The files and folders that are the campaign's record, those that are there."""
        return [p for p in ("registry.tsv", "listings", "publishers.jsonl", *(f.name for f in self.directory.glob("*-limits.tsv"))) if (self.directory / p).exists()]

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
            yield True

    def prepare(self, job, *args):
        """The batches batches.py prepares for a job, [(input file, model)]; None, after saying so, where preparing fails."""
        with self.keep() as did:
            made = self.lib("batches.py", "prepare", job, *args)
            did.append(f"what preparing the {job}'s batches wrote")
        if made.returncode:
            return self.say(f"{job}: preparing failed: " + " ".join((made.stderr or made.stdout).split())[-300:])
        return [(Path(cells[0]), cells[1]) for line in made.stdout.split("\n") if line.startswith("/") and len(cells := line.split("\t")) == 3]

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
        back, why = pool.run(job, batches, lambda: self.at_once(state), self.stop, self.say)
        if not why:   # a batch cut off by a limit or a stop was not the listing's doing
            for path, _ in batches:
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
            self.say(f"{state}: {why}")
            self.ended.add(state)
        return len(batches)

    def stopped(self, state):
        return self.stop.is_set() or state in self.ended or self.at_once(state) < 1


def refusal(done):
    """What a git command that failed says of why, on one line and without git's hints."""
    return " ".join(" ".join(l for l in (done.stderr or done.stdout).split("\n") if not l.startswith("hint:")).split())[:300]


def module(name):
    return importlib.import_module(f"transitions.{name}")


def overview(run):
    """The campaign's states, a line each: how many listings are in it, how many of them its work could take now, and how many agents
    the campaign lets work it at once."""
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
                note = f"stopped: at_once.{state} is 0" + ("; " + note if note else "") if number == "0" else note
        elif state == "held":
            note = "each waits on someone; notes_submission says on whom"
        lines.append(f"{state:<12}{count[state]:>9,}{ready:>8}{number:>9}   {note}".rstrip())
    lines.append(" · ".join(f"{s} {count[s]:,}" for s in states.ORDER[6:]))
    return "\n".join(lines)


def work(run, name):
    """Do the work of one state until nothing of it is ready, or say why this is not done here."""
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
            return run.say(f"{name}: stopped, at_once.{name} is 0 in campaign.yaml")
        with run.holding(name) as mine:
            # A transition that could do nothing has said why itself; search says what it did.
            if mine and not mod.run(run) and name in UNATTENDED:
                run.say(f"{name}: " + ("stopped" if run.stop.is_set() or name in run.ended else f"stopped, at_once.{name} is 0 in campaign.yaml"
                                       if run.at_once(name) < 1 else "nothing more is ready"))
    except shortlist.Fault as e:
        run.ended.add(name)
        run.say(f"{name}: stopped: {e}")


def go(run, names=None, every=None):
    """Work the states named, side by side, until nothing is ready; with no names, every state the campaign lets run unattended. With
    `every`, look again after that many seconds, until `run.stop` is set."""
    while True:
        threads = [threading.Thread(target=work, args=(run, n)) for n in names or [n for n in UNATTENDED if run.at_once(n) > 0]]
        for t in threads:
            t.start()
        while any(t.is_alive() for t in threads):   # joined in short waits, so that a signal is heard
            for t in threads:
                t.join(1)
        if not every or run.stop.is_set():
            return
        run.fresh()
        if run.stop.wait(every):
            return


def iso_time(text):
    return datetime.fromisoformat(text).astimezone()


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("campaign")
    ap.add_argument("names", nargs="*", choices=[[], *NAMES, "report"], metavar="name")
    ap.add_argument("--auto", action="store_true")
    ap.add_argument("--every", type=int)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--ids")
    ap.add_argument("--source")
    ap.add_argument("--since", type=iso_time)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.auto and a.names or a.every and not a.auto or a.source and "search" not in a.names:
        ap.error("--auto takes no name, --every goes with --auto, and --source with search")
    if "report" in a.names and len(a.names) > 1 or a.since and a.names != ["report"]:
        ap.error("report is asked for alone, and --since goes with it")
    ids = registry.ids(a.ids) if a.ids else None
    run = Run(a.campaign, a.limit, ids, a.dry_run, a.source)
    if a.names == ["report"] or not a.names and not a.auto:
        try:
            return print(module("report").text(run, a.since) if a.names else overview(run))
        except shortlist.Fault as e:
            sys.exit(str(e))
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: run.stop.set())
    go(run, a.names, a.every)
