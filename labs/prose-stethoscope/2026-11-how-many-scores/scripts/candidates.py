#!/usr/bin/env python3
"""Tests 1 to 23 of the README: build the material files the single-pass lab's arrange.py runs, and judge the
sealed runs against the sealed controls.
usage: candidates.py build --root cv=<CV root> --root essay=<essay root>
       candidates.py judge --root cv=<CV root> --root essay=<essay root> [--test N] [--first-rule]
build writes private/calls/materials/<id>.json, one module each, its prompt filled by the skill's own template()
from a module file, the text block of the control's material and the text's front matter, so that a candidate's
prompt differs from its control's only by the module file; it first checks that the shipped file filled the same
way gives the control's prompt byte for byte. A material named ctl-<base>-<module> holds a shipped module's prompt
and adds runs to the control on record. judge reads private/calls/runs and the single-pass lab's private/runs-clean,
each reply parsed again by arrange.parse. Tests 3 and 5 to 21 are judged by the second rule, three measures against
the control's own spread between pairs of runs, on the runs each verdict was given on; --first-rule prints test 5 by
the rule it was first run under, every flag kept, on the runs made before the change. Tests 1, 2 and 4 are judged at
each expectation by the rule of tally.py, through expectations.py. Tests 22 and 23 print run-lines: the runs scoring
4 or more at each recorded line, summed. It prints counts, score names and sentence numbers, never a label or a reason."""
import collections, glob, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, expectations as E

LAB = common.LAB
SINGLE = os.path.join(common.LABS, "2026-11-single-pass-versus-multipass")
sys.path.insert(0, os.path.join(SINGLE, "scripts"))
sys.path.insert(0, common.SKILL)
import arrange, stethoscope  # noqa: E402
run = E.run
CAND = os.path.join(LAB, "candidates")
METHOD = "/usr/local/src/aesop/career-hire/modules"  # restate and grain, the job-application method's modules
OUT = os.path.join(LAB, "private", "calls")
CONTROL = os.path.join(SINGLE, "private", "runs-clean")
CONTROL_MAT = os.path.join(SINGLE, "private", "materials")

ESSAYS = ["essay001", "essay004", "essay015", "essay016"]
CVS = ["own101", "own102", "own104"]
FAULTS_ONLY = ["faults013", "faults014", "faults017", "faults019"] + [f"faults0{n}" for n in range(21, 27)]
FRAME_TEXTS = ["027", "028", "029"]
BRIEFS = ["faults030", "faults031"]
HEIGHT_FACT = ("The reader should not come away concluding that the author stands below their own subject: that as they write they are "
               "still finding it out, guessing at it, or taking it from others, where the reader expects them to know it for themselves.")
OTHER = {"cv103": ("cv", "103"), "chap021": ("essay", "021"), "chap022": ("essay", "022"), "chap023": ("essay", "023")}  # texts with no sealed runs on record
FOOT = ["cv103", "chap021", "chap022", "chap023"]
FLOW7 = ["forgotten-beat", "unanchored-reference", "missing-link", "repetition", "contradiction", "register-shift", "long-dependency"]
FAULTSX = ["total", "defensive", "glib", "explained-to"]
MNCF = f"{CAND}/must-not-conclude-frame/must-not-conclude.md"

# test: [(material id, base control material or lab text id, module file, facts to set)]
SPEC = {
    5: [(f"t5-flow3-{b}", b, f"{CAND}/flow-three/flow.md", {}) for b in ESSAYS + CVS]
       + [(f"t5-flow5-{b}", b, f"{CAND}/flow-five/flow.md", {}) for b in ESSAYS + CVS]
       + [(f"t5-faults3-{b}", b, f"{CAND}/faults-three/faults.md", {}) for b in ESSAYS + FAULTS_ONLY + CVS]
       + [(f"ctl-{b}-flow", b, "flow", {}) for b in ESSAYS + CVS]
       + [(f"ctl-{b}-faults", b, "faults", {}) for b in ESSAYS + FAULTS_ONLY + CVS],
    6: [(f"t6-impression-{b}", b, f"{CAND}/impression/impression.md", {}) for b in CVS]
       + [(f"ctl-{b}-{m}", b, m, {}) for b in CVS for m in ("level", "must-not-conclude")],
    3: [(f"t3-frame-{t}", t, "frame", {}) for t in FRAME_TEXTS]
       + [(f"t3-mncf-{t}", t, MNCF, {"must-not-conclude": ""}) for t in FRAME_TEXTS]
       + [("t3-frame-own101", "own101", "frame", {"frame": "taken-for"}), ("t3-mncf-own101", "own101", MNCF, {"frame": "taken-for"})],
    1: [(f"t1-restate-{b}", b, f"{METHOD}/restate.md", {}) for b in ("essay016", "essay001", "essay015")],
    2: [(f"t2-grain-{b}", b, f"{METHOD}/grain.md", {}) for b in ("faults013", "faults014")],
    4: [("ctl-own101-work", "own101", "work", {})],  # test 4's flow runs on 001 and 004 are ctl-essay001-flow and ctl-essay004-flow
    7: [(f"t7-flow7-{b}", b, f"{CAND}/flow-seven/flow.md", {}) for b in ESSAYS + CVS],
    8: [(f"t8-faultsx-{b}", b, f"{CAND}/faults-swap/faults.md", {}) for b in ESSAYS + FAULTS_ONLY + BRIEFS + CVS]
       + [(f"ctl-{b}-faults", b, "faults", {}) for b in BRIEFS],
    9: [(f"t9-conlevel-{b}", b, f"{CAND}/conclusions-level/must-not-conclude.md", {}) for b in CVS],
    10: [(f"t10-conall-{b}", b, f"{CAND}/conclusions-all/must-not-conclude.md", {}) for b in CVS]
        + [(f"ctl-{b}-learning-path", b, "learning-path", {}) for b in CVS],
    22: [(f"t22-w{n}-{b}", b, f"{CAND}/whole-{n}/impression.md", {}) for n in (1, 2, 3) if os.path.exists(f"{CAND}/whole-{n}/impression.md") for b in CVS]
        + [(f"ctl-{b}-{m}", b, m, {}) for b in ESSAYS + FOOT for m in ("height",)] + [(f"ctl-{b}-work", b, "work", {}) for b in CVS],
    23: [(f"t23-wsel-{b}", b, f"{CAND}/whole-selection/selection.md", {}) for b in CVS],
    21: [(f"t21-flowm-{b}", b, f"{CAND}/flow-merged/flow.md", {}) for b in ESSAYS + CVS],
    18: [(f"t18-stance-{b}", b, f"{CAND}/stance/stance.md", {}) for b in CVS],
    19: [(f"t19-selection-{b}", b, f"{CAND}/selection/selection.md", {}) for b in CVS],
    20: [(f"t20-plain-{b}", b, f"{CAND}/stance-plain/stance-plain.md", {}) for b in ESSAYS + FOOT],
    16: [(f"t16-chosen-{b}", b, f"{CAND}/chosen/chosen.md", {}) for b in CVS],
    17: [(f"t17-footing-{b}", b, f"{CAND}/footing/footing.md", {}) for b in FOOT]
        + [(f"ctl-{b}-{m}", b, m, {}) for b in FOOT for m in ("height", "learning-path")],
    14: [(f"t14-standing-{b}", b, f"{CAND}/standing/standing.md", {}) for b in CVS],
    15: [(f"t15-footing-{b}", b, f"{CAND}/footing/footing.md", {}) for b in ESSAYS + CVS]
        + [(f"ctl-{b}-height", b, "height", {}) for b in CVS],
    13: [(f"t13-author-{b}", b, f"{CAND}/author/author.md", {}) for b in CVS]
        + [(f"t13-frame-{b}", b, "frame", {"frame": "taken-for"}) for b in ("own102", "own104")],
    12: [(f"t12-selection-{b}", b, f"{CAND}/selection-lp/selection.md", {}) for b in CVS]
        + [(f"ctl-{b}-work", b, "work", {}) for b in ("own102", "own104")],
    11: [(f"t11-conheight-{b}", b, "must-not-conclude", {"must-not-conclude": HEIGHT_FACT}) for b in ESSAYS]
        + [(f"ctl-{b}-height", b, "height", {}) for b in ESSAYS],
}
FIRST_RULE_RUNS = {"own": 2, "": 3}  # runs a cell of test 5 before the rule changed: two on the CVs, three elsewhere


