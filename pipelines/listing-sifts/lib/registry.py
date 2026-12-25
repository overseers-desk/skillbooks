#!/usr/bin/env python3
"""Read or change a SIFTS campaign's registry with SQL, one writer at a time.

Usage: registry.py <campaign-directory> < statements.sql
The table is `registry` and every column is text. A SELECT prints its rows tab-separated. Any other statement prints how
many rows it changed, so a write that restates its row's state prints 0 where the state no longer held.
place(value, N, FIGURE) is `value` with its N-th place, counted from 1, holding FIGURE, or emptied by ''.
A row inserted with an empty `id` is given the next one in the campaign's `id_format`.
"""
import fcntl, json, os, re, sqlite3, subprocess, sys
from contextlib import nullcontext
from datetime import datetime
from pathlib import Path


def locked(path):
    """The file, locked, for a `with`. A writer replaces the file by rename, so the lock is taken again until it is on the file now at the path."""
    while True:
        f = open(path, "rb")
        fcntl.flock(f, fcntl.LOCK_EX)
        if os.path.samestat(os.fstat(f.fileno()), os.stat(path)):
            return f
        f.close()


def git(where, *args, text=True):
    """git run in a folder, its output captured as text, or as bytes where a carriage return in it matters."""
    return subprocess.run(["git", *args], cwd=where, capture_output=True, text=text)


