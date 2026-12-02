#!/usr/bin/env python3
"""Settle a SIFTS campaign's rulings that a registry column's value decides, writing or clearing `ruled_out_by`.

Usage: rulings.py <campaign-directory> [--dry-run]
Reads campaign.yaml and registry.tsv. Prints "id<TAB>ruling<TAB>value<TAB>set|cleared" per change, "unsettled: reason" lines for amounts whose
currency or unit the configuration does not give, then a count. Rulings on stars or chance are not its own.
"""
import re, sys
from pathlib import Path

import yaml

COMPUTED = {"stars", "chance"}
AMOUNT = re.compile(r"(?:[~>]|<=?)?(\d+(?:\.\d+)?)([km]?)(?:[-–—](\d+(?:\.\d+)?)([km]?))?(?:/([a-z]+))?")
MAGNITUDE = {"": 1, "k": 1e3, "m": 1e6}


def amount(text, cfg, row, convert=True):
    """The figure a value is judged by (a range's top, an estimate's figure), in the campaign's currency
    and for the whole; or (None, reason) where the configuration lacks the currency or unit, or (None, None)
    where the text is no amount."""
    t = re.sub(r"[\s,$€£¥']", "", str(text))
    c = re.match(r"([A-Za-z]{3})(?=[~><\d])", t)
    code = c.group(1).upper() if c else None
    m = AMOUNT.fullmatch(t[3:].lower() if c else t.lower())
    if not m:
        return None, None
    lo, lo_m, hi, hi_m, unit = m.groups()
    top = float(lo) * MAGNITUDE[lo_m or hi_m or ""]
    if hi is not None:
        # "45-52k" is 45k-52k: a figure with no magnitude takes the magnitude of the other end
        top = max(top, float(hi) * MAGNITUDE[hi_m or ""])
    if not convert:
        return top, None
    if code and code != str(cfg.get("currency")):
        rate = (cfg.get("rates") or {}).get(code)
        if not isinstance(rate, (int, float)):
            return None, f"no rate for {code}"
        top *= rate
    if unit:
        n = (cfg.get("units") or {}).get(unit)
        if isinstance(n, dict):
            by = n.get("by")
            if by not in row:
                return None, f"unit {unit} goes by {by!r}, which is no column"
            n = n.get(row[by].strip())
            if not isinstance(n, (int, float)):
                return None, f"no figure for unit {unit} where {by} is {row[by].strip()!r}"
        elif not isinstance(n, (int, float)):
            return None, f"no unit {unit}"
        top *= n
    return top, None


def fails(ruling, value, cfg, row):
    """(True where the value fails the ruling, False where it passes, None where it settles nothing; reason)."""
    value = value.strip()
    if not value:
        return None, None
    if "floor" in ruling or "ceiling" in ruling:
        figure, why = amount(value, cfg, row)
        if figure is None:
            return None, why
        for key, over in (("floor", False), ("ceiling", True)):
            if key in ruling:
                limit, _ = amount(ruling[key], cfg, row, convert=False)
                if limit is None:
                    return None, f"{key} {ruling[key]!r} is no figure"
                if (figure > limit) if over else (figure < limit):
                    return True, None
        return False, None
    if "among" in ruling:
        return value.lower() in {str(x).strip().lower() for x in ruling["among"] or []}, None
    return None, None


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
    rulings = cfg.get("rulings") or {}
    kind = {}
    for name, ruling in rulings.items():
        field = (ruling or {}).get("field")
        if field and field not in COMPUTED:
            if field not in col:
                sys.exit(f"ruling {name}: its field {field} is no column of the registry")
            kind[name] = ruling
    republishers = {s.get("name") for s in cfg.get("sources") or [] if s.get("republishes") and s.get("name")}

    changes, unsettled = [], set()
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
            if ruling is None or fails(ruling, value, cfg, dict(zip(header, row)))[0] is False:
                changes.append((n, rid, held, value, "cleared", ""))
                row[out] = ""
        if not row[out]:
            for name, ruling in kind.items():
                value = row[col[ruling["field"]]]
                failed, why = fails(ruling, value, cfg, dict(zip(header, row)))
                if why:
                    unsettled.add((rid, name, value, why))
                if failed:
                    changes.append((n, rid, name, value, "set", name))
                    row[out] = name
                    break
    for _, rid, name, value, what, _ in changes:
        print(f"{rid}\t{name}\t{value}\t{what}")
    for rid, name, value, why in sorted(unsettled):
        print(f"{rid}\t{name}\t{value}\tunsettled: {why}")
    print(f"{len(changes)} changes" + (" (dry run, none written)" if dry else ""))
    if changes and not dry:
        out = lines[:]
        for n, *_ in changes:
            out[n] = "\t".join(cells[n])
        with open(directory / "registry.tsv", "w", newline="") as f:
            f.write("\n".join(out))


if __name__ == "__main__":
    main()
