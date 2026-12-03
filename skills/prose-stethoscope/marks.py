#!/usr/bin/env python3
"""Find the marks in a prose draft that a search can see without reading for sense, a row for each.
usage: marks.py <draft.md> | --list signal-word | --list ai-vocabulary
It prints one TSV table: sentence (paragraph.sentence), mark, found (the text matched) and text (the sentence). The
draft is read with stethoscope.py's units and sentence split, so a sentence has the number stethoscope.py's table gives
it; a first line starting with '#' is taken as the title and not read. --list prints one of the two word lists, a word
a line.
A mark is a pointer, not a verdict: the script reports where one stands and judges nothing about its sentence.
  em-dash            an em dash (—), but not one that attributes a quotation, as in "Knowledge is power." — Bacon: a
                     capital follows it, and it comes after a closing quotation mark, opens its unit or a blockquote
                     line, or follows the end of a sentence in a blockquote. The en dash (–), as in a numeric range,
                     is a different mark and is not looked for.
  signal-word        a word of the signal-word list: words a model drifts toward when it is told to improve a text
  ai-vocabulary      a word of the AI-vocabulary list: words that grew common after chatbots spread; a cluster in one
                     passage says more than one word
  curly-quote        a curly quotation mark or apostrophe, with the word it is on
  emoji              an emoji, or a run of them
  chat-leftover      a chatbot's talk to its user left in the text: "I hope this helps", "Would you like me to"
  cutoff-disclaimer  a model's disclaimer about what it knows: "as of my last knowledge update"
  placeholder        a template left unfilled: "[Your Name]", "INSERT_SOURCE_URL", lorem ipsum
  refusal            a model's refusal left in the text: "As an AI language model"
  citation-artifact  a chatbot's citation token or attribution JSON: "oaicite:0", "turn0search0", {"attribution": ...}
  chatbot-utm        a link parameter showing the link was fetched through a chatbot: utm_source=chatgpt.com
  self-reference     a phrase by which the text points at itself: "as noted above", "this memo", "in the section below"
A listed word also matches its regular endings and the -ise spelling of an -ize; a phrase's words may be joined by a
space or a hyphen. The same text found twice in one sentence as the same mark gives one row."""
import argparse, re, sys

sys.dont_write_bytecode = True  # so a run leaves no compiled file beside the skill
from stethoscope import SPLIT, units

LISTS = {
    # Anchor is a signal word as a metaphor, and harness and surface are as verbs; the script matches every use, and
    # only a reader can tell which use a row is. Add a word when it keeps turning up in drafts the skills are run on.
    "signal-word": ["anchor", "enabler", "enabling", "load-bearing", "leverage", "robust", "seamless", "unlock", "driver",
                    "drives", "harness", "surface", "cornerstone", "ecosystem", "delve", "smoking gun"],
    "ai-vocabulary": [  # from Wikipedia's "Signs of AI writing", by the era of models in which each grew common
        # common from 2023 to mid 2024, in the GPT-4 era
        "additionally", "boasts", "bolstered", "crucial", "delve", "emphasizing", "enduring", "garner", "intricate",
        "intricacies", "interplay", "key", "landscape", "meticulous", "meticulously", "pivotal", "underscore",
        "tapestry", "testament", "valuable", "vibrant",
        # added from mid 2024 to mid 2025, in the GPT-4o era
        "align with", "enhance", "fostering", "highlighting", "showcasing",
        # the GPT-5 era's, from mid 2025, are all listed already: emphasizing, enhance, highlighting, showcasing
    ],
}

