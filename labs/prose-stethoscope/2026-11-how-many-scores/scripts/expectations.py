#!/usr/bin/env python3
"""For every expectation on record, which of the scores fire there, whichever score it was written for.
usage: expectations.py [--root <label>=<dir> ...] [--sealed <single-pass private dir>] [--near] [--primed-only | --only clean|agent] [--labels]
The texts and cells are the reader-stumble-scores lab's, plus each private root named, whose texts print as
<label>:<id>. A text that two roots hold with the same body is one text, with the expectations of both. --sealed
adds the separate calls the single-pass lab made in sealed rooms and with the skill's own reader on those texts.
A score counts on a text when its module ran there in its shipped wording, the cell's runs made with the prompt as
the files now assemble it (the rule of the lab's tally.py); --near also counts earlier formats that ask the same
criterion (flow 003+006, faults 005+016 for its four unchanged criteria, learning-path 003+028); --primed-only drops
the sealed and skill-reader runs; --only clean or --only agent keeps the sealed runs or the skill's own reader's runs
alone, with no cells. A flag is met by a score when more than half of that score's runs score 4 or more at
one of its sentences; a quiet is broken by the rule of tally.py. Labels quote private texts, so they print only with
--labels, which is for a reader of private/. Prints the expectation table, each score's record, and the smallest sets
of scores that meet every flag some score meets."""
import collections, glob, itertools, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

STUMBLE = os.path.join(common.LABS, "2026-11-reader-stumble-scores")
sys.path.insert(0, os.path.join(STUMBLE, "scripts"))
import run  # noqa: E402

SHIPPED = {"flow": "003+015", "faults": "005+032", "height": "003+019", "level": "003+027", "frame": "003+033",
           "learning-path": "003+021", "must-not-conclude": "003+023", "work": "003+029", "infantilization": "003+034"}
NEAR = {"003+006": ("flow", None), "005+016": ("faults", ["total", "defensive", "explained-to", "lowered-standing"]),
        "003+028": ("learning-path", None)}
STRENGTHS = ["owner", "accepted", "audit", "reading", "author", "constructed", "unmarked"]
SCORE_NAMES = [c for _, c in common.SCORES]


AUTHOR_CAUGHT = {("001", "19,20")}  # the hiccup: the author caught it by hand (reader-stumble-scores README, Problem)


def strength(key, sents, label, role):
    """The strength in brackets where the line gives one. A line without brackets is the public lab's. It is 'author'
    where it gives the author's own words, ruling or hand edit, or stands on a text whose role says the author rejected
    what it marks; 'constructed' where the text was made for the lab knowing the expectation, unless the author ruled on
    that very sentence; else 'unmarked'."""
    m = re.match(r"\[(\w+)", label)
    if m:
        return m.group(1)
    if (key, sents) in AUTHOR_CAUGHT or re.search(r"the author, \d", label):
        return "author"
    if "constructed for this lab" in role:
        return "constructed"
    if re.search(r"the author[:,]|author's hand edit|author split|remark of the author's", label) or \
            re.search(r"the author rejected|disowned what the author", role):
        return "author"
    return "unmarked"


def texts(roots):
    """{key: {roots: [(label, dir)], meta, body, sents}} for every text with expectations, merged across roots."""
    out, by_body = {}, {}
    for label, root in roots:
        for path in sorted(glob.glob(f"{root}/texts/*.md")):
            tid = os.path.basename(path)[:-3]
            meta, body = run.load(path)
            if not any(meta.get(k) for k in ("flag", "quiet")):
                continue
            key = by_body.get(body) or (tid if label == "lab" else f"{label}:{tid}")
            if key in out:
                t = out[key]
                t["roots"].append((label, root, tid))
                for kind in ("flag", "quiet", "contested"):
                    for line in meta.get(kind, []):
                        if line not in t["meta"].setdefault(kind, []):
                            t["meta"][kind].append(line)
            else:
                run.DATA = root
                out[key] = {"roots": [(label, root, tid)], "meta": {k: list(v) for k, v in meta.items()}, "body": body,
                            "sents": run.sentences(tid)}
                by_body[body] = key
    return out


