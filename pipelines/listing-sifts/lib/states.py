"""The states of a listing. No column holds one: a listing's state is the first of `state_of`'s lines that holds for its row."""
import glob, os, re, types
from pathlib import Path

import yaml

import shortlist
from registry import id_parts

ORDER = ("readable", "scorable", "shortlisted", "held", "submittable", "submitted", "dismissed", "discarded", "shelved", "closed")


def unread(row):
    """Whether a row waits to be read, as far as the row tells: no route, removed by no condition, and neither sent nor closed."""
    return not row["route"].strip() and not row["removed_by"] and row["submission"] not in ("sent", "closed")


def state_of(row, shortlisted, waits_for_fit, written):
    if row["submission"] == "sent":
        return "submitted"
    if row["removed_by"]:
        return "discarded" if row["route"] else "dismissed"   # `route` is filled by the reader alone, so it shows the listing was read
    if row["submission"] == "closed":
        return "closed"
    if shortlisted:
        return "held" if row["submission"] == "held" else "submittable" if written else "shortlisted"
    if row["value"] and not waits_for_fit:
        return "shelved"
    return "readable" if unread(row) else "scorable"


def config(directory):
    """The campaign's configuration, read anew."""
    return yaml.safe_load((Path(directory) / "campaign.yaml").read_text()) or {}


def written(directory, cfg):
    """The listings whose submission is written, each id with the file `submissions.written` names for it; None where the configuration names none."""
    pattern = (cfg.get("submissions") or {}).get("written")
    if not pattern:
        return None
    prefix, _ = id_parts(cfg["id_format"])
    place = lambda p: os.path.normpath(os.path.join(os.path.abspath(directory), p))   # as written, with no link followed
    form = re.compile(re.escape(place(pattern)).replace(r"\{id\}", f"(?P<id>{re.escape(prefix)}\\d+)").replace(r"\*", "[^/]*"))
    found = (form.fullmatch(place(p)) for p in glob.glob(os.path.join(os.path.abspath(directory), pattern.replace("{id}", "*"))))
    return {m["id"]: m[0] for m in found if m}


def drawn(directory, by):
    """{id: the marks} of the listings drawn for a submitter with no outcome recorded. A mark is the submitter's input file, which bears the
    listing's id, until submission.py adds .settled to its name; one of a listing recorded as sent is not counted, and counts again should the
    registry lose that. `by` holds the rows by their ids."""
    out = {}
    for p in sorted((Path(directory) / "data" / "batches").glob("submitter-*.md")):
        i = re.sub(r"^submitter-|-\d+-\d+-\d+$", "", p.stem)
        if i in by and by[i]["submission"] != "sent":
            out.setdefault(i, []).append(p)
    return out


def picture(directory, cfg=None):
    """Every listing of a campaign, by the configuration given or by the file's, with its state: `rows`, `state` (id -> state), `shortlist` (its ids, in its order), `written`
    (as `written` gives it), and the shortlist's `sent` and `room` (shortlist.compute)."""
    directory = Path(directory)
    cfg = cfg or config(directory)
    found = shortlist.compute(directory, cfg)
    order = [row["id"] for _, _, row in found["shortlist"]]
    on, waiting, has = set(order), set(found["waiting"]), written(directory, cfg)
    state = {r["id"]: state_of(r, r["id"] in on, r["id"] in waiting, r["id"] in (has or ())) for r in found["rows"]}
    return types.SimpleNamespace(cfg=cfg, rows=found["rows"], state=state, shortlist=order, written=has, waiting=waiting,
                                 sent=found["sent"], room=found["room"])
