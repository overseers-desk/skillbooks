#!/usr/bin/env python3
"""Scores of a module's runs on the bench, made by run.py into <out>.

usage: score.py <out> [--flags]

For whichever texts have replies it prints: the session's eleven targets against the module's scores in each run; the
owner's nineteen marked sentences; December's findings (private/texts/dec-key.tsv); the questions of issue #232 as shown
and as rewritten (private/texts/q232-key.tsv); and flags a text-run for each set of texts, split by the module's scores.
--flags also lists every flagged sentence with the reader's reason. A flag is a score of 4 or more."""
import argparse, collections, csv, difflib, glob, os, re, subprocess, sys

BENCH = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(BENCH)
PRIVATE = os.path.join(LAB, "private", "texts")
SKILL = os.path.join(LAB, "..", "..", "..", "skills", "prose-stethoscope")
sys.path.insert(0, SKILL)
import stethoscope  # noqa: E402

CUT = 4


def table(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def draft(out, name):
    p = os.path.join(out, name + ".txt")  # an email, stripped of its front matter by run.py
    return p if os.path.exists(p) else os.path.join(PRIVATE, name + ".md")


def sentences(path):
    lines = open(path).read().strip().split("\n")
    if lines and lines[0].startswith("#"):
        lines = lines[1:]
    return {f"{pi}.{si}": s for pi, p in enumerate(stethoscope.units(lines), 1)
            for si, s in enumerate(stethoscope.SPLIT.split(p), 1)}


def read(out, module):
    """-> {text: {run: {sentence: ([scores], why)}}}, read through stethoscope.py's own table."""
    res = {}
    for d in sorted(glob.glob(os.path.join(out, "*", ""))):
        name = os.path.basename(d.rstrip("/"))
        runs = len(glob.glob(os.path.join(d, module + ".*.prompt")))
        if not runs:
            continue
        mods = os.path.join(out, module + ".md")
        if not os.path.exists(os.path.join(d, "faults.1.prompt")):
            mods = "-faults," + mods
        t = subprocess.run([sys.executable, os.path.join(SKILL, "stethoscope.py"), draft(out, name), "--replies", d,
                            "--modules", mods, "--runs", str(runs)], capture_output=True, text=True).stdout.split("\n")
        head = t[0].split("\t")
        col = next(i for i, h in enumerate(head) if h.startswith(module + ":"))
        rows = {r: {} for r in range(1, runs + 1)}
        for line in t[1:]:
            f = line.split("\t")
            if len(f) <= col:
                continue
            if f[0] == "-":
                if f[col]:
                    print(f"{name} run {f[1]}: no complete reply")
                continue
            if f[col]:
                why = next((w[len(module) + 2:] for w in f[-2].split(" | ") if w.startswith(module + ":")), "")
                rows[int(f[1])][f[0]] = ([int(x) for x in re.findall(r"\d+", f[col])], why)
        res[name] = rows
    return res


def scores(res, text, sid, n):
    return [res[text][r].get(sid, ([0] * n, ""))[0] for r in sorted(res[text])]


def main():
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--flags", action="store_true")
    a = a.parse_args()
    mods = [m for m in glob.glob(os.path.join(a.out, "*.md"))]
    if len(mods) != 1:
        sys.exit(f"{a.out} should hold the one module file run.py copied there")
    module = os.path.basename(mods[0])[:-3]
    res = read(a.out, module)
    n = max((len(s) for t in res.values() for r in t.values() for s, _ in r.values()), default=1)
    fmt = lambda runs: "; ".join(",".join(map(str, s)) for s in runs)

    tg = [t for t in table(os.path.join(BENCH, "targets.tsv")) if t["text"] in res]
    if tg:
        cols = [c for c in tg[0] if c not in ("text", "sentence", "note")]
        print(f"== the session's targets ({', '.join(cols)}): session | each run | met in more than half the runs")
        met = 0
        for t in tg:
            want = [int(t[c]) >= CUT for c in cols]
            runs = scores(res, t["text"], t["sentence"], n)
            ok = sum([x >= CUT for x in s[:len(cols)]] == want for s in runs) * 2 > len(runs)
            met += ok
            print(f"{t['text']} {t['sentence']}\t{','.join(t[c] for c in cols)} | {fmt(runs)} | {'met' if ok else 'missed'}")
        print(f"met {met} of {len(tg)}")

    mk = [m for m in table(os.path.join(BENCH, "marks.tsv")) if m["text"] in res]
    if mk:
        print("== the owner's marks: verdict | each run | flagged in every run, some, none")
        tally = collections.Counter()
        for m in mk:
            runs = scores(res, m["text"], m["sentence"], n)
            k = sum(max(s) >= CUT for s in runs)
            got = "every" if k == len(runs) else "some" if k else "none"
            kind = "machine" if m["verdict"] == "machine" else "passed"
            tally[kind, got] += 1
            print(f"{m['mark']}\t{m['text']} {m['sentence']}\t{m['verdict']} | {fmt(runs)} | {got}")
        for kind in ("machine", "passed"):
            print(f"{kind}: " + ", ".join(f"{tally[kind, g]} {g}" for g in ("every", "some", "none")))

    dk = os.path.join(PRIVATE, "dec-key.tsv")
    dec = [d for d in table(dk) if d["text"] in res] if os.path.exists(dk) else []
    if dec:
        print("== December's findings: sentence | each run | upheld by both checkers")
        got = collections.Counter()
        for d in dec:
            sents = sentences(draft(a.out, d["text"]))
            best = max(sents, key=lambda k: difflib.SequenceMatcher(None, sents[k], d["sentence"], autojunk=False).ratio())
            runs = scores(res, d["text"], best, n)
            k = sum(max(s) >= CUT for s in runs)
            up = d["gpt"] == "True" and d["sonnet"] == "True"
            got[up, "every" if k == len(runs) else "some" if k else "none"] += 1
            print(f"{d['text']} {best}\t{fmt(runs)}\t{'upheld' if up else '-'}")
        for up in (True, False):
            print(("upheld" if up else "not upheld") + ": " + ", ".join(f"{got[up, g]} {g}" for g in ("every", "some", "none")))

    qk = os.path.join(PRIVATE, "q232-key.tsv")
    q = [r for r in table(qk) if r["text"] in res] if os.path.exists(qk) else []
    if q:
        hit, tot = collections.Counter(), collections.Counter()
        for r in q:
            for run, rows in res[r["text"]].items():
                tot[r["form"]] += 1
                hit[r["form"]] += any(s.split(".")[0] == r["paragraph"] and max(sc) >= CUT for s, (sc, _) in rows.items())
        print(f"== issue #232: questions as shown flagged in {hit['q']} of {tot['q']} card-runs, "
              f"plain rewrites in {hit['r']} of {tot['r']}")

    sets = collections.defaultdict(lambda: [0, [0] * n])
    for name, runs in res.items():
        s = re.sub(r"-.*", "", name) if not name.startswith("170") else name
        for rows in runs.values():
            sets[s][0] += 1
            for sc, _ in rows.values():
                for i, x in enumerate(sc):
                    sets[s][1][i] += x >= CUT
    print("== flags a text-run, by score")
    for s, (k, f) in sorted(sets.items()):
        print(f"{s}: {k} text-runs; " + ", ".join(f"{x / k:.2f}" for x in f))
    if a.flags:
        for name, runs in sorted(res.items()):
            sents = sentences(draft(a.out, name))
            for r, rows in sorted(runs.items()):
                for sid, (sc, why) in rows.items():
                    if max(sc) >= CUT:
                        print(f"{name} {sid} r{r} {','.join(map(str, sc))} | {why} || {sents.get(sid, '?')[:100]}")


if __name__ == "__main__":
    main()