def roots(args):
    rs = [("lab", E.STUMBLE)] + [tuple(args[i + 1].split("=", 1)) for i, a in enumerate(args) if a == "--root"]
    return rs, dict(rs)


def fill(module, facts, text):
    name, cols, body = stethoscope.template(module)
    for k, v in facts.items():
        body = body.replace("{" + k + "}", v)
    left = sorted(set(re.findall(r"\{([a-z][a-z-]*)\}", body)) - {"text"})
    if left:
        sys.exit(f"{module}: no value for {', '.join(left)}")
    return name, cols, body.replace("{text}", text)


def base(b, rootd):
    """The control material, text block, sentence numbering, text id and root label of a base: a control material or a lab text."""
    path = f"{CONTROL_MAT}/{b}.json"
    if os.path.exists(path):
        m = json.load(open(path))
        tid, label = m["source"].split()[-1], "cv" if b.startswith("own") else "lab"
        text = arrange.parts(next(iter(m["modules"].values()))["prompt"])["text"]
        return m, text, m["where"], tid, label
    label, tid = OTHER.get(b, ("lab", b))
    run.DATA = rootd[label]
    text = "\n\n".join(f"[P{n}] {x}" for n, x in enumerate(run.paragraphs(tid), 1))
    where, k = {}, 0
    for pi, x in enumerate(run.paragraphs(tid), 1):
        for si, _ in enumerate(run.SPLIT.split(x), 1):
            k += 1
            where[f"{pi}.{si}"] = k
    return None, text, where, tid, label


def build(args):
    _, rootd = roots(args)
    os.makedirs(f"{OUT}/materials", exist_ok=True)
    for test, items in SPEC.items():
        for mid, b, module, extra in items:
            m, text, where, tid, label = base(b, rootd)
            meta = run.load(f"{rootd[label]}/texts/{tid}.md")[0]
            facts = {k: x[0] for k, x in meta.items() if k not in run.NOT_SLOTS}
            facts.setdefault("reader", "")
            if m:  # the shipped modules, filled this way, must give the control's prompts exactly
                for n, v in m["modules"].items():
                    assert fill(n, facts, text)[2] == v["prompt"], f"{b} {n}: the template does not give the control's prompt"
            for k, v in extra.items():
                facts[k] = facts[v] if v in facts else v
            name, cols, prompt = fill(module, facts, text)
            if mid.startswith("ctl-") and m:  # a base with no control material has no prompt on record to match
                assert prompt == m["modules"][name]["prompt"], f"{mid}: not the control's prompt"
            json.dump({"source": f"lab text {tid}", "root": label, "test": test, "base": b, "module_file": os.path.relpath(module, LAB) if module.startswith(LAB) else module,
                       "modules": {name: {"columns": cols, "prompt": prompt}}, "where": where},
                      open(f"{OUT}/materials/{mid}.json", "w"), indent=1, ensure_ascii=False)
            print(test, mid, name, cols, len(prompt))


def replies(folder, mid, module, mat, upto=None, skip=None):
    """[{score: {sentence number: score}}] for each complete run of one module on one material, in run order."""
    out = []
    files = glob.glob(f"{folder}/{mid}__separate__{module}__clean__r*.json")
    for f in sorted(files, key=lambda f: int(re.search(r"__r(\d+)\.json$", f).group(1))):
        d = json.load(open(f))
        if not d["complete"] or (upto and d["run"] > upto) or d["run"] == skip:
            continue
        rows = arrange.parse(d["result"], mat, [module])[0]
        cols = mat["modules"][module]["columns"]
        out.append({c: {mat["where"][k]: v[module][i] for k, v in rows.items() if k in mat["where"]} for i, c in enumerate(cols)})
    return out


def runs_of(arr, score):
    return [r[score] for r in arr]


TEXTS, KEYS, MATS, CMATS = {}, {}, {}, {}


def load(args):
    """The texts with their merged expectations, and the material files of the candidates and of the controls."""
    rs, _ = roots(args)
    TEXTS.update(E.texts(rs))
    KEYS.update({(label, tid): key for key, t in TEXTS.items() for label, _, tid in t["roots"]})
    MATS.update({os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(f"{OUT}/materials/*.json")})
    CMATS.update({os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(f"{CONTROL_MAT}/*.json")})


def text_key(b):
    m = CMATS.get(b)
    return KEYS[("cv" if b.startswith("own") else "lab", m["source"].split()[-1])] if m else KEYS[OTHER.get(b, ("lab", b))]


def candidate(mid, upto=None):
    mat = MATS[mid]
    return replies(f"{OUT}/runs", mid, next(iter(mat["modules"])), mat, upto)