def cell_runs(text, near):
    """{score: [run, ...]} from the cells, a run being {sentence number: score}."""
    by = collections.defaultdict(list)
    pairs = [(pf, m, None) for m, pf in SHIPPED.items()] + ([(pf, m, cols) for pf, (m, cols) in NEAR.items()] if near else [])
    for label, root, tid in text["roots"]:
        run.DATA = root
        for pf, m, only in pairs:
            path = f"{root}/runs/{pf}/{common.MODEL}+{tid}.json"
            if not os.path.exists(path):
                continue
            cell = json.load(open(path))
            fmt = run.load(f"{run.ROOT}/formats/{cell['format']}.md")[0]
            cols = [run.load(f"{run.ROOT}/criteria/{c.strip()}.md")[0]["offence"][0] for c in fmt["criteria"][0].split(",")]
            try:
                now = run.render(cell["prompt"], cell["format"], tid)
            except SystemExit:
                continue
            for b in cell["batches"]:
                if b["assembled_prompt"] != now or b.get("overrides"):
                    continue
                for r in b["runs"]:
                    if not r["valid"]:
                        continue
                    for i, c in enumerate(cols):
                        if c in SCORE_NAMES and (only is None or c in only):
                            by[c].append({int(k): v["s"][i] for k, v in r["rows"].items() if k.lstrip("-").isdigit()})
    return by


def sealed_runs(folder, keys, mode=None):
    """{text key: {score: [run, ...]}} from the single-pass lab's separate calls without the start-up text."""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    mats = {}
    for path in glob.glob(f"{folder}/materials/*.json"):
        m = json.load(open(path))
        if m["source"].startswith("lab text "):
            mats[os.path.basename(path)[:-5]] = m
    for path in sorted(glob.glob(f"{folder}/runs-clean/*__separate__*.json") + glob.glob(f"{folder}/runs-agent/*__separate__*.json")):
        d = json.load(open(path))
        if not d.get("complete") or d["material"] not in mats or d.get("model", common.MODEL) != common.MODEL:
            continue
        if mode and d.get("mode") != mode:
            continue
        mat = mats[d["material"]]
        tid = mat["source"].split()[-1]
        key = keys.get(("cv" if d["material"].startswith("own") else "lab", tid))
        if key is None:
            continue
        module = d["call"]
        cols = common.COLUMNS[module]
        rows = common.rows(d["result"], len(cols))
        if rows is None:
            continue
        where = mat["where"]
        for i, c in enumerate(cols):
            out[key][c].append({where[f"{p}.{s}"]: v[i] for (p, s), v in rows.items() if f"{p}.{s}" in where})
    return out


def judge(kind, sents, runs):
    """Whether one score's runs meet a flag, or break a quiet, at these sentences, by the rule of tally.py."""
    if not runs:
        return None
    hot = lambda r, k: r.get(k, 0) >= common.FLAG
    listed = lambda r: list(r) if sents == "all" else [int(x) for x in sents.split(",")]
    if kind == "flag":
        return sum(any(hot(r, k) for k in listed(r)) for r in runs) * 2 > len(runs)
    places = {k for r in runs for k in listed(r)}
    near = lambda r, k: any(hot(r, n) for n in (k - 1, k, k + 1) if n in places)
    return any(sum(near(r, k) for r in runs) * 2 > len(runs) for k in places)


def chance(sents, runs, n):
    """The share of the text's other stretches, as many sentences long as the flag and not touching it, that the same
    runs would meet by the same rule: how often the score would meet a flag placed anywhere else in this text."""
    mine = [int(x) for x in sents.split(",")]
    span = len(mine)
    lo, hi = min(mine), max(mine)
    starts = [i for i in range(1, n - span + 2) if i + span - 1 < lo - 1 or i > hi + 1]
    if not starts:
        return None
    return sum(judge("flag", ",".join(str(i + j) for j in range(span)), runs) for i in starts) / len(starts)


