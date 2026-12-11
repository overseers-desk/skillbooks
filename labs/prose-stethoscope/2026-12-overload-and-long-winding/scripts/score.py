#!/usr/bin/env python3
"""Each arm's flags read against the labels, from the table run.py writes.
usage: score.py TABLE.tsv [--sentences]
Labels come from private/labels/<text>.tsv (number, label, better, why); the session's reading in private/reading.tsv
stands over a label, and the owner's ruling in private/owner.tsv over both.
A sentence is flagged when any vector's score carries the star the table gives a flag. Without --sentences it prints,
for each arm and text, the sick sentences flagged in any vector and in construction, and the fine ones construction
flags; with it, every labelled sentence and the vectors each arm flags there. With --added BASE, for each other arm, the
labelled sentences it flags in at least half its runs that BASE flags in none of its own."""
import collections, os, sys
LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
labels = {}
for f in os.listdir(os.path.join(LAB, "private/labels")):
    for line in open(os.path.join(LAB, "private/labels", f)):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2 and p[1] in ("sick", "fine", "unsure"):
            labels[(f[:-4], p[0])] = {"label": p[1], "better": p[2] if len(p) > 2 else "", "by": "labeller"}
for listing, by in (("private/reading.tsv", "session"), ("private/owner.tsv", "owner")):
    head, *rows = open(os.path.join(LAB, listing)).read().splitlines()
    for r in rows:
        t, s, ruling, why = r.split("\t")
        labels.setdefault((t, s), {"better": ""}).update(label=ruling, by=by)
flags, runs, text = collections.defaultdict(set), collections.defaultdict(set), {}
head = None
for line in open(sys.argv[1]):
    cells = line.rstrip("\n").split("\t")
    if cells[0] == "arm":
        head = cells; continue
    r = dict(zip(head, cells))
    runs[(r["arm"], r["draft"])].add(r["run"])
    text[(r["draft"], r["sentence"])] = r["text"]
    for col, cell in r.items():
        if ":" in col and cell:
            module, vectors = col.split(":")
            for v, sc in zip(vectors.split(","), cell.split(",")):
                if "*" in sc:
                    flags[(r["arm"], r["draft"], r["sentence"])].add((module, v, r["run"]))
arms = list(dict.fromkeys(a for a, _ in runs))
texts = sorted({t for _, t in runs})
if "--sentences" in sys.argv:
    print("text\tsentence\tlabel\tby\t" + "\t".join(arms) + "\ttext")
    for (t, s), l in sorted(labels.items(), key=lambda kv: (kv[0][0], [int(x) for x in kv[0][1].split(".")])):
        if t not in texts:
            continue
        cells = [",".join(sorted({v for m, v, _ in flags.get((a, t, s), ())})) for a in arms]
        print(f"{t}\t{s}\t{l['label']}\t{l['by']}\t" + "\t".join(cells) + f"\t{text.get((t, s), '')[:150]}")
    sys.exit()
if "--added" in sys.argv:
    base = sys.argv[sys.argv.index("--added") + 1]
    print("arm\ttext\tsentence\tlabel\tby\truns flagged\tvectors\ttext")
    for a in arms:
        if a == base:
            continue
        for (t, s), l in sorted(labels.items()):
            if (a, t) not in runs or l["label"] not in ("sick", "fine") or flags.get((base, t, s)):
                continue
            got = flags.get((a, t, s), set())
            k = len({run for _, _, run in got})
            if k and 2 * k >= len(runs[(a, t)]):
                vs = ",".join(sorted({v for _, v, _ in got}))
                print(f"{a}\t{t}\t{s}\t{l['label']}\t{l['by']}\t{k}/{len(runs[(a, t)])}\t{vs}\t{text.get((t, s), '')[:140]}")
    sys.exit()
print("arm\ttext\truns\tsick\tsick flagged, any\tsick flagged, construction\tfine\tfine flagged, construction\tfine flagged, any")
for a in arms:
    for t in texts:
        if (a, t) not in runs:
            continue
        n = len(runs[(a, t)])
        sick = [s for (tt, s), l in labels.items() if tt == t and l["label"] == "sick"]
        fine = [s for (tt, s), l in labels.items() if tt == t and l["label"] == "fine"]
        def share(ss, pick):
            return sum(len({run for m, v, run in flags.get((a, t, s), ()) if pick(m)}) for s in ss) / n
        print(f"{a}\t{t}\t{n}\t{len(sick)}\t{share(sick, lambda m: True):.1f}\t{share(sick, lambda m: m == 'construction'):.1f}\t{len(fine)}\t"
              f"{share(fine, lambda m: m == 'construction'):.1f}\t{share(fine, lambda m: True):.1f}")
