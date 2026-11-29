#!/usr/bin/env python3
"""The six tests of the README's "Tests with new reader calls": build the material files the single-pass lab's
arrange.py runs, and judge the sealed runs against the sealed controls.
usage: candidates.py build --root cv=<CV root> --root essay=<essay root>
       candidates.py judge --root cv=<CV root> --root essay=<essay root> [--test N]
build writes private/calls/materials/<id>.json, one module each, its prompt filled by the skill's own template()
from a module file, the text block of the control's material and the text's front matter, so that a candidate's
prompt differs from its control's only by the module file; it first checks that the shipped file filled the same
way gives the control's prompt byte for byte. judge reads private/calls/runs and the single-pass lab's
private/runs-clean, each reply parsed again by arrange.parse, and judges each score at each expectation by the rule
of tally.py, through expectations.py. It prints counts, score names and sentence numbers, never a label or a reason."""
import collections, glob, json, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, expectations as E

LAB = common.LAB
SINGLE = os.path.join(common.LABS, "2026-11-single-pass-versus-multipass")
sys.path.insert(0, os.path.join(SINGLE, "scripts"))
sys.path.insert(0, common.SKILL)
import arrange, stethoscope  # noqa: E402
run = E.run
CAND = os.path.join(LAB, "candidates")
METHOD = "/usr/local/src/aesop/sales-hire/modules"  # restate and grain, the job-application method's modules
OUT = os.path.join(LAB, "private", "calls")
CONTROL = os.path.join(SINGLE, "private", "runs-clean")
CONTROL_MAT = os.path.join(SINGLE, "private", "materials")

ESSAYS = ["essay001", "essay004", "essay015", "essay016"]
CVS = ["own101", "own102", "own104"]
FAULTS_ONLY = ["faults013", "faults014", "faults017", "faults019"] + [f"faults0{n}" for n in range(21, 27)]

# test: [(material id, base control material or lab text id, module file, facts to set)]
SPEC = {
    5: [(f"t5-flow3-{b}", b, f"{CAND}/flow-three/flow.md", {}) for b in ESSAYS + CVS]
       + [(f"t5-flow5-{b}", b, f"{CAND}/flow-five/flow.md", {}) for b in ESSAYS + CVS]
       + [(f"t5-faults3-{b}", b, f"{CAND}/faults-three/faults.md", {}) for b in ESSAYS + FAULTS_ONLY + CVS],
    6: [(f"t6-impression-{b}", b, f"{CAND}/impression/impression.md", {}) for b in CVS],
    3: [(f"t3-frame-{t}", t, "frame", {}) for t in ("027", "028", "029")]
       + [(f"t3-mncf-{t}", t, f"{CAND}/must-not-conclude-frame/must-not-conclude.md", {"must-not-conclude": ""}) for t in ("027", "028", "029")]
       + [(f"t3-frame-{b}", b, "frame", {"frame": "taken-for"}) for b in CVS]
       + [(f"t3-mncf-{b}", b, f"{CAND}/must-not-conclude-frame/must-not-conclude.md", {"frame": "taken-for"}) for b in CVS],
    1: [(f"t1-restate-{b}", b, f"{METHOD}/restate.md", {}) for b in ("essay016", "essay001", "essay015")],
    2: [(f"t2-grain-{b}", b, f"{METHOD}/grain.md", {}) for b in ("faults013", "faults014")],
    4: [("t4-flow-essay001", "essay001", "flow", {}), ("t4-flow-essay004", "essay004", "flow", {}), ("t4-work-own101", "own101", "work", {})],
}


def roots(args):
    rs = [("lab", E.STUMBLE)] + [tuple(args[i + 1].split("=", 1)) for i, a in enumerate(args) if a == "--root"]
    return rs, dict(rs)


def fill(module, facts, text):
    name, cols, body = stethoscope.template(module)
    for k, v in facts.items():
        body = body.replace("{" + k + "}", v)
    left = sorted(set(__import__("re").findall(r"\{([a-z][a-z-]*)\}", body)) - {"text"})
    if left:
        sys.exit(f"{module}: no value for {', '.join(left)}")
    return name, cols, body.replace("{text}", text)


