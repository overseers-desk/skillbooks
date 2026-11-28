#!/usr/bin/env python3
"""Set the arrangements of each text beside one another: scores, flags, expectations met, tokens and cost.
usage: compare.py <runs-dir> <materials-dir> [--separate <archive>] [--cells <root> ...] [--mode clean|primed]
The runs are arrange.py's. Under --mode primed the separate arrangement can come from calls already on record:
with --separate, a corpus text's own listen is read from that archive; with --cells, a lab text's runs are
read from the cells under those roots, counting only runs made with the prompt the material holds."""
import collections, glob, json, os, re, statistics, sys, tarfile

args = sys.argv[1:]
runs_dir, mat_dir = args[0], args[1]
archive = args[args.index("--separate") + 1] if "--separate" in args else None
roots = []
if "--cells" in args:
    for a in args[args.index("--cells") + 1:]:
        if a.startswith("--"):
            break
        roots.append(a)
mode = args[args.index("--mode") + 1] if "--mode" in args else "primed"
FLAG = 4


def recorded(material):
    """The separate calls a corpus text's own listen made: one run file's worth of rows for each of its runs."""
    unit = material["source"].split(" ", 1)[1]
    by = collections.defaultdict(list)
    with tarfile.open(archive, "r:zst") as tf:
        for m in sorted((m for m in tf if m.isfile() and m.name.startswith(unit + "/")), key=lambda m: m.name):
            r = json.load(tf.extractfile(m))
            rows = {}
            for p, s, sc, _ in re.findall(r"^\s*P?(\d+)\.(\d+)\t([\d ,]+)\t(.*)$", r["reply"], re.M):
                rows[f"{int(p)}.{int(s)}"] = [int(x) for x in re.findall(r"\d", sc)][:len(r["criteria"])]
            u = r["usage"]
            by[r["module"]].append({"rows": rows, "tin": sum(u[k] or 0 for k in u if k != "output_tokens"), "tout": u["output_tokens"] or 0, "cost": None})
    return by


def cells(material):
    """A lab text's recorded runs, module by module, as {module: [{sentence: [scores]}, ...]}."""
    back = {str(v): k for k, v in material["where"].items()}
    text = material["source"].split()[-1]
    by = {}
    for m, pf in material.get("cells", {}).items():
        for root in roots:
            path = f"{root}/runs/{pf}/claude-opus-5-5+{text}.json"
            if not os.path.exists(path):
                continue
            for b in json.load(open(path))["batches"]:
                if b["assembled_prompt"] == material["modules"][m]["prompt"] and not b.get("overrides"):
                    by.setdefault(m, []).extend({back[k]: v["s"] for k, v in r["rows"].items() if k in back} for r in b["runs"] if r["valid"])
    return by


def load(mid, material):
    """{arrangement: [run, ...]}, a run being {module: {sentence: [scores]}} with its tokens and cost."""
    out = {}
    files = collections.defaultdict(list)
    for f in glob.glob(f"{runs_dir}/{mid}__*__{mode}__r*.json"):
        d = json.load(open(f))
        if d["complete"]:
            files[(d["arrangement"], d["run"])].append(d)
    for (arr, r), ds in sorted(files.items()):
        run = {"mods": collections.defaultdict(dict), "tin": 0, "tout": 0, "cost": 0.0, "misfit": 0, "calls": len(ds)}
        for d in ds:
            for k, row in d["rows"].items():
                for m, sc in row.items():
                    run["mods"][m][k] = sc
            u = d.get("usage") or {}
            run["tin"] += sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            run["tout"] += u.get("output_tokens") or 0
            run["cost"] += d.get("cost") or 0
            run["misfit"] += d["misfit_rows"]
            run["covered"] = run.get("covered", []) + d["modules"]
        out.setdefault(arr, []).append(run)
    if archive and material["source"].startswith("corpus ") and mode == "primed":
        by = recorded(material)
        n = min(len(v) for v in by.values())
        out["separate"] = [{"mods": {m: by[m][i]["rows"] for m in by}, "tin": sum(by[m][i]["tin"] for m in by),
                            "tout": sum(by[m][i]["tout"] for m in by), "cost": None, "misfit": 0, "calls": len(by),
                            "covered": list(by)} for i in range(n)]
    if roots and material["source"].startswith("lab ") and mode == "primed":
        by = cells(material)
        if by:
            n = min(len(v) for v in by.values())
            out["separate"] = [{"mods": {m: by[m][i] for m in by}, "tin": 0, "tout": 0, "cost": None, "misfit": 0,
                                "calls": len(by), "covered": list(by)} for i in range(n)]
    return out


def whole(arr, runs, sep):
    """An authors run covers only the modules it holds; flow and faults come from the separate run of the same number."""
    if arr != "authors" or not sep:
        return runs
    done = []
    for i, r in enumerate(runs):
        s = sep[i % len(sep)]
        mods = dict(r["mods"])
        for m in ("flow", "faults"):
            if m in s["mods"]:
                mods[m] = s["mods"][m]
        done.append(dict(r, mods=mods))
    return done


def flags(run, m):
    return {(k, i) for k, sc in run["mods"].get(m, {}).items() for i, x in enumerate(sc) if x >= FLAG}


def total(run, m):
    return sum(sum(sc) for sc in run["mods"].get(m, {}).values())


