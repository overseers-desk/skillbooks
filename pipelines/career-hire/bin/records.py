"""The application on disk. A reader gets just the CV between the two markers."""
import json
import re
from pathlib import Path

BRIEF = Path("01-brief/01-brief.md")
OPENINGS = Path("02-approaches/01-approaches.md")
DRAFTING = Path("03-drafting")
DRAFTS = tuple(DRAFTING / f"{n:02}-draft.md" for n in (1, 4, 6, 8))
TABLES = {4: DRAFTING / "02-stethoscope.tsv", 6: DRAFTING / "07-stethoscope.tsv"}
COMMENTS = {4: DRAFTING / "03-common-sense.md", 5: DRAFTING / "05-judge.md"}
CV, NOTES = "<!-- CV -->", "<!-- Notes -->"


def metadata(text):
    """HIRE writes one JSON scalar or collection per YAML field."""
    if not text.startswith("---\n"):
        return {}, text
    head, sep, body = text[4:].partition("\n---\n")
    if not sep:
        raise ValueError("unfinished front matter")
    return {k: json.loads(v) for k, v in (line.split(": ", 1) for line in head.splitlines())}, body.lstrip("\n")


def record(body, **fields):
    head = "".join(f"{key}: {json.dumps(value, ensure_ascii=False)}\n" for key, value in fields.items() if value is not None)
    return f"---\n{head}---\n\n{body}" if head else body


def stamp(path, **fields):
    text = path.read_text()
    old, body = metadata(text)
    new = record(body, **(old | {k: v for k, v in fields.items() if v is not None}))
    if new != text:
        path.write_text(new)


def draft(cv, notes):
    return f"{CV}\n\n{cv.rstrip()}\n\n{NOTES}\n\n{notes.rstrip()}\n"


def parts(text):
    _, body = metadata(text)
    if body.count(CV) != 1 or body.count(NOTES) != 1 or not body.startswith(CV + "\n"):
        raise ValueError(f"put the CV between {CV} and {NOTES}, with private notes after {NOTES}")
    cv, notes = body[len(CV):].split(NOTES)
    if not cv.strip():
        raise ValueError("empty draft")
    return cv.strip() + "\n", notes.strip()


def openings(text):
    """Only these reserved headings delimit the writer's three tops, shared outline and notes."""
    sections = re.split(r"^## (A|B|C|Outline|Notes|Decision)[ \t]*$", metadata(text)[1], flags=re.M)
    if sections[0].strip() or sections[1::2] not in (["A", "B", "C", "Outline", "Notes"],
                                                    ["A", "B", "C", "Outline", "Notes", "Decision"]):
        raise ValueError("use the headings ## A, ## B, ## C, ## Outline, ## Notes in order")
    result = dict(zip(sections[1::2], (s.strip() for s in sections[2::2])))
    if not all(result.values()):
        raise ValueError("empty approach section")
    return result
