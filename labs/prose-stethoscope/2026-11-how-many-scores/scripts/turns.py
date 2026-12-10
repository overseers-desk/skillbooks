#!/usr/bin/env python3
"""Whole arrangements of modules asked a turn each of one sealed reader, as the skill asks them by default, and their judging.
usage: turns.py run --root cv=<CV root> --root essay=<essay root> [--runs N] [--jobs N] [--cap USD] <arrangement>:<base>[,<base>...] ...
       turns.py judge --root cv=<CV root> --root essay=<essay root> <arrangement>,<arrangement> <base>[,<base>...]
An arrangement is a name in ARRANGEMENTS: an ordered list of (module name, module file, facts to set). The first module's
whole prompt opens the session and each later module's question follows alone, as stethoscope.turns() lays them out.
One claude process is fed the turns on stdin as stream-json, in a sealed room made for it and removed after, so the
room's first session is its only one; a turn whose input exceeds what its session has said so far by more than 3,000
tokens, and is not that amount counted twice, is reported as not clean. Each turn is kept in private/calls/turns as <base>__<arrangement>__<module>__r<n>.json.
judge prints, for two arrangements on the same bases, each module's flags a run, and the objections of strength owner,
author or accepted and the kept lines that any score of the arrangement scores 4 or more, by share of runs. Counts,
score names and sentence numbers only."""
import json, os, re, shutil, statistics, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import candidates as C

OUT = os.path.join(C.OUT, "turns")
CAND = C.CAND
FRAME = {"frame": "taken-for"}
# The module files as the five-module release shipped them, which the released arrangements below were run on. Flow
# has since become two questions, so they are read at that release's last commit, taken from git into private/ on first use.
RELEASED_AT = "da6173e0"
RELEASED = os.path.join(C.common.LAB, "private", f"skill-at-{RELEASED_AT}")
if not os.path.isdir(RELEASED):
    os.makedirs(RELEASED)
    subprocess.run(f"git -C '{C.common.REPO}' archive {RELEASED_AT} skills/prose-stethoscope | tar -x --strip-components=2 --exclude=__pycache__ -C '{RELEASED}'",
                   shell=True, check=True)
