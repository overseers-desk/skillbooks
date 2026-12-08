#!/usr/bin/env python3
"""Each group's CVs on each density count, a CV being one point: median and quartiles, and where our median CV
falls among each group of comparables.
usage: summarise.py SENTENCES.tsv [--kind para|item] [--verbs]
Counts sentences of six words or more in paragraphs and list items; headings and table rows are left out.
--verbs counts only sentences with a verb, which leaves out lines of names, titles and dates."""
import collections, statistics, sys

rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
head, rows = rows[0], [dict(zip(rows[0], r)) for r in rows[1:]]
kind = sys.argv[sys.argv.index("--kind") + 1] if "--kind" in sys.argv else None
verbs = "--verbs" in sys.argv
NUM = [c for c in head if c not in ("group", "doc", "year", "form", "level", "source", "kind", "sentence", "text")]


def group(r):
    if r["group"] == "ours":
        return "ours"
    if r["form"] != "cv document":
        return "web-or-profile"
    return "cv-to-2022" if r["year"] and int(r["year"]) <= 2022 else "cv-2023-on"


docs = collections.defaultdict(list)
for r in rows:
    if r["kind"] in (("para", "item") if not kind else (kind,)) and int(r["words"]) >= 6 and (not verbs or int(r["verbs"])):
        docs[(group(r), r["doc"])].append({c: float(r[c]) for c in NUM})


def measures(ss):
    t = {c: sum(s[c] for s in ss) for c in NUM}
    n, w = len(ss), t["words"]
    return {
        "words a sentence": w / n,
        "sentences of 30 words or more, %": 100 * sum(s["words"] >= 30 for s in ss) / n,
        "lexical density": t["content"] / w,
        "lexical density, names and numbers out": t["core_content"] / t["core_words"],
        "content words a clause": t["content"] / t["clauses"],
        "propositions per 100 words, by rule": 100 * t["cpidr_props"] / w,
        "propositions a sentence, by rule": t["cpidr_props"] / n,
        "dependency density": t["depid"] / n,
        "mean dependency length": t["dep_len"] / n,
        "longest dependency, mean": t["dep_max"] / n,
        "longest noun run, mean": t["noun_run"] / n,
        "sentences with a noun run of 4 or more, %": 100 * sum(s["noun_run"] >= 4 for s in ss) / n,
        "nominalisations per 100 words": 100 * t["nominal"] / w,
        "-ing clauses per 100 words": 100 * t["ing_clause"] / w,
        "numbers per 100 words": 100 * t["numbers"] / w,
        "prepositions per 100 words": 100 * t["preps"] / w,
        "new nouns a sentence": t["new_nouns"] / n,
        "counted words in the CV": w,
    }


by = collections.defaultdict(list)
for (g, d), ss in docs.items():
    if len(ss) >= 5:
        by[g].append(measures(ss))
order = ["ours", "cv-to-2022", "cv-2023-on", "web-or-profile"]
print("CVs:", {g: len(by[g]) for g in order})
print(f"{'measure':44}" + "".join(f"{g:>22}" for g in order) + "   ours' median CV sits above this share of: to-2022, 2023-on")
for m in next(iter(by.values()))[0]:
    cells, med = [], {}
    for g in order:
        v = sorted(x[m] for x in by[g])
        q = statistics.quantiles(v, n=4)
        med[g] = statistics.median(v)
        cells.append(f"{med[g]:8.2f} [{q[0]:.2f}-{q[2]:.2f}]".rjust(22))
    pct = [100 * sum(x[m] < med["ours"] for x in by[g]) / len(by[g]) for g in ("cv-to-2022", "cv-2023-on")]
    print(f"{m:44}" + "".join(cells) + f"   {pct[0]:3.0f}%  {pct[1]:3.0f}%")
