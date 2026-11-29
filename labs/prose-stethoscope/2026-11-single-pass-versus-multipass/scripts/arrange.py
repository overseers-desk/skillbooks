#!/usr/bin/env python3
"""Run one text's modules as an arrangement of reader calls and keep each call's reply, rows, tokens and cost.
usage: arrange.py [--cap USD] [--mode clean|primed] [--runs N] [--jobs N] [--out DIR] <material.json>:<arrangement> ...
A material file holds one text as its modules' prompts, each as the skill's script sends it (material.py
writes one). An arrangement says which modules share a call:
  separate  each module in a call of its own, its prompt sent unchanged
  three   the modules other than flow and faults in one call
  one       every module in one call
  multi-turn  one reader, one session: the first module's prompt as the skill sends it, then each later
            module's question alone, a turn each, the reader keeping the text and its earlier replies
  multi-turn-reversed  the same, the modules asked last to first
  multi-turn-<order>   the same, in an order ORDERS names
A shared call keeps each module's criteria word for word as a group, and asks for one field of scores per
group. A turn returns its own module's rows and no other; setting the columns side by side is the caller's work.
--mode primed launches a reader as the skill does; clean launches it in a sealed room made as the
undercover skill makes one, a new room for each call, since a room is clean for its first session only.
A call whose output file exists is skipped. No call starts once the ledger passes the cap."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = "The text, each paragraph starting with its number:\n\n"
SYSTEM = "You are a careful reader of prose."
MODEL = "claude-opus-5-5"
SCALE = ("Score each sentence on the offences below. They come in groups, and each group is one field of your answer. "
         "A score is roughly how many intended readers in ten would meet the problem at that sentence (0 = none, 9 = nearly all).")
PLAIN_WHY = "in at most 15 words, what the reader meets at this sentence"
BRIDGE = "A further question on the same text, scored by itself."
ORDERS = {  # further orders of the turns; a module a text does not carry is left out
    "multi-turn-flow-reversed": "flow grain restate must-not-conclude work learning-path frame level height faults",
    "multi-turn-restate-flow": "restate flow faults height level frame learning-path work must-not-conclude grain",
    "multi-turn-grain-flow": "grain flow faults height level frame learning-path work must-not-conclude restate",
    "multi-turn-flow-fifth": "height level frame faults flow learning-path work must-not-conclude restate grain",
}
lock = threading.Lock()


def parts(prompt):
    """A module's prompt as reader line, numbered text, criteria, ground rule, output rule and what follows it."""
    head, rest = prompt.split(MARK, 1)
    paras = rest.split("\n\n")
    k = 0
    while re.match(r"\[P\d+\] ", paras[k]):
        k += 1
    tail = paras[k + 1:]  # paras[k] is the module's own sentence about scoring
    w = next(i for i, x in enumerate(tail) if x.startswith("Write a TSV and nothing else."))
    # a criterion can run over several paragraphs: a fact given as a document, such as an advertisement, sits inside it
    return {"reader": head.strip(), "text": "\n\n".join(paras[:k]), "scale": paras[k], "criteria": "\n\n".join(tail[:w - 1]),
            "ground": tail[w - 1], "output": tail[w], "after": tail[w + 1:]}


