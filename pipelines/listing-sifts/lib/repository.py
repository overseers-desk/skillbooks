"""The campaign's record kept in git: committed, pushed, and taken in from the remote. Only `transitions.in_git` imports this, and only
where the campaign's configuration names a `repository`; nothing else in the pipeline runs git. Each function is handed the run
(`transitions.Run`) whose campaign it works on."""
import copy, os, re, subprocess, time
from pathlib import Path

import registry
from batches import limits_file
from transitions import AT_ONCE

OPEN = "a rebase or merge is open in the campaign's repository"


def git(where, *args, text=True, env={}):
    """git run in a folder, its output captured as text, or as bytes where a carriage return in it matters; its messages in English, which
    this file reads. `env` adds to the environment."""
    return subprocess.run(["git", *args], cwd=where, capture_output=True, text=text, env={**os.environ, "LC_ALL": "C", **env})


def refusal(done):
    """What a git command that failed says of why, on one line and without git's hints."""
    return " ".join(" ".join(l for l in (done.stderr or done.stdout).split("\n") if not l.startswith("hint:")).split())[:300]


def keep(run, did):
    """What `Run.keep` does after its block: what changed is committed and pushed under the words the block added to `did`."""
    name = registry.SETTINGS
    run.kept_out.pop(name, None)
    paths, was = record(run), git(run.directory, "show", f"HEAD:./{name}")
    if registry.configuration(run.directory) == run.directory and not was.returncode and (now := run.cfg().get("at_once")) != registry.settings(run.directory, was.stdout).get("at_once"):
        rest = lambda text: AT_ONCE.sub("", text, count=1).split()
        if not run.settings.broken and rest(was.stdout) == rest((run.directory / name).read_text()):
            paths.append(name)   # a number changed while the run went on, which nobody may be there to commit
            did.append(f"at_once is now {', '.join(f'{k} {v}' for k, v in (now or {}).items())}")
        elif run.log:   # somebody is changing more of it, and may be in the middle
            run.kept_out[name] = "more than at_once is changed in it, which is for whoever changed it to commit"
    commits(run, [(paths, "; ".join(did) or "what a run of the campaign wrote")])


def commits(run, pairs):
    """Commit each (paths, words) on its own, by the campaign's `repository`, and push where one was committed; a list of whether
    each was committed, empty where the configuration names no `repository`."""
    if not run.cfg().get("repository"):
        return []
    done, busy = [], ""
    for paths, words in pairs:
        ok, said = (False, []) if busy else heard(run, commit, paths, words)   # another session's git, waited for once, is not waited for again for each of the others
        done.append(ok)
        why = busy or (said[-1].partition("): ")[2] if said else "")
        if said and run.kept_out.get(paths[0]) != why:   # tried again on every pass, and said once
            run.say(said[-1])
        run.kept_out.pop(paths[0], None)
        if why:
            run.kept_out[paths[0]] = why
        busy = busy or why * (why == OPEN or "index.lock" in why)
    if any(done):
        said = heard(run, push)[1]
        run.unpushed = next((x for x in said if x.startswith("committed and not pushed")), "")
        for x in said:
            run.say(x)
    return done


def heard(run, do, *args):
    """(what `do` gives on the run, the lines it had to say), which are left to the caller to say."""
    apart, said = copy.copy(run), []
    apart.say = said.append
    return do(apart, *args), said


def submissions(run, pic, ids):
    """Commit the submission of each listing of `ids` that is written, a commit each; the ids of those git refused, which are tried
    again on the next look."""
    folders = {i: str(Path(pic.written[i]).parent) for i in sorted(ids) if i in pic.written}
    with run.keep() as did:
        commits(run, [([f], f"the submission of {i} written") for i, f in folders.items()])
        did.append("the listings found closed as their submission was to start")
    return {i for i, f in folders.items() if f in run.kept_out}


def record(run):
    """The files and folders that are the campaign's record, those that are there."""
    return [p for p in ("registry.tsv", "listings", "publishers.jsonl", limits_file(run.cfg().get("kind")))
            if p and (at := run.directory / p).is_file() or at.is_dir() and any(at.iterdir())]   # git refuses the whole command over an empty folder


