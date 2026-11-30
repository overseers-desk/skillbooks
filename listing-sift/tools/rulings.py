#!/usr/bin/env python3
"""Settle a SIFT campaign's rulings that a registry column's value decides, writing or clearing `ruled_out_by`.

Usage: rulings.py <campaign-directory> [--dry-run]
Reads campaign.yaml and registry.tsv. Prints "id<TAB>ruling<TAB>value<TAB>set|cleared" per change, then a count.
"""
import re, sys
from pathlib import Path

import yaml

SCORES = {"stars", "pct", "pct_base"}
AMOUNT = re.compile(r"[~>]?(\d+(?:\.\d+)?)([km]?)(?:[-–—](\d+(?:\.\d+)?)([km]?))?")
UNIT = {"": 1, "k": 1e3, "m": 1e6}


def amount(text):
    """The figure a value is judged by (a range's top, a floor's figure, an estimate's figure), or None."""
    t = re.sub(r"[\s,$€£¥']", "", str(text).lower())
    m = AMOUNT.fullmatch(t)
    if not m:
        return None
    lo, lo_unit, hi, hi_unit = m.groups()
    if hi is None:
        return float(lo) * UNIT[lo_unit]
    # "45-52k" is 45k-52k: a figure with no unit takes the unit of the other end
    return max(float(lo) * UNIT[lo_unit or hi_unit], float(hi) * UNIT[hi_unit])


def fails(ruling, value):
    """True where the value fails the ruling, False where it passes, None where it settles nothing."""
    value = value.strip()
    if not value:
        return None
    if "floor" in ruling:
        figure, floor = amount(value), amount(ruling["floor"])
        return None if figure is None or floor is None else figure < floor
    if "among" in ruling:
        return value.lower() in {str(x).strip().lower() for x in ruling["among"] or []}
    return None


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    if len(args) != 1:
        sys.exit(__doc__)
    dry = "--dry-run" in sys.argv[1:]
    directory = Path(args[0])
    cfg = yaml.safe_load((directory / "campaign.yaml").read_text()) or {}
    # A field may hold \r as its own line break, so only \n ends a row, and rows are written back as read.
    with open(directory / "registry.tsv", newline="") as f:
        lines = f.read().split("\n")
    header = lines[0].split("\t")
    for need in ("id", "alive", "source", "ruled_out_by"):
        if need not in header:
            sys.exit(f"registry.tsv has no column `{need}`")
    col = {name: i for i, name in enumerate(header)}
    dims = {d.get("name") for d in cfg.get("dimensions") or []}
    rulings = cfg.get("rulings") or {}
    kind = {}
    for name, ruling in rulings.items():
        field = (ruling or {}).get("field")
        if field and field not in SCORES | dims:
            if field not in col:
                sys.exit(f"ruling {name}: its field {field} is no column of the registry")
            kind[name] = ruling
    republishers = {s.get("name") for s in cfg.get("sources") or [] if s.get("republishes") and s.get("name")}

    changes = []
    cells = [line.split("\t") for line in lines]
    for n, row in enumerate(cells[1:], 1):
        if not lines[n]:
            continue
        row += [""] * (len(header) - len(row))
        if row[col["alive"]] == "no" or row[col["source"]].split(",")[0].strip() in republishers:
            continue
        rid, out = row[col["id"]], col["ruled_out_by"]
        held = row[out]
        if held and (held in kind or held not in rulings):
            ruling = kind.get(held)
            value = row[col[ruling["field"]]] if ruling else "-"
            if ruling is None or fails(ruling, value) is False:
                changes.append((n, rid, held, value, "cleared", ""))
                row[out] = ""
        if not row[out]:
            for name, ruling in kind.items():
                value = row[col[ruling["field"]]]
                if fails(ruling, value):
                    changes.append((n, rid, name, value, "set", name))
                    row[out] = name
                    break
    for _, rid, name, value, what, _ in changes:
        print(f"{rid}\t{name}\t{value}\t{what}")
    print(f"{len(changes)} changes" + (" (dry run, none written)" if dry else ""))
    if changes and not dry:
        out = lines[:]
        for n, *_ in changes:
            out[n] = "\t".join(cells[n])
        with open(directory / "registry.tsv", "w", newline="") as f:
            f.write("\n".join(out))


if __name__ == "__main__":
    main()
