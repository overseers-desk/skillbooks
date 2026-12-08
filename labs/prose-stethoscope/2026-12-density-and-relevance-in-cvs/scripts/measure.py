#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "spacy>=3.8,<3.9",
#   "ideadensity",
#   "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
# ]
# ///
"""Density counts for every sentence of a set of CVs, one row a sentence.
usage: uv run measure.py CAREER_REPO OUT.tsv
CAREER_REPO holds cvs/<posting>/<date>-cv-<slug>.en.md (the CVs the method wrote) and comparables/ (index.tsv,
and each person's text under corpus/extracted/<unit>/ as corpus-unit writes it, or beside a PDF under corpus/raw/).
The text is cut into the stethoscope's units and sentences, so a row here and a row of its table name one sentence."""
import csv, glob, importlib.util, os, re, sys
import spacy
from ideadensity import cpidr, depid
from cvtext import seen_words, documents

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("stethoscope", os.path.join(HERE, "../../../../skills/prose-stethoscope/stethoscope.py"))
steth = importlib.util.module_from_spec(spec); spec.loader.exec_module(steth)

NOMINAL = re.compile(r".{4,}(tion|sion|ment|ness|ity|ance|ence|ship|ism)s?$")
CLAUSE = {"ROOT", "ccomp", "xcomp", "advcl", "relcl", "acl", "conj", "csubj", "parataxis", "pcomp"}
CONTENT = {"NOUN", "PROPN", "ADJ", "ADV", "VERB", "NUM"}
COLS = ["words", "verbs", "content", "core_words", "core_content", "clauses", "cpidr_props", "depid", "dep_len", "dep_max",
        "noun_run", "nominal", "ing_clause", "numbers", "preps", "new_nouns"]


def kinds(lines):
    """The stethoscope's units, each with what it is on the page: heading, item, row or para."""
    out, cur, fenced = [], [], False
    def flush():
        if cur:
            out.append((cur[0], " ".join(cur[1:]))); cur.clear()
    for raw in lines:
        line = raw.strip()
        if re.match(r"^(```|~~~)", line):
            flush(); fenced = not fenced; continue
        if fenced:
            continue
        if not line or line.startswith(":::"):
            flush(); continue
        if re.match(r"^\|?\s*:?-{3,}", line):
            continue
        if line.startswith("|"):
            flush(); out.append(("row", "; ".join(c.strip() for c in line.strip("|").split("|") if c.strip()))); continue
        if re.match(r"^#+\s", line):
            flush(); out.append(("heading", re.sub(r"^#+\s+", "", line))); continue
        if re.match(r"^([-*+]\s|\d+[.)]\s)", line):
            flush(); cur.extend(["item", re.sub(r"^([-*+]|\d+[.)])\s+", "", line)]); continue
        if not cur:
            cur.append("para")
        cur.append(line)
    flush()
    return [(k, u) for k, u in out if u]


def count(doc, seen):
    toks = [t for t in doc if not t.is_punct and not t.is_space]
    core = [t for t in toks if t.pos_ not in ("PROPN", "NUM") and not any(c.isdigit() for c in t.text)]
    run = best = 0
    for t in doc:
        if t.pos_ in ("NOUN", "PROPN", "ADJ") or (t.text == "-" and run):
            run += t.text != "-"; best = max(best, run)
        else:
            run = 0
    nouns = {t.lemma_.lower() for t in toks if t.pos_ in ("NOUN", "PROPN")}
    new = len(nouns - seen); seen |= nouns
    lens = [abs(t.i - t.head.i) for t in toks if t.head is not t]
    props = cpidr(doc.text)[1]
    return {
        "words": len(toks), "verbs": sum(t.pos_ == "VERB" for t in toks), "content": sum(t.pos_ in CONTENT for t in toks),
        "core_words": len(core), "core_content": sum(t.pos_ in CONTENT for t in core),
        "clauses": max(1, sum(t.pos_ == "VERB" and t.dep_ in CLAUSE for t in toks)),
        "cpidr_props": props, "depid": round(depid(doc.text)[0], 3),
        "dep_len": round(sum(lens) / len(lens), 2) if lens else 0, "dep_max": max(lens, default=0),
        "noun_run": best, "nominal": sum(t.pos_ == "NOUN" and bool(NOMINAL.match(t.lemma_.lower())) for t in toks),
        "ing_clause": sum(t.tag_ == "VBG" and t.dep_ in ("advcl", "acl") for t in toks),
        "numbers": sum(any(c.isdigit() for c in t.text) for t in toks), "preps": sum(t.pos_ == "ADP" for t in toks),
        "new_nouns": new,
    }


def main():
    repo, out = sys.argv[1], sys.argv[2]
    nlp = spacy.load("en_core_web_sm")
    with open(out, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar=None, quotechar=None)
        w.writerow(["group", "doc", "year", "form", "level", "source", "kind", "sentence"] + COLS + ["text"])
        for meta, text in documents(repo):
            lines = seen_words(text).split("\n")
            if lines and lines[0].startswith("#"):
                lines = lines[1:]
            pairs = kinds(lines)
            us, ks = [u for _, u in pairs], [k for k, _ in pairs]
            if us != steth.units(lines):
                sys.exit(f"{meta['doc']}: kinds() no longer cuts as the stethoscope's units() does")
            seen = set()
            for i, (u, k) in enumerate(zip(us, ks), 1):
                for j, s in enumerate(steth.SPLIT.split(u), 1):
                    s = s.replace("\t", " ").strip()
                    if s:
                        c = count(nlp(s), seen)
                        w.writerow([meta[x] for x in ("group", "doc", "year", "form", "level", "source")] + [k, f"{i}.{j}"] + [c[x] for x in COLS] + [s])
            print(meta["group"], meta["doc"], len(us), file=sys.stderr)


if __name__ == "__main__":
    main()
