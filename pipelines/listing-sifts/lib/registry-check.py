#!/usr/bin/env python3
"""Check a SIFTS campaign's registry against its configuration and the registry format.

Usage: registry-check.py <campaign-directory>
Reads campaign.json5 and registry.tsv, and what bin/states.sql says of them and of the limits file. Prints one line per finding, as
"check<TAB>row id<TAB>what is wrong", then the number of rows and a count per check. Exits 1 when
there is a finding.
The checks are the registry format's quality checklist and what follows from the campaign's configuration.
"""
import fcntl, re, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))  # found beside this file however Python was started
from conditions import REPEAT, STAGES, amount, conditions, removable
from enter import Identity, live, standing
from registry import id_parts, locked, settings
from batches import fit_lines, fit_of
from registry import Fault
from sending import shared
import states, registry

CORE = ("id date_found date_posted source_name on_behalf_of title location url source notes_sweep "
        "value fit notes_fit removed_by route "
        "submission submission_at submission_session notes_submission status notes_target").split()
CORE_VALUES = {"submission": {"sent", "held", "tried", "closed"}}

findings = []


def find(check, row_id, what):
    findings.append((check, row_id, what))


def number(cell):
    try:
        return float(cell.strip().replace("−", "-"))
    except ValueError:
        return None


def plain(value):
    """A listed value as the registry holds it: YAML reads a bare yes or no as a boolean."""
    return {True: "yes", False: "no"}.get(value, str(value)) if isinstance(value, bool) else str(value)


def check_configuration(cfg, directory):
    if not any(s in cfg for s in STAGES):
        find("configuration", "-", "no `read`, `score` or `shortlist`")
    for key in ["kind", "applicant_profile", "id_format", "sources", "value", "shortlist"]:
        if not cfg.get(key):
            find("configuration", "-", f"`{key}` is missing or empty")
    for path in cfg.get("applicant_profile") or []:
        if not (registry.configuration(directory) / path).exists():
            find("configuration", "-", f"applicant_profile names {path}, which is not there")
    for source in cfg.get("sources") or []:
        for key in ("place", "name"):
            if not (source or {}).get(key):
                find("configuration", "-", f"a source has no `{key}`")
    for s in STAGES:
        for c in (cfg.get(s) or {}).get("conditions") or []:
            if not (c or {}).get("id"):
                find("configuration", "-", f"a `{s}` condition has no `id`")
            elif not c.get("removes"):
                find("configuration", "-", f"condition {c['id']} has no `removes`")
    cut = (cfg.get("assay") or {}).get("cutoff", 0)
    if isinstance(cut, bool) or not isinstance(cut, (int, float)):
        find("configuration", "-", f"`assay.cutoff` is {cut!r}, no number")
    sending = cfg.get("sending") or {}
    if wrong := shared(cfg):
        find("configuration", "-", wrong)
    if sending.get("browser_notes") and not (registry.configuration(directory) / sending["browser_notes"]).is_file():
        find("configuration", "-", f"`sending.browser_notes` names {sending['browser_notes']}, which is not there")
    value = cfg.get("value") or {}
    if cfg.get("value") and not value.get("weighs"):
        find("configuration", "-", "`value` has no `weighs`")
    names = []
    for entry in value.get("weighs") or []:
        name = entry.get("name", "")
        names.append(name)
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            find("configuration", "-", f"value.weighs name {name!r} is not lowercase words joined by underscores")
        key = "from" if entry.get("field") else "scale"
        scale = entry.get(key) or {}
        if not scale or any(number(k) is None or v is None or v == "" for k, v in scale.items()):   # a key is a string, as in JSON5 every key is
            find("configuration", "-", f"value.weighs {name}: `{key}` needs each figure as a number with its anchor")
    for name, n in Counter(names).items():
        if n > 1:
            find("configuration", "-", f"value.weighs {name} is listed {n} times")
    known = set(cfg) | set(names) | set(cfg.get("other") or {}) | set(conditions(cfg)) | set(cfg.get("sending") or {}) | {f"sources.{x['name']}.searches" for x in cfg.get("sources") or [] if isinstance(x, dict) and x.get("name")}
    for key in cfg.get("unconfirmed") or []:
        if key not in known:
            find("configuration", "-", f"`unconfirmed` names {key}, which is no key, name under value.weighs, condition id, source's `sources.{name}.searches`, or name under `other` or `sending`")


