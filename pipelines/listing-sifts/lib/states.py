"""The states of a listing, as bin/states.sql gives them. Every predicate is there; this file runs it and reads what it prints."""
import os, subprocess, types
from pathlib import Path

import registry
from registry import Fault, settings

SQL = Path(__file__).resolve().parent.parent / "bin" / "states.sql"


def output(directory, what, date=None):
    """The lines of one output of bin/states.sql, each by its header's names. It reads the registry under the registry's lock, so no
    caller holds that lock meanwhile (registry.locked). Fault, with what it said, where it stops."""
    p = subprocess.run(["sh", str(SQL), str(registry.configuration(directory)), what, *([date] if date else [])], capture_output=True)
    if p.returncode:
        said = [x for x in p.stderr.decode(errors="replace").split("\n") if x.strip() and not x.startswith("Runtime error")]   # sqlite3's own line after a fault's
        raise Fault(" ".join(" ".join(said).split()) or f"bin/states.sql exited {p.returncode}")
    head, *lines = p.stdout.decode().split("\n")[:-1] or [""]   # only a newline ends a line: a cell may hold a carriage return
    return [dict(zip(head.split("\t"), x.split("\t"))) for x in lines]


def rows(directory, date=None):
    """{id: its `rows` line}, `text` and `file` as absolute paths, with no link followed."""
    place = lambda p: p and os.path.normpath(os.path.join(os.path.abspath(directory), p))
    return {x["id"]: {**x, "text": place(x["text"]), "file": place(x["file"])} for x in output(directory, "rows", date)}


def picture(directory, cfg=None, date=None):
    """Every listing of a campaign: `rows`, the registry's rows by column name, in the order of the `rows` output; `state` and `of`, each id's state and `rows` line;
    `ranking`, the ids on the ranking in its order; `written`, id -> text of each written submission, None where the configuration
    names no `submissions.written`. A row written between the two reads is left to the next picture."""
    directory = Path(directory)
    cfg = cfg or settings(directory)
    of = rows(directory, date)
    header, cells, _ = registry.read(directory / "registry.tsv")
    at = {i: n for n, i in enumerate(of)}
    found = sorted((r for r in (dict(zip(header, c)) for c in cells) if r["id"] in at), key=lambda r: at[r["id"]])
    of = {r["id"]: of[r["id"]] for r in found}
    written = {i: x["text"] for i, x in of.items() if x["file"]} if (cfg.get("submissions") or {}).get("written") else None
    return types.SimpleNamespace(cfg=cfg, rows=found, of=of, state={i: x["state"] for i, x in of.items()},
                                 ranking=sorted((i for i, x in of.items() if x["rank"]), key=lambda i: int(of[i]["rank"])), written=written)