def main():
    args = sys.argv[1:]
    roots = [("lab", STUMBLE)]
    for i, a in enumerate(args):
        if a == "--root":
            label, d = args[i + 1].split("=", 1)
            roots.append((label, d))
    sealed = args[args.index("--sealed") + 1] if "--sealed" in args else None
    near, labels, primed_only = "--near" in args, "--labels" in args, "--primed-only" in args
    ts = texts(roots)
    keys = {}
    for key, t in ts.items():
        for label, _, tid in t["roots"]:
            keys[(label, tid)] = key
    only = args[args.index("--only") + 1] if "--only" in args else None
    extra = sealed_runs(sealed, keys, only) if sealed and not primed_only else {}
    rows, coverage = [], {}
    for key, t in sorted(ts.items()):
        runs = cell_runs(t, near) if not only else collections.defaultdict(list)
        for c, rs in extra.get(key, {}).items():
            runs[c].extend(rs)
        coverage[key] = {c: len(runs[c]) for c in SCORE_NAMES if runs.get(c)}
        role = t["meta"].get("role", [""])[0]
        for kind in ("flag", "quiet"):
            for line in t["meta"].get(kind, []):
                offences, sents, label = line.split(" ", 2)
                named = SCORE_NAMES if offences == "any" else [o for o in offences.split(",") if o in SCORE_NAMES]
                if sents != "all" and any(int(x) > len(t["sents"]) for x in sents.split(",")):
                    continue
                # a quiet over the whole text says only that its named scores should not fire anywhere
                judged = [c for c in SCORE_NAMES if runs.get(c) and (kind == "flag" or sents != "all" or c in named)]
                res = {c: judge(kind, sents, runs[c]) for c in judged}
                fired = [c for c in judged if res[c]]
                rows.append({"text": key, "kind": kind, "sents": sents, "offences": offences, "named": named,
                             "strength": strength(key, sents, label, role) if kind == "flag" else ("owner" if label.startswith("[owner") else "kept"),
                             "label": label, "fired": fired, "ran": judged,
                             "modules": sorted({common.MODULE_OF[c] for c in judged}),
                             "chance": {c: chance(sents, runs[c], len(t["sents"])) for c in judged} if kind == "flag" else {}})
    report(rows, coverage, labels)


STRONG = {"owner", "author", "accepted"}


def cover(universe, names):
    """Every smallest set of scores that has one score in each set of the universe."""
    need = [c for c in names if any(c in u for u in universe)]
    for k in range(1, len(need) + 1):
        sols = [set(s) for s in itertools.combinations(need, k) if all(u & set(s) for u in universe)]
        if sols:
            return need, k, sols
    return need, 0, [set()]