def opened(run):
    """Whether a rebase or a merge is open in the campaign's repository."""
    # REBASE_HEAD outlives a rebase a person settled with --continue; the sequencer's folders and MERGE_HEAD do not
    return any((run.directory / git(run.directory, "rev-parse", "--git-path", d).stdout.strip()).exists() for d in ("rebase-merge", "rebase-apply", "MERGE_HEAD"))


def changed(run, paths):
    return bool(git(run.directory, "status", "--porcelain", "--", *paths).stdout.strip())


# The functions below are for whoever holds the registry's lock; each gives why git refused, or None.

def committed(run, paths, words):
    """Commit what changed under the paths, by the campaign's `repository`."""
    prefix = (run.cfg().get("repository") or {}).get("commit_prefix")
    done = git(run.directory, "add", "--", *paths)
    if not done.returncode:
        # --only: what a session has staged beside these paths is not swept in.
        done = git(run.directory, "commit", "-q", "--only", "-m", ": ".join(filter(None, [prefix, words])), "--", *paths)
    if done.returncode:
        # nothing of it stays staged for another session's commit to take
        return refusal(done) + ("; and it is still staged" if git(run.directory, "reset", "-q", "--", *paths).returncode else "")


def recorded(run):
    """Commit what stands uncommitted of the campaign's record."""
    if changed(run, paths := record(run)):
        return committed(run, paths, "what the campaign's programs wrote")


def rebased(run):
    """Put the branch's own commits after what was fetched, and bring into the checkout the files the remote changed. Git's own rebase
    takes every file back and puts it forward again; here no other file is touched, so nobody's unfinished change is set aside."""
    here, there = (git(run.directory, "rev-parse", x).stdout.strip() for x in ("HEAD", "@{upstream}"))
    if not there:   # someone's rebase, begun since `opened` looked, has no branch checked out
        return OPEN if git(run.directory, "symbolic-ref", "-q", "HEAD").returncode else "the campaign's branch follows none on a remote"
    if not git(run.directory, "merge-base", "--is-ancestor", there, here).returncode:
        return
    # A merge may contain changes that neither parent holds. Only replay a linear history.
    history = git(run.directory, "rev-list", "--reverse", "--parents", f"{there}..{here}")
    if history.returncode:
        return refusal(history)
    commits = [line.split() for line in history.stdout.splitlines()]
    for own, *parents in commits:
        if len(parents) != 1:
            return f"cannot replay local {'merge' if parents else 'root'} commit {own} automatically"
    tip = there
    for own, parent in commits:
        merged = git(run.directory, "merge-tree", "--write-tree", "--name-only", "--no-messages", f"--merge-base={parent}", tip, own)
        if merged.returncode:
            return "conflict in " + ", ".join(merged.stdout.split("\n")[1:6]).strip(", ") if merged.returncode == 1 else refusal(merged)
        tree = merged.stdout.strip()
        if tree != git(run.directory, "rev-parse", tip + "^{tree}").stdout.strip():   # else the remote has it already
            name, mail, when, words = git(run.directory, "log", "-1", "--date=raw", "--format=%an%x00%ae%x00%ad%x00%B", own).stdout.split("\0", 3)
            tip = git(run.directory, "commit-tree", tree, "-p", tip, "-m", words.strip("\n"),
                      env=dict(GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=mail, GIT_AUTHOR_DATE=when)).stdout.strip()
    git(run.directory, "update-index", "-q", "--refresh")
    # The files first, which git refuses where one is changed and not committed; then the branch, which it refuses where someone committed meanwhile.
    for step in (("read-tree", "-m", "-u", here, tip), ("update-ref", "-m", "pull: the branch's own commits after the remote's", "HEAD", tip, here)):
        if (done := git(run.directory, *step)).returncode:
            return refusal(done)


def commit(run, paths, words):
    """Commit what changed under the paths; says so, and commits nothing, where git refuses."""
    if git(run.directory, "rev-parse", "--is-inside-work-tree").returncode:
        return False
    for wait in [5] * 12 + [0]:   # another session's commit or pull is over within seconds; a minute is waited before giving up
        with registry.locked(run.directory / "registry.tsv"):   # no commit between a run's reading of the branch and its moving it
            if not changed(run, paths):
                return False
            why = OPEN if opened(run) else committed(run, paths, words)
        if not why:
            return True
        if why != OPEN and "index.lock" not in why and "still staged" not in why:
            break
        time.sleep(wait)
    run.say(f"not committed ({words}): {why}")
    return False


