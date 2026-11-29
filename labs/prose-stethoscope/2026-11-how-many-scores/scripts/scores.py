#!/usr/bin/env python3
"""Each of the 23 scores by itself: how often it flags, how often it repeats itself, and how often it stands alone.
usage: scores.py [--root <label>=<dir> ...] [--sealed <single-pass private dir>] [--keep <score>,<score>,...]
Over the corpus's complete CV checks, for each of the 22 scores a check runs:
- flags a check: sentences at 4 or more in one run, the mean of the two runs;
- repeats: the Jaccard overlap of the sentences its two runs flag, and the share of one run's flags the other run also
  flags;
- alone: the share of its flags, run by run, at sentences no other score flags in another reply; a score of the same
  module counts only in the module's other run, since one reply scoring two columns at once is not two hearings; and
  the same share among the flags both its runs raise, where any other score's flag in any run counts.
Infantilization runs on no CV. For it the same figures come from the briefs on record: the lab's texts 030 and 031,
and the corpus's two checks of a brief outside the lab, where faults is the only other module run.
With --keep, the share of a CV check's flags the scores named raise, and the scores left out that raise most of the rest.
Last, flags per hundred sentences by kind of text, from the lab's runs in their shipped wording, for the rule that a
score only some kinds of text load does not share a module with scores other kinds load."""
import collections, itertools, json, os, re, sys, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
import expectations as E

FLAG = common.FLAG


def cv_table(checks):
    S = common.CV_SCORES
    flags = collections.Counter()
    jac_num, jac_den, back, back_den = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    alone, alone_den, alone2, alone2_den = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    sentences = 0
    for c in checks:
        keys, cols = common.table(c)
        sentences += len(keys)
        F = {s: [{k for k, v in zip(keys, run) if v >= FLAG} for run in cols[s]] for s in S}
        for s in S:
            a, b = F[s]
            flags[s] += (len(a) + len(b)) / 2
            jac_num[s] += len(a & b)
            jac_den[s] += len(a | b)
            back[s] += len(a & b) * 2
            back_den[s] += len(a) + len(b)
            for r in (0, 1):
                others = set()
                for t in S:
                    if t == s:
                        continue
                    if t[0] == s[0]:
                        others |= F[t][1 - r]
                    else:
                        others |= F[t][0] | F[t][1]
                alone[s] += len(F[s][r] - others)
                alone_den[s] += len(F[s][r])
            # a flag both runs raise: a same-module score's flag in either run sits in the other reply from one of the two
            both = a & b
            others = set().union(*(F[t][0] | F[t][1] for t in S if t != s))
            alone2[s] += len(both - others)
            alone2_den[s] += len(both)
    return S, len(checks), sentences, flags, jac_num, jac_den, back, back_den, alone, alone_den, alone2, alone2_den


def briefs():
    """Infantilization and faults on briefs: per text, each module's runs as {sentence: [scores]}."""
    texts = {}
    ts = E.texts([("lab", E.STUMBLE)])
    for tid in ("030", "031"):
        runs = E.cell_runs(ts[tid], False)
        texts[tid] = {c: runs[c] for c in ("infantilization", "total", "defensive", "glib", "explained-to", "lowered-standing")}
    tf = tarfile.open(common.ARCHIVE, "r:zst")
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for m in tf:
        if not m.isfile() or m.name.split("/")[1].endswith("-lab"):
            continue
        r = json.load(tf.extractfile(m))
        if r["module"] not in ("infantilization", "faults") or not r["complete"]:
            continue
        unit = m.name.split("/")[1]
        rows = common.rows(r["reply"], len(common.COLUMNS[r["module"]]))
        if rows is None:
            continue
        for i, c in enumerate(common.COLUMNS[r["module"]]):
            by[unit][c].append({k: v[i] for k, v in rows.items()})
    for unit, d in by.items():
        if "infantilization" in d:
            texts["brief " + unit] = dict(d)
    return texts


