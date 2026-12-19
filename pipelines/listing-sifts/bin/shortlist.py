#!/usr/bin/env python3
"""Print a SIFTS campaign's shortlist, computed from its registry and configuration.

Usage: shortlist.py <campaign-directory> [--all]
Reads campaign.yaml and registry.tsv. Prints a header line, then one line per listing as
"id<TAB>title<TAB>stars<TAB>chance" followed by the `shortlist.group_by` columns, best first. Without
--all the list stops at `shortlist.size`. Rows left out for want of a figure are named on stderr.
A party's listings not yet submitted to beyond what its limit leaves, by the campaign's `*-limits.tsv`, are left out.
"""
import re, sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))  # found beside this file however Python was started
from conditions import STAGES, conditions

CAP = 95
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
            sys.exit(f"formula {text!r}: {other!r} is not arithmetic")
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
                sys.exit(f"formula {text!r}: a bracket is not closed")
            return inner
        sys.exit(f"formula {text!r}: expected a figure, a name or a bracket")

    tree = expr()
    if peek() != ("end", None):
        sys.exit(f"formula {text!r}: stray {peek()[1]!r}")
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


def number(cell):
    try:
        return float(cell.strip().replace("−", "-"))
    except ValueError:
        return None


def figures_of(row, weighs):
    """Name -> figure for each entry of `weighs`: the place, else `unscored`, else None."""
    places = row.get("value", "").split(",") if row.get("value", "").strip() else []
    if len(places) > len(weighs):
        raise ValueError(f"value holds {len(places)} places and the configuration lists {len(weighs)}")
    out = {}
    for i, entry in enumerate(weighs):
        cell = places[i].strip() if i < len(places) else ""
        if cell:
            n = number(cell)
            if n is None:
                raise ValueError(f"value place {i + 1} ({entry['name']}) holds {cell!r}")
            out[entry["name"]] = n
        else:
            u = entry.get("unscored")
            out[entry["name"]] = None if u is None else float(u)
    return out


def read_caps(directory):
    """Party, in lower case -> [(limit, days)], from the campaign's limits file, where it has one."""
    files = sorted(directory.glob("*-limits.tsv"))
    if len(files) > 1:
        sys.exit("more than one limits file: " + ", ".join(f.name for f in files))
    caps = {}
    for line in (files[0].read_text().split("\n") if files else []):
        cells = line.split("\t")
        if line.strip() and cells[0] != "on_behalf_of":
            caps.setdefault(cells[0].strip().lower(), []).append((int(cells[1]), int(cells[2])))
    return caps


