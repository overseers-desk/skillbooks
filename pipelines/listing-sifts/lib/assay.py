"""A listing's assay: over the words of its title, their pairs and the places of its `location`, how much likelier each was on the
listings the campaign wanted than on the others it read, as logarithms added up. `bin/enter.py enter` writes it on each listing it
enters that passed the check of its title, and bin/states.sql opens a listing only where it is above the campaign's `assay.cutoff`."""
import math, re
from collections import Counter

from conditions import REPEAT
from enter import words

ENOUGH = 300   # listings judged before an assay is learned from them; until then none is worked out
LEAST = 6      # a word, a pair of words or a place seen on fewer judged listings than this counts for nothing


def wanted(pic):
    """The ids of the listings the campaign wanted, of those judged so far: on the ranking, or their submission held, tried or sent. A
    row that repeats another's listing is not one."""
    return {r["id"] for r in pic.rows if r["submission"] in ("held", "tried", "sent") and r["removed_by"] != REPEAT} | set(pic.ranking)


def features(row):
    w = words(row.get("title", ""))
    return {*w, *map(" ".join, zip(w, w[1:])), *("@" + " ".join(p) for x in re.split(r"[|;,]", row.get("location", "")) if (p := words(x)))}


def learned(judged, want):
    """A function giving a listing's score: over its features, how much likelier each was on the judged listings that were wanted than on the
    others, as logarithms added up."""
    yes, no = Counter(), Counter()
    for r in judged:
        (yes if r["id"] in want else no).update(features(r))
    n = sum(r["id"] in want for r in judged)
    weight = {f: math.log((yes[f] + 1) / (n + 2)) - math.log((no[f] + 1) / (len(judged) - n + 2)) for f in yes.keys() | no.keys() if yes[f] + no[f] >= LEAST}
    return lambda row: sum(weight.get(f, 0) for f in features(row))


def of(pic):
    """A function giving a listing's assay as the registry's cell holds it, from its title and location, learned from the listings of the
    picture (states.picture) read and scored; empty where fewer than ENOUGH are, or none was wanted."""
    judged, want = [r for r in pic.rows if r["route"].strip() and pic.state[r["id"]] != "scorable"], wanted(pic)
    if len(judged) < ENOUGH or not want:
        return lambda row: ""
    score = learned(judged, want)
    return lambda row: f"{round(score(row), 2) + 0.0:g}"