def base(b, rootd):
    """The text block, sentence numbering, text id, root label and front matter of a base: a control material or a lab text."""
    path = f"{CONTROL_MAT}/{b}.json"
    if os.path.exists(path):
        m = json.load(open(path))
        tid, label = m["source"].split()[-1], "cv" if b.startswith("own") else "lab"
        text = arrange.parts(next(iter(m["modules"].values()))["prompt"])["text"]
        return m, text, m["where"], tid, label
    run.DATA = rootd["lab"]
    text = "\n\n".join(f"[P{n}] {x}" for n, x in enumerate(run.paragraphs(b), 1))
    where, k = {}, 0
    for pi, x in enumerate(run.paragraphs(b), 1):
        for si, _ in enumerate(run.SPLIT.split(x), 1):
            k += 1
            where[f"{pi}.{si}"] = k
    return None, text, where, b, "lab"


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
            json.dump({"source": f"lab text {tid}", "root": label, "test": test, "base": b, "module_file": os.path.relpath(module, LAB) if module.startswith(LAB) else module,
                       "modules": {name: {"columns": cols, "prompt": prompt}}, "where": where},
                      open(f"{OUT}/materials/{mid}.json", "w"), indent=1, ensure_ascii=False)
            print(test, mid, name, cols, len(prompt))


def replies(folder, mid, module, mat):
    """[{score: {sentence number: score}}] for each complete run of one module on one material."""
    out = []
    for f in sorted(glob.glob(f"{folder}/{mid}__separate__{module}__clean__r*.json")):
        d = json.load(open(f))
        if not d["complete"]:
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
    return KEYS[("cv" if b.startswith("own") else "lab", m["source"].split()[-1])] if m else KEYS[("lab", b)]


def candidate(mid):
    mat = MATS[mid]
    return replies(f"{OUT}/runs", mid, next(iter(mat["modules"])), mat)


def control(b, module):
    return replies(CONTROL, b, module, CMATS[b])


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


def chance(k, sents, arr, score):
    return E.chance(sents, runs_of(arr, score), len(TEXTS[k]["sents"]))


def flagged(arr, score):
    """Sentences a score flags in more than half its runs."""
    c = collections.Counter(k for r in arr for k, v in r[score].items() if v >= common.FLAG)
    return {k for k, n in c.items() if n * 2 > len(arr)}


def per_run(arr, score):
    return statistics.mean(sum(v >= common.FLAG for v in r[score].values()) for r in arr) if arr else 0.0


def hits(arr, score, sents):
    """Runs that score 4 or more at one of a flag's sentences."""
    return sum(any(r[score].get(int(k), 0) >= common.FLAG for k in sents.split(",")) for r in arr)


def place(key, sents):
    return f"{key}:{sents}" if len(sents) < 20 else f"{key}:{sents.split(',')[0]}-{sents.split(',')[-1]}"


def compare(pairs, kept, label):
    """Candidate against control on each text, score by score: flags met in each, lost and gained; quiets broken."""
    lost, gained, qnew, qgone, rows = [], [], [], [], []
    met_c = collections.Counter()
    met_n = collections.Counter()
    for key, ctrl, cand in pairs:
        a = expect(key, ctrl, kept)
        b = expect(key, cand, kept)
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
                    if x and not y:
                        lost.append(tag)
                    if y and not x:
                        gained.append(tag)
                else:
                    if y and not x:
                        qnew.append(tag)
                    if x and not y:
                        qgone.append(tag)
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
    return lost, qnew


def dropped(pairs, gone, label):
    """What the dropped columns raise under the control: flags a run, expected flags met, quiets broken."""
    fl = collections.Counter()
    met, broke = [], []
    for key, ctrl, _ in pairs:
        for c in gone:
            fl[c] += per_run(ctrl, c)
        for e, res in expect(key, ctrl, gone).items():
            kind, sents, s, offences = e
            for c, v in res.items():
                if v:
                    (met if kind == "flag" else broke).append(f"{c} at {place(key, sents)} ({s})")
    print(f"\n{label}: flags a run summed over the texts, under the control: " + ", ".join(f"{c} {fl[c]:.1f}" for c in gone))
    print(f"- expected flags they meet ({len(met)}): " + ("; ".join(met) or "none"))
    print(f"- quiets they break ({len(broke)}): " + ("; ".join(broke) or "none"))


