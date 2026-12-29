#!/usr/bin/env python3
"""Read or change a SIFTS campaign's registry with SQL, one writer at a time.

Usage: registry.py <campaign-directory> < statements.sql
The table is `registry` and every column is text. A SELECT prints its rows tab-separated. Any other statement prints how
many rows it changed, so a write that restates its row's state prints 0 where the state no longer held.
place(value, N, FIGURE) is `value` with its N-th place, counted from 1, holding FIGURE, or emptied by ''. joined(cell, NAMES) is a cell of
names with commas between, with each of NAMES it lacks added. assay(title, location) is the `assay` bin/enter.py would write on a listing
entered now (lib/assay.py), and state(id) a listing's state (bin/states.sql); both are worked out before the registry is locked.
A row inserted with an empty `id` is given the next one in the campaign's `id_format`.

Usage: registry.py <campaign-directory> cat <file>
prints a file of the campaign as it stands while the registry is kept from being written, then a line holding \\x04 alone, so that
what reads it from a pipe tells a file read whole from one cut short. A file that is not there prints that line alone; one that
cannot be read prints no such line.
"""
import fcntl, hashlib, json, os, re, sqlite3, subprocess, sys
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path


@contextmanager
def locked(path, how=fcntl.LOCK_EX):
    """For a `with`: the registry at the path locked for this process, or with LOCK_SH kept from being written. The lock is on the
    file's parent directory: a writer replaces the file, and so does git where the remote changed it (repository.take_in). One process
    asks for it once at a time: a second `with` inside the first, or a program called inside it that takes the lock, waits for ever."""
    fd = os.open(Path(path).parent, os.O_RDONLY)
    try:
        fcntl.flock(fd, how)
        yield
    finally:
        os.close(fd)


class Fault(Exception):
    """What keeps a program from its work: a file of the campaign that does not parse, or does not hold what the work needs."""


SETTINGS = "campaign.json5"


# Each process handles one campaign. Children receive its configuration directory to rebuild this mapping.
_configurations = {}


def configuration(directory):
    path = Path(directory).absolute()
    return _configurations.get(path, path)


def working_directory(directory):
    base = Path(directory).resolve()
    if not (base / SETTINGS).is_file():
        return base
    value = settings(base).get("working_directory", ".")
    work = (base / Path(value).expanduser()).resolve(strict=True)
    if not work.is_dir():
        raise NotADirectoryError(work)
    _configurations[work] = base
    return work


def run_directory(directory):
    """Where the runs on a working directory keep their logs, locks and batches: on the machine they run on, since a lock and a pid mean
    nothing on another, and the applicant's storage need not take an append. It is named for the working directory, whose records the
    locks guard."""
    work = Path(directory).resolve()
    state = Path(os.environ.get("XDG_STATE_HOME") or "~/.local/state").expanduser()
    return state / "sifts" / f"{work.name}-{hashlib.sha256(str(work).encode()).hexdigest()[:8]}"


def settings(directory, text=None):
    """The campaign's settings, as nested values: its campaign.json5, or `text`, a copy of that file. SQLite reads the JSON5, as
    bin/states.sql does. JSON5 has no number as a key and no date, so a figure keying a `scale` or a `from` arrives as a string
    ("0.25"), and so does a date ("2026-11-25"). Fault names the line where the file does not parse."""
    if sqlite3.sqlite_version_info < (3, 42):
        raise Fault(f"{SETTINGS} is read by SQLite 3.42 or later, and Python's sqlite3 is {sqlite3.sqlite_version}")
    text = (configuration(directory) / SETTINGS).read_text() if text is None else text
    with closing(sqlite3.connect(":memory:")) as db:
        at, read = db.execute("SELECT p, CASE p WHEN 0 THEN json(?1) END FROM (SELECT json_error_position(?1) AS p)", (text,)).fetchone()
    if at:   # the character it stops at, counted from 1
        line = text[:at - 1].count("\n") + 1
        held = text.split("\n")[line - 1].strip()[:80]
        raise Fault(f"{SETTINGS} does not parse at line {line}: {held}")
    return json.loads(read)


KEPT = "SIFTS_KEPT"   # set for the programs another of these starts, which commits what they wrote


def kept():
    """The environment of a program started by one that commits what it writes."""
    return {**os.environ, KEPT: "1"}


def sql(directory, text):
    """The lines this file prints for the statements when run as a command on a campaign; exits where it refuses them."""
    p = subprocess.run([sys.executable, str(Path(__file__).resolve()), str(configuration(directory))], input=text.encode(), capture_output=True)
    if p.returncode:
        sys.exit(f"registry.py: {p.stderr.decode(errors='replace').strip()}")
    return p.stdout.decode().split("\n")[:-1]


