"""Submittable: shortlisted, and its submission is written. It is sent, by a session that has a browser: this command lists what
may be sent and sends nothing."""
from shortlist import party, standing

WHY_NOT = "a submission is sent by a session with a browser, one at a time; batches.py prepare submitter draws the next"


def ready(run, pic):
    by = {r["id"]: r for r in pic.rows}
    rows = [by[i] for i in pic.shortlist if pic.state[i] == "submittable"]
    return rows, "sent by a session with a browser"


def listing(run, pic):
    """The listings that may be sent, in the shortlist's order, each with how many submissions its party has been sent and how many
    more its limit takes now."""
    lines = ["id\ttitle\ton_behalf_of\tsent\tleft"]
    for r in ready(run, pic)[0]:
        lines.append("\t".join([r["id"], r["title"], r["on_behalf_of"], *standing(party(r["on_behalf_of"]), pic.sent, pic.room)]))
    return "\n".join(lines)
