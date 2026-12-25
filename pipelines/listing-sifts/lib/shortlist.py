#!/usr/bin/env python3
"""Print a SIFTS campaign's shortlist, computed from its registry and configuration.

Usage: shortlist.py <campaign-directory> [--all | --unfitted]
Reads campaign.yaml and registry.tsv. Prints a header line, then one line per listing as
"id<TAB>title<TAB>stars<TAB>fit<TAB>submission<TAB>on_behalf_of<TAB>sent<TAB>left", the highest stars × fit first. `sent` is how many
submissions that party has been sent, and `left` how many more its limit takes now, by the campaign's `*-limits.tsv`, empty where it has
none; neither keeps a listing off the list. Without --all the list stops at `shortlist.size`. Rows left out for want of a figure are
named on stderr.
--unfitted prints instead, under the header `id`, the ids of the listings that wait for the fit judge (`waits`).
"""
import fcntl, re, sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean

import yaml

sys.path.insert(0, str(Path(__file__).parent))  # found beside this file however Python was started
import registry
from conditions import AXES, STAGES, amount, conditions


class Fault(Exception):
    """What keeps the shortlist from being computed: the configuration, the registry or the limits file."""


TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d+)?|\.\d+)|([A-Za-z_][A-Za-z0-9_]*)|(.))")


def parse_formula(text):
    """The formula as a tree of tuples; numbers, names, + - * / and brackets only."""
    tokens, pos, text = [], 0, str(text)
    while pos < len(text) and text[pos:].strip():
        m = TOKEN.match(text, pos)
        num, name, other = m.groups()
        if num is not None:
            tokens.append(("num", float(num)))
        elif name is not None:
            tokens.append(("name", name))
        elif other in "+-*/()":
            tokens.append(("op", other))
        else:
            raise Fault(f"formula {text!r}: {other!r} is not arithmetic")
        pos = m.end()
    tokens.append(("end", None))
    at = [0]

    def peek():
        return tokens[at[0]]

    def take():
        at[0] += 1
        return tokens[at[0] - 1]

    def expr():
        left = term()
        while peek() in (("op", "+"), ("op", "-")):
            left = (take()[1], left, term())
        return left

    def term():
        left = unary()
        while peek() in (("op", "*"), ("op", "/")):
            left = (take()[1], left, unary())
        return left

    def unary():
        if peek() == ("op", "-"):
            take()
            return ("neg", unary())
        if peek() == ("op", "+"):
            take()
            return unary()
        return atom()

    def atom():
        kind, val = take()
        if kind in ("num", "name"):
            return (kind, val)
        if (kind, val) == ("op", "("):
            inner = expr()
            if take() != ("op", ")"):
                raise Fault(f"formula {text!r}: a bracket is not closed")
            return inner
        raise Fault(f"formula {text!r}: expected a figure, a name or a bracket")

    tree = expr()
    if peek() != ("end", None):
        raise Fault(f"formula {text!r}: stray {peek()[1]!r}")
    return tree


def evaluate(tree, figures):
    kind = tree[0]
    if kind == "num":
        return tree[1]
    if kind == "name":
        if tree[1] not in figures:
            raise KeyError(tree[1])
        if figures[tree[1]] is None:
            raise ValueError(f"no figure for {tree[1]}")
        return figures[tree[1]]
    if kind == "neg":
        return -evaluate(tree[1], figures)
    a, b = evaluate(tree[1], figures), evaluate(tree[2], figures)
    if kind == "+":
        return a + b
    if kind == "-":
        return a - b
    if kind == "*":
        return a * b
    if b == 0:
        raise ValueError("division by zero")
    return a / b


def names_in(tree):
    return {tree[1]} if tree[0] == "name" else set().union(*(names_in(t) for t in tree[1:] if isinstance(t, tuple)))


def number(cell):
    try:
        return float(cell.strip().replace("−", "-"))
    except ValueError:
        return None


def fit_of(cell):
    """A listing's fit, 0 to 100, from its `fit` cell, "subject,role": the square root of the two multiplied, so that neither makes up
    for the want of the other. None where the cell does not hold the two."""
    m = re.fullmatch(r"(\d{1,3}),(\d{1,3})", cell.strip())
    two = [int(x) for x in m.groups()] if m else []
    return (two[0] * two[1]) ** 0.5 if two and max(two) <= 100 else None