def lit(s):
    """An SQL string literal; a carriage return is written as char(13), which a text read of stdin would turn into a newline."""
    return " || char(13) || ".join("'" + part.replace("'", "''") + "'" for part in s.split("\r"))


DELETE = object()   # what `update` is given in place of a row's changes to take the row out


def update(row, sets, also=(), adds=(), stands=None):
    """(id, UPDATE) restating the row as it was read: submission, removed_by, each column it changes and those named in `also`. With
    no column to change it writes nothing and still says whether the row is as it was read. DELETE for `sets` takes the row out.
    A column named in `adds` gains the names it lacks, whatever it then holds, and is not restated. With `stands`, a row, it takes effect
    only where that row then holds its listing still: it has the route given, and is sent, or neither removed nor closed."""
    where = "".join(f" AND {k} = {lit(row.get(k, ''))}" for k in dict.fromkeys(["submission", "removed_by", *(() if sets is DELETE else sets), *also]) if k not in adds)
    if stands:
        where += (f" AND EXISTS (SELECT 1 FROM registry s WHERE s.id = {lit(stands['id'])} AND s.route = {lit(stands['route'])}"
                  " AND (s.submission = 'sent' OR s.removed_by = '' AND s.submission <> 'closed'))")
    value = lambda k, v: f"joined({k}, {lit(v)})" if k in adds else lit(v)
    body = "DELETE FROM registry" if sets is DELETE else "UPDATE registry SET " + (", ".join(f"{k} = {value(k, v)}" for k, v in sets.items()) or "id = id")
    return (row["id"], f"{body} WHERE id = {lit(row['id'])}{where};")


def write_rows(directory, stmts, before=None):
    """Run the (key, statement) pairs in one write; for each, (key, whether it changed its row)."""
    if not stmts:
        return []
    said = execute(Path(directory), [s for _, s in stmts], before=before)
    if len(said) != len(stmts):
        sys.exit(f"registry.py answered {len(said)} lines to {len(stmts)} statements: {said[:3]}")
    return [(k, line == "1 rows changed") for (k, _), line in zip(stmts, said)]


def read(path):
    """What `parse` gives, the registry kept from being written meanwhile."""
    with locked(path, fcntl.LOCK_SH):
        return parse(path)


def parse(path):
    """(header, rows, whether the file ends in a newline), for whoever holds the registry's lock. Only a newline ends a row and only a tab
    a field; nothing is quoted."""
    with open(path, newline="") as f:
        lines = f.read().split("\n")
    ends = lines[-1] == ""
    header, *rows = [line.split("\t") for line in (lines[:-1] if ends else lines)]
    for n, row in enumerate(rows, 2):
        if len(row) != len(header):
            sys.exit(f"{path.name} line {n} has {len(row)} fields and the header {len(header)}")
    return header, rows, ends


def withheld(directory, cfg):
    """Case-fold the configured profile values once, before reading any agent results."""
    import yaml
    values = []
    for w in cfg.get("withheld") or []:
        try:
            node = yaml.safe_load((configuration(directory) / w["profile"]).read_text())
            for key in str(w["entry"]).split("."):
                node = node[key]
        except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError):
            raise Fault("cannot read an entry in withheld") from None
        values.extend(s.casefold() for s in result_values(node) if s)
    return values


def result_values(obj, keys=False):
    """Strings as they will be used, before nested objects are encoded for the batch handlers."""
    if isinstance(obj, dict):
        if keys:
            yield from map(str, obj)
        for v in obj.values():
            yield from result_values(v, keys)
    elif isinstance(obj, list):
        for v in obj:
            yield from result_values(v, keys)
    elif obj is not None:
        yield str(obj)


def read_jsonl(path, private=()):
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
        if private:
            # Some agents encode an object as a JSON string. Check the decoded fields in either representation.
            values = [s for value in obj.values() for s in result_values(value, keys=True)]
            for k in ("row", "judged", "others"):
                if isinstance(obj.get(k), str):
                    try:
                        values.extend(result_values(json.loads(obj[k]), keys=True))
                    except ValueError:
                        pass   # the job will reject malformed objects
            if any(w in s.casefold() or w in cell(s).casefold() for s in values for w in private):
                key = obj["key"] if not any(w in obj["key"].casefold() for w in private) else f"line {n}"
                problems.append(f"{key}: result repeats a withheld entry and was refused")
                continue
        lines.append({k: "" if v is None else v if isinstance(v, str) else json.dumps(v) for k, v in obj.items()})
    return lines, problems


def ids(given):
    """The ids a command line's --ids gives: those a file of that name lists, else the ones written there with commas between."""
    return Path(given).read_text().split() if Path(given).is_file() else [i for i in given.split(",") if i]


def cell(v):
    """A value as a cell holds it: tabs and line breaks made spaces, trimmed, and None empty."""
    return re.sub(r"[\t\r\n]+", " ", "" if v is None else str(v)).strip()


