#!/usr/bin/env python3
"""How often two modules flag the same sentence, over the corpus's listens of a CV under ten modules run twice.
usage: overlap.py <archive>
A sentence counts for a module in a listen when either run scores it 4 or more on any of the module's scores.
For each pair: the sentences both flag, and that number as a share of the flags of whichever module has fewer."""
import collections, itertools, json, re, sys, tarfile

MODULES = "flow faults height level frame learning-path work must-not-conclude restate grain".split()

units = collections.defaultdict(list)
tf = tarfile.open(sys.argv[1], "r:zst")
for m in tf:
    if m.isfile() and not m.name.split("/")[1].endswith("-lab"):
        units[m.name.rsplit("/", 1)[0]].append(m)
both, alone, listens = collections.Counter(), collections.Counter(), 0
for ms in units.values():
    if len(ms) != 2 * len(MODULES):
        continue
    calls = [json.load(tf.extractfile(m)) for m in ms]
    if collections.Counter(c["module"] for c in calls) != collections.Counter({m: 2 for m in MODULES}):
        continue
    if not all(c["complete"] and c["model"] == "claude-opus-5-5" for c in calls):  # a failed call, or another model's
        continue
    listens += 1
    flagged = collections.defaultdict(set)
    for c in calls:
        for p, s, scores, _ in re.findall(r"^\s*P?(\d+)\.(\d+)\t([\d ,]+)\t(.*)$", c["reply"], re.M):
            if any(int(x) >= 4 for x in re.findall(r"\d", scores)):
                flagged[c["module"]].add((p, s))
    for m in MODULES:
        alone[m] += len(flagged[m])
    for a, b in itertools.combinations(MODULES, 2):
        both[(a, b)] += len(flagged[a] & flagged[b])
print(f"{listens} listens\n\n| Pair | Sentences both flag | Share of the smaller module's flags |\n|---|---|---|")
for (a, b), v in sorted(both.items(), key=lambda kv: -kv[1] / min(alone[kv[0][0]], alone[kv[0][1]])):
    print(f"| {a} and {b} | {v} | {v / min(alone[a], alone[b]):.0%} |")
