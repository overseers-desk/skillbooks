#!/usr/bin/env python3
"""Whether sentences flagged under today's default modules are still flagged with construction added, module by module.
usage: default.py RUNS CANDIDATES
RUNS holds <text>/draft.md and <text>/<today|new>/<module>.<run>.reply. A sentence counts for a set of three readers when
two of them flag it. Where today has six readers, every way of splitting them into threes gives the measure of chance."""
import glob, itertools, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.join(HERE, "../../../../skills/prose-stethoscope")
sys.path.insert(0, SKILL)
import stethoscope as st
runs, cands = sys.argv[1:3]
def flags(d, arm):
    out = {}
    for f in glob.glob(f"{d}{arm}/*.reply"):
        m, r, _ = os.path.basename(f).split("."); own = f"{cands}/{'before' if arm == 'today' else 'after'}/{m}.md"
        vs = [v.strip() for v in re.search(r"^vectors: (.*)$", open(own if os.path.exists(own) else f"{SKILL}/{m}.md").read(), re.M)[1].split(",")]
        t = open(f).read(); rows = re.findall(r"^P?(\d+\.\d+)\t(\d(?:, *\d)*)(?=\t|$)", t, re.M)
        if "END" not in t or any(len(s.split(",")) != len(vs) for _, s in rows): print("BAD REPLY", f)
        for k, s in rows:
            hit = {v for v, x in zip(vs, s.split(",")) if int(x) > 3}
            for g in ({m, "any module"} if hit else set()): out.setdefault(g, {}).setdefault(k, set()).add(r)
            for v in hit: out.setdefault("v:" + v, {}).setdefault(k, set()).add(r)
    return out
most = lambda c, rs: {k for k, v in c.items() if len(v & set(rs)) > 1}
total = {}
for d in sorted(glob.glob(os.path.join(runs, "*", ""))):
    text = os.path.basename(d.rstrip("/")); T, N = flags(d, "today"), flags(d, "new")
    L = open(d + "draft.md").read().split("\n"); L = L[1:] if L[0].startswith("#") else L
    sent = {f"{p}.{i}": s for p, u in enumerate(st.units(L), 1) for i, s in enumerate(st.SPLIT.split(u), 1)}
    ids = sorted({r for g in T.values() for v in g.values() for r in v}); tri = list(itertools.combinations(ids, 3))
    print(f"\n== {text}, {len(sent)} sentences, {len(ids)} readers today")
    for g in ["any module", "flow", "faults", "construction", "stance", "selection"]:
        if g not in T and g not in N: continue
        t, n = T.get(g, {}), most(N.get(g, {}), "123"); b = [most(t, x) for x in tri]
        kept = sum(len(x & n) for x in b) / len(b); size = sum(map(len, b)) / len(b)
        ch = [len(most(t, x) & most(t, set(ids) - set(x))) for x in tri] if len(ids) == 6 else []
        c = sum(ch) / len(ch) if ch else None
        a = total.setdefault(g, [0, 0, 0, 0, 0]); a[0] += size; a[1] += len(n); a[2] += kept
        if ch: a[3] += c; a[4] += size
        print(f"  {g:13} today {size:5.1f} | new {len(n):3} | of today's, kept by new {kept:5.1f}" + (f", by another three of today's {c:5.1f}" if ch else ""))
    A, B = T["any module"], N["any module"]
    for k in sent:
        b, a = len(A.get(k, ())), len(B.get(k, ()))
        w = lambda F: ",".join(sorted(f"{v[2:]}:{len(q[k])}" for v, q in F.items() if v.startswith("v:") and k in q))
        if b * 3 >= 2 * len(ids) and a < 2: print(f"  LOST {k} {b}/{len(ids)}->{a}/3 [{w(T)}] {sent[k][:110]}")
        if a > 1 and b * 3 <= len(ids): print(f"  NEW  {k} {b}/{len(ids)}->{a}/3 [{w(N)}] {sent[k][:200]}")
print("\nall texts")
for g, (s, n, k, c, z) in total.items(): print(f"  {g:13} today {s:5.1f} | new {n:3} | kept by new {k:5.1f} ({k / s if s else 0:.0%})" + (f" | on the texts read six times, kept by chance {c / z:.0%}" if z else ""))