def report(rows, coverage, labels):
    print("## Scores run on each text with expectations (runs)\n")
    print("| Text | " + " | ".join(SCORE_NAMES) + " |")
    print("|---|" + "---|" * len(SCORE_NAMES))
    for key, cov in coverage.items():
        print(f"| {key} | " + " | ".join(str(cov.get(c, "")) for c in SCORE_NAMES) + " |")
    print("\n## Every expectation, and the scores that fire there in most of their runs\n")
    print("A flag's chance figure, after each score that meets it, is how often that score would meet a stretch of the same length elsewhere in the text.\n")
    print("| Text | Kind | Sentences | Written for | Strength | Modules run there | Scores that fire there (chance) |" + (" Label |" if labels else ""))
    print("|---|---|---|---|---|---|---|" + ("---|" if labels else ""))
    for r in rows:
        lab = f" {r['label'][:200]} |" if labels else ""
        ch = lambda c: f" ({r['chance'][c]:.0%})" if r["chance"].get(c) is not None else ""
        sents = r["sents"] if len(r["sents"]) < 30 else r["sents"][:27] + "..."
        print(f"| {r['text']} | {r['kind']} | {sents} | {r['offences'] if len(r['offences']) < 40 else 'several'} | {r['strength']} | "
              f"{len(r['modules'])} | {', '.join(c + ch(c) for c in r['fired']) or '-'} |{lab}")
    flags = [r for r in rows if r["kind"] == "flag"]
    quiets = [r for r in rows if r["kind"] == "quiet"]
    met = [r for r in flags if r["fired"]]
    by = lambda rs: collections.Counter(r["strength"] for r in rs)
    print(f"\n{len(flags)} flags, {len(met)} met by some score; {len(quiets)} quiets.\n")
    print("| Strength | Flags | Met by some score | No score of the one written for ran | Two or more modules ran |")
    print("|---|---|---|---|---|")
    for s in STRENGTHS:
        if by(flags)[s]:
            print(f"| {s} | {by(flags)[s]} | {by(met)[s]} | {by([r for r in flags if not any(c in r['ran'] for c in r['named'])])[s]} | {by([r for r in flags if len(r['modules']) > 1])[s]} |")
    print("\n## Each score against the record\n")
    print("Alone: no other score that ran there meets it, counted only where two or more modules ran. Chance: the flags it would meet if each were moved elsewhere in its text, summed.\n")
    print("| Score | Flags where it ran | Met | Met, owner/author/accepted | Expected by chance | Met where written for another score | Met alone | Met alone, owner/author/accepted | Quiets where it ran | Broken where named | Fires at a kept line written for another score |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for c in SCORE_NAMES:
        f_ran = [r for r in flags if c in r["ran"]]
        f_met = [r for r in flags if c in r["fired"]]
        alone = [r for r in f_met if r["fired"] == [c] and len(r["modules"]) > 1]
        other = [r for r in f_met if c not in r["named"]]
        exp = sum(r["chance"][c] for r in f_ran if r["chance"].get(c) is not None)
        q_ran = [r for r in quiets if c in r["ran"]]
        q_named = [r for r in quiets if c in r["fired"] and c in r["named"]]
        q_other = [r for r in quiets if c in r["fired"] and c not in r["named"]]
        print(f"| {c} | {len(f_ran)} | {len(f_met)} | {sum(r['strength'] in STRONG for r in f_met)} | {exp:.1f} | {len(other)} | {len(alone)} | "
              f"{sum(r['strength'] in STRONG for r in alone)} | {len(q_ran)} | {len(q_named)} | {len(q_other)} |")
    print("\n## Smallest sets of scores that meet every flag some score meets\n")
    for name, subset in (("every strength", met), ("owner, author and accepted", [r for r in met if r["strength"] in STRONG]),
                         ("every strength, meets at a chance of a half or more left out",
                          [dict(r, fired=f) for r in met for f in [[c for c in r["fired"] if (r["chance"].get(c) or 0) < 0.5]] if f])):
        universe = [frozenset(r["fired"]) for r in subset]
        need, k, sols = cover(universe, SCORE_NAMES)
        forced = [c for c in need if any(u == {c} for u in universe)]
        print(f"- {name}: {len(subset)} flags, met by {len(need)} scores between them; a smallest cover has {k} scores, and there are {len(sols)} such covers.")
        print(f"  - in every smallest cover: {', '.join(c for c in SCORE_NAMES if c in set.intersection(*sols))}")
        if len(sols) > 1:
            print(f"  - in some: {', '.join(c for c in SCORE_NAMES if c in set.union(*sols) - set.intersection(*sols))}")
        print(f"  - the only score to meet some flag: {', '.join(forced)}")
        print(f"  - meets only flags another score also meets: {', '.join(c for c in need if c not in forced) or 'none'}")
        print(f"  - meets none of these flags: {', '.join(c for c in SCORE_NAMES if c not in need)}")


if __name__ == "__main__":
    main()