SLIPPED = {("own102", "level"): 2}  # a run on record that slipped in form, a table where the TSV belongs, rerun here


def control(b, module, n=None):
    """The shipped module's sealed runs on a base: those on record but one that slipped, then the ones added here; the first n."""
    runs = replies(CONTROL, b, module, CMATS[b], skip=SLIPPED.get((b, module))) if b in CMATS else []
    if f"ctl-{b}-{module}" in MATS:
        runs += candidate(f"ctl-{b}-{module}")
    return runs[:n] if n else runs


def lines(k):
    """A text's objections of strength owner, author or accepted, its kept lines (quiets at named sentences on a text the
    author wrote) and its constructed flags and quiets, each a set of sentence lists, so a line written twice counts once."""
    t = TEXTS[k]
    role = t["meta"].get("role", [""])[0]
    made = "constructed for this lab" in role
    out = {"strong": set(), "kept": set(), "made-flag": set(), "made-quiet": set()}
    for kind in ("flag", "quiet"):
        for line in t["meta"].get(kind, []):
            offences, sents, label = line.split(" ", 2)
            if sents == "all" or any(int(x) > len(t["sents"]) for x in sents.split(",")):
                continue
            if kind == "flag":
                s = E.strength(k, sents, label, role)
                if s in E.STRONG:
                    out["strong"].add(sents)
                elif s == "constructed":
                    out["made-flag"].add(sents)
            else:
                out["made-quiet" if made else "kept"].add(sents)
    return out


def expect(k, arr, scores, kinds=("flag", "quiet")):
    """{(kind, sentences, strength, offences): {score: met or broken}} at every expectation of the text, for the scores given."""
    t = TEXTS[k]
    role = t["meta"].get("role", [""])[0]
    out = {}
    for kind in kinds:
        for line in t["meta"].get(kind, []):
            offences, sents, label = line.split(" ", 2)
            if sents != "all" and any(int(x) > len(t["sents"]) for x in sents.split(",")):
                continue
            s = E.strength(k, sents, label, role) if kind == "flag" else ("owner" if label.startswith("[owner") else "kept")
            res = {}
            for c in scores:
                if kind == "quiet" and sents == "all" and c not in offences.split(",") and offences != "any":
                    continue  # a quiet over a whole text says only that its named scores should not fire
                res[c] = E.judge(kind, sents, runs_of(arr, c)) if arr else None
            out[(kind, sents, s, offences)] = res
    return out


def per_run(arr, score, cut=common.FLAG):
    return statistics.mean(sum(v >= cut for v in r[score].values()) for r in arr) if arr else 0.0


def hits(arr, score, sents, cut=common.FLAG):
    """Runs that score cut or more at one of a set of sentences."""
    return sum(any(r[score].get(int(k), 0) >= cut for k in sents.split(",")) for r in arr)


def written_for(k, score):
    """[(sentences, strengths)] of a text's flags written for a score; a line written twice is one, with both strengths."""
    t = TEXTS[k]
    role = t["meta"].get("role", [""])[0]
    out = {}
    for line in t["meta"].get("flag", []):
        offences, sents, label = line.split(" ", 2)
        if score in offences.split(",") and all(int(x) <= len(t["sents"]) for x in sents.split(",")):
            out.setdefault(sents, set()).add(E.strength(k, sents, label, role))
    return sorted(out.items(), key=lambda x: int(x[0].split(",")[0]))


def strong_for(k, score):
    return [s for s, st in written_for(k, score) if st & set(E.STRONG)]


def runlines(sets, score, which, cut=common.FLAG):
    """(runs scoring cut or more at a line, run-lines counted), summed over texts and the lines which(text) names."""
    return sum(hits(arr, score, s, cut) for k, arr in sets for s in which(k)), sum(len(arr) * len(which(k)) for k, arr in sets)


def share(h_n):
    h, n = h_n
    return f"{h} of {n}" + (f", {h / n:.0%}" if n else "")


def place(key, sents):
    return f"{key}:{sents}" if len(sents) < 20 else f"{key}:{sents.split(',')[0]}-{sents.split(',')[-1]}"


# ---- the second rule: three measures, and the control's spread between pairs of its runs

PAIRINGS = (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))
MEASURES = ("flags a run", "objections met", "kept lines scored")


def measure(sets, score, which=("strong", "kept")):
    """Flags a run, then for each kind of line the share of runs scoring it, summed over its lines and over the texts."""
    out = [0.0] * (1 + len(which))
    for k, arr in sets:
        ls = lines(k)
        out[0] += per_run(arr, score)
        for j, w in enumerate(which, 1):
            out[j] += sum(hits(arr, score, s) for s in ls[w]) / len(arr)
    return out


def spread(sets, score, which=("strong", "kept")):
    """The absolute difference between two pairs of the control's four runs on each measure, averaged over the three pairings."""
    assert all(len(arr) == 4 for _, arr in sets), "the second rule needs four control runs on every text"
    out = [0.0] * (1 + len(which))
    for p, q in PAIRINGS:
        x = measure([(k, [arr[i] for i in p]) for k, arr in sets], score, which)
        y = measure([(k, [arr[i] for i in q]) for k, arr in sets], score, which)
        out = [o + abs(a - b) / len(PAIRINGS) for o, a, b in zip(out, x, y)]
    return out


def verdict(c, n, s):
    """One score on the three measures: within the spread, a failure, or between. A fall fails on flags and objections,
    a rise on kept lines, when it passes the spread and is at least a third of the control's figure."""
    out = []
    for j, (x, y, sp) in enumerate(zip(c, n, s)):
        d = y - x
        bad = d if j == 2 else -d
        out.append("within" if abs(d) <= sp + 1e-9 else "FAIL" if bad > sp and bad >= x / 3 else "between")
    return out