def judge(args):
    load(args)
    want = int(args[args.index("--test") + 1]) if "--test" in args else None
    if want in (None, 5):
        print("## Test 5")
        for tag, module, kept, gone, bases in (
                ("flow3", "flow", ["forgotten-beat", "unanchored-reference", "missing-link"],
                 ["out-of-order", "repetition", "contradiction", "purpose-unclear", "register-shift", "long-dependency"], ESSAYS + CVS),
                ("flow5", "flow", ["forgotten-beat", "unanchored-reference", "missing-link", "contradiction", "long-dependency"],
                 ["out-of-order", "repetition", "purpose-unclear", "register-shift"], ESSAYS + CVS),
                ("faults3", "faults", ["total", "defensive", "glib"], ["explained-to", "lowered-standing"], ESSAYS + FAULTS_ONLY + CVS)):
            pairs = [(text_key(b), control(b, module), candidate(f"t5-{tag}-{b}")) for b in bases]
            pairs = [p for p in pairs if p[2]]
            if pairs:
                compare(pairs, kept, f"{tag}: {module} cut to {', '.join(kept)}")
                dropped(pairs, gone, f"{tag}: the columns cut")
    if want in (None, 6):
        print("## Test 6")
        pairs = []
        for b in CVS:
            lv, mn, cand = control(b, "level"), control(b, "must-not-conclude"), candidate(f"t6-impression-{b}")
            n = min(len(lv), len(mn))
            if cand:
                pairs.append((text_key(b), [{**lv[i], **mn[i]} for i in range(n)], cand))
        if pairs:
            compare(pairs, ["level", "must-not-conclude"], "impression: level and must-not-conclude in one module, against each alone")
            either(pairs, ["level", "must-not-conclude"])
    if want in (None, 3):
        print("## Test 3")
        sets = []
        for b in ("027", "028", "029"):
            fr, cand = candidate(f"t3-frame-{b}"), candidate(f"t3-mncf-{b}")
            if fr and cand:
                sets.append((text_key(b), fr, [], cand))
        for b in CVS:
            fr, mn, cand = candidate(f"t3-frame-{b}"), control(b, "must-not-conclude"), candidate(f"t3-mncf-{b}")
            if fr and cand:
                sets.append((text_key(b), fr, mn, cand))
        if sets:
            fold(sets)
    if want in (None, 1):
        print("## Test 1")
        for b in ("essay016", "essay001", "essay015"):
            cand, ctrl = candidate(f"t1-restate-{b}"), control(b, "flow")
            if cand:
                alone(text_key(b), cand, "restate", ctrl, "unanchored-reference")
    if want in (None, 2):
        print("## Test 2")
        for b in ("faults013", "faults014"):
            cand = candidate(f"t2-grain-{b}")
            if cand:
                alone(text_key(b), cand, "grain", None, None)
    if want in (None, 4):
        print("## Test 4")
        more()


def either(pairs, scores):
    """Strong flags met apart by either score, and whether the candidate meets them with either column."""
    out = []
    for key, ctrl, cand in pairs:
        a, b = expect(key, ctrl, scores, ("flag",)), expect(key, cand, scores, ("flag",))
        for e, res in a.items():
            if e[2] in ("owner", "accepted") and any(res.values()):
                out.append(f"{place(key, e[1])} ({e[2]}): apart {'+'.join(c for c in scores if res[c])}, together {'+'.join(c for c in scores if b[e][c]) or 'neither'}")
    print(f"\nFlags of strength owner or accepted met apart ({len(out)}): " + "; ".join(out))


