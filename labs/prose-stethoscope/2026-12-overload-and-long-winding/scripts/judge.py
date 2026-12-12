#!/usr/bin/env python3
"""Judge the sentences the arms flag by rewriting them, as this lab's README describes.
usage: judge.py items | rewrite J | compare J | verdicts J
  items     every sentence a construction vector other than agent-demotion flags, in any arm and run that
            private/all.tsv holds, and control sentences that no arm flags, written to private/judge/items.tsv
  rewrite   a prompt for each text asking a fresh agent to rewrite every listed sentence so that the text's reader
            takes it in more easily with nothing lost; flagged and control sentences are listed alike, in text order
  compare   once the rewrites are in, a prompt for each text showing each sentence's paragraph once with the original
            and once with each version, lettered in an order drawn at random, for a second fresh agent to choose among
  verdicts  joins the choices to the items and prints, for each arm, its flags a run by verdict and confidence
J names a judging and how it asks: j1 has one version a sentence, chosen against the original; j2 has up to three
versions of different kinds, a choice among all copies with a dropped fact or link reported apart from a shift of
emphasis, and one calibration item, the owner's sentence beside the rewrite he called good. Each judging's prompts,
replies, order.tsv and verdicts.tsv sit under private/judge/J/.
Verdicts: "better", a version chosen that leaves nothing out; "loses", a version chosen that leaves something out;
"worse", the original chosen; "same", none chosen; "none", the rewriter found no better version."""
import collections, os, random, re, sys

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JUDGE = os.path.join(LAB, "private", "judge")
sys.path.insert(0, os.path.join(LAB, "../2026-12-density-and-relevance-in-cvs/scripts"))
sys.path.insert(0, os.path.join(LAB, "../../../skills/prose-stethoscope"))
sys.dont_write_bytecode = True
from cvtext import seen_words
from stethoscope import units, SPLIT

CONTROLS = 5  # control sentences a text
SEED = 20261212
CALIBRATION = {("j2124", "3.2"): "I designed TokenScript, the protocol under the company's products, and led the engineers who built it. "
                                 "Those products reached more than 3 million wallets."}  # the owner called this rewrite good

REWRITE = {
    "j1": """{reader}

Below is a CV, each paragraph starting with its number, and after it a list of sentences from it, each named by paragraph.sentence.

For each listed sentence, write the version you would put in its place so that this reader takes in what it says more easily at one reading, with nothing lost. Every fact, figure, name and claim it makes stays, and it still sounds like its author. You may split it into two or more sentences, reorder it, or drop words that carry nothing. Where you find no version that is better with nothing lost, write NONE and, in a few words, why; that is an answer like any other.

The CV:

{text}

The sentences:

{listing}

Write a TSV and nothing else. One row a listed sentence, in the order listed: paragraph.sentence, TAB, your version, or NONE followed by your reason. Last line: END.""",
    "j2": """{reader}

Below is a CV, each paragraph starting with its number, and after it a list of sentences from it, each named by paragraph.sentence.

For each listed sentence, write up to three versions you might put in its place, so that this reader takes in what it says more easily at one reading with nothing lost: every fact and figure stays, and so does every link between them, such as "by", "so that" or "because", and it still sounds like its author. Make the versions different in kind: one a single sentence, rebuilt, or with words gone that tell the reader nothing; one split into two or more sentences; one in any other way you judge best. Where you find no version that is better with nothing lost, write NONE and, in a few words, why; that is an answer like any other.

The CV:

{text}

The sentences:

{listing}

Write a TSV and nothing else. One row a listed sentence, in the order listed: paragraph.sentence, then each version after a TAB of its own, or a single NONE followed by your reason. Last line: END.""",
}

COMPARE = {
    "j1": """{reader}

Each item below is one paragraph of this reader's CV, given twice. The two copies differ in one sentence only: version A and version B.

For each item, say which copy you would rather this reader met: A, B, or same where neither is better. Then say what one version loses or changes that the other says, if anything: a fact, a figure, a name, a claim, or an emphasis the author seems to have chosen, naming the version that loses it. Then say how sure you are of your choice: high or low.

{listing}

Write a TSV and nothing else. One row an item, in the order given: item number, TAB, A or B or same, TAB, what is lost or changed and in which version, or none, TAB, high or low. Last line: END.""",
    "j2": """{reader}

Each item below is one paragraph of this reader's CV, given in two or more copies, lettered. The copies differ in one sentence only.

For each item, say which copy you would rather this reader met, by its letter, or same where none is better than the rest. Then say what the copy you chose leaves out that another copy says, if anything: a fact, a figure, a name, a claim, or a link between two of them, such as which led to which. Then, apart from that, say whether the copy you chose shifts an emphasis the author seems to have chosen. Then say how sure you are of your choice: high or low.

{listing}

Write a TSV and nothing else. One row an item, in the order given: item number, TAB, the letter or same, TAB, what the chosen copy leaves out and which copy has it, or none, TAB, the emphasis it shifts, or none, TAB, high or low. Last line: END.""",
}