def second(label, kept, sets_c, sets_n, cfile, one_run_decides=False):
    """A candidate against its control by the second rule, each kept score on the three measures. From test 7 a rise on
    kept lines fails a score only where the candidate scores some kept line in two or more runs; tests 3, 5 and 6, judged
    before that reading was fixed, pass one_run_decides."""
    print(f"\n### {label}\n\nFile: {cfile}. Texts: {', '.join(k for k, _ in sets_n)}. Runs a text: control {sorted({len(a) for _, a in sets_c})}, candidate {sorted({len(a) for _, a in sets_n})}.\n")
    print("| Score | " + " | ".join(f"{m}: control / candidate / spread" for m in MEASURES) + " | Verdict |")
    print("|---|---|---|---|---|")
    scores = []
    for sc in kept:
        c, n, s = measure(sets_c, sc), measure(sets_n, sc), spread(sets_c, sc)
        v = verdict(c, n, s)
        if v[2] == "FAIL" and not one_run_decides and not any(hits(a, sc, x) >= 2 for k, a in sets_n for x in lines(k)["kept"]):
            v[2] = "one run, reported"
        word = "fails" if "FAIL" in v else "stands" if all(x == "within" for x in v) else "undecided"
        scores.append(word)
        print(f"| {sc} | " + " | ".join(f"{a:.2f} / {b:.2f} / {d:.2f} ({w})" for a, b, d, w in zip(c, n, s, v)) + f" | {word} |")
    word = "fails" if "fails" in scores else "stands" if all(x == "stands" for x in scores) else "undecided"
    print(f"\nCandidate: **{word}**.")
    # what the test can catch: a change fails only past the spread and at least a third of the control's figure
    print("\nSmallest change the rule calls a failure (a fall on the first two measures, a rise on the third; '>' means just past):")
    for sc in kept:
        c, s = measure(sets_c, sc), spread(sets_c, sc)
        print(f"- {sc}: " + "; ".join(f"{m} {'>' if x / 3 <= sp else ''}{max(sp, x / 3):.2f} of {x:.2f}" for m, x, sp in zip(MEASURES, c, s)))
    print("\nObjections and kept lines whose share of runs differs, control then candidate:")
    for sc in kept:
        diff = []
        for (k, a), (_, b) in zip(sets_c, sets_n):
            ls = lines(k)
            for w in ("strong", "kept"):
                for sn in sorted(ls[w], key=lambda x: int(x.split(",")[0])):
                    x, y = hits(a, sc, sn), hits(b, sc, sn)
                    if x / len(a) != y / len(b):
                        diff.append(f"{place(k, sn)} {'objection' if w == 'strong' else 'kept line'} {x}/{len(a)} -> {y}/{len(b)}")
        print(f"- {sc}: " + ("; ".join(diff) or "none"))
    return word


def gone(sets_c, cut):
    """What the columns a cut drops raise under the control: flags a run, objections met and kept lines scored."""
    print("\nThe cut columns under the control: " + "; ".join(f"{c} " + ", ".join(f"{m} {v:.2f}" for m, v in zip(MEASURES, measure(sets_c, c))) for c in cut))


def merged(fr, mn):
    """Frame's and must-not-conclude's runs taken together, run n with run n, as must-not-conclude's: a sentence scores the larger."""
    out = []
    for i, f in enumerate(fr):
        m = mn[i]["must-not-conclude"] if mn else {}
        out.append({"must-not-conclude": {k: max(f["frame"].get(k, 0), m.get(k, 0)) for k in set(f["frame"]) | set(m)}})
    return out


def union(*module_runs, name="must-not-conclude"):
    """Several modules' runs taken together as one score, run n with run n: a sentence scores the largest any gives it."""
    out = []
    for i in range(min(len(r) for r in module_runs)):
        d = {}
        for runs in module_runs:
            for col in runs[i].values():
                for k, v in col.items():
                    d[k] = max(d.get(k, 0), v)
        out.append({name: d})
    return out


# ---- the first rule, under which test 5 was first run: every flag a kept score meets, kept

def first_rule(pairs, kept, label):
    """Candidate against control on each text, score by score: flags met in each, lost and gained; quiets broken."""
    lost, gained, qnew, qgone, rows = [], [], [], [], []
    met_c, met_n = collections.Counter(), collections.Counter()
    for key, ctrl, cand in pairs:
        a, b = expect(key, ctrl, kept), expect(key, cand, kept)
        for e, res in a.items():
            kind, sents, s, offences = e
            for c in kept:
                x, y = res.get(c), b[e].get(c)
                if x is None or y is None:
                    continue
                tag = f"{c} at {place(key, sents)} ({s}{', written for ' + offences if c not in offences.split(',') else ''})"
                if kind == "flag" and x != y:  # a flag met in one arrangement only: how many runs of each scored it 4 or more
                    tag += f": control {hits(ctrl, c, sents)} of {len(ctrl)}, candidate {hits(cand, c, sents)} of {len(cand)}"
                if kind == "flag":
                    met_c[c] += x
                    met_n[c] += y
                    (lost if x and not y else gained if y and not x else []).append(tag)
                else:
                    (qnew if y and not x else qgone if x and not y else []).append(tag)
        rows.append((key, len(ctrl), len(cand), {c: (per_run(ctrl, c), per_run(cand, c)) for c in kept}))
    print(f"\n### {label}\n")
    print("| Text | Runs: control / candidate | " + " | ".join(f"{c} flags a run: control / candidate" for c in kept) + " |")
    print("|---|---|" + "---|" * len(kept))
    for key, nc, nn, d in rows:
        print(f"| {key} | {nc} / {nn} | " + " | ".join(f"{d[c][0]:.1f} / {d[c][1]:.1f}" for c in kept) + " |")
    print("\nExpected flags met, control / candidate: " + ", ".join(f"{c} {met_c[c]} / {met_n[c]}" for c in kept))
    print(f"- lost ({len(lost)}): " + ("; ".join(lost) or "none"))
    print(f"- gained ({len(gained)}): " + ("; ".join(gained) or "none"))
    print(f"- quiets newly broken ({len(qnew)}): " + ("; ".join(qnew) or "none"))
    print(f"- quiets the control breaks and the candidate does not ({len(qgone)}): " + ("; ".join(qgone) or "none"))


def dropped(pairs, cut, label):
    """What the dropped columns raise under the control: flags a run, expected flags met, quiets broken."""
    fl = collections.Counter()
    met, broke = [], []
    for key, ctrl, _ in pairs:
        for c in cut:
            fl[c] += per_run(ctrl, c)
        for e, res in expect(key, ctrl, cut).items():
            for c, v in res.items():
                if v:
                    (met if e[0] == "flag" else broke).append(f"{c} at {place(key, e[1])} ({e[2]})")
    print(f"\n{label}: flags a run summed over the texts, under the control: " + ", ".join(f"{c} {fl[c]:.1f}" for c in cut))
    print(f"- expected flags they meet ({len(met)}): " + ("; ".join(met) or "none"))
    print(f"- quiets they break ({len(broke)}): " + ("; ".join(broke) or "none"))