def check_registry(cfg, header, rows):
    for column in CORE:
        if column not in header:
            find("header", "-", f"no column `{column}`")
    if header[:len(CORE)] != CORE:
        find("header", "-", "the first columns are not the core columns in the registry format's order")
    if "assay" not in header:
        find("header", "-", "no column `assay`: specs/registry.md gives the command that adds it")
    width = len(header)
    ids, live_urls = Counter(r.get("id", "") for r in rows), Counter(r.get("url", "") for r in rows if r.get("submission") != "closed" and r.get("removed_by") != REPEAT)
    prefix, digits = id_parts(cfg.get("id_format") or "0")
    id_form = re.compile(re.escape(prefix) + r"\d{%d,}" % len(digits))
    weighs = (cfg.get("value") or {}).get("weighs") or []
    scales = [{number(k) for k in (w.get("scale") or {}) if number(k) is not None and not w.get("field")} for w in weighs]
    conds = removable(cfg)
    listed = dict(CORE_VALUES, **{c: set(map(plain, v)) for c, v in (cfg.get("values") or {}).items()})

    for column in [c for c in listed if c not in CORE_VALUES]:
        if column not in header:
            find("header", "-", f"no column `{column}`, which the configuration calls for")
    computed = [w for w in weighs if w.get("field")]
    for w in computed:
        if w["field"] not in header:
            find("header", "-", f"value.weighs {w.get('name')} names {w['field']}, which is no column of the registry")

    for row in rows:
        rid = row.get("id") or f"line {row['_line']}"
        if row["_width"] != width:
            find("fields", rid, f"{row['_width']} fields where the header has {width}")
        if not row.get("id"):
            find("id", rid, "empty id")
        elif ids[row["id"]] > 1:
            find("id", rid, "id is shared with another row")
        elif not id_form.fullmatch(row["id"]):
            find("id", rid, f"id is not in the configuration's format ({cfg.get('id_format')})")
        if not row.get("url"):
            find("url", rid, "empty url")
        elif row.get("submission") != "closed" and row.get("removed_by") != REPEAT and live_urls[row["url"]] > 1:
            find("url", rid, "url is shared with another row that is neither closed nor removed as a repeat")

        value, fit = row.get("value", ""), row.get("fit", "")
        if fit and not value:
            find("fit", rid, "fit is filled and value is empty")
        if fit and fit_of(fit) is None:
            find("fit", rid, f"fit holds {fit!r}, which is not two whole numbers from 0 to 100, subject and role")
        if value:
            places = value.split(",")
            if len(places) > len(weighs):
                find("value", rid, f"{len(places)} places where the configuration lists {len(weighs)}")
            for i, cell in enumerate(places[:len(weighs)]):
                if cell.strip() and (number(cell) is None or number(cell) not in scales[i]):
                    find("value", rid, f"place {i + 1} ({weighs[i].get('name')}) holds {cell!r}, which is " + ("computed and not recorded" if weighs[i].get("field") else "not on its scale"))
            for w in computed if row.get("submission") != "closed" and not row.get("removed_by") else []:
                if row.get(w["field"], "").strip() and amount(row[w["field"]], cfg, row)[0] is None:
                    find(w["field"], rid, f"{row[w['field']]!r} gives no amount for {w['name']}, which counts as if the column were empty")

        if row.get("assay", "").strip() and not re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)", row["assay"].strip()):   # as bin/states.sql reads it
            find("assay", rid, f"assay holds {row['assay']!r}, which is no number")
        if row.get("submission") not in (None, "", "closed") and not row.get("submission_at"):
            find("submission", rid, f"submission is {row['submission']} and submission_at is empty")
        cond = row.get("removed_by", "")
        if cond:
            if cond not in conds and cond != REPEAT:
                find("removed_by", rid, f"{cond!r} is not the id of a removal condition")

        for column, allowed in listed.items():
            cell = row.get(column, "")
            if cell and cell not in allowed:
                find("values", rid, f"{column} holds {cell!r}, which is not among its listed values")


