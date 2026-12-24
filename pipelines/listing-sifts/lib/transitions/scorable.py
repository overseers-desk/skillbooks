"""Scorable: read, removed by no condition, and Fit is not through with it. Its publisher is researched, it is scored, and its fit is
judged where its stars meet the shortlist's conditions. The three are steps: a listing cut off between them is still scorable."""
JOBS = ("researcher", "scorer", "fit-judge")


def ready(run, pic):
    rows = [r for r in pic.rows if pic.state[r["id"]] == "scorable"]
    fit = sum(r["id"] in pic.waiting for r in rows)
    researched = 0
    for r in rows:
        if r["id"] not in pic.waiting:
            f = run.directory / "listings" / f"{r['id']}.md"
            researched += f.exists() and "\n## Source background" in f.read_text(errors="replace")
    return rows, f"{len(rows) - fit - researched} to research, {researched} to score, {fit} for fit"


def run(run):
    while not run.stopped("scorable"):
        rows = run.narrowed("scorable", ready(run, run.picture())[0])
        if not sum(run.judged("scorable", job, rows) for job in JOBS if not run.stopped("scorable")):
            break