def shared(material, names):
    """One prompt for several modules: the text once, each module's criteria as a group, one field per group."""
    ps = {n: parts(material["modules"][n]["prompt"]) for n in names}
    text = {p["text"] for p in ps.values()}
    assert len(text) == 1, "the modules do not hold the same text"
    reader = next((p["reader"] for p in ps.values() if p["reader"]), "")
    counts = [len(material["modules"][n]["columns"]) for n in names]
    rules, plain = [], "Spelling and grammar do not count."
    ground = plain
    for n in names:
        p = ps[n]
        if p["ground"] != plain:
            ground += f" In group {n} alone: {p['ground']}"
        why = re.search(r"why: (.*?)\. Describe", p["output"]).group(1)
        # a module of several scores words its reason for its own form; only a one-score module's wording is a rule
        if len(material["modules"][n]["columns"]) == 1 and why != PLAIN_WHY:
            rules.append(f"In group {n} the why gives, {why}.")
        rules += [f"In group {n}: {s[0].lower()}{s[1:]}" for s in re.findall(r"(Where [^.]*\.)", p["output"])]
        rules += [a.replace("Special instruction for the why field.", f"Special instruction for the why field of group {n}.") for a in p["after"]]
    out = ("Write a TSV and nothing else. One row per sentence where any score is 2 or more, in reading order: "
           "paragraph.sentence (e.g. 3.2), TAB, then one field for each group in the order above, with a TAB between fields, "
           f"each field holding that group's scores comma-separated in the order listed ({', '.join(f'{n}: {c}' for n, c in zip(names, counts))}), "
           "TAB, why: for each group with a score of 2 or more, the group's name, a colon and what the reader meets at this sentence, "
           "in at most 15 words except as the instructions below require, with \" | \" between groups. "
           "Describe the stumble, not a way to fix it. Last line: END.")
    body = [reader] if reader else []
    body += [MARK + text.pop(), SCALE] + [f"Group {n}:\n{ps[n]['criteria']}" for n in names] + [ground, out] + rules
    return "\n\n".join(body)


def calls(material, arrangement):
    """The calls of an arrangement: (label, modules, prompt)."""
    names = list(material["modules"])
    if arrangement == "separate":
        return [(n, [n], material["modules"][n]["prompt"]) for n in names]
    if arrangement == "three":
        group = [n for n in names if n not in ("flow", "faults")]
        return [("three", group, shared(material, group))]
    if arrangement == "one":
        return [("one", names, shared(material, names))]
    if arrangement in ("multi-turn", "multi-turn-reversed") or arrangement in ORDERS:
        if arrangement in ORDERS:
            names = [n for n in ORDERS[arrangement].split() if n in names]
        elif arrangement == "multi-turn-reversed":
            names = names[::-1]
        turns = [(names[0], material["modules"][names[0]]["prompt"])]
        for n in names[1:]:
            p = parts(material["modules"][n]["prompt"])
            turns.append((n, "\n\n".join([BRIDGE, p["scale"], p["criteria"], p["ground"], p["output"]] + p["after"])))
        return [(arrangement, names, turns)]
    sys.exit(f"no arrangement named {arrangement}")


def parse(reply, material, names):
    """Rows as {paragraph.sentence: {module: [scores]}}, their reasons, the rows whose scores do not fit, and
    the rows that held the right number of scores in other fields than asked for, which are read in order."""
    counts = [len(material["modules"][n]["columns"]) for n in names]
    rows, whys, bad, regrouped = {}, {}, 0, 0
    for p, s, rest in re.findall(r"^\s*P?(\d+)\.(\d+)\t(.*)$", reply, re.M):
        f = rest.split("\t")
        k = 0
        while k < len(f) and f[k].strip() and not re.search(r"[^\d ,]", f[k]):
            k += 1
        digits = [int(x) for c in f[:k] for x in re.findall(r"\d", c)]
        slip = re.match(r"((?:\d[ ,]*){%d}\d) *,(.*)" % (sum(counts) - 1), rest) if not k else None
        if slip:  # a comma where the TAB before the reason belongs
            digits, f, k = [int(x) for x in re.findall(r"\d", slip.group(1))], [slip.group(1), slip.group(2)], 1
        if len(digits) != sum(counts):
            bad += 1
            continue
        regrouped += [len(re.findall(r"\d", c)) for c in f[:k]] != counts
        it = iter(digits)
        rows[f"{int(p)}.{int(s)}"] = {n: [next(it) for _ in range(c)] for n, c in zip(names, counts)}
        whys[f"{int(p)}.{int(s)}"] = " ".join(" ".join(f[k:]).split())
    return rows, whys, bad, regrouped


