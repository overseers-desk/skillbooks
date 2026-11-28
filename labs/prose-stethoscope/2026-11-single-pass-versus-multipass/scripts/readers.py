#!/usr/bin/env python3
"""Set the reader that receives the plugin's start-up text beside the reader that does not, module by module.
usage: readers.py <clean-runs-dir> <materials-dir> --cells <root> ... [--lines]
The first reader is the runs on record in the lab's cells under the roots given; the second is arrange.py's
separate calls made with --mode clean. For each lab text and module the same number of runs of each is taken.
Per module, over its texts: expectations met by strength and quiets broken, by the rule of the lab's tally.py;
flags a run; and the flags two runs have in common, within each reader and between them. For a module of
several scores a second table gives flags a run score by score. --lines also prints each expectation of a
text of the lab's own that the two readers meet differently."""
import collections, glob, json, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare


def common(pairs, m):
    x = y = 0
    for a, b in pairs:
        fa, fb = compare.flags(a, m), compare.flags(b, m)
        x += 2 * len(fa & fb)
        y += len(fa) + len(fb)
    return x, y


if __name__ == "__main__":
    runs_dir, mat_dir = sys.argv[1], sys.argv[2]
    rest = sys.argv[sys.argv.index("--cells") + 1:]
    roots = [a for a in rest if not a.startswith("--")]
    tot = collections.defaultdict(lambda: {"with": [collections.Counter(), collections.Counter(), [0, 0]], "without": [collections.Counter(), collections.Counter(), [0, 0]],
                                           "flags": {"with": 0.0, "without": 0.0}, "sum": {"with": 0.0, "without": 0.0}, "texts": 0, "runs": 0,
                                           "agree": collections.defaultdict(lambda: [0, 0]), "by": collections.defaultdict(lambda: {"with": 0.0, "without": 0.0})})
    lines = []
    for path in sorted(glob.glob(f"{mat_dir}/*.json")):
        material = json.load(open(path))
        if not material["source"].startswith("lab "):
            continue
        mid = os.path.splitext(os.path.basename(path))[0]
        rec = compare.cells(material, roots)
        got = compare.load(runs_dir, mid, material, None, [], "clean").get("separate", [])
        for m, v in material["modules"].items():
            a = [{"mods": {m: rows}} for rows in rec.get(m, [])]
            b = [{"mods": {m: r["mods"][m]}} for r in got if m in r["mods"]]
            n = min(len(a), len(b))
            if not n:
                continue
            a, b = a[:n], b[:n]
            t = tot[m]
            t["texts"] += 1
            t["runs"] += n
            for name, runs in (("with", a), ("without", b)):
                met, total, quiet = compare.expectations(material, runs, [m])
                t[name][0].update(met)
                t[name][1].update(total)
                t[name][2][0] += quiet[0]
                t[name][2][1] += quiet[1]
                t["flags"][name] += statistics.mean(len(compare.flags(r, m)) for r in runs)
                t["sum"][name] += statistics.mean(compare.total(r, m) for r in runs)
                for i, c in enumerate(v["columns"]):
                    t["by"][c][name] += statistics.mean(sum(1 for k, j in compare.flags(r, m) if j == i) for r in runs)
            for key, pairs in (("with", [(a[i], a[j]) for i in range(n) for j in range(i + 1, n)]),
                               ("without", [(b[i], b[j]) for i in range(n) for j in range(i + 1, n)]),
                               ("between", [(x, y) for x in a for y in b])):
                x, y = common(pairs, m)
                t["agree"][key][0] += x
                t["agree"][key][1] += y
            if "--lines" in sys.argv and not mid.startswith("own"):
                for kind in ("flag", "quiet"):
                    for line in material["expectations"].get(kind, []):
                        one = dict(material, expectations={kind: [line]})
                        ra, rb = compare.expectations(one, a, [m]), compare.expectations(one, b, [m])
                        hit = lambda r: sum(r[0].values()) if kind == "flag" else r[2][0]
                        if (sum(ra[1].values()) or ra[2][1]) and hit(ra) != hit(rb):
                            lines.append(f"- {mid}, {m}, {kind} {line[:150]}: with {hit(ra)}, without {hit(rb)}")
    print("| Module | Texts | Flags met with the start-up text, by strength | without it | Quiets broken with | without | Flags a run, over the texts: with | without | Sum of scores: with | without | Flags two runs have in common: with | without | one of each |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for m, t in tot.items():
        sh = lambda k: compare.shown(*t[k])
        ag = lambda k: f"{t['agree'][k][0] / t['agree'][k][1]:.0%}" if t["agree"][k][1] else ""
        print(f"| {m} | {t['texts']} | {sh('with')[0]} | {sh('without')[0]} | {sh('with')[1]} | {sh('without')[1]} | {t['flags']['with']:.1f} | {t['flags']['without']:.1f} | "
              f"{t['sum']['with']:.0f} | {t['sum']['without']:.0f} | {ag('with')} | {ag('without')} | {ag('between')} |")
    print("\n| Module | Score | Flags a run, over the texts: with | without |")
    print("|---|---|---|---|")
    for m, t in tot.items():
        if len(t["by"]) > 1:
            for c, v in t["by"].items():
                print(f"| {m} | {c} | {v['with']:.1f} | {v['without']:.1f} |")
    if lines:
        print("\nExpectations the two readers meet differently:\n\n" + "\n".join(lines))
