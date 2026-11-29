"""What the scripts of this lab share: the scores, how a reply is read, and the corpus's CV checks as scores alone.

A check is a unit of the corpus archive that is not a lab call and holds each of the ten CV modules twice. From each
call only the scores are kept: no sentence of the text and no reason a reader wrote leaves this module, so what the
scripts print is counts and score names. A score below 2 counts as 0, since a reply lists only the sentences where
some score of its module reaches 2, and a one-score module's 0 and 1 cannot be told apart."""
import collections, hashlib, json, os, re, subprocess, tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
LABS = os.path.dirname(LAB)
REPO = os.path.dirname(os.path.dirname(LABS))
ARCHIVE = os.path.join(LABS, "corpus", "2026-11-29-pages.tar.zst")
# The skill as every test here ran it. The release these tests led to removed or rewrote most of its module files, so
# the scripts read the folder as it stood at the commit before that release, taken from git into private/ on first use.
SKILL_AT = "8ff02596"
SKILL = os.path.join(LAB, "private", f"skill-at-{SKILL_AT}")
if not os.path.isdir(SKILL):
    os.makedirs(SKILL)
    subprocess.run(f"git -C '{REPO}' archive {SKILL_AT} skills/prose-stethoscope | tar -x --strip-components=2 --exclude=__pycache__ -C '{SKILL}'",
                   shell=True, check=True)
MODEL = "claude-opus-5-5"
FLAG = 4

COLUMNS = {
    "flow": ["forgotten-beat", "unanchored-reference", "missing-link", "out-of-order", "repetition", "contradiction",
             "purpose-unclear", "register-shift", "long-dependency"],
    "faults": ["total", "defensive", "glib", "explained-to", "lowered-standing"],
}
for _m in ("height", "level", "frame", "learning-path", "work", "must-not-conclude", "restate", "grain", "infantilization"):
    COLUMNS[_m] = [_m]
CV_MODULES = ["flow", "faults", "height", "level", "frame", "learning-path", "work", "must-not-conclude", "restate", "grain"]
SCORES = [(m, c) for m in CV_MODULES + ["infantilization"] for c in COLUMNS[m]]  # every score, as (module, column)
CV_SCORES = [s for s in SCORES if s[0] != "infantilization"]  # the scores a CV check runs
NAME = {s: s[1] for s in SCORES}
MODULE_OF = {c: m for m, c in SCORES}
SPLIT = re.compile(r'(?<=[.?!:])\s+(?=[A-Z"*“‘])')


def rows(reply, n):
    """A reply's rows as {(paragraph, sentence): [n scores]}, read as the skill's script reads them; None if incomplete."""
    if "END" not in reply or "API Error" in reply:
        return None
    out = {}
    for p, s, sc, _ in re.findall(rf"^\s*P?(\d+)\.(\d+)\t((?:\d[ ,]*){{{n - 1}}}\d) *[\t,](.*)$", reply, re.M):
        out[(int(p), int(s))] = [int(x) for x in re.findall(r"\d", sc)]
    return out


def floor(v):
    return v if v >= 2 else 0


def template_tail(module):
    """The literal pieces of a module's shipped prompt after {text}, to tell a call made with that wording."""
    path = os.path.join(SKILL, f"{module}.md")
    if not os.path.exists(path):
        return None
    body = open(path).read().split("\n---\n", 1)[1]
    tail = body.split("{text}", 1)[1]
    return [p.strip() for p in re.split(r"\{[a-z-]+\}", tail) if p.strip()]


def shipped(prompt, pieces):
    if pieces is None:
        return None
    tail = prompt.split("Score each sentence", 1)[-1]
    tail = "Score each sentence" + tail if "Score each sentence" in prompt else tail
    pos = 0
    for piece in pieces:
        for line in piece.split("\n"):
            line = line.strip()
            if not line:
                continue
            i = tail.find(line, pos)
            if i < 0:
                return False
            pos = i + len(line)
    return True


def checks(archive=ARCHIVE, modules=CV_MODULES):
    """The corpus's CV checks that hold every module named twice, each call valid: complete, the opus reader, every row
    read. Each is {unit, reader, sents, digest, runs: {module: [run, run]}, shipped: {module: bool}}, a run being
    {(paragraph, sentence): [scores]}, sents the sentences the skill's splitter finds in the text the prompt holds, and
    digest a short hash of each sentence and of the reader line, so that checks of one text or one post can be grouped
    without holding their words, and kind each sentence's sort: the sentences in its paragraph (1, 2, 3 or more) and its
    length (under 12 words, under 25, longer), which tells a CV's lines of a list from the prose of its summary."""
    units = collections.defaultdict(list)
    tf = tarfile.open(archive, "r:zst")
    for m in tf:
        if m.isfile() and not m.name.split("/")[1].endswith("-lab"):
            units[m.name.rsplit("/", 1)[0]].append(m)
    tails = {m: template_tail(m) for m in modules}
    out, dropped = [], collections.Counter()
    for unit, ms in sorted(units.items()):
        calls = [json.load(tf.extractfile(m)) for m in sorted(ms, key=lambda m: m.name)]
        if collections.Counter(c["module"] for c in calls) != collections.Counter({m: 2 for m in modules}):
            continue
        runs, ok, ship = collections.defaultdict(list), True, {}
        for c in calls:
            r = rows(c["reply"], len(COLUMNS[c["module"]])) if c["complete"] and c["model"] == MODEL else None
            if r is None:
                ok = False
                dropped[c["module"]] += 1
                break
            runs[c["module"]].append(r)
            ship[c["module"]] = ship.get(c["module"], True) and bool(shipped(c["prompt"], tails[c["module"]]))
        if not ok:
            dropped["checks"] += 1
            continue
        prompt = next(c["prompt"] for c in calls if c["module"] == "flow")
        paras = re.findall(r"^\[P(\d+)\] (.*)$", prompt, re.M)
        split = [(int(p), si, s) for p, x in paras for si, s in enumerate(SPLIT.split(x), 1)]
        sents = [(p, si) for p, si, _ in split]
        digest = {(p, si): hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:12] for p, si, s in split}
        size = collections.Counter(p for p, _, _ in split)
        kind = {(p, si): (min(size[p], 3), 0 if len(s.split()) < 12 else 1 if len(s.split()) < 25 else 2) for p, si, s in split}
        out.append({"unit": unit, "reader": hashlib.sha1((calls[0]["reader"] or "").encode()).hexdigest()[:12],
                    "sents": sents, "digest": digest, "kind": kind, "runs": dict(runs), "shipped": ship})
    return out, dropped


def table(check, scores=CV_SCORES):
    """One check as a sentence-by-score table: keys, and for each score its two runs as lists of floored scores. A
    sentence is any the splitter finds or any a reply names."""
    keys = set(check["sents"])
    for m in {s[0] for s in scores}:
        for r in check["runs"][m]:
            keys |= set(r)
    keys = sorted(keys)
    cols = {}
    for m, c in scores:
        i = COLUMNS[m].index(c)
        cols[(m, c)] = [[floor(r.get(k, [0] * len(COLUMNS[m]))[i]) for k in keys] for r in check["runs"][m]]
    return keys, cols