def sent_at(text):
    """When an attempt ended, or None where the cell is no ISO time; a time with no offset is read as UTC."""
    try:
        t = datetime.fromisoformat(text.strip())
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def main():
    args = [a for a in sys.argv[1:] if a != "--all"]
    if len(args) != 1:
        sys.exit(__doc__)
    show_all = "--all" in sys.argv[1:]
    directory = Path(args[0])
    cfg = yaml.safe_load((directory / "campaign.yaml").read_text()) or {}
    weighs = (cfg.get("value") or {}).get("weighs") or []
    names = [w["name"] for w in weighs]
    formula = (cfg.get("value") or {}).get("formula")
    tree = parse_formula(formula) if formula is not None else None
    used, stack = set(), [tree] if tree else []
    while stack:
        t = stack.pop()
        if t[0] == "name":
            used.add(t[1])
        elif t[0] == "neg":
            stack.append(t[1])
        elif t[0] != "num":
            stack += [t[1], t[2]]
    for n in sorted(used - set(names)):
        sys.exit(f"formula {str(formula)!r}: {n} is not a name under value.weighs")
    summed = [w["name"] for w in weighs if not w.get("retired")]
    factor = (cfg.get("chance") or {}).get("factor")
    if not isinstance(factor, (int, float)):
        sys.exit("`chance.factor` is missing or not a number")
    stage = cfg.get("shortlist") or {}
    size, group_by = stage.get("size"), stage.get("group_by") or []
    if not any(s in cfg for s in STAGES):
        sys.exit("campaign.yaml has no `read`, `score` or `shortlist`")
    conds = [(n, r) for n, r in conditions(cfg).items()
               if (r or {}).get("field") in ("stars", "chance")]
    limits = []
    for n, r in conds:
        for side in ("floor", "ceiling"):
            v = r.get(side)
            if v is None:
                continue
            tree_ = ("num", float(v)) if isinstance(v, (int, float)) else parse_formula(str(v))
            stack_, names_ = [tree_], set()
            while stack_:
                t = stack_.pop()
                if t[0] == "name":
                    names_.add(t[1])
                elif t[0] == "neg":
                    stack_.append(t[1])
                elif t[0] != "num":
                    stack_ += [t[1], t[2]]
            if names_ - {"stars", "chance"}:
                sys.exit(f"condition {n}: its {side} may name only stars and chance")
            limits.append((r["field"], side, tree_))

    with open(directory / "registry.tsv", newline="\n") as f:
        lines = f.read().split("\n")
    header = lines[0].split("\t")
    for need in ["id", "title", "alive", "value", "chance_base", "chance_tags", "removed_by", "attempt"] + group_by:
        if need not in header:
            sys.exit(f"registry.tsv has no column `{need}`")

    caps, sent = read_caps(directory), {}
    candidates, submitted = [], set()
    for line in lines[1:]:
        if not line:
            continue
        cells = line.split("\t")
        row = dict(zip(header, cells + [""] * (len(header) - len(cells))))
        values = tuple(row[c] for c in group_by)
        key = values if group_by and all(values) else ("row", row["id"])
        if row["attempt"].startswith("submitted"):
            submitted.add(key)
            sent.setdefault(row["on_behalf_of"].strip().lower(), []).append(sent_at(row.get("attempted_at", "")))
        if row["alive"] == "no" or row["removed_by"] or not row["chance_base"].strip():
            continue
        try:
            fig = figures_of(row, weighs)
            if tree is not None:
                stars = evaluate(tree, fig)
            else:
                if any(fig[n] is None for n in summed):
                    raise ValueError("an empty place has no `unscored`")
                stars = sum(fig[n] for n in summed)
        except ValueError as e:
            print(f"{row['id']}: no stars ({e})", file=sys.stderr)
            continue
        base = number(row["chance_base"])
        if base is None:
            print(f"{row['id']}: no chance (chance_base {row['chance_base']!r})", file=sys.stderr)
            continue
        tags = [t for t in row["chance_tags"].split(",") if t.strip()]
        chance = min(CAP, int(base * factor ** len(tags) + 0.5))
        both = {"stars": stars, "chance": chance}
        if any((both[f] < evaluate(t, both)) if side == "floor" else (both[f] > evaluate(t, both))
               for f, side, t in limits):
            continue
        candidates.append((stars, chance, row, key))

    best = {}
    for item in candidates:
        stars, chance, row, key = item
        if key in submitted and not row["attempt"].startswith("submitted"):
            continue
        if key not in best or (stars, chance) > best[key][:2]:
            best[key] = item
    chosen = sorted(best.values(), key=lambda t: (-t[0], -t[1], t[2]["id"]))
    now = datetime.now(timezone.utc)
    # A sent submission with no time read is counted as within every period.
    room = {p: min(n - sum(1 for t in sent.get(p, []) if t is None or (now - t).days < d) for n, d in rules)
            for p, rules in caps.items()}
    kept = []
    for item in chosen:
        party = item[2]["on_behalf_of"].strip().lower()
        if party in room and not item[2]["attempt"].startswith("submitted"):
            if room[party] <= 0:
                continue
            room[party] -= 1
        kept.append(item)
    chosen = kept
    if not show_all and size:
        chosen = chosen[:int(size)]
    print("\t".join(["id", "title", "stars", "chance"] + group_by))
    for stars, chance, row, _ in chosen:
        print("\t".join([row["id"], row["title"], f"{stars:.2f}", str(chance)] + [row[c] for c in group_by]))


if __name__ == "__main__":
    main()