def tsv(path):
    head, *lines = open(path).read().splitlines()
    head = head.split("\t")
    return [dict(zip(head, l.split("\t"))) for l in lines]


def texts():
    return {r["name"]: r for r in tsv(os.path.join(LAB, "private", "texts.tsv"))}


def paragraphs(name):
    lines = seen_words(open(os.path.join(LAB, texts()[name]["path"])).read()).split("\n")
    if lines and lines[0].startswith("#"):
        lines = lines[1:]
    return units(lines)


def order_key(sid):
    return tuple(map(int, sid.split(".")))


def flags():
    """(text, sentence) -> {(arm, run): construction cell} for every load or length flag in private/all.tsv, and the runs."""
    rows = [l.split("\t") for l in open(os.path.join(LAB, "private", "all.tsv")).read().splitlines()]
    ci = next(i for i, c in enumerate(rows[0]) if c.startswith("construction"))
    out, runs = collections.defaultdict(dict), collections.defaultdict(set)
    for r in rows[1:]:
        arm, text, sid, run, cell = r[0], r[1], r[2], r[3], r[ci]
        runs[(arm, text)].add(run)
        if "*" in "".join(cell.split(",")[1:]):
            out[(text, sid)][(arm, run)] = cell
    return out, runs


def items():
    os.makedirs(JUDGE, exist_ok=True)
    flagged, _ = flags()
    rnd = random.Random(SEED)
    rows = []
    for name in texts():
        paras = paragraphs(name)
        for sid in sorted({sid for (t, sid) in flagged if t == name}, key=order_key):
            p, s = order_key(sid)
            rows.append((name, sid, "flagged", SPLIT.split(paras[p - 1])[s - 1]))
        quiet = [(f"{p}.{s}", x) for p, para in enumerate(paras, 1) for s, x in enumerate(SPLIT.split(para), 1)
                 if len(x.split()) >= 15 and (name, f"{p}.{s}") not in flagged and not re.search(r"\s[-—|]\s", x)]  # no job headings
        for sid, x in sorted(rnd.sample(quiet, min(CONTROLS, len(quiet))), key=lambda q: order_key(q[0])):
            rows.append((name, sid, "control", x))
    with open(os.path.join(JUDGE, "items.tsv"), "w") as f:
        f.write("text\tsentence\tkind\toriginal\n")
        f.writelines("\t".join(r) + "\n" for r in rows)
    print(dict(collections.Counter((r[0], r[2]) for r in rows)))


def rewrite(j):
    os.makedirs(os.path.join(JUDGE, j), exist_ok=True)
    rows, t = tsv(os.path.join(JUDGE, "items.tsv")), texts()
    for name in t:
        paras = paragraphs(name)
        text = "\n\n".join(f"[P{n}] {p}" for n, p in enumerate(paras, 1))
        mine = sorted((r for r in rows if r["text"] == name), key=lambda r: order_key(r["sentence"]))  # controls among the rest
        listing = "\n".join(f"{r['sentence']}: {r['original']}" for r in mine)
        path = os.path.join(JUDGE, j, f"{name}.rewrite.prompt")
        open(path, "w").write(REWRITE[j].format(reader=t[name]["reader"], text=text, listing=listing))
        print(path)


def versions(j, name):
    """sentence -> its versions, or ["NONE: reason"]."""
    out = {}
    for line in open(os.path.join(JUDGE, j, f"{name}.rewrite.reply")).read().splitlines():
        m = re.match(r"^\s*P?(\d+\.\d+)\t(.+)$", line)
        if m:
            out[m.group(1)] = [v.strip() for v in m.group(2).split("\t") if v.strip()]
    return out


def compare(j):
    rows, t = tsv(os.path.join(JUDGE, "items.tsv")), texts()
    rnd = random.Random(SEED + 1)
    with open(os.path.join(JUDGE, j, "order.tsv"), "w") as order:
        order.write("text\titem\tsentence\tcopies\n")
        for name in t:
            paras, new = paragraphs(name), versions(j, name)
            blocks = []
            todo = [(r["sentence"], new.get(r["sentence"], [])) for r in rows if r["text"] == name]
            if j != "j1":
                todo += [(f"{sid}-cal", [v]) for (tx, sid), v in CALIBRATION.items() if tx == name]
            for sid, vs in todo:
                if not vs or vs[0].upper().startswith("NONE"):
                    continue
                p, s = order_key(sid.split("-")[0])
                parts = SPLIT.split(paras[p - 1])
                copies = [("original", parts[s - 1])] + [(f"v{k}", v) for k, v in enumerate(vs[:1] if j == "j1" else vs[:3], 1)]
                rnd.shuffle(copies)
                letters = "ABCD"
                lines = [f"{letters[i]}: " + " ".join(parts[:s - 1] + [c[1]] + parts[s:]) for i, c in enumerate(copies)]
                blocks.append(f"Item {len(blocks) + 1}\n" + "\n".join(lines))
                order.write(f"{name}\t{len(blocks)}\t{sid}\t" + ",".join(f"{letters[i]}={c[0]}" for i, c in enumerate(copies)) + "\n")
            path = os.path.join(JUDGE, j, f"{name}.compare.prompt")
            open(path, "w").write(COMPARE[j].format(reader=t[name]["reader"], listing="\n\n".join(blocks)))
            print(path, len(blocks))