def launch(prompt, mode, resume=None):
    if mode == "primed":
        argv = ["claude", "-p", "--model", MODEL, "--tools", "", "--system-prompt", SYSTEM,
                "--setting-sources", "", "--strict-mcp-config", "--output-format", "json"] + (["--resume", resume] if resume else [])
        kw = dict(cwd=tempfile.gettempdir())
    else:
        room = tempfile.mkdtemp(prefix="office-", dir=os.environ.get("ROOMS", "/var/tmp"))
        os.makedirs(os.path.join(room, "work"))
        env = {"PATH": os.environ["PATH"], "HOME": room, "CLAUDE_CONFIG_DIR": os.path.join(room, ".claude"),
               "CLAUDE_CODE_OAUTH_TOKEN": open(os.path.expanduser("~/.jail-claude-token")).read().strip()}
        argv = ["claude", "-p", "--safe-mode", "--model", MODEL, "--tools", "", "--system-prompt", SYSTEM, "--output-format", "json"]
        kw = dict(cwd=os.path.join(room, "work"), env=env)
    t0 = time.time()
    try:
        p = subprocess.run(argv, input=prompt, capture_output=True, text=True, timeout=1200, **kw)
        d = json.loads(p.stdout[p.stdout.index("{"):])
    except Exception as e:
        return {"result": "", "error": f"{type(e).__name__}: {str(e)[:200]}", "secs": round(time.time() - t0)}
    finally:
        if mode != "primed":
            shutil.rmtree(room, ignore_errors=True)
    return {"result": d.get("result") or "", "usage": d.get("usage"), "cost": d.get("total_cost_usd"),
            "session": d.get("session_id"), "secs": round(time.time() - t0)}


def spent(ledger):
    return sum(float(l.split("\t")[1]) for l in open(ledger) if l.strip()) if os.path.exists(ledger) else 0.0


def session(job, mode, cap, out_dir):
    """The turns of one reader: each turn resumes the session the first one opened, and is kept as a call of its module."""
    mid, material, arrangement, label, names, turns, r = job
    path = lambda n: os.path.join(out_dir, f"{mid}__{arrangement}__{n}__{mode}__r{r}.json")
    ledger = os.path.join(out_dir, "ledger.tsv")
    if mode != "primed":
        return "multi-turn runs with --mode primed: a sealed room is clean for its first session only"
    if os.path.exists(path(names[-1])):
        return f"skip {mid} {arrangement} r{r}"
    with lock:
        if spent(ledger) >= cap:
            return f"cap reached, not run: {mid} {arrangement} r{r}"
    sid, lines, billed = None, [], 0.0
    for k, (n, prompt) in enumerate(turns, 1):
        res = launch(prompt, mode, resume=sid)
        sid = sid or res.get("session")
        u = res.get("usage") or {}
        if res.get("cost") is not None:  # a resumed session reports what the whole session has cost so far
            res["session_cost"], res["cost"] = res["cost"], res["cost"] - billed
            billed = res["session_cost"]
        with lock:
            open(ledger, "a").write(f"{os.path.basename(path(n))}\t{res.get('cost') or 0}\n")
        ok = "END" in res["result"] and "API Error" not in res["result"]
        rows, whys, bad, regrouped = parse(res["result"], material, [n]) if ok else ({}, {}, 0, 0)
        json.dump({"material": mid, "arrangement": arrangement, "call": n, "modules": [n], "turn": k, "mode": mode, "run": r, "model": MODEL,
                   "complete": ok, "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:12], "prompt_chars": len(prompt),
                   "rows": rows, "whys": whys, "misfit_rows": bad, "regrouped_rows": regrouped, **res}, open(path(n), "w"), indent=1, ensure_ascii=False)
        lines.append(f"{'ok ' if ok else 'BAD'} {os.path.basename(path(n))} turn {k} in={u.get('input_tokens')}+{u.get('cache_creation_input_tokens')} "
                     f"read={u.get('cache_read_input_tokens')} out={u.get('output_tokens')} ${res.get('cost')} {res['secs']}s rows={len(rows)} {res.get('error', '')}")
        if not ok or not sid:
            break
    return "\n".join(lines)