CUTS = (("flow3", "flow", "flow-three", ["forgotten-beat", "unanchored-reference", "missing-link"],
         ["out-of-order", "repetition", "contradiction", "purpose-unclear", "register-shift", "long-dependency"], ESSAYS + CVS),
        ("flow5", "flow", "flow-five", ["forgotten-beat", "unanchored-reference", "missing-link", "contradiction", "long-dependency"],
         ["out-of-order", "repetition", "purpose-unclear", "register-shift"], ESSAYS + CVS),
        ("faults3", "faults", "faults-three", ["total", "defensive", "glib"], ["explained-to", "lowered-standing"], ESSAYS + FAULTS_ONLY + CVS))


def judge(args):
    load(args)
    want = int(args[args.index("--test") + 1]) if "--test" in args else None
    if "--first-rule" in args:
        print("## Test 5 under the first rule")
        for tag, module, folder, kept, cut, bases in CUTS:
            upto = lambda b: FIRST_RULE_RUNS["own" if b.startswith("own") else ""]
            pairs = [(text_key(b), replies(CONTROL, b, module, CMATS[b]), candidate(f"t5-{tag}-{b}", upto(b))) for b in bases]
            first_rule(pairs, kept, f"{tag}: {module} cut to {', '.join(kept)}")
            dropped(pairs, cut, f"{tag}: the columns cut")
        return
    if want in (None, 5):
        print("## Test 5")
        for tag, module, folder, kept, cut, bases in CUTS:
            sets_c = [(text_key(b), control(b, module, 4)) for b in bases]
            sets_n = [(text_key(b), candidate(f"t5-{tag}-{b}")) for b in bases]
            if any(len(a) < 4 for _, a in sets_c + sets_n):
                print(f"\n### {tag}: not judged by the second rule; runs a text, control {[len(a) for _, a in sets_c]}, candidate {[len(a) for _, a in sets_n]}")
                continue
            second(f"{tag}: {module} cut to {', '.join(kept)}", kept, sets_c, sets_n, f"candidates/{folder}/{module}.md", True)
            gone(sets_c, cut)
    if want in (None, 6):
        print("## Test 6")
        sets_c = [(text_key(b), [{**l, **m} for l, m in zip(control(b, "level", 4), control(b, "must-not-conclude", 4))]) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t6-impression-{b}")) for b in CVS]
        second("impression: level and must-not-conclude in one module, against each alone", ["level", "must-not-conclude"],
               sets_c, sets_n, "candidates/impression/impression.md", True)
    if want in (None, 3):
        print("## Test 3")
        sets_c = [(text_key(t), merged(candidate(f"t3-frame-{t}"), None)) for t in FRAME_TEXTS]
        sets_c.append((text_key("own101"), merged(candidate("t3-frame-own101", 4), control("own101", "must-not-conclude", 4))))
        sets_n = [(text_key(t), candidate(f"t3-mncf-{t}")) for t in FRAME_TEXTS + ["own101"]]
        second("must-not-conclude with frame's sentence, against frame and must-not-conclude apart", ["must-not-conclude"],
               sets_c, sets_n, "candidates/must-not-conclude-frame/must-not-conclude.md", True)
        c = measure(sets_c[:3], "must-not-conclude", ("made-flag", "made-quiet"))
        n = measure(sets_n[:3], "must-not-conclude", ("made-flag", "made-quiet"))
        s = spread(sets_c[:3], "must-not-conclude", ("made-flag", "made-quiet"))
        print("\nOn 027 to 029 alone, not deciding (control / candidate / spread): " + "; ".join(
            f"{m} {a:.2f} / {b:.2f} / {d:.2f}" for m, a, b, d in zip(("flags a run", "constructed flags met", "constructed quiets scored"), c, n, s)))
    if want in (None, 1):
        print("## Test 1")
        for b in ("essay016", "essay001", "essay015"):
            cand = candidate(f"t1-restate-{b}")
            if cand:
                alone(text_key(b), cand, "restate", control(b, "flow", 3), "unanchored-reference")
    if want in (None, 2):
        print("## Test 2")
        for b in ("faults013", "faults014"):
            cand = candidate(f"t2-grain-{b}")
            if cand:
                alone(text_key(b), cand, "grain", None, None)
    if want in (None, 4):
        print("## Test 4")
        more()
    if want in (None, 7):
        print("## Test 7")
        bases = ESSAYS + CVS
        sets_c = [(text_key(b), control(b, "flow", 4)) for b in bases]
        sets_n = [(text_key(b), candidate(f"t7-flow7-{b}", 4)) for b in bases]  # runs 5 to 8 on 001 and 101 came after the verdict
        second("flow-seven: flow without out-of-order and purpose-unclear", FLOW7, sets_c, sets_n, "candidates/flow-seven/flow.md")
        gone(sets_c, ["out-of-order", "purpose-unclear"])
    if want in (None, 8):
        print("## Test 8")
        bases = ESSAYS + FAULTS_ONLY + BRIEFS + CVS
        sets_c = [(text_key(b), control(b, "faults", 4)) for b in bases]
        sets_n = [(text_key(b), candidate(f"t8-faultsx-{b}")) for b in bases]
        second("faults-swap: lowered-standing gives its place to shouted", FAULTSX, sets_c, sets_n, "candidates/faults-swap/faults.md")
        gone(sets_c, ["lowered-standing"])
        print("\nThe new score, shouted, flags a run by text: " + "; ".join(f"{k} {per_run(a, 'shouted'):.2f}" for k, a in sets_n))
        for b in BRIEFS:
            arr = candidate(f"t8-faultsx-{b}")
            every = sorted({k for r in arr for k, v in r["shouted"].items() if v >= common.FLAG})
            print(f"- {text_key(b)}: " + ("; ".join(f"sentence {k} in {sum(r['shouted'].get(k, 0) >= common.FLAG for r in arr)} of {len(arr)} runs" for k in every) or "no sentence flagged"))
    if want in (None, 9):
        print("## Test 9")
        sets_c = [(text_key(b), union(control(b, "level", 4), control(b, "must-not-conclude", 4))) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t9-conlevel-{b}")) for b in CVS]
        second("conclusions-level: level's question as a sentence of must-not-conclude's fact, against level and must-not-conclude apart",
               ["must-not-conclude"], sets_c, sets_n, "candidates/conclusions-level/must-not-conclude.md")
    if want in (None, 10):
        print("## Test 10")
        sets_c = []
        for b in CVS:
            mods = [control(b, "level", 4), control(b, "must-not-conclude", 4), control(b, "learning-path", 4)]
            if b == "own101":
                mods.append(candidate("t3-frame-own101"))
            sets_c.append((text_key(b), union(*mods)))
        sets_n = [(text_key(b), candidate(f"t10-conall-{b}")) for b in CVS]
        second("conclusions-all: level's, frame's and learning-path's questions as sentences of the fact, against the modules apart",
               ["must-not-conclude"], sets_c, sets_n, "candidates/conclusions-all/must-not-conclude.md")
    if want in (None, 21):
        print("## Test 21")
        bases = ESSAYS + CVS
        sets_c = [(text_key(b), control(b, "flow", 4)) for b in bases]
        sets_n = [(text_key(b), candidate(f"t21-flowm-{b}")) for b in bases]
        second("flow-merged: out-of-order folded into unanchored-reference, purpose-unclear into missing-link", FLOW7, sets_c, sets_n,
               "candidates/flow-merged/flow.md")
        gone(sets_c, ["out-of-order", "purpose-unclear"])
        against_itself()
    if want in (None, 18):
        print("## Test 18")
        frame = lambda b: candidate("t3-frame-own101" if b == "own101" else f"t13-frame-{b}")
        sets_c = [(text_key(b), [{**h, **l, **f} for h, l, f in zip(control(b, "height", 4), control(b, "level", 4), frame(b))]) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t18-stance-{b}")) for b in CVS]
        second("stance: height, level and frame as findings of one question, against each alone", ["height", "level", "frame"], sets_c, sets_n,
               "candidates/stance/stance.md")
    if want in (None, 19):
        print("## Test 19")
        sets_c = [(text_key(b), [{**w, **m} for w, m in zip(control(b, "work", 4), control(b, "must-not-conclude", 4))]) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t19-selection-{b}")) for b in CVS]
        second("selection: work and must-not-conclude as findings of one question, against each alone", ["work", "must-not-conclude"], sets_c, sets_n,
               "candidates/selection/selection.md")
    if want in (None, 20):
        print("## Test 20")
        low = lambda b: [{"lowered-standing": r["lowered-standing"]} for r in control(b, "faults", 4)]
        sets_c = [(text_key(b), [{**h, **l} for h, l in zip(control(b, "height", 4), low(b))]) for b in ESSAYS]
        sets_n = [(text_key(b), candidate(f"t20-plain-{b}")) for b in ESSAYS]
        second("stance with no fact, on the essays: height and lowered-standing as findings of one question, against height alone and faults' lowered-standing",
               ["height", "lowered-standing"], sets_c, sets_n, "candidates/stance-plain/stance-plain.md")
        sets_c = [(text_key(b), control(b, "height", 4)) for b in FOOT]
        sets_n = [(text_key(b), candidate(f"t20-plain-{b}")) for b in FOOT]
        second("the same on the owner's two spoken CV examples and the whole chapter, against height alone", ["height"], sets_c, sets_n,
               "candidates/stance-plain/stance-plain.md")
        print("\nLowered-standing in those replies: flags a run by text " + "; ".join(f"{k} {per_run(a, 'lowered-standing'):.2f}" for k, a in sets_n))
    if want in (None, 16):
        print("## Test 16")
        sets_c = [(text_key(b), [{**l, **w} for l, w in zip(control(b, "level", 4), control(b, "work", 4))]) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t16-chosen-{b}")) for b in CVS]
        second("chosen: level and work as two findings of one question on what the author chose to tell, against each alone", ["level", "work"],
               sets_c, sets_n, "candidates/chosen/chosen.md")
    if want in (None, 17):
        print("## Test 17")
        sets_c = [(text_key(b), [{**h, **p} for h, p in zip(control(b, "height", 4), control(b, "learning-path", 4))]) for b in FOOT]
        sets_n = [(text_key(b), candidate(f"t17-footing-{b}")) for b in FOOT]
        second("footing on the owner's two spoken CV examples and the whole chapter: height and learning-path as findings of one question, against each alone",
               ["height", "learning-path"], sets_c, sets_n, "candidates/footing/footing.md")
        print("\nLowered-standing in the same replies: flags a run by text " + "; ".join(f"{k} {per_run(a, 'lowered-standing'):.2f}" for k, a in sets_n))
    if want in (None, 14):
        print("## Test 14")
        frame = lambda b: candidate("t3-frame-own101" if b == "own101" else f"t13-frame-{b}")
        sets_c = [(text_key(b), [{**l, **f} for l, f in zip(control(b, "level", 4), frame(b))]) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t14-standing-{b}", 4)) for b in CVS]  # runs 5 to 8 came after the verdict
        second("standing: level and frame as two findings of one question on one fact, against each alone", ["level", "frame"], sets_c, sets_n,
               "candidates/standing/standing.md")
    if want in (None, 15):
        print("## Test 15")
        low = lambda b: [{"lowered-standing": r["lowered-standing"]} for r in control(b, "faults", 4)]
        sets_c = [(text_key(b), [{**h, **l} for h, l in zip(control(b, "height", 4), low(b))]) for b in ESSAYS]
        sets_n = [(text_key(b), candidate(f"t15-footing-{b}")) for b in ESSAYS]
        second("footing on the essays: height and lowered-standing as findings of one question, against height alone and faults' lowered-standing",
               ["height", "lowered-standing"], sets_c, sets_n, "candidates/footing/footing.md")
        print("\nLearning-path in the same replies, which no essay loads today: flags a run by text " + "; ".join(f"{k} {per_run(a, 'learning-path'):.2f}" for k, a in sets_n))
        sets_c = [(text_key(b), [{**h, **l, **p} for h, l, p in zip(control(b, "height", 4), low(b), control(b, "learning-path", 4))]) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t15-footing-{b}")) for b in CVS]
        second("footing on the CVs: height, lowered-standing and learning-path as findings of one question, against each as shipped",
               ["height", "lowered-standing", "learning-path"], sets_c, sets_n, "candidates/footing/footing.md")
    if want in (None, 13):
        print("## Test 13")
        AUTHOR = ["must-not-conclude", "frame", "learning-path", "work", "level"]
        frame = lambda b: candidate("t3-frame-own101" if b == "own101" else f"t13-frame-{b}")
        sets_c = [(text_key(b), [{**a, **f, **l, **w, **v} for a, f, l, w, v in zip(control(b, "must-not-conclude", 4), frame(b), control(b, "learning-path", 4),
                                                                                  control(b, "work", 4), control(b, "level", 4))]) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t13-author-{b}")) for b in CVS]
        second("author: must-not-conclude, frame, learning-path, work and level as one question, against each alone", AUTHOR, sets_c, sets_n,
               "candidates/author/author.md")
    if want in (None, 12):
        print("## Test 12")
        sets_c = [(text_key(b), [{**w, **l} for w, l in zip(control(b, "work", 4), control(b, "learning-path", 4))]) for b in CVS]
        sets_n = [(text_key(b), candidate(f"t12-selection-{b}", 4)) for b in CVS]  # runs 5 to 8 were made for test 23
        second("selection: learning-path and work in one module, against each alone", ["learning-path", "work"], sets_c, sets_n,
               "candidates/selection-lp/selection.md")
    if want in (None, 11):
        print("## Test 11")
        sets_c = [(text_key(b), union(control(b, "height", 4))) for b in ESSAYS]
        sets_n = [(text_key(b), candidate(f"t11-conheight-{b}")) for b in ESSAYS]
        second("height's question as the one fact of must-not-conclude, against height", ["must-not-conclude"], sets_c, sets_n,
               "skills/prose-stethoscope/must-not-conclude.md, with height's question as its fact")
    if want in (None, 22):
        print("## Test 22")
        impression()
    if want in (None, 23):
        print("## Test 23")
        selection()


def any_share(sets, cols, kind="strong"):
    """A text's objections (or kept lines) scored 4 or more by any of some columns, as a share of runs, summed."""
    return sum(sum(any(r[c].get(int(x), 0) >= common.FLAG for c in cols for x in s.split(",")) for r in arr) / len(arr)
               for k, arr in sets for s in lines(k)[kind])


def against_itself():
    """Flow as shipped, its first four runs against its later ones on 001 and CV 101, beside the two seven-score flows;
    and forgotten-beat at the deferral 004:14 and the hiccup 001:19,20, in separate calls and a turn each."""
    import turns as T
    two = ["essay001", "own101"]
    ship = {b: control(b, "flow") for b in two}
    nine = FLOW7 + ["out-of-order", "purpose-unclear"]
    print("\n### Flow against itself, on 001 and cv:101: objections scored 4 or more by some score of flow, summed shares of runs\n")
    for label, sets, cols in (("shipped, first four runs", [(text_key(b), ship[b][:4]) for b in two], nine),
                              ("shipped, later runs", [(text_key(b), ship[b][4:]) for b in two], nine),
                              ("flow asking seven, all runs", [(text_key(b), candidate(f"t7-flow7-{b}")) for b in two], FLOW7),
                              ("the fold", [(text_key(b), candidate(f"t21-flowm-{b}")) for b in two], FLOW7)):
        print(f"- {label} ({', '.join(str(len(a)) for _, a in sets)} runs): {any_share(sets, cols):.2f}")
    for b, sents in (("essay004", "14"), ("essay001", "19,20")):
        fb = lambda runs: f"{hits(runs, 'forgotten-beat', sents)} of {len(runs)}"
        print(f"\nForgotten-beat at {text_key(b)}:{sents}, runs scoring 4 or more: shipped, separate {fb(control(b, 'flow'))}, a turn each "
              f"{fb(T.runs('essay-shipped', b))} and {fb(T.runs('essay-recut', b))}; seven scores, separate {fb(candidate(f't7-flow7-{b}'))} "
              f"and {fb(candidate(f't21-flowm-{b}'))}, a turn each {fb(T.runs('essay-merged', b))}")


def impression():
    """Test 22: level and must-not-conclude (named unwanted in the wordings) at their recorded objections, as run-lines."""
    two = CVS[:2]
    lv, mn = (lambda k: strong_for(k, "level")), (lambda k: strong_for(k, "must-not-conclude"))
    kept = lambda k: sorted(lines(k)["kept"])
    both = lambda mid, n=None, frm=0: {s: [(text_key(b), candidate(f"{mid}-{b}", n)[frm:]) for b in two] for s in ("level", "must-not-conclude")}
    alone = lambda bases, frm=0, to=None: [(text_key(b), control(b, "level")[frm:to]) for b in bases]
    print("\nLevel's objections (strength owner, author or accepted, written for level): " + "; ".join(f"{text_key(b)}:{', '.join(lv(text_key(b)))}" for b in two))
    print("Must-not-conclude's: " + "; ".join(f"{text_key(b)}:{', '.join(mn(text_key(b)))}" for b in two))
    print("\n| Question | Level's objections, run-lines scored | Must-not-conclude's | Kept lines of either scored |\n|---|---|---|---|")
    for label, q in (("each alone", {"level": alone(two), "must-not-conclude": [(text_key(b), control(b, "must-not-conclude", 4)) for b in two]}),
                     ("the pasted pair of test 6", both("t6-impression")), ("first wording", both("t22-w1")), ("second wording", both("t22-w2")),
                     ("third wording, four tuning runs", both("t22-w3", 4)), ("third wording, its later four runs", both("t22-w3", None, 4)),
                     ("third wording, all eight runs", both("t22-w3"))):
        k = [runlines(q[s], s, kept) for s in q]
        print(f"| {label} | {share(runlines(q['level'], 'level', lv))} | {share(runlines(q['must-not-conclude'], 'must-not-conclude', mn))} | "
              f"{share((sum(h for h, _ in k), sum(n for _, n in k)))} |")
    print(f"\nLevel alone, first four runs {share(runlines(alone(two, 0, 4), 'level', lv))}, later runs {share(runlines(alone(two, 4), 'level', lv))}")
    print("Level in company: " + "; ".join(f"{label} {share(runlines([(text_key(b), candidate(f'{mid}-{b}')) for b in two], 'level', lv))}" for label, mid in (
        ("with frame (test 14)", "t14-standing"), ("with must-not-conclude (test 6)", "t6-impression"), ("with work (test 16)", "t16-chosen"),
        ("with height and frame (test 18)", "t18-stance"), ("one of five (test 13)", "t13-author"))))
    print("\nLevel on the three CVs at a cut-off of 4 and of 3: its objections, the kept lines, flags a run summed, and its mean score at its objections")
    for label, sets in [("alone", alone(CVS))] + [(label, [(text_key(b), candidate(f"{mid}-{b}")) for b in CVS]) for label, mid in (
            ("pasted with frame (test 14)", "t14-standing"), ("pasted with must-not-conclude (test 6)", "t6-impression"),
            ("pasted with work (test 16)", "t16-chosen"), ("third wording", "t22-w3"))]:
        mean = statistics.mean(max(r["level"].get(int(x), 0) for x in s.split(",")) for k, arr in sets for r in arr for s in lv(k))
        print(f"- {label}: " + "; ".join(f"at {c}, {share(runlines(sets, 'level', lv, c))}, kept {share(runlines(sets, 'level', kept, c))}, "
                                         f"{sum(per_run(a, 'level', c) for _, a in sets):.1f} flags a run" for c in (4, 3)) + f"; mean {mean:.2f}")
    most = lambda arr, s: {x for x in {x for r in arr for x in r[s]} if sum(r[s].get(x, 0) >= common.FLAG for r in arr) > len(arr) / 2}
    print("\nSentences flagged in most runs, alone and in the third wording (CV 104 was held out of tuning):")
    for b in CVS:
        w3 = candidate(f"t22-w3-{b}")
        mn, fr = most(control(b, "must-not-conclude", 4), "must-not-conclude"), most(candidate("t3-frame-own101" if b == "own101" else f"t13-frame-{b}"), "frame")
        un = most(w3, "must-not-conclude")
        print(f"- {text_key(b)}: level {sorted(most(control(b, 'level'), 'level'))} alone, {sorted(most(w3, 'level'))} in the wording; unwanted flags "
              f"{len(un - mn)} that must-not-conclude alone does not, and leaves {len((mn | fr) - un)} of the {len(mn | fr)} that must-not-conclude or frame alone flag")
    print(f"The kept line 104:27, level: {hits(control('own104', 'level'), 'level', '27')} of {len(control('own104', 'level'))} runs alone, "
          f"{hits(candidate('t22-w3-own104'), 'level', '27')} of {len(candidate('t22-w3-own104'))} in the wording")


def selection():
    """Test 23: work's and learning-path's recorded flags, alone, as the whole question and as test 12's pasted pair;
    and on CV 101 a turn each, the shipped eight turns against the five modules."""
    import turns as T
    whole, pair = ({b: candidate(f"{mid}-{b}") for b in CVS} for mid in ("t23-wsel", "t12-selection"))
    for s in ("work", "learning-path"):
        al = {b: control(b, s) for b in CVS}
        print(f"\n{s}, runs scoring 4 or more at each flag written for it: alone / whole question / test 12's pair. Flags a run summed over the CVs: "
              + " / ".join(f"{sum(per_run(d[b], s) for b in CVS):.2f}" for d in (al, whole, pair)))
        for b in CVS:
            for sents, st in written_for(text_key(b), s):
                print(f"- {place(text_key(b), sents)} ({', '.join(sorted(st))}): " + " / ".join(f"{hits(d[b], s, sents)} of {len(d[b])}" for d in (al, whole, pair)))
        kl = [(text_key(b), d[b]) for d in (al, whole) for b in CVS[:2]]
        print(f"- kept lines of 101 and 102 scored: alone {share(runlines(kl[:2], s, lambda k: sorted(lines(k)['kept'])))}, whole {share(runlines(kl[2:], s, lambda k: sorted(lines(k)['kept'])))}")
    k = text_key("own101")
    d = {a: T.runs(a, "own101") for a in ("cv-shipped", "cv-whole")}
    print("\nCV 101 a turn each, runs scoring 4 or more, shipped eight turns / five modules:")
    for s in ("level", "must-not-conclude", "work"):
        print(f"- {s}: " + "; ".join(f"{sents} {hits(d['cv-shipped'], s, sents)} of {len(d['cv-shipped'])} / {hits(d['cv-whole'], s, sents)} of {len(d['cv-whole'])}"
                                     for sents, st in written_for(k, s)))


def alone(key, cand, score, ctrl, other):
    """A score run alone on a text: every expectation it meets or breaks, with chance, beside another score's control."""
    res = expect(key, cand, [score])
    ores = expect(key, ctrl, [other]) if ctrl else {}
    print(f"\n{key}, {score} alone, {len(cand)} runs, {per_run(cand, score):.1f} flags a run" + (f"; {other} in the shipped flow, {len(ctrl)} runs" if ctrl else ""))
    for e, r in res.items():
        kind, sents, s, offences = e
        hit = r.get(score)
        o = ores.get(e, {}).get(other) if ores else None
        if kind == "flag":
            ch = E.chance(sents, runs_of(cand, score), len(TEXTS[key]["sents"]))
            print(f"- flag {place(key, sents)} ({s}, written for {offences}): {score} {'met' if hit else 'not met'} in {hits(cand, score, sents)} of {len(cand)} runs"
                  + (f", chance {ch:.0%}" if ch is not None else "") + (f"; {other} {'met' if o else 'not met'}" if ores else ""))
        elif hit is not None:
            print(f"- quiet {place(key, sents)} ({s}, written for {offences}): {score} {'BREAKS it' if hit else 'quiet'}" + (f"; {other} {'breaks it' if o else 'quiet'}" if ores else ""))


def more():
    """The two scores at half: every run on record of the module as shipped, with the new sealed runs."""
    sealed = E.sealed_runs(os.path.join(SINGLE, "private"), KEYS)
    clean = E.sealed_runs(os.path.join(SINGLE, "private"), KEYS, "clean")
    # the new runs test 4 was decided on; the same materials took more runs later, as controls of tests 7 and 22
    for mid, upto, b, score, flag in (("ctl-essay001-flow", 1, "essay001", "forgotten-beat", ("flag", "19,20")),
                                      ("ctl-essay004-flow", 1, "essay004", "forgotten-beat", ("quiet", "14")),
                                      ("ctl-own101-work", 2, "own101", "work", ("flag", "25"))):
        key = text_key(b)
        new = runs_of(candidate(mid, upto), score)
        cells = E.cell_runs(TEXTS[key], False).get(score, [])
        old = sealed.get(key, {}).get(score, [])
        oclean = clean.get(key, {}).get(score, [])
        hot = lambda runs: sum(any(r.get(int(k), 0) >= common.FLAG for k in flag[1].split(",")) for r in runs)
        for name, runs in (("primed cells", cells), ("sealed and skill-reader runs on record", old), ("sealed on record", oclean),
                           ("new sealed", new), ("all", cells + old + new), ("sealed, on record and new", oclean + new)):
            verdict_ = E.judge(flag[0], flag[1], runs) if runs else None
            word = ("met" if verdict_ else "not met") if flag[0] == "flag" else ("BROKEN" if verdict_ else "kept")
            print(f"- {key}:{flag[1]} {flag[0]}, {score}, {name}: {hot(runs)} of {len(runs)} runs at 4 or more, {word if runs else '-'}")


if __name__ == "__main__":
    {"build": build, "judge": judge}[sys.argv[1]](sys.argv[2:])