def fit_from(line):
    """The `fit` cell a fit judge's result line gives, "subject,role"."""
    return ",".join(line.get(x, "").strip() for x in ("subject", "role"))


def reached(entry, row, cfg):
    """The figure of a thing weighed that a column decides: the highest whose `from` the column's amount reaches, a range by its middle.
    None where the column holds no amount."""
    n, _ = amount(row[entry["field"]], cfg, row, of=fmean)
    return None if n is None else max((float(f) for f, least in entry["from"].items() if n >= least), default=None)


def figures_of(row, cfg):
    """Name -> figure for each thing weighed: what its `field` reaches where it has one, else its place in `value`; else `unscored`, else None."""
    weighs = (cfg.get("value") or {}).get("weighs") or []
    places = row.get("value", "").split(",") if row.get("value", "").strip() else []
    if len(places) > len(weighs):
        raise ValueError(f"value holds {len(places)} places and the configuration lists {len(weighs)}")
    out = {}
    for i, entry in enumerate(weighs):
        cell = places[i].strip() if i < len(places) else ""
        n = reached(entry, row, cfg) if entry.get("field") else number(cell) if cell else None
        if n is None and cell and not entry.get("field"):
            raise ValueError(f"value place {i + 1} ({entry['name']}) holds {cell!r}")
        u = entry.get("unscored")
        out[entry["name"]] = n if n is not None or u is None else float(u)
    return out


def waits(row, stars, meets):
    """Whether a scored row with these stars waits for the fit judge: not sent to, `fit` without its two judgements, and the stars
    meeting every `shortlist` condition that rests on them alone."""
    return row["submission"] != "sent" and fit_of(row["fit"]) is None and meets({"stars": stars})


def party(name):
    """The key a party is counted under, for its limit and its submissions sent: its name in lower case."""
    return name.strip().lower()


def standing(key, sent, room):
    """[how many submissions a party has been sent, how many more its limit takes now (empty where it has no limit)], as two cells."""
    return [str(len(sent.get(key, []))), str(max(room[key], 0)) if key in room else ""]


def read_caps(directory):
    """Party, in lower case -> [(limit, days)], from the campaign's limits file, where it has one."""
    files = sorted(directory.glob("*-limits.tsv"))
    if len(files) > 1:
        raise Fault("more than one limits file: " + ", ".join(f.name for f in files))
    caps = {}
    for line in (files[0].read_text().split("\n") if files else []):
        cells = line.split("\t")
        if line.strip() and cells[0] != "on_behalf_of":
            caps.setdefault(party(cells[0]), []).append((int(cells[1]), int(cells[2])))
    return caps


def sent_at(text):
    """When a submission was sent, or None where the cell is no ISO time; a time with no offset is read as UTC."""
    try:
        t = datetime.fromisoformat(text.strip())
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def standard(cfg):
    """Two functions, by the configuration: stars(row), the row's stars, a ValueError where it has none; and meets(figures), whether
    the figures given, of `stars` and `fit`, meet every `shortlist` condition that rests on them alone."""
    if not any(s in cfg for s in STAGES):
        raise Fault("campaign.yaml has no `read`, `score` or `shortlist`")
    value = cfg.get("value") or {}
    weighs, formula = value.get("weighs") or [], value.get("formula")
    tree = parse_formula(formula) if formula is not None else None
    for n in sorted((names_in(tree) if tree else set()) - {w["name"] for w in weighs}):
        raise Fault(f"formula {str(formula)!r}: {n} is not a name under value.weighs")
    summed = [w["name"] for w in weighs if not w.get("retired")]
    limits = []
    for n, r in conditions(cfg).items():
        for side in ("floor", "ceiling"):
            if r.get("field") in AXES and r.get(side) is not None:
                bound = parse_formula(r[side])
                if names_in(bound) - AXES:
                    raise Fault(f"condition {n}: its {side} may name only stars and fit")
                limits.append((r["field"], side, bound, names_in(bound) | {r["field"]}))

    def stars(row):
        fig = figures_of(row, cfg)
        if tree is not None:
            return evaluate(tree, fig)
        if any(fig[n] is None for n in summed):
            raise ValueError("an empty place has no `unscored`")
        return sum(fig[n] for n in summed)

    def meets(figures):
        return not any((figures[f] < evaluate(t, figures)) if side == "floor" else (figures[f] > evaluate(t, figures))
                       for f, side, t, needs in limits if needs <= set(figures))

    return stars, meets