ARRANGEMENTS = {
    # a CV as the skill's page names its modules, in the order it asks for
    "cv-shipped": [("flow", "flow", {}), ("faults", "faults", {}), ("height", "height", {}), ("level", "level", {}), ("frame", "frame", FRAME),
                   ("learning-path", "learning-path", {}), ("work", "work", {}), ("must-not-conclude", "must-not-conclude", {})],
    "essay-shipped": [("flow", "flow", {}), ("faults", "faults", {}), ("height", "height", {})],
    "brief-shipped": [("flow", "flow", {}), ("faults", "faults", {}), ("infantilization", "infantilization", {})],
    # the recut tests 3 and 8 support: shouted in lowered-standing's place in faults, frame's question carried by
    # must-not-conclude's fact, and no infantilization module
    "cv-recut": [("flow", "flow", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}), ("height", "height", {}), ("level", "level", {}),
                 ("learning-path", "learning-path", {}), ("work", "work", {}), ("must-not-conclude", C.MNCF, FRAME)],
    # a module for each of the owner's axes above the sentence: stance, narration, selection
    "cv-axes": [("flow", "flow", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}), ("stance", f"{CAND}/stance/stance.md", {}),
                ("learning-path", "learning-path", {}), ("selection", f"{CAND}/selection/selection.md", {})],
    # the modules by loading and diagnosis, each asked as the tests allow: level with frame, every other score above the sentence alone
    "cv-shaped": [("flow", "flow", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}), ("height", "height", {}), ("standing", f"{CAND}/standing/standing.md", {}),
                  ("learning-path", "learning-path", {}), ("work", "work", {}), ("must-not-conclude", "must-not-conclude", {})],
    "cv-shaped-merged": [("flow", f"{CAND}/flow-merged/flow.md", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}), ("height", "height", {}),
                         ("standing", f"{CAND}/standing/standing.md", {}), ("learning-path", "learning-path", {}), ("work", "work", {}),
                         ("must-not-conclude", "must-not-conclude", {})],
    "cv-recut-merged": [("flow", f"{CAND}/flow-merged/flow.md", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}), ("height", "height", {}), ("level", "level", {}),
                        ("learning-path", "learning-path", {}), ("work", "work", {}), ("must-not-conclude", C.MNCF, FRAME)],
    "brief-merged": [("flow", f"{CAND}/flow-merged/flow.md", {}), ("faults", f"{CAND}/faults-swap/faults.md", {})],
    "essay-merged": [("flow", f"{CAND}/flow-merged/flow.md", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}), ("height", "height", {})],
    # a module is a question: impression and selection each written as a whole, five turns on a CV
    "cv-whole": [("flow", "flow", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}), ("height", "height", {}),
                 ("impression", f"{CAND}/whole-3/impression.md", {}), ("selection", f"{CAND}/whole-selection/selection.md", {})],
    # cv-whole as released, the acceptance run of that release: the released files, whose prompts are cv-whole's
    # the released modules with impression's two scores asked as two questions: level as it shipped before the release,
    # unwanted as must-not-conclude carrying frame's question (test 3)
    "cv-fix": [("flow", f"{RELEASED}/flow.md", {}), ("faults", f"{RELEASED}/faults.md", {}), ("footing", f"{RELEASED}/footing.md", {}),
               ("level", "level", {}), ("must-not-conclude", C.MNCF, FRAME), ("selection", f"{RELEASED}/selection.md", {})],
    # the files as they now ship: impression asks its two questions from the skill's questions/ folder
    "cv-fix-shipped": [("flow", f"{RELEASED}/flow.md", {}), ("faults", f"{RELEASED}/faults.md", {}), ("footing", f"{RELEASED}/footing.md", {}),
                       ("level", f"{RELEASED}/questions/level.md", {}), ("unwanted", f"{RELEASED}/questions/unwanted.md", {"unwanted": "must-not-conclude"}),
                       ("selection", f"{RELEASED}/selection.md", {})],
    # the released five, impression as one shared question asked second, straight after flow
    "cv-impression-second": [("flow", f"{CAND}/../private/skill-at-6aa18325/flow.md", {}), ("impression", f"{CAND}/whole-3/impression.md", {}),
                             ("faults", f"{CAND}/faults-swap/faults.md", {}), ("footing", f"{CAND}/../private/skill-at-6aa18325/footing.md", {}),
                             ("selection", f"{CAND}/whole-selection/selection.md", {})],
    # the same, impression asked third, after the two base modules, the earliest the skill's order allows
    "cv-impression-third": [("flow", f"{CAND}/../private/skill-at-6aa18325/flow.md", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}),
                            ("impression", f"{CAND}/whole-3/impression.md", {}), ("footing", f"{CAND}/../private/skill-at-6aa18325/footing.md", {}),
                            ("selection", f"{CAND}/whole-selection/selection.md", {})],
    "cv-released": [("flow", f"{RELEASED}/flow.md", {}), ("faults", f"{RELEASED}/faults.md", {}), ("footing", f"{RELEASED}/footing.md", {}),
                    ("impression", f"{RELEASED}/impression.md", {"unwanted": "must-not-conclude"}), ("selection", f"{RELEASED}/selection.md", {})],
    "essay-recut": [("flow", "flow", {}), ("faults", f"{CAND}/faults-swap/faults.md", {}), ("height", "height", {})],
    "brief-recut": [("flow", "flow", {}), ("faults", f"{CAND}/faults-swap/faults.md", {})],
}
lock = threading.Lock()


def prompts(arrangement, b, rootd):
    """[(module name, columns, the text of its turn)] for one base."""
    m, text, where, tid, label = C.base(b, rootd)
    meta = C.run.load(f"{rootd[label]}/texts/{tid}.md")[0]
    facts = {k: x[0] for k, x in meta.items() if k not in C.run.NOT_SLOTS}
    facts.setdefault("reader", "")
    out = []
    for i, (name, module, extra) in enumerate(ARRANGEMENTS[arrangement]):
        f = dict(facts)
        for k, v in extra.items():
            f[k] = f[v] if v in f else v
        _, cols, prompt = C.fill(module, f, text)
        out.append((name, cols, prompt if not i else C.stethoscope.BRIDGE + "\n\n" + prompt.split(text, 1)[1].strip()))
    return out, where


