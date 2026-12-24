"""Shortlisted: scored, its fit judged, and on the shortlist. Its submission is written, by the command the campaign names for it. A
held listing's is written too: a hold stops the sending alone."""
import subprocess
from pathlib import Path

import registry

QUEUE = ("id", "title", "on_behalf_of", "listing", "sent")
LOOK = 60    # seconds between two looks at what the command has written
STOP = 600   # seconds a stopped command is given to end by itself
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
            sent.setdefault(r["on_behalf_of"].strip().lower(), []).append(r["id"])
    path = run.directory / "data" / "transition-shortlisted.queue.tsv"
    lines = ["\t".join(QUEUE)] + ["\t".join([r["id"], r["title"], r["on_behalf_of"], str(run.directory / "listings" / f"{r['id']}.md"),
                                             " ".join(sent.get(r["on_behalf_of"].strip().lower(), []))]) for r in rows]
    path.with_suffix(".new").write_text("\n".join(lines) + "\n")
    path.with_suffix(".new").replace(path)
    return path


def keep(run, pic, ids, refused):
    """Commit and push the submissions newly written, a commit each, by the campaign's `repository`. One git refuses is said once."""
    repo = run.cfg().get("repository")
    if not repo or not ids:
        return
    with registry.held(repo.get("lock")):
        done = [run.commit(repo, [str(Path(pic.written[i]).parent)], f"the submission of {i} written") for i in sorted(ids - refused)]
        refused |= {i for i, ok in zip(sorted(ids - refused), done) if not ok}
        if any(done):
            run.push()


def run(run):
    command = (run.cfg().get("submissions") or {}).get("command")
    number = run.directory / "data" / "transition-shortlisted.at_once"
    child, seen, refused, over = None, None, set(), False
    while True:
        pic = run.picture()
        if not command or pic.written is None:
            print(listing(run, pic))
            run.say("shortlisted: " + (ready(run, pic)[1] or WHY_NOT))
            return True
        rows = [] if run.stopped("shortlisted") else run.narrowed("shortlisted", ready(run, pic)[0])
        path = queue(run, pic, rows)   # emptied where the state is stopped: the command then starts none and ends when its runs have
        number.write_text(f"{run.at_once('shortlisted')}\n")
        if seen is not None:
            keep(run, pic, set(pic.written) - seen, refused)
            with run.keep() as did:
                did.append("the listings found closed as their submission was to start")
        seen = set(pic.written)
        if over:   # the look after the command's end, so that what it wrote last is committed too
            log.close()
            return run.say(f"shortlisted: the campaign's command ended ({child.returncode})") or child.returncode != 0
        if child is None:
            if not rows:
                return
            log = (run.directory / "data" / "transition-shortlisted.log").open("a")
            child = subprocess.Popen([a.replace("{queue}", str(path)).replace("{at_once}", str(number)) for a in map(str, command)],
                                     cwd=run.directory, stdout=log, stderr=subprocess.STDOUT)
            run.say(f"shortlisted: {len(rows):,} listings handed to the campaign's command (pid {child.pid}; what it says is in data/transition-shortlisted.log)")
        if run.stop.is_set():
            child.terminate()
            try:
                child.wait(STOP)
            except subprocess.TimeoutExpired:
                child.kill()
        over = child.poll() is not None
        if not over:
            run.stop.wait(LOOK)
