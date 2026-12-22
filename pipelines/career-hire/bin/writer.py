#!/usr/bin/env python3
"""The writer's job done by a Codex model: one session kept through the run, given a message at a time by whoever runs HIRE.

Usage: writer.py <record> --room <the writer's working place> --model <model> [--effort <effort>]

The runner writes each message for the writer as <record>/message-<n>.txt, n from 1, and then runs this command, the same one
each time. It gives the writer the first message not yet given, the first by starting a session and each later one by resuming
it, and waits. It prints the writer's reply when the writer has stopped, and says to run it again while the writer is at work.
A step that ends without a reply is given once more on the next call, and after that is reported as failed.

The writer can read and write the room and its own temporary folder, and can read the system's programs; it can read neither the
record nor any other folder of the user's. The user's Codex configuration is not loaded. For message <n>, the record keeps
events-<n>.jsonl, errors-<n>.txt, reply-<n>.txt, exit-<n> and times-<n>, a second try's under <n>b, and `session` names the session.
"""
import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

WAIT = 160  # seconds a call watches for the reply: Claude Code moves a command to the background after 180
LIMIT = 2400  # seconds after which a step's process is ended
OFF = ("plugins", "apps", "image_generation", "browser_use", "computer_use", "in_app_browser")


def codex(record, room, model, effort, n, tag):
    """The shell line that gives the writer message n and leaves its exit code in the record."""
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    access = {":minimal": "read", str(home / "packages"): "read", "/usr/local/src": "deny", str(record / "tmp"): "write", str(room): "write"}
    table = "{" + ", ".join(f"{json.dumps(k)}={json.dumps(v)}" for k, v in access.items()) + "}"
    session = record / "session"
    cmd = [shutil.which("codex") or sys.exit("codex is not installed"), "exec"] + (["resume", session.read_text().strip()] if session.exists() else [])
    cmd += ["--ignore-user-config", "--skip-git-repo-check", "--json", "-m", model, "-o", str(record / f"reply-{tag}.txt")]
    cmd += [x for f in OFF for x in ("--disable", f)]
    for setting in (f"model_reasoning_effort={json.dumps(effort)}", 'approval_policy="never"', 'web_search="live"',
                    'default_permissions="room"', f"permissions.room.filesystem={table}"):
        cmd += ["-c", setting]
    paths = {k: shlex.quote(str(record / f"{k}-{tag}{x}")) for k, x in (("events", ".jsonl"), ("errors", ".txt"), ("times", ""), ("exit", ""))}
    return (f"date +%s > {paths['times']}; timeout {LIMIT} {shlex.join(cmd + ['-'])} < {shlex.quote(str(record / f'message-{n}.txt'))} "
            f"> {paths['events']} 2> {paths['errors']}; code=$?; date +%s >> {paths['times']}; echo $code > {paths['exit']}")


def outcome(record, tag):
    """The reply of a finished try, or None and what went wrong."""
    events = [json.loads(line) for line in (record / f"events-{tag}.jsonl").read_text().split("\n") if line.startswith("{")]
    for e in events:
        if e.get("type") == "thread.started" and not (record / "session").exists():
            (record / "session").write_text(e["thread_id"] + "\n")
    reply = record / f"reply-{tag}.txt"
    code = (record / f"exit-{tag}").read_text().strip()
    if code == "0" and any(e.get("type") == "turn.completed" for e in events) and reply.exists() and reply.read_text().strip():
        return reply.read_text().strip(), None
    wrong = [json.dumps(e) for e in events if e.get("type") in ("error", "turn.failed")][-2:]
    return None, f"exit code {code}; " + ("; ".join(wrong) or (record / f"errors-{tag}.txt").read_text().strip()[-600:] or "no error message")


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("record")
    ap.add_argument("--room", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--effort", default="medium")
    a = ap.parse_args()
    record, room = Path(a.record).resolve(), Path(a.room).resolve()
    if not room.is_dir() or record == room or room in record.parents:
        sys.exit("--room takes the writer's working place, a folder that does not hold the record")
    (record / "tmp").mkdir(parents=True, exist_ok=True)
    messages = sorted(int(m.group(1)) for p in record.glob("message-*.txt") if (m := re.fullmatch(r"message-(\d+)\.txt", p.name)))
    if messages != list(range(1, len(messages) + 1)) or not messages:
        sys.exit(f"{record} holds messages {messages}; write the next as {record}/message-<n>.txt, n from 1 without a gap")
    n = messages[-1]
    earlier = [m for m in messages[:-1] if not any((record / f"exit-{m}{b}").exists() for b in ("", "b"))]
    if earlier:
        sys.exit(f"message {earlier[0]} has not been answered, and message {n} waits for it")
    tag = str(n)
    if (record / f"exit-{n}").exists() and outcome(record, tag)[0] is None:
        tag = f"{n}b"
    if not (record / f"events-{tag}.jsonl").exists():
        env = {k: os.environ[k] for k in ("HOME", "USER", "LANG", "PATH", "CODEX_HOME") if k in os.environ}
        subprocess.Popen(["bash", "-c", codex(record, room, a.model, a.effort, n, tag)], cwd=room, env=env | {"TMPDIR": str(record / "tmp")},
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    until = time.time() + WAIT
    while not (record / f"exit-{tag}").exists():
        if time.time() > until:
            print("The writer is still at work. Run the same command again, in the foreground.")
            return
        time.sleep(2)
    reply, wrong = outcome(record, tag)
    if reply:
        print(f"The writer has stopped after message {n}. Its reply:\n\n{reply}")
    elif tag.endswith("b"):
        sys.exit(f"The writer failed twice on message {n} ({wrong}). Stop the run here and report this line.")
    else:
        print(f"The writer ended without a reply ({wrong}). Run the same command once more: it gives the writer the message again.")


if __name__ == "__main__":
    main()
