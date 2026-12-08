"""The CVs the counts and the readers are run on, as the words a reader of the page sees."""
import glob, os, re

RAW = re.compile(r"`#\w+((?:\[[^\]]*\])+)`\{=typst\}")

def seen_words(text):
    """The words a reader of the page sees: template calls turned into their arguments, front matter and emphasis marks gone."""
    if text.startswith("---\n"):
        text = text.split("\n---\n", 1)[1]
    text = RAW.sub(lambda m: ", ".join(re.findall(r"\[([^\]]*)\]", m.group(1))), text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\{[#.][^}]*\}", "", text)
    return re.sub(r"(\*\*|__|(?<!\w)[*_]|[*_](?!\w)|\\)", "", text)


def documents(repo):
    for p in sorted(glob.glob(os.path.join(repo, "cvs/*/*-cv-*.en.md"))):
        yield {"group": "ours", "doc": os.path.basename(os.path.dirname(p)), "year": "2026", "form": "cv document", "level": "", "source": "method", "post": post(p)}, open(p).read()
    comp = os.path.join(repo, "comparables")
    rows = [dict(zip(h, l.rstrip("\n").split("\t"))) for h in [open(os.path.join(comp, "index.tsv")).readline().rstrip("\n").split("\t")]
            for l in list(open(os.path.join(comp, "index.tsv")))[1:]]
    for r in rows:
        twin = [d for d in glob.glob(os.path.join(comp, "corpus/raw/*", r["unit"])) if os.path.exists(os.path.join(d, "01.pdf")) and os.path.exists(os.path.join(d, "01.md"))]
        paths = [os.path.join(twin[0], "01.md")] if twin else sorted(glob.glob(os.path.join(comp, "corpus/extracted", r["unit"], "*.md")))
        if r["text"] != "complete" or r["written_for"] != "general" or not paths:
            continue
        yield {"group": "comparable", "doc": r["unit"], "year": r["year"], "form": r["form"], "level": r["level"], "source": "pdf" if twin else "archive", "post": r["highest_post"], "words": r["words"]}, "\n\n".join(open(p).read() for p in paths)


def post(cv_path):
    """The post a CV of ours answers, from the heading of the brief beside it."""
    brief = os.path.join(os.path.dirname(cv_path), "brief.md")
    m = re.search(r"^# Brief: (.+)$", open(brief).read(), re.M) if os.path.exists(brief) else None
    return re.sub(r"\s*\(J\d+\)|^J\d+,\s*", "", m.group(1)).strip() if m else ""
