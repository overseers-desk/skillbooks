"""Scorable: read, removed by no condition, and Fit is not through with it. Its publisher is researched, it is scored, and its fit is
judged where its stars meet the shortlist's conditions. The three are steps: a listing cut off between them is still scorable."""
from batches import listing_path, researched

JOBS = ("researcher", "scorer", "fit-judge")


def ready(run, pic):
    rows = [r for r in pic.rows if pic.state[r["id"]] == "scorable"]
    waiting = {r["id"] for r in rows if pic.of[r["id"]]["waits"] == "1"}
    fit = len(waiting)
    done = sum(r["id"] not in waiting and (f := listing_path(run.directory, r["id"])).exists() and researched(f.read_text(errors="replace")) for r in rows)
    return rows, f"{len(rows) - fit - done} to research, {done} to score, {fit} for fit"


def run(run):
    while not run.stopped("scorable"):
        rows = run.narrowed("scorable", ready(run, run.picture())[0])
        if not sum(run.judged("scorable", job, rows) for job in JOBS if not run.stopped("scorable")):
            break