def fold(sets):
    """Frame and must-not-conclude apart, against must-not-conclude with frame's sentence."""
    lost, kept_n, kept_all, sent_a, sent_b, qbroke, rows = [], 0, 0, 0, 0, [], []
    for key, fr, mn, cand in sets:
        for e, res in expect(key, fr, ["frame"]).items():
            r2 = expect(key, mn, ["must-not-conclude"]).get(e, {}) if mn else {}
            c2 = expect(key, cand, ["must-not-conclude"])[e]
            kind, sents, s, offences = e
            apart = res.get("frame") or r2.get("must-not-conclude")
            if kind == "flag" and apart:
                kept_all += 1
                kept_n += bool(c2.get("must-not-conclude"))
                if not c2.get("must-not-conclude"):
                    lost.append(f"{place(key, sents)} ({s}, met apart by {'frame' if res.get('frame') else 'must-not-conclude'})")
            if kind == "quiet" and c2.get("must-not-conclude"):
                was = res.get("frame") or r2.get("must-not-conclude")
                qbroke.append(f"{place(key, sents)} ({s}){' (broken apart too)' if was else ''}")
        a = flagged(fr, "frame") | (flagged(mn, "must-not-conclude") if mn else set())
        b = flagged(cand, "must-not-conclude")
        sent_a += len(a)
        sent_b += len(a & b)
        rows.append(f"| {key} | {len(fr)} / {len(mn)} / {len(cand)} | {per_run(fr, 'frame'):.1f} | {per_run(mn, 'must-not-conclude'):.1f} | {per_run(cand, 'must-not-conclude'):.1f} | {len(a)} | {len(a & b)} | {len(b - a)} |")
    print("\n| Text | Runs: frame / must-not-conclude / candidate | frame flags a run | must-not-conclude | candidate | Sentences either flags apart in most runs | of them, the candidate flags in most runs | sentences only the candidate flags |")
    print("|---|---|---|---|---|---|---|---|")
    print("\n".join(rows))
    print(f"\nExpected flags met apart: {kept_all}; met by the candidate: {kept_n}. Lost: " + ("; ".join(lost) or "none"))
    print(f"Sentences flagged apart that the candidate flags: {sent_b} of {sent_a}" + (f" ({sent_b / sent_a:.0%})" if sent_a else ""))
    print("Quiets the candidate breaks: " + ("; ".join(qbroke) or "none"))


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
            ch = chance(key, sents, cand, score)
            print(f"- flag {place(key, sents)} ({s}, written for {offences}): {score} {'met' if hit else 'not met'} in {hits(cand, score, sents)} of {len(cand)} runs"
                  + (f", chance {ch:.0%}" if ch is not None else "") + (f"; {other} {'met' if o else 'not met'}" if ores else ""))
        elif hit is not None:
            print(f"- quiet {place(key, sents)} ({s}, written for {offences}): {score} {'BREAKS it' if hit else 'quiet'}" + (f"; {other} {'breaks it' if o else 'quiet'}" if ores else ""))


def more():
    """The two scores at half: every run on record of the module as shipped, with the new sealed runs."""
    rs, _ = roots(sys.argv[2:])
    sealed = E.sealed_runs(os.path.join(SINGLE, "private"), KEYS)
    clean = E.sealed_runs(os.path.join(SINGLE, "private"), KEYS, "clean")
    for mid, b, score, flag in (("t4-flow-essay001", "essay001", "forgotten-beat", ("flag", "19,20")),
                                ("t4-flow-essay004", "essay004", "forgotten-beat", ("quiet", "14")),
                                ("t4-work-own101", "own101", "work", ("flag", "25"))):
        key = text_key(b)
        new = runs_of(candidate(mid), score)
        cells = E.cell_runs(TEXTS[key], False).get(score, [])
        old = sealed.get(key, {}).get(score, [])
        oclean = clean.get(key, {}).get(score, [])
        hot = lambda runs: sum(any(r.get(int(k), 0) >= common.FLAG for k in flag[1].split(",")) for r in runs)
        for name, runs in (("primed cells", cells), ("sealed and skill-reader runs on record", old), ("sealed on record", oclean),
                           ("new sealed", new), ("all", cells + old + new), ("sealed, on record and new", oclean + new)):
            verdict = E.judge(flag[0], flag[1], runs) if runs else None
            word = ("met" if verdict else "not met") if flag[0] == "flag" else ("BROKEN" if verdict else "kept")
            print(f"- {key}:{flag[1]} {flag[0]}, {score}, {name}: {hot(runs)} of {len(runs)} runs at 4 or more, {word if runs else '-'}")


if __name__ == "__main__":
    {"build": build, "judge": judge}[sys.argv[1]](sys.argv[2:])