def one(job, mode, cap, out_dir):
    if job[2].startswith("multi-turn"):
        return session(job, mode, cap, out_dir)
    mid, material, arrangement, label, names, prompt, r = job
    out = os.path.join(out_dir, f"{mid}__{arrangement}__{label}__{mode}__r{r}.json")
    ledger = os.path.join(out_dir, "ledger.tsv")
    if os.path.exists(out):
        return f"skip {os.path.basename(out)}"
    with lock:
        if spent(ledger) >= cap:
            return f"cap reached, not run: {os.path.basename(out)}"
    res = launch(prompt, mode)
    u = res.get("usage") or {}
    tin = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    with lock:
        open(ledger, "a").write(f"{os.path.basename(out)}\t{res.get('cost') or 0}\n")
    # a clean call reads under a thousand tokens beside its prompt, and one that received the plugin's start-up text
    # about fifteen thousand; 3000 sits between them, over a count of the prompt's tokens that errs high
    if mode == "clean" and tin > len(prompt) / 3 + 3000:
        return f"NOT CLEAN, not kept: {os.path.basename(out)} in={tin}"
    ok = "END" in res["result"] and "API Error" not in res["result"]
    rows, whys, bad, regrouped = parse(res["result"], material, names) if ok else ({}, {}, 0, 0)
    json.dump({"material": mid, "arrangement": arrangement, "call": label, "modules": names, "mode": mode, "run": r, "model": MODEL,
               "complete": ok, "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:12], "prompt_chars": len(prompt),
               "rows": rows, "whys": whys, "misfit_rows": bad, "regrouped_rows": regrouped, **res}, open(out, "w"), indent=1, ensure_ascii=False)
    return (f"{'ok ' if ok else 'BAD'} {os.path.basename(out)} in={tin} out={u.get('output_tokens')} ${res.get('cost')} "
            f"{res['secs']}s rows={len(rows)} misfit={bad} {res.get('error', '')}")


if __name__ == "__main__":
    args, opt = sys.argv[1:], {"--cap": "25", "--mode": "primed", "--runs": "2", "--jobs": "6", "--out": os.path.join(HERE, "private", "runs")}
    while args and args[0] in opt:
        opt[args[0]] = args[1]
        args = args[2:]
    if args and args[0] == "--show":  # print the prompts of an arrangement and call nothing
        material = json.load(open(args[1].split(":")[0]))
        for label, names, prompt in calls(material, args[1].split(":")[1]):
            for n, p in (prompt if isinstance(prompt, list) else [(label, prompt)]):
                print(f"=== {n}: {', '.join(names) if n == label else 'a turn'}\n{p}\n")
        sys.exit()
    os.makedirs(opt["--out"], exist_ok=True)
    jobs = []
    for a in args:
        path, arrangement = a.rsplit(":", 1)
        material = json.load(open(path))
        mid = os.path.splitext(os.path.basename(path))[0]
        jobs += [(mid, material, arrangement, label, names, prompt, r)
                 for label, names, prompt in calls(material, arrangement) for r in range(1, int(opt["--runs"]) + 1)]
    print(f"{len(jobs)} calls, {opt['--mode']}, cap ${opt['--cap']}", flush=True)
    with ThreadPoolExecutor(int(opt["--jobs"])) as ex:
        for line in ex.map(lambda j: one(j, opt["--mode"], float(opt["--cap"]), opt["--out"]), jobs):
            print(line, flush=True)
    print(f"spent so far: ${spent(os.path.join(opt['--out'], 'ledger.tsv')):.2f}")