def sql(directory, text):
    """The lines this file prints for the statements when run as a command on a campaign; exits where it refuses them."""
    p = subprocess.run([sys.executable, str(Path(__file__).resolve()), str(directory)], input=text.encode(), capture_output=True)
    if p.returncode:
        sys.exit(f"registry.py: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode().split("\n")[:-1]


def lit(s):
    """An SQL string literal; a carriage return is written as char(13), which a text read of stdin would turn into a newline."""
    return " || char(13) || ".join("'" + part.replace("'", "''") + "'" for part in s.split("\r"))


DELETE = object()   # what `update` is given in place of a row's changes to take the row out


def update(row, sets, also=()):
    """(id, UPDATE) restating the row as it was read: submission, removed_by, each column it changes and those named in `also`. With
    no column to change it writes nothing and still says whether the row is as it was read. DELETE for `sets` takes the row out."""
    where = "".join(f" AND {k} = {lit(row.get(k, ''))}" for k in dict.fromkeys(["submission", "removed_by", *(() if sets is DELETE else sets), *also]))
    body = "DELETE FROM registry" if sets is DELETE else "UPDATE registry SET " + (", ".join(f"{k} = {lit(v)}" for k, v in sets.items()) or "id = id")
    return (row["id"], f"{body} WHERE id = {lit(row['id'])}{where};")


def write_rows(directory, stmts):
    """Run the (key, statement) pairs in one write; for each, (key, whether it changed its row)."""
    if not stmts:
        return []
    said = sql(directory, "\n".join(s for _, s in stmts))
    if len(said) != len(stmts):
        sys.exit(f"registry.py answered {len(said)} lines to {len(stmts)} statements: {said[:3]}")
    return [(k, line == "1 rows changed") for (k, _), line in zip(stmts, said)]


def read(path):
    """(header, rows, whether the file ends in a newline). Only a newline ends a row and only a tab a field; nothing is quoted."""
    with open(path, newline="") as f:
        lines = f.read().split("\n")
    ends = lines[-1] == ""
    header, *rows = [line.split("\t") for line in (lines[:-1] if ends else lines)]
    for n, row in enumerate(rows, 2):
        if len(row) != len(header):
            sys.exit(f"{path.name} line {n} has {len(row)} fields and the header {len(header)}")
    return header, rows, ends


def read_jsonl(path):
    """(lines, problems) of a result file (specs/batches.md): `lines` the objects that hold a `key`, `problems` a message for each other non-empty line."""
    lines, problems = [], []
    for n, text in enumerate(Path(path).read_text().split("\n"), 1):
        if not text.strip():
            continue
        try:
            obj = json.loads(text)
        except ValueError as e:
            problems.append(f"line {n} of {Path(path).name} is not valid JSON ({e}); its listing is left as it was")
            continue
        if not isinstance(obj, dict) or not isinstance(obj.get("key"), str) or not obj["key"].strip():
            problems.append(f"line {n} of {Path(path).name} has no key; its listing is left as it was")
            continue
        lines.append({k: "" if v is None else v if isinstance(v, str) else json.dumps(v) for k, v in obj.items()})
    return lines, problems


def ids(given):
    """The ids a command line's --ids gives: those a file of that name lists, else the ones written there with commas between."""
    return Path(given).read_text().split() if Path(given).is_file() else [i for i in given.split(",") if i]


def cell(v):
    """A value as a cell holds it: tabs and line breaks made spaces, trimmed, and None empty."""
    return re.sub(r"[\t\r\n]+", " ", "" if v is None else str(v)).strip()


def write(path, header, rows, ends):
    for row in rows:
        if any("\t" in v or "\n" in v for v in row):
            sys.exit(f"row {row[0]}: a value holds a tab or a newline; nothing written")
    tmp = path.with_name(f".{path.name}.{os.getpid()}")
    with open(tmp, "w", newline="") as f:
        f.write("\n".join("\t".join(r) for r in [header] + rows) + ("\n" if ends else ""))
    os.replace(tmp, path)


def submission(word, note="", at=None):
    """The cells that record what happened last to a listing's submission: sent, held, tried or closed, at a time (now, where none is given)."""
    return {"submission": word, "submission_at": at or datetime.now().astimezone().isoformat(timespec="seconds"),
            "submission_session": os.environ.get("CLAUDE_CODE_SESSION_ID") or "user", "notes_submission": " ".join(note.split())}


def place(value, n, figure):
    p = value.split(",") + [""] * (n - 1 - value.count(","))
    return ",".join(p[:n - 1] + [str(figure)] + p[n:])


def id_parts(form):
    """(prefix, digits) of a campaign's `id_format`: J001 gives ("J", "001")."""
    return re.fullmatch(r"(\D*)(\d+)", str(form)).groups()


def number(directory, header, rows):
    """Give each row with an empty id the next id in the campaign's format."""
    at = header.index("id")
    blank = [r for r in rows if not r[at]]
    if blank:
        import yaml
        prefix, digits = id_parts(yaml.safe_load((directory / "campaign.yaml").read_text())["id_format"])
        last = max((int(r[at][len(prefix):]) for r in rows if r[at].startswith(prefix) and r[at][len(prefix):].isdigit()), default=0)
        for n, r in enumerate(blank, last + 1):
            r[at] = f"{prefix}{n:0{len(digits)}d}"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    directory = Path(sys.argv[1])
    path, sql, one, said = directory / "registry.tsv", [], "", []
    for piece in sys.stdin.read().split(";"):
        one += piece + ";"
        if sqlite3.complete_statement(one):
            sql, one = sql + [one] * bool(one.strip("; \t\n")), ""
    sql += [one[:-1]] * bool(one.strip("; \t\n"))
    reading = all(re.match(r"\s*select\b", s, re.I) for s in sql)
    with nullcontext() if reading else locked(path):
        header, rows, ends = read(path)
        db = sqlite3.connect(":memory:")
        db.create_function("place", 3, place)
        db.execute("CREATE TABLE registry (%s)" % ", ".join('"%s" TEXT' % c.replace('"', '""') for c in header))
        db.executemany("INSERT INTO registry VALUES (%s)" % ",".join("?" * len(header)), rows)
        db.execute("CREATE INDEX by_id ON registry (id)")   # a write of many rows names each by its id
        try:
            for s in sql:
                cur = db.execute(s)
                said += ["\t".join("" if v is None else str(v) for v in r) for r in cur] if cur.description else [f"{cur.rowcount} rows changed"]
            cur = db.execute("SELECT * FROM registry ORDER BY rowid")
        except sqlite3.Error as e:
            sys.exit(f"{e}; nothing written")
        if not reading:
            rows = [["" if v is None else str(v) for v in r] for r in cur]
            header = [d[0] for d in cur.description]
            number(directory, header, rows)
            write(path, header, rows, ends)
    print("\n".join(said))


if __name__ == "__main__":
    main()
