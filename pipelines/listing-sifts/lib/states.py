"""The states of a listing. No column holds one: a listing's state is the first of `state_of`'s lines that holds for its row."""
import glob, os, re, types
from pathlib import Path

import yaml

import shortlist

ORDER = ("readable", "scorable", "shortlisted", "held", "submittable", "submitted", "dismissed", "discarded", "shelved", "closed")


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
    return "scorable" if row["route"] else "readable"


def config(directory):
    """The campaign's configuration, read anew."""
    return yaml.safe_load((Path(directory) / "campaign.yaml").read_text()) or {}


def written(directory, cfg):
    """The listings whose submission is written, each id with the file `submissions.written` names for it; None where the configuration names none."""
    pattern = (cfg.get("submissions") or {}).get("written")
    if not pattern:
        return None
    prefix, digits = re.fullmatch(r"(\D*)(\d+)", str(cfg["id_format"])).groups()
    place = lambda p: os.path.normpath(os.path.join(os.path.abspath(directory), p))   # as written, with no link followed
    form = re.compile(re.escape(place(pattern)).replace(r"\{id\}", f"(?P<id>{re.escape(prefix)}\\d+)").replace(r"\*", "[^/]*"))
    found = (form.fullmatch(place(p)) for p in glob.glob(os.path.join(directory, pattern.replace("{id}", "*"))))
    return {m["id"]: m[0] for m in found if m}


def picture(directory):
    """Every listing of a campaign with its state: `rows`, `state` (id -> state), `shortlist` (its ids, in its order), `written`
    (as `written` gives it), and the shortlist's `sent` and `room` (shortlist.compute)."""
    directory = Path(directory)
    cfg = config(directory)
    found = shortlist.compute(directory, cfg)
    size = (cfg.get("shortlist") or {}).get("size")
    order = [row["id"] for _, _, row in found["chosen"]][:int(size) if size else None]
    on, waiting, has = set(order), set(found["waiting"]), written(directory, cfg)
    state = {r["id"]: state_of(r, r["id"] in on, r["id"] in waiting, r["id"] in (has or ())) for r in found["rows"]}
    return types.SimpleNamespace(cfg=cfg, rows=found["rows"], state=state, shortlist=order, written=has, waiting=waiting,
                                 sent=found["sent"], room=found["room"])
