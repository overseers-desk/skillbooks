#!/usr/bin/env python3
"""Compare the runs of the chance test: every post side by side, each group's mean, how well each run separates, and how far runs agree."""
import json
import statistics as st
from pathlib import Path

D = Path(__file__).resolve().parent
RUNS = ("a1", "a2", "a3", "b1", "b2", "c1", "c2")

def load(x):
    out = {}
    for l in (D / "batches" / f"chancetest-{x}.jsonl").read_text().split("\n"):
        if l.strip():
            d = json.loads(l)
            if "able" in d:
                d["chance"] = d["allowed"] * d["able"] * d["picked"] / 10000
            d.setdefault("chance", d.get("fit"))
            out[d["id"]] = d
    return out

R = {x: load(x) for x in RUNS}
key = [l.split("\t") for l in (D / "chancetest-key.tsv").read_text().rstrip("\n").split("\n")]
now = {k[0]: int(k[2]) for k in key}
print("id | group | now | a1 a2 a3(opus) | b1 b2 | b1 allowed/able/picked | employer | title")
for i, g, n, e, t in key:
    b = R["b1"][i]
    print(i, g, n, "|", *(round(R[x][i]["chance"]) for x in RUNS[:3]), "|", *(round(R[x][i]["chance"]) for x in RUNS[3:]), "|",
          f'{b["allowed"]}/{b["able"]}/{b["picked"]}', "|", e[:18], "|", t[:45])
print()
for g in dict.fromkeys(k[1] for k in key):
    ids = [k[0] for k in key if k[1] == g]
    print(f"{g:20} n={len(ids)} now {st.mean(now[i] for i in ids):.0f}",
          *(f"{x} {st.mean(R[x][i]['chance'] for i in ids):.0f} [{min(R[x][i]['chance'] for i in ids):.0f}-{max(R[x][i]['chance'] for i in ids):.0f}]" for x in RUNS))
no, yes = ([k[0] for k in key if k[1] == g] for g in ("audit no", "audit covers"))

def above(f):
    p = [(f(y) > f(n)) + .5 * (f(y) == f(n)) for y in yes for n in no]
    return f"{sum(p) / len(p):.0%}"

print("\na 'covers' job scored above a 'no' job: today", above(now.get), *(f"{x} {above(lambda i, x=x: R[x][i]['chance'])}" for x in RUNS))

def ranks(d):
    s = sorted(d.values())
    return {i: s.index(v) + (s.count(v) - 1) / 2 for i, v in d.items()}

for x, y in (("c1", "c2"), ("a1", "c1"), ("a1", "a2"), ("b1", "b2"), ("a1", "a3"), ("a1", "b1")):
    a, b = (ranks({i: R[z][i]["chance"] for i in now}) for z in (x, y))
    print(x, y, f"rank agreement {st.correlation([a[i] for i in now], [b[i] for i in now]):.2f},",
          f"mean gap {st.mean(abs(R[x][i]['chance'] - R[y][i]['chance']) for i in now):.1f} points")
