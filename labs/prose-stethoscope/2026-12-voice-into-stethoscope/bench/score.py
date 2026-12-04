#!/usr/bin/env python3
"""Scores of a module's runs on the bench, made by run.py into <out>.

usage: score.py <out> [--flags]

For whichever texts have replies it prints: the hand-scored sentences of targets.tsv against the module's scores in each
run; the owner's sentences of marks.tsv; December's findings (private/texts/dec-key.tsv); the questions of issue #232 as
shown and as rewritten (private/texts/q232-key.tsv); and flags a text-run for each set of texts, split by the module's scores.
--flags also lists every flagged sentence with the reader's reason. A flag is a score at its column's cut-off or above: 4,
or what the module's cut-off line sets, as stethoscope.py marks it. The session's scores are read at 4."""
import argparse, collections, csv, difflib, glob, hashlib, os, re, subprocess, sys

BENCH = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(BENCH)
PRIVATE = os.path.join(LAB, "private", "texts")
SKILL = os.path.join(LAB, "..", "..", "..", "skills", "prose-stethoscope")
sys.path.insert(0, SKILL)
import stethoscope  # noqa: E402

CUT = 4
# The owner's verdicts in marks.tsv. machine-unseen is a sentence he could tell a machine wrote but thought no reader
# could; the lab has counted it with his passes, as human-accepted, a sentence that passes as a person's.
VERDICTS = {"machine": "machine", "machine-unseen": "passed", "human": "passed", "human-accepted": "passed"}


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
        p = subprocess.run([sys.executable, os.path.join(SKILL, "stethoscope.py"), draft(out, name), "--replies", d,
                            "--modules", mods, "--runs", str(runs)], capture_output=True, text=True)
        t = p.stdout.split("\n")
        head = t[0].split("\t")
        col = next((i for i, h in enumerate(head) if h.startswith(module + ":")), None)
        if col is None:
            sys.exit(f"{name}: stethoscope.py gave no column for {module}\n{p.stderr}")
        cols = head[col].split(":", 1)[1].split(",")
        rows, bad = {r: {} for r in range(1, runs + 1)}, set()
        for line in t[1:]:
            f = line.split("\t")
            if len(f) <= col:
                continue
            if f[0] == "-":
                if f[col]:
                    bad.add(int(f[1]))
                continue
            if f[col]:
                why = next((w[len(module) + 2:] for w in f[-2].split(" | ") if w.startswith(module + ":")), "")
                rows[int(f[1])][f[0]] = ([int(x) for x in re.findall(r"\d+", f[col])], why)
        for r in sorted(bad):  # a run with no complete reply is left out, not read as all zeros
            print(f"{name} run {r}: no complete reply, left out")
            del rows[r]
        res[name] = rows
    return res, cols


def scores(res, text, sids, n):
    """Each run's scores for a sentence, or the highest of several; a sentence a reader left out scored below 2."""
    return [[max(res[text][r].get(s, ([0] * n, ""))[0][i] for s in sids) for i in range(n)] for r in sorted(res[text])]


def check(row, text_sents):
    """Warn when the sentence at a recorded number is no longer the one recorded, as after a change to the split."""
    s = text_sents.get(row["sentence"], "")
    if hashlib.sha256(s.encode()).hexdigest()[:12] != row["sentence-sha256"]:
        print(f"warning: {row['text']} {row['sentence']} is not the sentence recorded; its scores below are of another")


def main():
    a = argparse.ArgumentParser(); a.add_argument("out"); a.add_argument("--flags", action="store_true")
    a = a.parse_args()
    mods = [m for m in glob.glob(os.path.join(a.out, "*.md"))]
    if len(mods) != 1:
        sys.exit(f"{a.out} should hold the one module file run.py copied there")
    module = os.path.basename(mods[0])[:-3]
    res, cols = read(a.out, module)
    n = len(cols)
    for name, runs in sorted(res.items()):  # a reader that numbered a paragraph differently, as after a bold run-in heading
        known = sentences(draft(a.out, name))
        for r, rows in sorted(runs.items()):
            odd = sorted(s for s in rows if s not in known)
            if odd:
                print(f"warning: {name} run {r} scored {', '.join(odd)}, which the split does not have; "
                      "nearby numbers in that paragraph may name other sentences")
    cut = stethoscope.cuts(mods[0], cols)
    flag = lambda s: any(x >= c for x, c in zip(s, cut))
    fmt = lambda runs: "; ".join(",".join(map(str, s)) for s in runs)

    tg = [t for t in table(os.path.join(BENCH, "targets.tsv")) if t["text"] in res]
    if tg:
        shared = [c for c in cols if c in tg[0]]
        print(f"== the session's targets ({', '.join(shared) or 'no score in common with the module'}): "
              "session | each run | met in more than half the runs")
        met = 0
        for t in tg:
            check(t, sentences(draft(a.out, t["text"])))
            want = [int(t[c]) >= CUT for c in shared]
            runs = scores(res, t["text"], [t["sentence"]], n)
            ok = bool(shared) and sum([s[cols.index(c)] >= cut[cols.index(c)] for c in shared] == want for s in runs) * 2 > len(runs)
            met += ok
            print(f"{t['text']} {t['sentence']}\t{','.join(t[c] for c in shared)} | {fmt(runs)} | {'met' if ok else 'missed'}")
        print(f"met {met} of {len(tg)}")

    mk = [m for m in table(os.path.join(BENCH, "marks.tsv")) if m["text"] in res]
    if mk:
        print("== the owner's marks: verdict | each run | flagged in every run, some, none")
        tally = collections.Counter()
        for m in mk:
            check(m, sentences(draft(a.out, m["text"])))
            runs = scores(res, m["text"], [m["sentence"]], n)
            k = sum(flag(s) for s in runs)
            got = "every" if k == len(runs) else "some" if k else "none"
            kind = VERDICTS[m["verdict"]]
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
            # a finding the split cuts in pieces is flagged where any piece is
            parts = [k for k, s in sents.items() if len(s) > 8 and s.strip() in d["sentence"]] or [best]
            runs = scores(res, d["text"], parts, n)
            k = sum(flag(s) for s in runs)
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
                hit[r["form"]] += any(s.split(".")[0] == r["paragraph"] and flag(sc) for s, (sc, _) in rows.items())
        print(f"== issue #232: questions as shown flagged in {hit['q']} of {tot['q']} card-runs, "
              f"plain rewrites in {hit['r']} of {tot['r']}")

    sets = collections.defaultdict(lambda: [0, [0] * n])
    for name, runs in res.items():
        s = re.sub(r"-.*", "", name) if not name.startswith("170") else name
        for rows in runs.values():
            sets[s][0] += 1
            for sc, _ in rows.values():
                for i, x in enumerate(sc):
                    sets[s][1][i] += x >= cut[i]
    print("== flags a text-run, by score")
    for s, (k, f) in sorted(sets.items()):
        print(f"{s}: {k} text-runs; " + ", ".join(f"{x / k:.2f}" for x in f))
    if a.flags:
        for name, runs in sorted(res.items()):
            sents = sentences(draft(a.out, name))
            for r, rows in sorted(runs.items()):
                for sid, (sc, why) in rows.items():
                    if flag(sc):
                        print(f"{name} {sid} r{r} {','.join(map(str, sc))} | {why} || {sents.get(sid, '?')[:100]}")


if __name__ == "__main__":
    main()
