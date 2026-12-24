"""Shortlisted: scored, its fit judged, and on the shortlist. Its submission is written. A held listing's is written too: a hold
stops the sending alone."""


def ready(run, pic):
    if pic.written is None:
        return [], "campaign.yaml names no `submissions.written`, so a written submission cannot be told"
    by = {r["id"]: r for r in pic.rows}
    rows = [by[i] for i in pic.shortlist if pic.state[i] == "shortlisted" or (pic.state[i] == "held" and i not in pic.written)]
    return rows, ""


WHY_NOT = "a submission is written by what the campaign names for it; this command lists the listings that wait for one"


def listing(run, pic):
    return "\n".join(["id\ttitle\ton_behalf_of", *("\t".join([r["id"], r["title"], r["on_behalf_of"]]) for r in ready(run, pic)[0])])