def check_evidence(cfg, directory, rows):
    """Report a missing listing or a Fit table left out of step with the row by an interrupted write."""
    weighs = (cfg.get("value") or {}).get("weighs") or []
    for row in rows:
        if not row.get("route"):
            continue
        rid = row["id"]
        path = directory / "listings" / f"{rid}.md"
        if not path.is_file():
            find("route", rid, f"route is filled but listings/{rid}.md is missing")
            continue
        _, lines, _ = fit_lines(cfg, path.read_text())
        values = row.get("value", "").split(",")
        figures = {w.get("name"): values[i] if i < len(values) else "" for i, w in enumerate(weighs)}
        figures["fit"] = row.get("fit", "")
        for name, line in lines.items():
            if name in figures and line.split("|")[2].strip() != figures[name].strip():
                find("Fit", rid, f"the figure for {name} in the listing file disagrees with the registry")


def check_identity(cfg, directory, rows, has, out):
    """The live rows whose route lacks the listing's own address, which their listing file gives; those that carry the posting id of another live row,
    each named with the one that stands; and those that hold a number that another of their party holds. `has` holds the ids of the listings
    whose submission is written, and `out` those drawn with no outcome recorded."""
    by, seen = {r["id"]: r for r in rows if live(r)}, set()
    ident = Identity(cfg, by.values(), directory)
    for r in by.values():
        if r["submission"] != "sent" and (at := ident.given(r)):
            find("route", r["id"], f"route is {r['route']}, where the listing file gives the listing's own address, {at}")
    for post, ids in ident.by_post.items():
        first, why = standing([by[i] for i in ids], has, out)
        for i in ids:
            if i != first["id"] and i not in seen:
                seen.add(i)
                find("repeat", i, f"repeats {first['id']} ({post}), " + ("and both were sent" if by[i]["submission"] == "sent" else f"which stands: {why}"))
    paired = set()   # each pair is named once, on the later of its rows
    for i, r in by.items():
        for other, n in ident.numbered(r).items():
            if other in paired and other not in ident.same(r):
                find("look-alike", i, f"holds {n} in an address, as {other} does: one listing, or a number of their place, department or site")
        paired.add(i)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    directory = registry.working_directory(sys.argv[1])
    cfg = settings(directory)
    # A field may hold \r as its own line break (registry format), so only \n ends a row.
    with locked(directory / "registry.tsv", fcntl.LOCK_SH), open(directory / "registry.tsv", newline="\n") as f:
        lines = f.read().split("\n")
        header = lines[0].split("\t")
        rows = []
        for n, line in enumerate(lines[1:], 2):
            if line:
                cells = line.split("\t")
                rows.append(dict(zip(header, cells), _line=n, _width=len(cells)))
        check_evidence(cfg, directory, rows)
    check_configuration(cfg, directory)
    check_registry(cfg, header, rows)
    try:   # it stops on a fault of the limits file, the settings or the registry, and says which
        of = {x["id"]: x for x in states.output(directory, "check")}
        for rid, x in of.items():
            if x["undefined"]:
                find("shortlist", rid, f"undefined bound at {x['undefined']}")
    except Fault as e:
        of = find("states", "-", f"bin/states.sql: {e}; the repeats are not checked")
    if of is not None and not set(CORE) - set(header) and cfg.get("id_format"):
        check_identity(cfg, directory, [r for r in rows if r["_width"] >= len(header)], {i for i, x in of.items() if x["text"]}, {i for i, x in of.items() if x["drawn"] == "1"})
    for check, rid, what in findings:
        print(f"{check}\t{rid}\t{what}")
    print(f"{len(rows)} rows checked; {len(findings)} findings" + ("" if findings else "."))
    for check, n in Counter(c for c, _, _ in findings).most_common():
        print(f"  {check}: {n}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