def push(run):
    """Push what was committed, taking in first what others pushed meanwhile; says so where it is not pushed."""
    for left in (2, 1, 0):
        if not git(run.directory, "push", "-q").returncode:
            return
        if left:
            git(run.directory, "fetch", "-q")   # before the lock is taken: a network can keep it waiting
            if why := take_in(run):
                return run.say(f"committed and not pushed: {why}")
    run.say("committed and not pushed; the next write-back pushes it")


def take_in(run):
    """Take in what was fetched; why it could not be, or None. The registry's lock is held, since git replaces the registry's file where
    the remote changed it, and what stands uncommitted of the campaign's record is committed first, so that it is merged with what the remote changed."""
    end = time.monotonic() + 30   # seconds another session's git is waited for
    while True:
        with registry.locked(run.directory / "registry.tsv"):
            if opened(run):
                why = OPEN
            else:
                why = recorded(run) or rebased(run)
        if not why:
            return
        passing = why == OPEN or "index.lock" in why or "cannot lock ref" in why
        if not passing or time.monotonic() > end:
            return "what others pushed could not be taken in, and " + (f"the next write-back tries again ({why})" if passing else f"a person settles it ({why})")
        time.sleep(1)


def carried(run):
    """Where the campaign's record is, in words: on the remote, where every commit made here has reached it."""
    if run.kept_out:
        return "NOT committed: " + "; ".join(run.kept_out.values())
    if git(run.directory, "rev-parse", "@{upstream}").returncode:
        return f"committed, and NOT on the remote: {OPEN}" if opened(run) else "committed, and on no remote, since the campaign's branch follows none"
    git(run.directory, "fetch", "-q")
    return "on the remote" if not git(run.directory, "merge-base", "--is-ancestor", "HEAD", "@{upstream}").returncode else run.unpushed or "committed, and NOT on the remote; the next call that writes pushes it"


def left_out(run):
    """What of a run's writing is not pushed or not committed, a line each, for what it reports at its end."""
    lines = [run.unpushed] if run.unpushed else []
    for by_hook, words in ((False, "not committed"), (True, "not committed, refused by the repository's own hook and refused again on every pass")):
        # git's own refusals open so, or are `commit`'s and `keep`'s; a hook's words are its own
        some = {"the campaign's record" if path == "registry.tsv" else Path(path).name: why for path, why in run.kept_out.items()
                if by_hook != bool(re.search(r"\b(?:fatal|error): |a rebase or merge is open|more than at_once", why))}
        for why in dict.fromkeys(some.values()):
            lines.append(f"{words}: {', '.join(p for p, w in some.items() if w == why)} ({why})")
    return lines


def carry(run, name, words, what, there):
    """Commit the campaign's file of that name and push it, and say whether the remote now holds what was written, whichever commit
    carried it: `there` tells it from the lines of the remote's copy."""
    mine = commit(run, [name], words)
    remote = git(run.directory, "rev-parse", "--abbrev-ref", "@{upstream}").stdout.strip()
    if not remote:
        return print(f"{what} is NOT on the remote: {OPEN}" if opened(run) else f"{what} is on no remote: the campaign's branch follows none")
    push(run)
    git(run.directory, "fetch", "-q")
    theirs = git(run.directory, "show", f"{remote}:./{name}", text=False)
    if theirs.returncode:
        print(f"{what}: the remote's copy cannot be read ({' '.join(theirs.stderr.decode().split())})")
    elif there(theirs.stdout.decode().split("\n")):
        print(f"{what} is on the remote" + ("" if mine else ", carried by another commit than this call's"))
    else:
        print(f"{what} is NOT on the remote; the same call made again commits and pushes once more")


def text_commit(text):
    """The last commit that changed the written submission, in the repository that holds it, followed by +dirty where the file has
    changes not committed; None where there is none. Prints why where it gives None or +dirty."""
    p = git(Path(text).parent, "log", "-1", "--format=%H", "--", text)
    if p.returncode or not p.stdout.strip():
        print(f"{text}: no commit of it is found ({' '.join(p.stderr.split()) or 'never committed'}); the record's commit is empty")
        return None
    if git(Path(text).parent, "status", "--porcelain", "--", text).stdout.strip():
        print(f"{text} has changes not committed; the record's commit is its last one, marked +dirty")
        return p.stdout.strip() + "+dirty"
    return p.stdout.strip()
