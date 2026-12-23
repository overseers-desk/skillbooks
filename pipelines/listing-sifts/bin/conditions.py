#!/usr/bin/env python3
"""Settle a SIFTS campaign's conditions that a registry column's value decides, writing or clearing `removed_by`.

Usage: conditions.py <campaign-directory> [--dry-run]
Reads campaign.yaml and registry.tsv. Prints "id<TAB>condition<TAB>value<TAB>set|cleared" per change, "unsettled: reason" lines for amounts whose
currency or unit the configuration does not give, then a count. Conditions on stars or fit are the shortlist's.
"""
import re, sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))  # found beside this file however Python was started
import registry

AXES = {"stars", "fit"}   # what a `shortlist` condition is on; bin/shortlist.py applies it, and nothing marks a row for it
AMOUNT = re.compile(r"(?:[~>]|<=?)?(\d+(?:\.\d+)?)([km]?)(?:[-–—](\d+(?:\.\d+)?)([km]?))?(?:/([a-z]+))?")
MAGNITUDE = {"": 1, "k": 1e3, "m": 1e6}
STAGES = ("read", "score", "shortlist")


def conditions(cfg):
    """Every condition in the configuration's stages, by its id."""
    return {c["id"]: c for s in STAGES for c in (cfg.get(s) or {}).get("conditions") or [] if c and c.get("id")}


def amount(text, cfg, row, convert=True):
    """The figure a value is judged by (a range's top, an estimate's figure), in the campaign's currency
    and for the whole; or (None, reason) where the configuration lacks the currency or unit, or (None, None)
    where the text is no amount."""
    t = re.sub(r"[\s,$€£¥']", "", str(text))
    c = re.match(r"((?:[~>]|<=?)?)([A-Za-z]{3})(?=[~><\d])", t)  # the sign may stand before the code or after it
    code = c.group(2).upper() if c else None
    m = AMOUNT.fullmatch((c.group(1) + t[c.end():] if c else t).lower())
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


def fails(cond, value, cfg, row):
    """(True where the value fails the condition, False where it passes, None where it settles nothing; reason)."""
    value = value.strip()
    if not value:
        return None, None
    if "floor" in cond or "ceiling" in cond:
        figure, why = amount(value, cfg, row)
        if figure is None:
            return None, why
        for key, over in (("floor", False), ("ceiling", True)):
            if key in cond:
                limit, _ = amount(cond[key], cfg, row, convert=False)
                if limit is None:
                    return None, f"{key} {cond[key]!r} is no figure"
                if (figure > limit) if over else (figure < limit):
                    return True, None
        return False, None
    if "among" in cond:
        return value.lower() in {str(x).strip().lower() for x in cond["among"] or []}, None
    return None, None


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    if len(args) != 1:
        sys.exit(__doc__)
    dry = "--dry-run" in sys.argv[1:]
    directory = Path(args[0])
    cfg = yaml.safe_load((directory / "campaign.yaml").read_text()) or {}
    path = directory / "registry.tsv"
    with registry.locked(path):
        settle(path, cfg, dry)


def settle(path, cfg, dry):
    if not any(s in cfg for s in STAGES):
        sys.exit("campaign.yaml has no `read`, `score` or `shortlist`")
    header, cells, ends = registry.read(path)
    for need in ("id", "alive", "source", "removed_by"):
        if need not in header:
            sys.exit(f"registry.tsv has no column `{need}`")
    col = {name: i for i, name in enumerate(header)}
    conds = conditions(cfg)
    kind = {}
    for name, cond in conds.items():
        field = (cond or {}).get("field")
        if field and field not in AXES:
            if field not in col:
                sys.exit(f"condition {name}: its field {field} is no column of the registry")
            kind[name] = cond
    republishers = {s.get("name") for s in cfg.get("sources") or [] if s.get("republishes") and s.get("name")}

    changes, unsettled = [], set()
    for row in cells:
        if row[col["alive"]] == "no" or row[col["source"]].split(",")[0].strip() in republishers:
            continue
        rid, out = row[col["id"]], col["removed_by"]
        held = row[out]
        if held and (held in kind or held not in conds):
            cond = kind.get(held)
            value = row[col[cond["field"]]] if cond else "-"
            if cond is None or fails(cond, value, cfg, dict(zip(header, row)))[0] is False:
                changes.append((rid, held, value, "cleared", ""))
                row[out] = ""
        if not row[out]:
            for name, cond in kind.items():
                value = row[col[cond["field"]]]
                failed, why = fails(cond, value, cfg, dict(zip(header, row)))
                if why:
                    unsettled.add((rid, name, value, why))
                if failed:
                    changes.append((rid, name, value, "set", name))
                    row[out] = name
                    break
    for rid, name, value, what, _ in changes:
        print(f"{rid}\t{name}\t{value}\t{what}")
    for rid, name, value, why in sorted(unsettled):
        print(f"{rid}\t{name}\t{value}\tunsettled: {why}")
    print(f"{len(changes)} changes" + (" (dry run, none written)" if dry else ""))
    if changes and not dry:
        registry.write(path, header, cells, ends)


if __name__ == "__main__":
    main()