def choices(j, name):
    out = {}
    for line in open(os.path.join(JUDGE, j, f"{name}.compare.reply")).read().splitlines():
        f = [x.strip() for x in line.split("\t")]
        m = re.match(r"^(?:Item\s*)?(\d+)$", f[0], re.I) if f else None
        if m and len(f) >= 4 and f[-1].lower() in ("high", "low"):
            out[m.group(1)] = {"pick": f[1].upper() if f[1].lower() != "same" else "same", "lost": f[2],
                               "emphasis": f[3] if len(f) > 4 else "", "sure": f[-1].lower()}
    return out


def verdicts(j):
    rows = tsv(os.path.join(JUDGE, "items.tsv"))
    order = {(o["text"], o["sentence"]): o for o in tsv(os.path.join(JUDGE, j, "order.tsv"))}
    picked = {name: choices(j, name) for name in texts()}
    nothing = lambda s: not s or re.match(r"^(none|nothing)\b", s, re.I)
    out = []
    for r in rows + [{"text": t, "sentence": f"{s}-cal", "kind": "calibration", "original": ""} for (t, s) in CALIBRATION if j != "j1"]:
        key, vs = (r["text"], r["sentence"]), versions(j, r["text"]).get(r["sentence"].split("-")[0], [])
        if r["kind"] != "calibration" and (not vs or vs[0].upper().startswith("NONE")):
            out.append((r, "none", "", vs[0][4:].strip(" :-") if vs else "", "", ""))
            continue
        o = order[key]
        copies = dict(c.split("=") for c in o["copies"].split(","))
        c = picked[r["text"]].get(o["item"], {"pick": "?", "lost": "", "emphasis": "", "sure": "?"})
        chosen = copies.get(c["pick"], c["pick"])
        if chosen == "same":
            v = "same"
        elif chosen == "original":
            v = "worse"
        elif chosen.startswith("v"):
            v = "better" if nothing(c["lost"]) else "loses"
        else:
            v = "?"
        out.append((r, v, c["sure"], c["lost"], c["emphasis"], chosen))
    with open(os.path.join(JUDGE, j, "verdicts.tsv"), "w") as f:
        f.write("text\tsentence\tkind\tverdict\tsure\tleaves out\temphasis\tchosen\toriginal\tversions\n")
        for r, v, sure, lost, emph, chosen in out:
            vs = versions(j, r["text"]).get(r["sentence"].split("-")[0], [])
            f.write("\t".join([r["text"], r["sentence"], r["kind"], v, sure, lost, emph, chosen, r["original"], " || ".join(vs)]) + "\n")
    keys = ["better-high", "better-low", "same-low", "same-high", "worse-low", "worse-high", "loses-low", "loses-high", "none"]
    label = lambda v, s: v + ("-" + s if v != "none" else "")
    print("kind\t" + "\t".join(keys))
    for kind in ("flagged", "control", "calibration"):
        cnt = collections.Counter(label(v, s) for r, v, s, *_ in out if r["kind"] == kind)
        print(kind + "\t" + "\t".join(str(cnt[k]) for k in keys))
    verdict = {(r["text"], r["sentence"]): label(v, s) for r, v, s, *_ in out}
    flagged, runs = flags()
    per = collections.defaultdict(collections.Counter)
    for (text, sid), by in flagged.items():
        for (arm, run) in by:
            per[(arm, text)][verdict.get((text, sid), "?")] += 1
    print("\narm\ttext\truns\tflags a run\t" + "\t".join(keys))
    for (arm, text), cnt in sorted(per.items()):
        n = len(runs[(arm, text)])
        print(f"{arm}\t{text}\t{n}\t{sum(cnt.values()) / n:.1f}\t" + "\t".join(f"{cnt[k] / n:.1f}" for k in keys))


step = sys.argv[1]
if step == "items":
    items()
else:
    {"rewrite": rewrite, "compare": compare, "verdicts": verdicts}[step](sys.argv[2])
