"""What became of a campaign's listings: those to whose submission something happened, counted by what it was, and named."""
import re

from batches import esc
from conditions import REPEAT
from registry import id_parts
from sending import WAITS_FOR
from shortlist import sent_at

ORDER = ("sent", "held", "tried", "closed", "ruled out")   # how the counts are ordered, by the word each opens with; any other follows


def repeated(cfg, r):
    """The id of the row a repeat's notes name: the first in what was recorded of its submission, else the last in what was found of it."""
    form = re.escape(id_parts(cfg["id_format"])[0]) + r"\d+\b"
    said = [[i for i in re.findall(rf"\b{form}", r[c]) if i != r["id"]] for c in ("notes_submission", "notes_sweep")]
    return said[0][0] if said[0] else said[1][-1] if said[1] else ""


def became(r, state):
    """What became of a listing, in a few words; its state where nothing happened to its submission."""
    if r["submission"] == "sent":
        return "sent"
    if r["removed_by"]:
        return "ruled out"
    if r["submission"] == "held":
        kind = r["notes_submission"].split(":")[0]
        return f"held for {kind}" if kind in WAITS_FOR else "held, for no kind of thing named"
    return r["submission"] or state


def text(run, since=None):
    """The report: a line of counts, then the listings of each count, a line each. With `since`, only what happened from that time on;
    with ids given to the run, those listings whatever happened to them, and for one id its row, a column a line."""
    pic = run.picture()
    by = {r["id"]: r for r in pic.rows}
    if none := [i for i in run.ids or [] if i not in by]:
        return "no row of the registry is " + ", ".join(none)
    if run.ids and len(run.ids) == 1:
        r = by[run.ids[0]]
        return "\n".join([f"state: {pic.state[r['id']]}"] + [f"{k}: {esc(v)}" for k, v in r.items() if v.strip()])
    rows = [by[i] for i in run.ids] if run.ids else [r for r in pic.rows if r["submission"]]
    if since:
        rows = [r for r in rows if (at := sent_at(r["submission_at"])) and at >= since]
    groups = {}
    for r in sorted(rows, key=lambda r: at.timestamp() if (at := sent_at(r["submission_at"])) else 0):
        groups.setdefault(became(r, pic.state[r["id"]]), []).append(r)
    order = sorted(groups, key=lambda g: (next((n for n, w in enumerate(ORDER) if g.startswith(w)), len(ORDER)), g))
    lines = [f"{len(rows)} listings: " + " · ".join(f"{len(groups[g])} {g}" for g in order)]
    for g in order:
        lines += ["", f"{g}:"]
        for r in groups[g]:
            more = [r["submission_at"], r["status"]] if g == "sent" else [r["route"], r["notes_submission"]] if g.startswith("held") else [r["submission_at"], r["notes_submission"]]
            if g == "ruled out":
                same = repeated(pic.cfg, r) if r["removed_by"] == REPEAT else ""
                more = [r["removed_by"] + (f": repeats {same} ({became(by[same], pic.state[same])})" if same in by else ""), r["notes_submission"]]
            lines.append("\t".join([r["id"], r["on_behalf_of"], r["title"], *more]))
    return "\n".join(lines)