def session(turns):
    room = tempfile.mkdtemp(prefix="office-", dir=os.environ.get("ROOMS", "/var/tmp")); os.makedirs(room + "/work")
    env = {"PATH": os.environ["PATH"], "HOME": room, "CLAUDE_CONFIG_DIR": room + "/.claude",
           "CLAUDE_CODE_OAUTH_TOKEN": open(os.path.expanduser("~/.jail-claude-token")).read().strip()}
    argv = ["claude", "-p", "--safe-mode", "--model", C.arrange.MODEL, "--tools", "", "--system-prompt", C.arrange.SYSTEM,
            "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
    out, billed = [], 0.0
    p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, cwd=room + "/work", env=env)
    try:
        for prompt in turns:
            t0 = time.time()
            p.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": prompt}}) + "\n"); p.stdin.flush()
            res = None
            while time.time() - t0 < 1500:
                line = p.stdout.readline()
                if not line:
                    break
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") == "result":
                    res = d; break
            if res is None:
                out.append({"result": "", "error": "no result event", "secs": round(time.time() - t0)}); break
            cost = res.get("total_cost_usd") or 0.0
            out.append({"result": res.get("result") or "", "usage": res.get("usage"), "cost": cost - billed, "secs": round(time.time() - t0)})
            billed = cost
    finally:
        try:
            p.stdin.close(); p.wait(timeout=20)
        except Exception:
            p.kill()
        shutil.rmtree(room, ignore_errors=True)
    return out


def parse(reply, cols, where):
    rows = {}
    for pp, ss, sc in re.findall(r"^\s*P?(\d+)\.(\d+)\t([\d ,]+)\t", reply, re.M):
        d = [int(x) for x in re.findall(r"\d", sc)]
        k = f"{int(pp)}.{int(ss)}"
        if len(d) == len(cols) and k in where:
            rows[where[k]] = d
    return rows


def one(job, cap):
    arrangement, b, r, turns, where = job
    path = lambda n: os.path.join(OUT, f"{b}__{arrangement}__{n}__r{r}.json")
    ledger = os.path.join(OUT, "ledger.tsv")
    if os.path.exists(path(turns[-1][0])):
        return f"skip {b} {arrangement} r{r}"
    with lock:
        if C.arrange.spent(ledger) >= cap:
            return f"cap reached, not run: {b} {arrangement} r{r}"
    res = session([t for _, _, t in turns])
    lines, said = [], 0
    for (name, cols, prompt), x in zip(turns, res):
        u = x.get("usage") or {}
        tin = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        # the start-up text adds about fourteen thousand tokens; a turn the CLI answers in two requests reports its input twice
        base = said + len(prompt) / 3
        clean = tin <= base + 3000 or abs(tin - 2 * base) <= 3000
        said = tin + (u.get("output_tokens") or 0)
        ok = "END" in x["result"] and "API Error" not in x["result"]
        rows = parse(x["result"], cols, where) if ok else {}
        with lock:
            open(ledger, "a").write(f"{os.path.basename(path(name))}\t{x.get('cost') or 0}\n")
        if clean:
            json.dump({"base": b, "arrangement": arrangement, "module": name, "columns": cols, "run": r, "complete": ok, "rows": rows,
                       "prompt_chars": len(prompt), **x}, open(path(name), "w"), indent=1, ensure_ascii=False)
        lines.append(f"{'ok ' if ok else 'BAD'}{'' if clean else ' NOT CLEAN, not kept'} {os.path.basename(path(name))} in={tin} out={u.get('output_tokens')} ${x.get('cost', 0):.3f} {x['secs']}s rows={len(rows)} {x.get('error', '')}")
    if len(res) < len(turns):
        lines.append(f"BAD {b} {arrangement} r{r}: the session ended after {len(res)} of {len(turns)} turns")
    return "\n".join(lines)


def runs(arrangement, b):
    """[{score: {sentence number: score}}], one for each run in which every module of the arrangement has a complete reply
    in the form asked; a run with a reply that slipped in form is left out whole."""
    out = []
    for r in range(1, 21):
        d, whole = {}, True
        for name, _, _ in ARRANGEMENTS[arrangement]:
            f = os.path.join(OUT, f"{b}__{arrangement}__{name}__r{r}.json")
            if not os.path.exists(f):
                whole = False; break
            x = json.load(open(f))
            like = len(re.findall(r"^\s*P?\d+\.\d+\b", x["result"], re.M))
            if not x["complete"] or len(x["rows"]) < like / 2:  # a reply whose rows mostly do not parse has slipped in form
                whole = False; break
            for i, c in enumerate(x["columns"]):
                d.setdefault(c, {}).update({int(k): v[i] for k, v in x["rows"].items()})
        if whole:
            out.append(d)
    return out