def write(path, header, rows, ends, publish=()):
    for row in rows:
        if any("\t" in v or "\n" in v for v in row):
            sys.exit(f"row {row[0]}: a value holds a tab or a newline; nothing written")
    tmp = path.with_name(f".{path.name}.{os.getpid()}")
    with open(tmp, "w", newline="") as f:
        f.write("\n".join("\t".join(r) for r in [header] + rows) + ("\n" if ends else ""))
    try:
        for action in publish:
            action()
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def session():
    """Who works: the session's id, or `user` where there is none."""
    return os.environ.get("CLAUDE_CODE_SESSION_ID") or "user"


def submission(word, note="", at=None):
    """The cells that record what happened last to a listing's submission: sent, held, tried or closed, at a time (now, where none is given)."""
    return {"submission": word, "submission_at": at or datetime.now().astimezone().isoformat(timespec="seconds"),
            "submission_session": session(), "notes_submission": " ".join(note.split())}


def place(value, n, figure):
    p = value.split(",") + [""] * (n - 1 - value.count(","))
    return ",".join(p[:n - 1] + [str(figure)] + p[n:])


def joined(cell, names):
    return ",".join(dict.fromkeys(x.strip() for x in f"{cell},{names}".split(",") if x.strip()))


def id_parts(form):
    """(prefix, digits) of a campaign's `id_format`: J001 gives ("J", "001")."""
    return re.fullmatch(r"(\D*)(\d+)", str(form)).groups()


def number(directory, header, rows):
    """Give each row with an empty id the next id in the campaign's format."""
    at = header.index("id")
    blank = [r for r in rows if not r[at]]
    if blank:
        prefix, digits = id_parts(settings(directory)["id_format"])
        last = max((int(r[at][len(prefix):]) for r in rows if r[at].startswith(prefix) and r[at][len(prefix):].isdigit()), default=0)
        for n, r in enumerate(blank, last + 1):
            r[at] = f"{prefix}{n:0{len(digits)}d}"


def main():
    if len(sys.argv) == 3 and sys.argv[2] == "working-directory":
        return print(working_directory(sys.argv[1]))
    if sys.argv[1:] == [".", "casefold"]:
        # Unicode mappings beyond SQLite's ASCII lower(), for bin/states.sql. The last line proves the pipe ran to completion.
        for ch in map(chr, range(128, sys.maxunicode + 1)):
            if ch != ch.casefold():
                print(ch, ch.casefold(), sep="\x1f")
        print("\x04\x1f")
        return
    if len(sys.argv) == 4 and sys.argv[2] == "cat":
        try:
            directory = working_directory(sys.argv[1])
            with locked(directory / "registry.tsv", fcntl.LOCK_SH):
                text = (directory / sys.argv[3]).read_bytes()
        except FileNotFoundError:
            text = b""
        except OSError as e:
            sys.exit(f"registry.py: {sys.argv[3]} in {sys.argv[1]}: {e.strerror}")
        sys.stdout.buffer.write(text + b"\n" * (text[-1:] not in (b"", b"\n")) + b"\x04\n")
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    directory = working_directory(sys.argv[1])
    sql, one, text, pic = [], "", sys.stdin.read(), None
    if re.search(r"\b(assay|state)\s*\(", text):   # the states read the registry under its lock, so before this takes it
        import states
        pic = states.picture(directory)
    for piece in text.split(";"):
        one += piece + ";"
        if sqlite3.complete_statement(one):
            sql, one = sql + [one] * bool(one.strip("; \t\n")), ""
    sql += [one[:-1]] * bool(one.strip("; \t\n"))
    print("\n".join(execute(directory, sql, pic)))


def execute(directory, sql, pic=None, before=None):
    """Run SQL under one lock. Publish evidence for successful updates before the rows that depend on it.
    Each optional callback runs under the same lock and must not acquire it again."""
    path, said = directory / "registry.tsv", []
    if pic:
        import assay
        worth = assay.of(pic)
    reading = all(re.match(r"\s*select\b", s, re.I) for s in sql)
    with locked(path, fcntl.LOCK_SH if reading else fcntl.LOCK_EX), closing(sqlite3.connect(":memory:")) as db:
        header, rows, ends = parse(path)
        db.create_function("place", 3, place)
        db.create_function("joined", 2, joined)
        if pic:
            db.create_function("assay", 2, lambda title, location: worth({"title": title or "", "location": location or ""}))
            db.create_function("state", 1, pic.state.get)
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
            if before is not None and len(before) != len(said):
                raise ValueError("each statement needs one entry in the list of evidence to publish")
            publish = [action for result, action in zip(said, before or ()) if result == "1 rows changed" and action]
            write(path, header, rows, ends, publish)
    return said


if __name__ == "__main__":
    main()