def compute(directory, cfg):
    """The shortlist and what it is computed from, as a dict: `rows`, every row of the registry by column name; `chosen`, the shortlist in
    its order, each (stars, fit, row), before any cut at `shortlist.size`; `shortlist`, `chosen` cut at `shortlist.size`; `waiting`,
    the ids of the listings that wait for the fit judge; `unstarred`, (id, why) of each scored row that has no stars; `sent`, a party in
    lower case -> when each submission to it was sent; `room`, such a party -> how many more submissions its limit takes now. Raises
    Fault where the configuration, the registry or the limits file keeps it from being computed."""
    stars_of, meets = standard(cfg)
    path = directory / "registry.tsv"
    try:
        with registry.locked(path, fcntl.LOCK_SH):   # the limits file is replaced under this lock too
            (header, cells, _), caps, sent = registry.parse(path), read_caps(directory), {}
    except SystemExit as e:   # registry.parse exits on a row whose fields are not the header's
        raise Fault(e.code) from None
    for need in ["id", "title", "value", "fit", "removed_by", "submission", "submission_at", "on_behalf_of"]:
        if need not in header:
            raise Fault(f"registry.tsv has no column `{need}`")

    rows, candidates, waiting, unstarred = [], [], [], []
    for row in (dict(zip(header, c)) for c in cells):
        rows.append(row)
        if row["submission"] == "sent":
            sent.setdefault(party(row["on_behalf_of"]), []).append(sent_at(row["submission_at"]))
        if row["submission"] == "closed" or row["removed_by"] or not row["value"].strip():
            continue
        try:
            stars = stars_of(row)
        except ValueError as e:
            unstarred.append((row["id"], str(e)))
            continue
        fit = fit_of(row["fit"])
        if fit is not None and meets({"stars": stars, "fit": fit}):
            candidates.append((stars, fit, row))
        elif waits(row, stars, meets):
            waiting.append(row["id"])
    chosen = sorted(candidates, key=lambda t: (-t[0] * t[1], -t[0], t[2]["id"]))
    now = datetime.now(timezone.utc)
    # A sent submission with no time read is counted as within every period.
    room = {p: min(n - sum(1 for t in sent.get(p, []) if t is None or (now - t).days < d) for n, d in rules)
            for p, rules in caps.items()}
    size = (cfg.get("shortlist") or {}).get("size")
    return {"rows": rows, "chosen": chosen, "shortlist": chosen[:int(size) if size else None], "waiting": waiting, "unstarred": unstarred,
            "sent": sent, "room": room}


def main():
    args = [a for a in sys.argv[1:] if a not in ("--all", "--unfitted")]
    if len(args) != 1:
        sys.exit(__doc__)
    show_all, unfitted = "--all" in sys.argv[1:], "--unfitted" in sys.argv[1:]
    directory = Path(args[0])
    cfg = yaml.safe_load((directory / "campaign.yaml").read_text()) or {}
    try:
        found = compute(directory, cfg)
    except Fault as e:
        sys.exit(str(e))
    for i, why in found["unstarred"]:
        print(f"{i}: no stars ({why})", file=sys.stderr)
    if unfitted:
        print("\n".join(["id", *found["waiting"]]))
        return
    print("\t".join(["id", "title", "stars", "fit", "submission", "on_behalf_of", "sent", "left"]))
    for stars, fit, row in found["chosen" if show_all else "shortlist"]:
        print("\t".join([row["id"], row["title"], f"{stars:.2f}", f"{fit:.0f}", row["submission"], row["on_behalf_of"],
                         *standing(party(row["on_behalf_of"]), found["sent"], found["room"])]))


if __name__ == "__main__":
    main()