def judge(args):
    C.load(args)
    rest = [a for i, a in enumerate(args) if a != "--root" and (i == 0 or args[i - 1] != "--root")]
    pair, bases = rest[0].split(","), rest[1].split(",")
    data = {a: {b: runs(a, b) for b in bases} for a in pair}
    print(f"\n### {pair[0]} against {pair[1]}, a turn each of one sealed reader\n\nTexts: {', '.join(C.text_key(b) for b in bases)}. Runs a text: " +
          "; ".join(f"{a} {sorted({len(v) for v in data[a].values()})}" for a in pair) + ".\n")
    scores = {a: [c for b in bases for r in data[a][b][:1] for c in r] for a in pair}
    allc = list(dict.fromkeys(scores[pair[0]] + scores[pair[1]]))
    print("| Score | " + " | ".join(f"{a}: flags a run" for a in pair) + " |\n|---|---|---|")
    tot = {a: 0.0 for a in pair}
    for c in allc:
        row = []
        for a in pair:
            v = sum(statistics.mean(sum(x >= C.common.FLAG for x in r.get(c, {}).values()) for r in data[a][b]) for b in bases if data[a][b]) if c in scores[a] else None
            tot[a] += v or 0.0
            row.append("not asked" if v is None else f"{v:.2f}")
        print(f"| {c} | " + " | ".join(row) + " |")
    print("| every score | " + " | ".join(f"{tot[a]:.2f}" for a in pair) + " |")
    cost = {a: [] for a in pair}
    for a in pair:
        for b in bases:
            for r in range(1, 21):
                fs = [os.path.join(OUT, f"{b}__{a}__{n}__r{r}.json") for n, _, _ in ARRANGEMENTS[a]]
                if all(os.path.exists(f) for f in fs):
                    cost[a].append(sum(json.load(open(f)).get("cost") or 0 for f in fs))
    print("\nCost of one run, mean: " + "; ".join(f"{a} ${statistics.mean(v):.2f} over {len(ARRANGEMENTS[a])} turns" for a, v in cost.items() if v))
    any_hit = lambda arr, sents: sum(any(col.get(int(k), 0) >= C.common.FLAG for col in r.values() for k in sents.split(",")) for r in arr)
    for w, word in (("strong", "Objections of strength owner, author or accepted scored 4 or more by some score, as a share of runs"),
                    ("kept", "Kept lines scored 4 or more by some score, as a share of runs")):
        sums, diff = {a: 0.0 for a in pair}, []
        n = 0
        for b in bases:
            k = C.text_key(b)
            for sn in sorted(C.lines(k)[w], key=lambda x: int(x.split(",")[0])):
                n += 1
                h = [any_hit(data[a][b], sn) / len(data[a][b]) if data[a][b] else 0.0 for a in pair]
                for a, x in zip(pair, h):
                    sums[a] += x
                if h[0] != h[1]:
                    diff.append(f"{C.place(k, sn)} {h[0]:.2f} -> {h[1]:.2f}")
        print(f"\n{word}, summed over {n} lines: " + "; ".join(f"{a} {sums[a]:.2f}" for a in pair))
        print("- where they differ: " + ("; ".join(diff) or "nowhere"))


if __name__ == "__main__":
    args = sys.argv[2:]
    if sys.argv[1] == "judge":
        judge(args)
    else:
        _, rootd = C.roots(args)
        opt = {"--runs": "3", "--jobs": "4", "--cap": "20"}
        rest, i = [], 0
        while i < len(args):
            if args[i] in opt:
                opt[args[i]] = args[i + 1]; i += 2
            elif args[i] == "--root":
                i += 2
            else:
                rest.append(args[i]); i += 1
        os.makedirs(OUT, exist_ok=True)
        jobs = []
        for spec in rest:
            a, bs = spec.split(":")
            for b in bs.split(","):
                turns, where = prompts(a, b, rootd)
                jobs += [(a, b, r, turns, where) for r in range(1, int(opt["--runs"]) + 1)]
        with ThreadPoolExecutor(int(opt["--jobs"])) as ex:
            for line in ex.map(lambda j: one(j, float(opt["--cap"])), jobs):
                print(line, flush=True)
        print(f"spent in this folder: ${C.arrange.spent(os.path.join(OUT, 'ledger.tsv')):.2f}")
