#!/usr/bin/env python3
"""Draw a sample of our CVs and of the comparables and write each reader's prompts.
usage: prepare.py CAREER_REPO OUT_DIR [--ours N] [--old N] [--new N] [--seed S]
Each CV gets a folder OUT_DIR/<doc>/ holding its draft as the reader sees it, overload.1.prompt (the whole first
question) and bearing.1.prompt (the second question alone, for the same reader). OUT_DIR/sample.tsv lists the sample.
A comparable is drawn from the CV documents of 400 to 1,600 words, old ones dated 2022 or earlier."""
import argparse, os, random, subprocess, sys
from cvtext import seen_words, documents

HERE = os.path.dirname(os.path.abspath(__file__))
STETH = os.path.join(HERE, "../../../../skills/prose-stethoscope/stethoscope.py")
READER = "The reader is a hiring manager filling the post of {post}. They are going through a pile of applications to decide whom to call, give each CV a minute or two on this first pass, and know the field."
FOR = "They are deciding whether to call this person about the post of {post}, and came for what shows the person can do that job."
BRIDGE = "A further question on the same text, scored by itself."

ap = argparse.ArgumentParser()
ap.add_argument("repo"); ap.add_argument("out")
ap.add_argument("--ours", type=int, default=6); ap.add_argument("--old", type=int, default=3); ap.add_argument("--new", type=int, default=3)
ap.add_argument("--seed", type=int, default=20261209)
a = ap.parse_args()
docs = list(documents(a.repo))
cv = [d for d in docs if d[0]["group"] == "comparable" and d[0]["form"] == "cv document" and 400 <= int(d[0]["words"]) <= 1600]
pools = {"ours": [d for d in docs if d[0]["group"] == "ours" and d[0]["post"]],
         "old": [d for d in cv if int(d[0]["year"]) <= 2022], "new": [d for d in cv if int(d[0]["year"]) >= 2023]}
rnd = random.Random(a.seed)
os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, "sample.tsv"), "w") as log:
    log.write("pool\tdoc\tyear\tpost\n")
    for pool, n in (("ours", a.ours), ("old", a.old), ("new", a.new)):
        for meta, text in rnd.sample(pools[pool], min(n, len(pools[pool]))):
            post = meta["post"] if pool == "ours" else meta["post"] + ", or a post like it"
            folder = os.path.join(os.path.abspath(a.out), meta["doc"])
            os.makedirs(folder, exist_ok=True)
            draft = os.path.join(folder, "draft.md")
            open(draft, "w").write(seen_words(text))
            subprocess.run([sys.executable, STETH, draft, "--prompts", folder, "--parallel", "--reader", READER.format(post=post),
                            "--modules", ",".join(os.path.join(HERE, "../candidates", m) for m in ("overload.md", "bearing.md")) + ",-faults",
                            "--fact", "reading-for=" + FOR.format(post=post)], check=True, stdout=subprocess.DEVNULL)
            whole = open(os.path.join(folder, "bearing.1.prompt")).read()
            open(os.path.join(folder, "bearing.1.prompt"), "w").write(BRIDGE + "\n\n" + whole[whole.index("What this reader came for."):])
            for f in os.listdir(folder):
                if f.startswith("flow"):
                    os.remove(os.path.join(folder, f))
            log.write(f"{pool}\t{meta['doc']}\t{meta['year']}\t{post}\n")
print(open(os.path.join(a.out, "sample.tsv")).read())
