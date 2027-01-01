"""List staged listings on the ranking, including outstanding draws. A browser session sends the submissions."""

WHY_NOT = "a submission is sent by a session with a browser, one at a time; batches.py prepare submitter draws the next"


def ready(run, pic):
    by = {r["id"]: r for r in pic.rows}
    rows = [by[i] for i in pic.ranking if pic.state[i] == "staged"]
    return rows, "sent by a session with a browser"


def listing(run, pic):
    """A blank in the last column means the party has no limit."""
    lines = ["id\ttitle\ton_behalf_of\tsent\tleft"]
    for r in ready(run, pic)[0]:
        lines.append("\t".join([r["id"], r["title"], r["on_behalf_of"], pic.of[r["id"]]["sent"], pic.of[r["id"]]["room"]]))
    return "\n".join(lines)
