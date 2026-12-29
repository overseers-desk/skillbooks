"""Search: no listing yet. The campaign's sources are searched, what the searches returned is matched against the registry, the
condition checker settles on the new finds' result lines the conditions that reading settles, and the finds are entered. It runs
only when it is named: when to search again is the runner's choice."""
import re, subprocess, sys
from pathlib import Path

import pool
from conditions import reading
from enter import tsv
from transitions import LIB

LOOK = 60   # seconds between two looks at how far the searches are


def run(run):
    command = [sys.executable, str(LIB / "fetch.py"), str(run.config_dir), "search", *(["--source", run.source] if run.source else []), *(["--search", run.searches] if run.searches else [])]
    if run.dry_run:
        return print(subprocess.run(command + ["--dry-run"], capture_output=True, text=True).stdout.rstrip())
    run.whole()
    searching = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    run.say(f"search: searching (pid {searching.pid}; its progress is in {run.place / 'fetch.log'})")
    n, why = 0, ""
    while searching.poll() is None:
        for _ in range(LOOK // 2):
            if searching.poll() is None and not run.stopped("search"):
                run.stop.wait(2)
        if searching.poll() is None and run.stopped("search"):
            run.end(searching)   # fetch.py writes its log line, and a report line for the search it was making
        n, why = run.follow(searching, " results", "result-pages", n)
    said = searching.stdout.read().split("\n")
    if other := "\n".join(x for x in said if not x.startswith("searches file: ")).strip():
        run.say(f"search: {other}")
    run.refused += [x.removeprefix("STOP ") for x in said if x.startswith("STOP ")]
    made = [Path(x.removeprefix("searches file: ")) for x in said if x.startswith("searches file: ")]   # a file another run wrote is the runner's to take
    if not made:
        run.refused += [why] if why.startswith("error: ") else []
        return run.say("search: no search was made")
    for found in made:
        if run.stopped("search"):
            return run.say("search: stopped; the searches files it has not entered wait for `enter.py take`")
        take(run, found)
    settle(run)


def take(run, found):
    """Take one searches file from matched to entered."""
    with run.keep() as did:
        matched = run.lib("enter.py", "match", found)
        did.append(f"what {found.name} returned, matched")
    lines = matched.stdout.strip().split("\n")
    if matched.returncode or not lines[-1].startswith("finds file: "):
        return run.say(f"search: matching {found.name} failed: " + " ".join((matched.stderr or matched.stdout).split())[-300:])
    run.say(f"search: {found.name}: {lines[0]}")
    for line in [x for x in lines if x.startswith("unsettled\t")]:   # a person decides each pair
        run.say(f"search: {line[:240]}")
    finds, results, why = lines[-1].removeprefix("finds file: "), [None], None
    if not tsv(finds)[1]:
        return
    if reading(run.cfg()):
        if (batches := run.prepare("condition-checker", "--finds", finds)) is None:
            return
        run.say(f"condition-checker: {len(batches)} batches, {run.at_once('search')} at once")
        results, why = pool.run(run, "search", "condition-checker", batches)
    for result in results:
        with run.keep() as did:
            entered = run.lib("enter.py", "enter", finds, *([result] if result else []))
            did.append(f"the new finds of {found.name}, entered")
        said = entered.stdout.strip().split("\n") if not entered.returncode else []
        for line in said[-12:]:
            run.say(f"search: {line[:240]}")
        if said and (m := re.match(r"entered (\d+)", said[-1])):
            run.done("finds", int(m[1]))
        if entered.returncode:
            run.say("search: entering failed: " + " ".join(entered.stderr.split())[-300:])
    if why:
        run.say(f"search: {run.over or why}; the finds whose batch did not come back are not entered, and {found.name} waits for `enter.py take`")


def settle(run):
    """Settle the conditions the new rows' values decide, and check the registry."""
    with run.keep() as did:
        settled = run.lib("conditions.py")
        did.append("the conditions the new rows' values settle")
    run.say(f"search: conditions.py: {settled.stdout.strip().split(chr(10))[-1]}")
    check = run.lib("registry-check.py")
    run.say("search: registry-check.py: " + "; ".join(x.strip() for x in check.stdout.split("\n") if x and "\t" not in x))
