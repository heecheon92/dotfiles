#!/usr/bin/env python3
"""Record which Claude Code or Codex session runs in the current Tern pane.

Run as a SessionStart hook: `agent-session-record claude|codex` reads the hook
JSON on stdin and writes
`${XDG_STATE_HOME:-~/.local/state}/tern-refresh/sessions/<TERN_PANE>.json`,
which `tern-refresh` uses to resume the same session after a daemon restart.

A SessionStart hook's stdout is injected into the model context, so this
prints nothing, never fails, and does nothing outside a Tern pane.
"""

import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time

AGENTS = frozenset(("claude", "codex"))
SESSION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")


def state_dir():
    base = os.environ.get("XDG_STATE_HOME") or os.path.join(Path.home(), ".local", "state")
    return Path(base) / "tern-refresh"


def text(value):
    return value if isinstance(value, str) and value else None


def record(agent, pane, hook):
    session_id = text(hook.get("session_id"))
    if session_id is None or SESSION_ID.fullmatch(session_id) is None:
        return
    entry = {
        "agent": agent,
        "session_id": session_id,
        "cwd": text(hook.get("cwd")) or os.getcwd(),
        "recorded_at": time.time(),
    }
    for key in ("transcript_path", "source"):
        if text(hook.get(key)):
            entry[key] = hook[key]
    target = state_dir() / "sessions"
    target.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=target, prefix=f".{pane}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(entry, handle, ensure_ascii=False, indent=1, sort_keys=True)
            handle.write("\n")
        os.replace(temp, target / f"{pane}.json")
    except BaseException:
        os.unlink(temp)
        raise


def main(argv):
    agent = argv[1] if len(argv) > 1 else ""
    pane = os.environ.get("TERN_PANE", "").strip()
    if agent not in AGENTS or not pane.isdigit() or sys.stdin is None or sys.stdin.isatty():
        return
    hook = json.loads(sys.stdin.read() or "{}")
    if isinstance(hook, dict):
        record(agent, pane, hook)


if __name__ == "__main__":
    try:
        main(sys.argv)
    except BaseException:
        pass
    sys.exit(0)
