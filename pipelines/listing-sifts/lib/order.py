"""The order the listings waiting to be read are opened in: `open_order` in campaign.json5. `newest`, the most recently posted first, holds
where it says nothing. `learned` puts first the listings most like those the campaign wanted, by the words of the title and the places of
`location`, with the most recently posted first among those that come out alike. In both, the listings that could not be opened twice come
last: a site is left alone after some failures in a row, and with those at the head every run would stop at them."""
import math, re
from collections import Counter

from conditions import REPEAT
from enter import words
from shortlist import Fault

ORDERS = ("newest", "learned")
ENOUGH = 300   # listings judged before an order is learned from them; until then the newest are opened first
LEAST = 6      # a word, a pair of words or a place seen on fewer judged listings than this counts for nothing


def newest(rows):
    return sorted(rows, key=lambda r: (r["date_posted"] or r["date_found"], r["date_found"]), reverse=True)


def failed(row):
    """Whether a listing could not be opened twice, as fetch.py noted it."""
    return row["notes_sweep"].count(" not opened: ") > 1


def wanted(pic):
    """The ids of the listings the campaign wanted, of those judged so far: on the shortlist, or their submission held, tried or sent. A
    row that repeats another's listing is not one."""
    return {r["id"] for r in pic.rows if r["submission"] in ("held", "tried", "sent") and r["removed_by"] != REPEAT} | set(pic.shortlist)


def features(row):
    w = words(row["title"])
    return {*w, *map(" ".join, zip(w, w[1:])), *("@" + " ".join(p) for x in re.split(r"[|;,]", row["location"]) if (p := words(x)))}


def learned(judged, want):
    """A function giving a listing's score: over its features, how much likelier each was on the judged listings that were wanted than on the
    others, as logarithms added up."""
    yes, no = Counter(), Counter()
    for r in judged:
        (yes if r["id"] in want else no).update(features(r))
    n = sum(r["id"] in want for r in judged)
    weight = {f: math.log((yes[f] + 1) / (n + 2)) - math.log((no[f] + 1) / (len(judged) - n + 2)) for f in yes.keys() | no.keys() if yes[f] + no[f] >= LEAST}
    return lambda row: sum(weight.get(f, 0) for f in features(row))


def ordered(cfg, rows, picture):
    """(the rows in the order they are opened in, whether that order was learned). `picture` gives the campaign's listings with their
    states, and is called only where the order is learned from them."""
    asked, rows = cfg.get("open_order") or ORDERS[0], newest(rows)
    if asked not in ORDERS:
        raise Fault(f"`open_order` is {asked!r}, neither {' nor '.join(ORDERS)}")
    rows.sort(key=failed)
    if asked == "newest":
        return rows, False
    pic = picture()
    judged, want = [r for r in pic.rows if r["route"].strip() and pic.state[r["id"]] != "scorable"], wanted(pic)
    if len(judged) < ENOUGH or not want:
        return rows, False
    score = learned(judged, want)
    return sorted(rows, key=lambda r: (failed(r), -round(score(r)))), True
