#!/usr/bin/env python3
"""Join the readers' replies to the counts, one row a sentence, and print each CV and each pool.
usage: readings.py SENTENCES.tsv READERS_DIR [OUT.tsv]
READERS_DIR is what prepare.py wrote, with a reply beside each prompt. A sentence the overload reader gave no row
scored below 2 and counts as 0. What a sentence says and what is spare are counted from the marks of the listing,
not from the numbers the reader wrote beside it. Sentences of six words or more in paragraphs and list items are counted."""
import collections, os, re, statistics, sys

rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
head = rows[0]
sent = {(r[1], r[head.index("sentence")]): dict(zip(head, r)) for r in rows[1:]}
folder = sys.argv[2]
sample = [l.rstrip("\n").split("\t") for l in open(os.path.join(folder, "sample.tsv"))][1:]
out, table = [], []
for pool, doc, *_ in sample:
    load, said = {}, {}
    p = os.path.join(folder, doc, "overload.1.reply")
    if os.path.exists(p):
        for a, b, sc, why in re.findall(r"^\s*P?(\d+)\.(\d+)\t(\d)\t?(.*)$", open(p).read(), re.M):
            load[f"{a}.{b}"] = (int(sc), why)
    p = os.path.join(folder, doc, "bearing.1.reply")
    if os.path.exists(p):
        for a, b, things in re.findall(r"^\s*P?(\d+)\.(\d+)\t(?:\d+\t){1,2}(.*)$", open(p).read(), re.M):
            marks = [t.strip()[:1] for t in things.split(" | ") if t.strip()]
            said[f"{a}.{b}"] = (len(marks), sum(k in "-\u2212\u2013" for k in marks), things)
    mine = [s for (d, i), s in sent.items() if d == doc and s["kind"] in ("para", "item") and int(s["words"]) >= 6]
    for s in mine:
        i = s["sentence"]
        n, m, things = said.get(i, ("", "", ""))
        table.append({"pool": pool, "doc": doc, "sentence": i, "words": int(s["words"]), "rule_props": int(s["cpidr_props"]),
                      "lexical": int(s["content"]) / int(s["words"]), "noun_run": int(s["noun_run"]), "dep_max": int(s["dep_max"]),
                      "overload": load.get(i, (0, ""))[0], "said": n, "spare": m, "why": load.get(i, (0, ""))[1], "things": things, "text": s["text"]})
    t = [x for x in table if x["doc"] == doc]
    b = [x for x in t if x["said"] != ""]
    out.append((pool, doc, len(t), sum(x["words"] for x in t), statistics.mean(x["overload"] for x in t), 100 * sum(x["overload"] >= 4 for x in t) / len(t),
                len(b), sum(x["said"] for x in b) / max(1, len(b)), 100 * sum(x["said"] for x in b) / max(1, sum(x["words"] for x in b)),
                100 * sum(x["spare"] for x in b) / max(1, sum(x["said"] for x in b)), 100 * sum(x["spare"] > 0 for x in b) / max(1, len(b)),
                len(set(load) - {x["sentence"] for x in t}), len(set(said) - {x["sentence"] for x in t})))
print("pool\tdoc\tsentences\twords\toverload mean\toverload>=4 %\tlisted\tthings/sentence\tthings/100w\tspare % of things\tsentences with spare %\tunmatched rows: overload, bearing")
for o in out:
    print(f"{o[0]}\t{o[1][:28]}\t{o[2]}\t{o[3]}\t{o[4]:.2f}\t{o[5]:.0f}\t{o[6]}\t{o[7]:.1f}\t{o[8]:.1f}\t{o[9]:.0f}\t{o[10]:.0f}\t{o[11]}, {o[12]}")
for pool in ("ours", "old", "new"):
    g = [o for o in out if o[0] == pool]
    if g:
        print(f"{pool}\tmedian of {len(g)}\t\t{statistics.median(o[3] for o in g):.0f}\t{statistics.median(o[4] for o in g):.2f}\t{statistics.median(o[5] for o in g):.0f}\t\t"
              f"{statistics.median(o[7] for o in g):.1f}\t{statistics.median(o[8] for o in g):.1f}\t{statistics.median(o[9] for o in g):.0f}\t{statistics.median(o[10] for o in g):.0f}")


def rho(a, b):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    return statistics.correlation(rank(a), rank(b))


both = [x for x in table if x["said"] != ""]
print("\nRank correlation with the reader's overload score, over", len(both), "sentences (ours:", sum(x["pool"] == "ours" for x in both), ")")
for k in ("words", "said", "rule_props", "lexical", "noun_run", "dep_max", "spare"):
    print(f"  {k:12} all {rho([x[k] for x in both], [x['overload'] for x in both]):+.2f}   ours {rho([x[k] for x in both if x['pool']=='ours'], [x['overload'] for x in both if x['pool']=='ours']):+.2f}"
          f"   comparables {rho([x[k] for x in both if x['pool']!='ours'], [x['overload'] for x in both if x['pool']!='ours']):+.2f}")


def residual(y, x):
    """y less its straight-line fit on x, both as ranks."""
    mx, my = statistics.mean(x), statistics.mean(y)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    return [c - my - b * (a - mx) for a, c in zip(x, y)]


print("The same with sentence length taken out of both:")
for k in ("said", "rule_props", "lexical", "noun_run", "dep_max", "spare"):
    cells = []
    for pick in (lambda x: True, lambda x: x["pool"] == "ours", lambda x: x["pool"] != "ours"):
        g = [x for x in both if pick(x)]
        w, o, v = ([float(i) for i in sorted(range(len(g)), key=lambda i: g[i][c])] for c in ("words", "overload", k))
        import statistics as st
        def rk(c):
            vals = [x[c] for x in g]; order = sorted(set(vals)); pos = {u: i for i, u in enumerate(order)}
            return [float(pos[u]) for u in vals]
        cells.append(st.correlation(residual(rk(k), rk("words")), residual(rk("overload"), rk("words"))))
    print(f"  {k:12} all {cells[0]:+.2f}   ours {cells[1]:+.2f}   comparables {cells[2]:+.2f}")
if len(sys.argv) > 3:
    cols = list(table[0])
    open(sys.argv[3], "w").write("\t".join(cols) + "\n" + "\n".join("\t".join(f"{x[c]:.2f}" if isinstance(x[c], float) else str(x[c]) for c in cols) for x in table) + "\n")
