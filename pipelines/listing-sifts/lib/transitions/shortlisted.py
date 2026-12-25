"""Shortlisted: scored, its fit judged, and on the shortlist. Its submission is written, by the command the campaign names for it. A
held listing's is written too: a hold stops the sending alone."""
import subprocess, time
from pathlib import Path

import pool
from batches import listing_path
from registry import kept
from shortlist import party

QUEUE = ("id", "title", "on_behalf_of", "listing", "sent")
LOOK = 60        # seconds between two looks at what the command has written
IDLE = 30 * 60   # a command that has written nothing for this long may be waiting at a usage limit, which only the account can say
ASKS = 3         # how often a run asks the account; each time is a call of an agent, which spends
WHY_NOT = "campaign.yaml names no `submissions.command`; this command lists the listings that wait for a submission"


def ready(run, pic):
    if pic.written is None:
        return [], "campaign.yaml names no `submissions.written`, so a written submission cannot be told"
    by = {r["id"]: r for r in pic.rows}
    rows = [by[i] for i in pic.shortlist if pic.state[i] == "shortlisted" or (pic.state[i] == "held" and i not in pic.written)]
    return rows, ""


def listing(run, pic):
    return "\n".join(["id\ttitle\ton_behalf_of", *("\t".join([r["id"], r["title"], r["on_behalf_of"]]) for r in ready(run, pic)[0])])


def queue(run, pic, rows):
    """Write the queue the campaign's command takes: the listings to write a submission for, in the shortlist's order, each with its
    listing file and the listings of the same party whose submission was sent and is on file. It is written whole and put in place
    in one move, since the command reads it while it runs."""
    sent = {}
    for r in pic.rows:
        if r["submission"] == "sent" and r["id"] in pic.written:
            sent.setdefault(party(r["on_behalf_of"]), []).append(r["id"])
    path = run.directory / "data" / "transition-shortlisted.queue.tsv"
    lines = ["\t".join(QUEUE)] + ["\t".join([r["id"], r["title"], r["on_behalf_of"], str(listing_path(run.directory, r["id"])),
                                             " ".join(sent.get(party(r["on_behalf_of"]), []))]) for r in rows]
    path.with_suffix(".new").write_text("\n".join(lines) + "\n")
    path.with_suffix(".new").replace(path)
    return path


def at_limit(run):
    """Ask the account whether the command stands still at a usage limit. The command waits for a reset by itself, and all this run can
    do about one it does not wait out is to empty its queue."""
    (run.directory / "data" / "batches").mkdir(exist_ok=True)
    said = pool.ask(run.directory / "data" / "batches")
    if said and said[0] == "wait":
        run.limited(time.time() + said[1])
    elif said:
        run.finish(said[1])


def run(run):
    command = (run.cfg().get("submissions") or {}).get("command")
    number = run.directory / "data" / "transition-shortlisted.at_once"
    child, had, mine, uncommitted, over = None, None, 0, set(), False
    while True:
        pic = run.picture()
        if not command or pic.written is None:
            print(listing(run, pic))
            run.say("shortlisted: " + (ready(run, pic)[1] or WHY_NOT))
            return run.ended.add("shortlisted") or True
        rows = [] if run.stopped("shortlisted") else run.narrowed("shortlisted", ready(run, pic)[0])
        path = queue(run, pic, rows)   # emptied where the state is stopped: the command then starts none and ends when its runs have
        number.write_text(f"{run.at_once('shortlisted')}\n")
        if had is not None:   # the submissions newly written, a commit each; one git refuses is tried again on every look
            if new := sorted(set(pic.written) - had):
                run.done("submissions", len(new))
                mine, heard = mine + len(new), time.time()
            uncommitted |= set(new)
            folders = {i: str(Path(pic.written[i]).parent) for i in sorted(uncommitted) if i in pic.written}
            with run.keep() as did:
                run.commits([([f], f"the submission of {i} written") for i, f in folders.items()])
                did.append("the listings found closed as their submission was to start")
            uncommitted = {i for i, f in folders.items() if f in run.kept_out}
        had = set(pic.written)
        if over:   # the look after the command's end, so that what it wrote last is committed too
            log.close()
            if rows and not mine:   # a later pass would start it again to the same end
                run.finish(f"the campaign's command for submissions ended ({child.returncode}) with none written; data/transition-shortlisted.log holds what it said")
            return run.say(f"shortlisted: the campaign's command ended ({child.returncode})") or child.returncode != 0
        if child is None:
            if not rows:
                return
            log = (run.directory / "data" / "transition-shortlisted.log").open("a")
            child = subprocess.Popen([a.replace("{queue}", str(path)).replace("{at_once}", str(number)) for a in map(str, command)],
                                     cwd=run.directory, stdout=log, stderr=subprocess.STDOUT, env=kept())
            heard = time.time()
            run.say(f"shortlisted: {len(rows):,} listings handed to the campaign's command (pid {child.pid}; what it says is in data/transition-shortlisted.log)")
        if run.stop.is_set():
            run.end(child)
        elif rows and time.time() > max(heard, run.waits, *run.asked[-1:]) + IDLE:
            if len(run.asked) < ASKS:
                run.asked.append(time.time())
                at_limit(run)
            if len(run.asked) == ASKS and time.time() > max(heard, run.waits) + ASKS * IDLE:
                run.finish(f"no submission was written in {(time.time() - max(heard, run.waits)) / 60:.0f} minutes, and the account was asked {ASKS} times whether it is at a limit, which is as often as a run asks")
        over = child.poll() is not None
        if not over:
            run.stop.wait(LOOK)