def main():
    args = sys.argv[1:]
    checks, _ = common.checks()
    S, n, sentences, flags, jn, jd, bk, bd, al, ad, al2, ad2 = cv_table(checks)
    print(f"## The 22 scores of a CV check, over {n} checks ({sentences} sentences)\n")
    print("| Score | Flags a check | Flags per 100 sentences | Overlap with own second run (Jaccard) | Share of one run's flags the other run raises | Flags no other score raises | Same, among flags both runs raise |")
    print("|---|---|---|---|---|---|---|")
    for s in S:
        print(f"| {s[1]} | {flags[s] / n:.2f} | {100 * flags[s] / sentences:.2f} | {jn[s] / max(jd[s], 1):.2f} | {bk[s] / max(bd[s], 1):.2f} | "
              f"{al[s] / max(ad[s], 1):.0%} | {al2[s] / max(ad2[s], 1):.0%} ({ad2[s]} sentences) |")

    if "--keep" in args:
        keep = args[args.index("--keep") + 1].split(",")
        total = sum(flags.values())
        kept = sum(v for s, v in flags.items() if s[1] in keep)
        print(f"\nThe {len(keep)} scores kept raise {kept / n:.2f} of the {total / n:.2f} flags a check raises ({kept / total:.1%}). "
              "Left out, by flags a check: " + ", ".join(f"{s[1]} {flags[s] / n:.2f}" for s in sorted(S, key=lambda s: -flags[s]) if s[1] not in keep) + ".")

    print("\n## Infantilization, on the briefs on record\n")
    print("| Text | Infantilization runs | Flags a run | Share of one run's flags another run raises | Share of its flags no faults score raises in any run | Faults runs |")
    print("|---|---|---|---|---|---|")
    for key, d in briefs().items():
        inf = d.get("infantilization", [])
        if not inf:
            continue
        fl = [{k for k, v in r.items() if v >= FLAG} for r in inf]
        pairs = list(itertools.combinations(fl, 2))
        back = sum(2 * len(a & b) for a, b in pairs) / max(sum(len(a) + len(b) for a, b in pairs), 1)
        faults = set()
        nf = 0
        for c in ("total", "defensive", "glib", "explained-to", "lowered-standing"):
            for r in d.get(c, []):
                faults |= {k for k, v in r.items() if v >= FLAG}
            nf = max(nf, len(d.get(c, [])))
        alone = sum(len(f - faults) for f in fl) / max(sum(len(f) for f in fl), 1)
        name = key if not key.startswith("brief ") else "a brief outside the lab, " + ("before" if nf else "after") + " its labels were struck"
        print(f"| {name} | {len(inf)} | {sum(map(len, fl)) / len(fl):.1f} | {back:.2f} | {alone:.0%} | {nf} |")

    print("\n## The labels of urgency on the brief outside the lab, which its author struck\n")
    print("Each sentence of the version before that holds one of the label words the reader-stumble-scores lab names, with the")
    print("scores of each run; faults' cell gives its five scores, or nothing where the reply has no row.\n")
    print("| Paragraph.sentence | Label | infantilization, by run | faults, by run |\n|---|---|---|---|")
    tf = tarfile.open(common.ARCHIVE, "r:zst")
    units = collections.defaultdict(list)
    for m in tf:
        if m.isfile() and not m.name.split("/")[1].endswith("-lab"):
            units[m.name.rsplit("/", 1)[0]].append(m)
    for unit, ms in sorted(units.items()):
        calls = [json.load(tf.extractfile(m)) for m in sorted(ms, key=lambda m: m.name)]
        mods = collections.Counter(c["module"] for c in calls)
        if not (mods["infantilization"] and mods["faults"]):
            continue
        prompt = next(c["prompt"] for c in calls if c["module"] == "infantilization")
        for p, x in re.findall(r"^\[P(\d+)\] (.*)$", prompt, re.M):
            for si, s in enumerate(common.SPLIT.split(x), 1):
                label = re.findall(r"IMPORTANT|Important Boundaries|Critical Understanding|Critical", s)
                if not label:
                    continue
                cell = lambda mod: ", ".join(str(r.get((int(p), si), "-")) for r in
                                             (common.rows(c["reply"], len(common.COLUMNS[mod])) for c in calls if c["module"] == mod) if r is not None)
                print(f"| {p}.{si} | {label[0]} | {cell('infantilization')} | {cell('faults')} |")

    print("\n## Flags per 100 sentences, by kind of text, in the shipped wordings\n")
    roots = [("lab", E.STUMBLE)]
    for i, a in enumerate(args):
        if a == "--root":
            label, d = args[i + 1].split("=", 1)
            roots.append((label, d))
    sealed = args[args.index("--sealed") + 1] if "--sealed" in args else None
    ts = E.texts(roots)
    keys = {(label, tid): key for key, t in ts.items() for label, _, tid in t["roots"]}
    extra = E.sealed_runs(sealed, keys) if sealed else {}
    kind_of = lambda key, t: ("CV, lab" if key.startswith("cv:") else "brief" if key in ("030", "031") else
                              "constructed" if "constructed for this lab" in t["meta"].get("role", [""])[0] else "essay or chapter")
    rate = collections.defaultdict(lambda: [0.0, 0])
    for key, t in ts.items():
        runs = E.cell_runs(t, False)
        for c, rs in extra.get(key, {}).items():
            runs[c].extend(rs)
        for c, rs in runs.items():
            if rs:
                k = kind_of(key, t)
                rate[(k, c)][0] += sum(sum(1 for v in r.values() if v >= FLAG) for r in rs) / len(rs)
                rate[(k, c)][1] += len(t["sents"])
    for s in S:
        rate[("CV, corpus", s[1])] = [flags[s], sentences]
    kinds = ["CV, corpus", "CV, lab", "essay or chapter", "brief", "constructed"]
    print("| Score | " + " | ".join(kinds) + " |\n|---|" + "---|" * len(kinds))
    for _, c in common.SCORES:
        print(f"| {c} | " + " | ".join(f"{100 * rate[(k, c)][0] / rate[(k, c)][1]:.1f} ({rate[(k, c)][1]})" if rate[(k, c)][1] else "" for k in kinds) + " |")
    print("\nIn brackets, the sentences the figure is over.")


if __name__ == "__main__":
    main()
