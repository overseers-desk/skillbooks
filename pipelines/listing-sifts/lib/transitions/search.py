"""Search: no listing yet. The campaign's sources are searched, what the searches returned is matched against the registry, the
condition checker settles on the new finds' result lines the conditions that reading settles, and the finds are entered. It runs
only when it is named: when to search again is the runner's choice."""
import subprocess, sys
from pathlib import Path

import pool
from conditions import reading
from enter import tsv
from transitions import LIB, SIZES


def run(run):
    command = [sys.executable, str(LIB / "fetch.py"), str(run.directory), "search", *(["--source", run.source] if run.source else [])]
    if run.dry_run:
        return print(subprocess.run(command + ["--dry-run"], capture_output=True, text=True).stdout.rstrip())
    if run.opening("search", "no search is made"):
        return
    searching = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    run.say(f"search: searching (pid {searching.pid}; its progress is in data/fetch.log)")
    while searching.poll() is None:
        if run.stop.wait(5):
            run.end(searching)   # fetch.py writes its log line; what it found is left unmatched, for the runner
            return run.say("search: stopped; what the searches wrote is not matched")
    said = searching.stdout.read().split("\n")
    if other := "\n".join(x for x in said if not x.startswith("searches file: ")).strip():
        run.say(f"search: {other}")
    made = [Path(x.removeprefix("searches file: ")) for x in said if x.startswith("searches file: ")]   # a file another run wrote is the runner's to match
    if not made:
        return run.say("search: no search was made")
    checked = bool(reading(run.cfg()))
    for found in made:
        if run.stopped("search"):
            break
        report = found.with_name(found.name.removesuffix(".tsv") + ".report.tsv")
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
        if checked:
            if (batches := run.prepare("condition-checker", "--finds", finds, *SIZES["condition-checker"])) is None:
                continue
            run.say(f"condition-checker: {len(batches)} batches, {run.at_once('search')} at once")
            results, why = pool.run("condition-checker", batches, lambda: run.at_once("search"), run.stop, run.say)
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
    check = run.lib("registry-check.py")
    run.say("search: registry-check.py: " + "; ".join(x.strip() for x in check.stdout.split("\n") if x and "\t" not in x))
