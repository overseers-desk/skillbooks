"""A Codex model as a run's writer, for examine.py next: the shell line that gives it a message, and what the record says of the turn.

The record is the run's writer/ folder. Message <n> is message-<n>.txt, n from 1, one for each message sent to the writer, one given
again included. The first message starts a session and each later one resumes it; `session` names it, once a turn has ended with a reply.
For message <n> the record keeps events-<n>.jsonl, errors-<n>.txt, reply-<n>.txt, times-<n>, exit-<n> where the turn is over, and pid,
the process group the turn runs in, which batch.py ends with the run.

The writer can read and write the room, this application and its own temporary folder (writer/tmp), and can read the system's programs; it can read neither
the record nor any other folder of the user's. The user's Codex configuration is not loaded.
"""
import json
import os
import shlex
import shutil
import sys
from pathlib import Path

LIMIT = 2400  # seconds after which a step's process is ended
OFF = ("plugins", "apps", "image_generation", "browser_use", "computer_use", "in_app_browser")


def codex(record, room, model, effort, n, app):
    """The shell line that gives the writer message n and leaves its exit code in the record."""
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    access = {":minimal": "read", str(home / "packages"): "read", "/usr/local/src": "deny", str(record / "tmp"): "write", str(room): "write", str(app): "write"}
    table = "{" + ", ".join(f"{json.dumps(k)}={json.dumps(v)}" for k, v in access.items()) + "}"
    session = record / "session"
    cmd = [shutil.which("codex") or sys.exit("codex is not installed"), "exec"] + (["resume", session.read_text().strip()] if session.exists() else [])
    cmd += ["--ignore-user-config", "--skip-git-repo-check", "--json", "-m", model, "-o", str(record / f"reply-{n}.txt")]
    cmd += [x for f in OFF for x in ("--disable", f)]
    for setting in (f"model_reasoning_effort={json.dumps(effort)}", 'approval_policy="never"', 'web_search="live"',
                    'default_permissions="room"', f"permissions.room.filesystem={table}"):
        cmd += ["-c", setting]
    paths = {k: shlex.quote(str(record / f"{k}-{n}{x}")) for k, x in (("events", ".jsonl"), ("errors", ".txt"), ("times", ""), ("exit", ""))}
    # --foreground keeps timeout in the process group of the shell, which is the group batch.py ends
    return (f"echo $$ > {shlex.quote(str(record / 'pid'))}; date +%s > {paths['times']}; "
            f"timeout --foreground {LIMIT} {shlex.join(cmd + ['-'])} < {shlex.quote(str(record / f'message-{n}.txt'))} "
            f"> {paths['events']} 2> {paths['errors']}; code=$?; date +%s >> {paths['times']}; echo $code > {paths['exit']}")


def outcome(record, n):
    """The reply of a turn that is over, or None and what went wrong."""
    events = []
    for line in (record / f"events-{n}.jsonl").read_text(errors="replace").split("\n"):
        try:
            events.append(json.loads(line))
        except ValueError:
            pass
    reply = record / f"reply-{n}.txt"
    code = (record / f"exit-{n}").read_text().strip()
    if code == "0" and any(e.get("type") == "turn.completed" for e in events) and reply.exists() and reply.read_text().strip():
        for e in events:
            if e.get("type") == "thread.started" and not (record / "session").exists():
                (record / "session").write_text(e["thread_id"] + "\n")
        return reply.read_text().strip(), None
    wrong = [json.dumps(e) for e in events if e.get("type") in ("error", "turn.failed")][-2:]
    return None, f"exit code {code}; " + ("; ".join(wrong) or (record / f"errors-{n}.txt").read_text(errors="replace").strip()[-600:] or "no error message")