def agree(a, b, m):
    fa, fb = flags(a, m), flags(b, m)
    return (2 * len(fa & fb), len(fa) + len(fb))


def expectations(material, runs, modules):
    """Flags met and quiets broken by the rule of the reader-stumble-scores lab's tally.py."""
    where = material.get("where") or {}
    cols = [(m, i, c) for m in modules for i, c in enumerate(material["modules"][m]["columns"])]
    rows = []
    for r in runs:
        d = {}
        for m in modules:
            for k, sc in r["mods"].get(m, {}).items():
                if k in where:
                    d.setdefault(str(where[k]), {})[m] = sc
        rows.append(d)
    met, tot, quiet = collections.Counter(), collections.Counter(), [0, 0]
    for kind in ("flag", "quiet"):
        for line in material.get("expectations", {}).get(kind, []):
            offences, sents, label = line.split(" ", 2)
            use = [(m, i) for m, i, c in cols if offences == "any" or c in offences.split(",")]
            if not use or not rows:
                continue
            hot = lambda r, k: k in r and any(r[k].get(m, [0] * 9)[i] >= FLAG for m, i in use if m in r[k])
            listed = lambda r: list(r) if sents == "all" else sents.split(",")
            if kind == "flag":
                won = sum(any(hot(r, k) for k in listed(r)) for r in rows) * 2 > len(rows)
                src = (re.match(r"\[(\w+)", label) or re.search(r"\[(\w+)\]", label))
                src = src.group(1) if src else "unmarked"
                tot[src] += 1
                met[src] += won
            else:
                places = {k for r in rows for k in listed(r) if k.lstrip("-").isdigit()}
                near = lambda r, k: any(hot(r, n) for n in (str(int(k) - 1), k, str(int(k) + 1)) if n in places)
                quiet[0] += any(sum(near(r, k) for r in rows) * 2 > len(rows) for k in places)
                quiet[1] += 1
    return ", ".join(f"{s} {met[s]}/{tot[s]}" for s in tot) or "none set", f"{quiet[0]}/{quiet[1]}"


if __name__ == "__main__":
    sums = collections.defaultdict(lambda: collections.defaultdict(list))   # module -> arrangement -> [per-text mean total]
    agr = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    cost = collections.defaultdict(list)
    print("| Text | Arrangement | Runs | Calls a run | Flags met, by source | Quiets broken | Rows at 4+ a run | Misfit rows | Tokens in / out a run | Cost a run |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for path in sorted(glob.glob(f"{mat_dir}/*.json")):
        mid = os.path.splitext(os.path.basename(path))[0]
        material = json.load(open(path))
        got = load(mid, material)
        sep = got.get("separate")
        for arr in ("separate", "authors", "one"):
            if arr not in got:
                continue
            runs = whole(arr, got[arr], sep)
            modules = [m for m in material["modules"] if any(m in r["mods"] or m in r.get("covered", []) for r in runs)]
            fl, qu = expectations(material, runs, modules)
            per = " ".join(str(len({k for m in modules for k, _ in flags(r, m)})) for r in runs)
            raw = got[arr]
            tin, tout = statistics.mean(r["tin"] for r in raw), statistics.mean(r["tout"] for r in raw)
            c = [r["cost"] for r in raw if r["cost"]]
            print(f"| {mid} | {arr} | {len(runs)} | {raw[0]['calls']} | {fl} | {qu} | {per} | {sum(r['misfit'] for r in raw)} | {tin:,.0f} / {tout:,.0f} | {'$%.2f' % statistics.mean(c) if c else ''} |")
            cost[(mid[:2], arr)].append((tin, tout, statistics.mean(c) if c else None))
            for m in modules:
                sums[m][arr].append((mid, statistics.mean(total(r, m) for r in runs), [total(r, m) for r in runs]))
            if sep:
                for m in modules:
                    pairs = [(a, b) for a in runs for b in sep] if arr != "separate" else [(sep[i], sep[j]) for i in range(len(sep)) for j in range(i + 1, len(sep))]
                    for a, b in pairs:
                        x, y = agree(a, b, m)
                        agr[m][arr][0] += x
                        agr[m][arr][1] += y
    print("\n| Module | Sum of scores a text: separate | authors | one | Texts where authors is lower / higher than separate by more than the two separate runs differ | the same for one | Flag agreement with a separate run: separate | authors | one |")
    print("|---|---|---|---|---|---|---|---|---|")
    for m in sums:
        cell = lambda arr: f"{statistics.mean(x[1] for x in sums[m][arr]):.1f}" if sums[m].get(arr) else ""
        def moved(arr):
            base = {mid: (mean, runs) for mid, mean, runs in sums[m].get("separate", [])}
            lo = hi = n = 0
            for mid, mean, _ in sums[m].get(arr, []):
                if mid in base:
                    n += 1
                    spread = max(base[mid][1]) - min(base[mid][1])
                    lo += mean < base[mid][0] - spread
                    hi += mean > base[mid][0] + spread
            return f"{lo} / {hi} of {n}" if n else ""
        ag = lambda arr: f"{agr[m][arr][0] / agr[m][arr][1]:.0%}" if agr[m][arr][1] else ""
        print(f"| {m} | {cell('separate')} | {cell('authors')} | {cell('one')} | {moved('authors')} | {moved('one')} | {ag('separate')} | {ag('authors')} | {ag('one')} |")
