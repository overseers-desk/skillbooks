"""Search: no listing yet. The campaign's sources are searched, what the searches returned is matched against the registry, the
condition checker settles on the new finds' result lines the conditions that reading settles, and the finds are entered. It runs
only when it is named: when to search again is the runner's choice."""
import re, subprocess, sys
from pathlib import Path

import fetch, pool
from enter import tsv
from transitions import LIB, SIZES

AT_ONCE = 4   # condition checkers at once; a default, nothing measured sets it
STOP = 600    # seconds a stopped run of fetch.py is given to end by itself


def run(run):
    command = [sys.executable, str(LIB / "fetch.py"), str(run.directory), "search", *(["--source", run.source] if run.source else [])]
    if run.dry_run:
        return print(subprocess.run(command + ["--dry-run"], capture_output=True, text=True).stdout.rstrip())
    if others := fetch.alive(run.directory):
        return run.say(f"search: pages are being opened by another run (pid {', '.join(map(str, others))}); no search is made beside it")
    log = run.directory / "data" / "fetch.log"
    start = log.stat().st_size if log.exists() else 0
    searching = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    run.say(f"search: searching (pid {searching.pid}; its progress is in data/fetch.log)")
    while searching.poll() is None:
        if run.stop.wait(5):
            searching.terminate()   # fetch.py writes its log line; what it found is left unmatched, for the runner
            try:
                searching.wait(STOP)
            except subprocess.TimeoutExpired:
                searching.kill()
            return run.say("search: stopped; what the searches wrote is not matched")
    if said := searching.stdout.read().strip():
        run.say(f"search: {said}")
    # This run's files alone, by the lines fetch.py logged under its pid: a searches file another run wrote is the runner's to match.
    with log.open("rb") as f:
        f.seek(start)
        logged = f.read().decode(errors="replace").split("\n")
    made = [run.directory / "data" / "searches" / f"{m[1]}.report.tsv" for line in logged
            if line.split("\t")[1:2] == [str(searching.pid)] and (m := re.search(r": \d+ searches into (\S+)$", line))]
    if not made:
        return run.say("search: no search was made")
    reading = any(not c.get("field") for c in (run.cfg().get("score") or {}).get("conditions") or [] if c)
    for report in made:
        if run.stop.is_set():
            break
        found = report.with_name(report.name.removesuffix(".report.tsv") + ".tsv")
        if cut := {line["search"] for line in tsv(found)[1]} - {line["search"] for line in tsv(report)[1]}:
            run.say(f"search: {found.name} is not matched: search {', '.join(sorted(cut))} has no line in its report")
            continue
        with run.keep() as did:
            matched = run.lib("enter.py", "match", found)
            did.append(f"what {found.name} returned, matched")
        lines = matched.stdout.strip().split("\n")
        if matched.returncode or not lines[-1].startswith("finds file: "):
            run.say(f"search: matching {found.name} failed: " + " ".join((matched.stderr or matched.stdout).split())[-300:])
            continue
        run.say(f"search: {found.name}: {lines[0]}")
        for line in [x for x in lines if x.startswith("unsettled\t")]:   # a person decides each pair
            run.say(f"search: {line[:240]}")
        finds = lines[-1].removeprefix("finds file: ")
        if not tsv(finds)[1]:
            continue
        results = [None]
        if reading:
            prepared = run.lib("batches.py", "prepare", "condition-checker", "--finds", finds, *SIZES["condition-checker"])
            if prepared.returncode:
                run.say("search: preparing the condition checker's batches failed: " + " ".join(prepared.stderr.split())[-300:])
                continue
            batches = [(Path(cells[0]), cells[1]) for line in prepared.stdout.split("\n") if line.startswith("/") and len(cells := line.split("\t")) == 3]
            run.say(f"condition-checker: {len(batches)} batches, {AT_ONCE} at once")
            results, why = pool.run("condition-checker", batches, lambda: AT_ONCE, run.stop, run.say)
            if why:
                run.say(f"search: {why}; the finds whose batch did not come back are not entered, and a later search that returns them finds them new")
        for result in results:
            with run.keep() as did:
                entered = run.lib("enter.py", "enter", finds, *([result] if result else []))
                did.append(f"the new finds of {found.name}, entered")
            for line in (entered.stdout.strip().split("\n") if not entered.returncode else [])[-12:]:
                run.say(f"search: {line[:240]}")
            if entered.returncode:
                run.say("search: entering failed: " + " ".join(entered.stderr.split())[-300:])
    with run.keep() as did:
        settled = run.lib("conditions.py")
        did.append("the conditions the new rows' values settle")
    run.say(f"search: conditions.py: {settled.stdout.strip().split(chr(10))[-1]}")
    check = subprocess.run([sys.executable, str(LIB.parent / "bin" / "registry-check.py"), str(run.directory)], capture_output=True, text=True)
    run.say("search: registry-check.py: " + "; ".join(x.strip() for x in check.stdout.split("\n") if x and "\t" not in x))