A = "['’]"  # an apostrophe, straight or curly
PHRASES = {
    "chat-leftover": [
        r"\bI hope this helps\b", r"\b(?:of course|certainly)!", rf"\byou{A}re absolutely right\b",
        r"\bwould you like me to\b", r"\bis there anything else\b", r"\bmore detailed breakdown\b",
        rf"\blet me know if you(?:{A}d| would)? (?:like|want|need) (?:me to|any (?:changes|adjustments|edits|tweaks)|anything else)\b",
        rf"\bhere(?:{A}s| is) (?:a|an|the|your) (?:revised|rewritten|polished|refined|improved|tightened|shorter|clearer|more \w+) (?:version|draft)\b",
        rf"\bhere(?:{A}s| is) a draft for you\b",
    ],
    "cutoff-disclaimer": [
        r"\bas of my (?:last |latest )?(?:knowledge |training )?(?:update|cut-?off)\b",
        r"\b(?:my|the) (?:knowledge|training(?: data)?) cut-?off\b", r"\bmy training data\b",
        r"\bspecific (?:details|information)\b[^.;]{0,60}?\b(?:limited|scarce)\b",
        r"\bnot (?:widely|extensively|readily) (?:available|documented|disclosed|reported)\b",
        r"\breadily available sources\b", r"\bbased on (?:the )?available information\b",
        r"\bkeeps? much of (?:his|her|their) (?:personal|private) life private\b",
    ],
    "placeholder": [
        r"\[[^\[\]\n]{0,60}?\b(?:name|insert|describe|your|date|link|url|placeholder|specify|enter|add|paste|fill in)\b[^\[\]\n]{0,60}\](?![(\[:])",
        r"(?-i:\b(?:INSERT|PASTE|ADD|ENTER|YOUR|PLACEHOLDER)(?:_[A-Z0-9]+)+\b|\b[A-Z0-9]+(?:_[A-Z0-9]+)*_HERE\b)",
        r"\blorem ipsum\b",
    ],
    "refusal": [
        r"\bas an? (?:AI(?: language)? model|AI assistant|artificial intelligence|(?:large )?language model)\b",
        r"\bas an AI,",
        rf"\b(?:cannot|can{A}t|unable to|not able to|won{A}t) (?:fulfil+|comply with|assist with) (?:this|that|your)(?: request)?\b",
        rf"\bI (?:do not|don{A}t) have (?:personal (?:opinions|feelings|experiences|beliefs|preferences)|(?:real-time|browsing|internet) (?:access|capabilities)|the ability to (?:browse|access))\b",
    ],
    "citation-artifact": [
        r"\bcontentReference\[[^\]\n]*\](?:\{[^}\n]*\})?", r"\boaicite:\d+",
        r"\b(?:cite)?[\ue200-\ue2ff]*(?:turn\d+[a-z]+\d+)+", r"\battached_file:\d+", r"\bgrok_card\b",
        r"【[^】\n]{0,40}†[^】\n]{0,40}】", r'\(?\{\s*"attribution"\s*:\s*\{[^{}\n]*\}\s*\}\)?',
    ],
    "chatbot-utm": [
        r"\b(?:utm_source|referrer)=[^\s&)\]\"'>]*(?:chatgpt|openai|copilot|grok|perplexity|claude|gemini)[^\s&)\]\"'>]*",
    ],
    "self-reference": [
        r"\b(?:as )?(?:noted|mentioned|stated|discussed|described|explained|shown|set out|outlined|detailed|covered|argued|listed) (?:above|below|earlier|previously|elsewhere)\b",
        r"\bas we (?:have )?(?:seen|saw|noted|discussed|shall see|will see)\b",
        rf"\bwe (?:will|shall|{A}ll) (?:see|explore|examine|discuss|look at|turn to|consider)\b",
        r"\b(?:in|see|under) the (?:[\w-]+ ){0,2}?section\b(?: (?:above|below))?",
        r"\b(?:section|paragraph|chapter|table|figure|list)s? (?:above|below)\b",
        r"\bthe (?:previous|preceding|next|following) (?:section|paragraph|chapter)\b",
        r"\bthis (?:memo|article|essay|paper|piece|post|section|chapter|document|report)\b",
        r"\b(?:aforementioned|above-mentioned)\b",
    ],
}

EMOJI = "[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B05-\u2B07\u2B1B\u2B1C\u2B50\u2B55\u231A\u231B\u23E9-\u23F3\u23F8-\u23FA]"
DASH = re.compile(r"([^\s—]+\s*)?(—)(\s*[^\s—]+)?")


def word(w):
    """The pattern for a listed word or phrase."""
    def one(x):
        x = re.escape(x).replace("iz", "i[sz]")
        if x.endswith("e"):
            return x[:-1] + "(?:e[sd]?|ely|ing)"
        if re.search("[^aeiou]y$", x):
            return x[:-1] + "(?:y|ies|ied|ying)"
        return x + "(?:s|es|ed|ing|ly)?"
    return r"[\s-]+".join(one(x) for x in re.split(r"[\s-]+", w))


PATTERNS = {name: re.compile(r"\b(?:" + "|".join(word(w) for w in ws) + r")\b", re.I) for name, ws in LISTS.items()}
PATTERNS |= {name: re.compile("|".join(ps), re.I) for name, ps in PHRASES.items()}
PATTERNS["curly-quote"] = re.compile(r"\S*[“”‘’]\S*")
PATTERNS["emoji"] = re.compile(f"{EMOJI}(?:{EMOJI}|[\uFE0F\u200D])*")


def attribution(s, i):
    """Whether the em dash at s[i] attributes a quotation."""
    before, after = s[:i].rstrip(), s[i + 1:].lstrip(" *_")
    return after[:1].isupper() and (not before or before[-1] in "\"'”’»>" or s.startswith(">") and before[-1] in ".!?")


def marks(s):
    """The marks in a sentence, in the order they stand in it, as (mark, what was found)."""
    found = [(m.start(2), "em-dash", m.group()) for m in DASH.finditer(s) if not attribution(s, m.start(2))]
    found += [(m.start(), name, m.group()) for name, p in PATTERNS.items() for m in p.finditer(s)]
    return list(dict.fromkeys((name, f) for _, name, f in sorted(found)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft", nargs="?")
    ap.add_argument("--list", choices=list(LISTS))
    a = ap.parse_args()
    if a.list:
        print("\n".join(LISTS[a.list]))
        return
    if not a.draft:
        ap.error("give a draft, or --list and a list's name")
    lines = open(a.draft).read().strip().split("\n")
    if lines and lines[0].startswith("#"):
        lines = lines[1:]
    print("sentence\tmark\tfound\ttext")
    for pi, p in enumerate(units(lines), 1):
        for si, s in enumerate(SPLIT.split(p), 1):
            for name, f in marks(s):
                print("\t".join([f"{pi}.{si}", name, f.replace("\t", " "), s.replace("\t", " ")]))


if __name__ == "__main__":
    sys.exit(main())
