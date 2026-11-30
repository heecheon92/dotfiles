#!/usr/bin/env python3
"""Restart the Tern session daemon so every pane gets a fresh login shell.

Without --apply this only prints what a restart does to each live pane. Tern
itself brings OMP back on the same session. For Claude Code and Codex it only
retypes the pane's original command line, so --apply first leaves a one-shot
pending marker per pane that the `claude`/`codex` zsh wrappers in
agent-resume.zsh turn into a resume of the same session id.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import traceback

AGENTS = ("claude", "codex")
PENDING_MAX_AGE = 6 * 3600
RECORD_MAX_AGE = 30 * 86400
STOP_TIMEOUT = 20
START_TIMEOUT = 20
SESSION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")
VERSION = re.compile(r"\d+\.\d+\.\d+[0-9A-Za-z.+-]*")
DAEMON_COMMAND = re.compile(r"(?:\S*/)?tern daemon(?: --(?:socket|login)\b.*)?")
TERN_APP_BINARY = "/Applications/Tern.app/Contents/MacOS/tern"
SHELLS = frozenset("zsh bash sh fish dash ksh tcsh nu".split())
# Tern's own restore reruns terminal editors, monitors and pagers.
RERUN = frozenset("nvim vim vi nano hx emacs micro htop top btop less more man".split())
HELP_FLAGS = frozenset(("-h", "--help", "-v", "-V", "--version"))
CLAUDE_OWN_SESSION = frozenset(("--session-id", "--fork-session", "-p", "--print"))
CODEX_VALUE_OPTIONS = frozenset((
    "-c --config --enable --disable --remote --remote-auth-token-env -i --image -m --model "
    "--local-provider -p --profile -s --sandbox -C --cd --add-dir -a --ask-for-approval"
).split())


class RefreshError(Exception):
    pass


def state_dir():
    base = os.environ.get("XDG_STATE_HOME") or os.path.join(Path.home(), ".local", "state")
    return Path(base) / "tern-refresh"


# --- agent command lines -----------------------------------------------------
# wrapper_args mirrors agent-resume.zsh; tests run one case table against both.


def wrapper_args(agent, args, session_id):
    """Arguments the zsh wrapper runs for a restored pane, or None to pass through."""
    if any(arg in HELP_FLAGS for arg in args):
        return None
    if agent == "claude":
        return claude_args(args, session_id)
    return codex_args(args, session_id)


def claude_args(args, session_id):
    if args and not args[0].startswith("-"):
        return None  # subcommand or prompt
    kept = []
    rest = iter(range(len(args)))
    for index in rest:
        arg = args[index]
        if arg in CLAUDE_OWN_SESSION or arg.startswith("--session-id="):
            return None
        if arg in ("--resume", "-r"):
            if index + 1 < len(args) and not args[index + 1].startswith("-"):
                next(rest, None)
        elif not (arg.startswith("--resume=") or arg in ("--continue", "-c")):
            kept.append(arg)
    return [*kept, "--resume", session_id]


def codex_args(args, session_id):
    before = []
    index = 0
    while index < len(args):
        arg = args[index]
        index += 1
        if arg in CODEX_VALUE_OPTIONS:
            before.append(arg)
            if index < len(args):
                before.append(args[index])
                index += 1
        elif arg == "resume":
            positional = 0
            for rest in args[index:]:
                if rest in ("--last", "--all"):
                    continue
                if rest.startswith("-"):
                    return None
                positional += 1
                if positional > 1:
                    return None
            break
        elif arg.startswith("-"):
            before.append(arg)
        else:
            return None  # subcommand or prompt
    return [*before, "resume", session_id]


def argv_session_id(agent, argv):
    """Session id selected on the agent's own command line, if any."""
    args = list(argv[1:])
    found = None
    if agent == "claude":
        if "--fork-session" in args:
            return None
        for index, arg in enumerate(args):
            for flag in ("--resume", "-r", "--session-id"):
                if arg == flag and index + 1 < len(args):
                    found = args[index + 1]
                elif flag.startswith("--") and arg.startswith(flag + "="):
                    found = arg[len(flag) + 1:]
    else:
        index = 0
        while index < len(args):
            arg = args[index]
            index += 1
            if arg in CODEX_VALUE_OPTIONS:
                index += 1
            elif arg == "resume":
                while index < len(args):
                    rest = args[index]
                    index += 1
                    if rest in CODEX_VALUE_OPTIONS:
                        index += 1
                    elif not rest.startswith("-"):
                        found = rest
                        break
                break
            elif not arg.startswith("-"):
                break
    if found and SESSION_ID.fullmatch(found):
        return found
    return None


# --- panes ---------------------------------------------------------------------


@dataclass
class Pane:
    pane: int
    location: str
    cwd: str
    kind: str  # shell | omp | claude | codex | rerun | other | unknown
    pid: int | None = None
    argv: list[str] = field(default_factory=list)
    name: str = ""
    omp_version: str | None = None
    start: float | None = None
    session_id: str | None = None
    source: str | None = None


def classify(process):
    foreground = (process or {}).get("foreground") or {}
    child = (process or {}).get("child") or {}
    if not foreground:
        return "unknown", None
    argv = foreground.get("argv") or []
    name = foreground.get("name") or ""
    exe = os.path.basename(argv[0]) if argv else name
    if child and foreground.get("pid") == child.get("pid"):
        return "shell", None
    if exe == "omp" or (argv and "/omp/versions/" in argv[0]):
        version = name if VERSION.fullmatch(name) else exe if VERSION.fullmatch(exe) else None
        return "omp", version
    for agent in AGENTS:
        if agent in (exe, name):
            return agent, None
    if exe.lstrip("-") in SHELLS or name.lstrip("-") in SHELLS:
        return "shell", None
    if exe in RERUN or name in RERUN:
        return "rerun", None
    return "other", None


def parse_lstart(text):
    try:
        return time.mktime(time.strptime(text.strip(), "%a %b %d %H:%M:%S %Y"))
    except ValueError:
        return None


def process_starts(pids):
    if not pids:
        return {}
    result = subprocess.run(
        ["ps", "-o", "pid=,lstart=", "-p", ",".join(str(pid) for pid in pids)],
        capture_output=True, text=True, env={**os.environ, "LC_ALL": "C"}, timeout=10,
    )
    starts = {}
    for line in result.stdout.splitlines():
        pid, _, lstart = line.strip().partition(" ")
        if pid.isdigit():
            starts[int(pid)] = parse_lstart(lstart)
    return starts


def record_matches(record, pane):
    if not isinstance(record, dict) or record.get("agent") != pane.kind:
        return False
    session_id = record.get("session_id")
    if not isinstance(session_id, str) or SESSION_ID.fullmatch(session_id) is None:
        return False
    if pane.start is not None:
        recorded = record.get("recorded_at")
        return isinstance(recorded, (int, float)) and recorded >= pane.start
    return record.get("cwd") == pane.cwd


def claude_project_dir(root, cwd):
    return Path(root) / re.sub(r"[^A-Za-z0-9]", "-", cwd)


def newest_claude_transcript(root, cwd, since, exclude):
    best = None
    try:
        entries = list(os.scandir(claude_project_dir(root, cwd)))
    except OSError:
        return None
    for entry in entries:
        session_id = entry.name[:-6]
        if not entry.name.endswith(".jsonl") or session_id in exclude:
            continue
        if SESSION_ID.fullmatch(session_id) is None or not entry.is_file():
            continue
        mtime = entry.stat().st_mtime
        if mtime >= since and (best is None or mtime > best[0]):
            best = (mtime, session_id)
    return best and best[1]


def newest_codex_transcript(root, cwd, since, exclude):
    candidates = []
    for directory, _, files in os.walk(root):
        for name in files:
            if name.startswith("rollout-") and name.endswith(".jsonl"):
                path = os.path.join(directory, name)
                try:
                    mtime = os.stat(path).st_mtime
                except OSError:
                    continue
                if mtime >= since:
                    candidates.append((mtime, path))
    for _, path in sorted(candidates, reverse=True):
        try:
            with open(path, encoding="utf-8") as handle:
                meta = json.loads(handle.readline()).get("payload") or {}
        except (OSError, ValueError, AttributeError):
            continue
        session_id = meta.get("id")
        if meta.get("cwd") != cwd or not isinstance(session_id, str) or session_id in exclude:
            continue
        if SESSION_ID.fullmatch(session_id):
            return session_id
    return None


def default_transcript_finder(claude_root, codex_root):
    def find(agent, cwd, since, exclude):
        if agent == "claude":
            return newest_claude_transcript(claude_root, cwd, since, exclude)
        return newest_codex_transcript(codex_root, cwd, since, exclude)
    return find


def resolve_sessions(panes, records, find_transcript):
    """Fill session_id/source of claude/codex panes.

    Order: this pane's hook record written after the process started; the id
    on the process's own command line; the newest transcript for that cwd
    modified after the process started, used only when it is the single
    unresolved pane of that agent in that cwd and no other pane claims it.
    """
    agents = [pane for pane in panes if pane.kind in AGENTS]
    for pane in agents:
        record = records.get(pane.pane)
        if record_matches(record, pane):
            pane.session_id, pane.source = record["session_id"], "hook record"
            continue
        session_id = argv_session_id(pane.kind, pane.argv)
        if session_id:
            label = "--resume arg" if pane.kind == "claude" else "resume arg"
            pane.session_id, pane.source = session_id, label
    claimed = {pane.session_id for pane in agents if pane.session_id}
    unresolved = {}
    for pane in agents:
        if not pane.session_id:
            unresolved.setdefault((pane.kind, pane.cwd), []).append(pane)
    for (agent, cwd), group in unresolved.items():
        if len(group) != 1 or group[0].start is None:
            continue
        session_id = find_transcript(agent, cwd, group[0].start, claimed)
        if session_id:
            group[0].session_id, group[0].source = session_id, "transcript heuristic"
            claimed.add(session_id)


# --- state files ----------------------------------------------------------------


def load_records(directory):
    records = {}
    for path in Path(directory).glob("*.json"):
        if path.stem.isdigit():
            try:
                records[int(path.stem)] = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
    return records


def prune(directory, max_age, now):
    for path in Path(directory).glob("*.json"):
        try:
            if now - path.stat().st_mtime > max_age:
                path.unlink()
        except OSError:
            continue


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.stem}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=1, sort_keys=True)
            handle.write("\n")
        os.replace(temp, path)
    except BaseException:
        os.unlink(temp)
        raise


def write_markers(directory, panes, now):
    """Replace all pending markers with one per pane that the wrapper resumes."""
    for path in Path(directory).glob("*.json"):
        path.unlink(missing_ok=True)
    written = 0
    for pane in panes:
        if pane.kind in AGENTS and pane.session_id and wrapper_args(pane.kind, pane.argv[1:], pane.session_id):
            write_json(Path(directory) / f"{pane.pane}.json", {
                "agent": pane.kind,
                "session_id": pane.session_id,
                "cwd": pane.cwd,
                "pane": pane.pane,
                "created_at": int(now),
            })
            written += 1
    return written


# --- Tern -------------------------------------------------------------------------


def tern_binary():
    return shutil.which("tern") or TERN_APP_BINARY


def run_text(argv, timeout=10):
    try:
        result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def tern_json(tern, *args):
    try:
        result = subprocess.run([tern, *args, "--json"], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RefreshError(f"tern {' '.join(args)}: {error}") from error
    if result.returncode != 0:
        raise RefreshError(f"tern {' '.join(args)}: {result.stderr.strip() or 'failed'}")
    return json.loads(result.stdout)


def daemon_pids():
    result = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=10)
    pids = []
    for line in result.stdout.splitlines():
        pid, _, command = line.strip().partition(" ")
        if pid.isdigit() and DAEMON_COMMAND.fullmatch(command.strip()):
            pids.append(int(pid))
    return pids


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def collect_panes(tern):
    first = tern_json(tern, "inspect", "--window", "")
    windows = [""] + sorted({
        client.get("window") for client in first.get("clients") or []
        if client.get("kind") == "window" and client.get("window")
    })
    panes, seen = [], set()
    for window in windows:
        inspect = first if window == "" else tern_json(tern, "inspect", "--window", window)
        omp_files = {info.get("pane"): info.get("omp_session_file") for info in inspect.get("panes") or []}
        for session in inspect.get("sessions") or []:
            for tab in session.get("tabs") or []:
                tab_label = f'tab {tab.get("number")}' + (f' "{tab["name"]}"' if tab.get("name") else "")
                location = " · ".join(part for part in (
                    f'window "{window}"' if window else "", session.get("name") or "", tab_label,
                ) if part)
                for block in tab.get("blocks") or []:
                    if not block.get("live") or not block.get("program") or block.get("id") in seen:
                        continue
                    seen.add(block["id"])
                    panes.append((window, location, block, omp_files.get(block["id"])))

    def inspect_process(entry):
        window, location, block, omp_file = entry
        try:
            process = tern_json(tern, "process", str(block["id"]), "--window", window)
        except (RefreshError, ValueError):
            process = None
        kind, version = classify(process)
        if kind == "unknown" and omp_file:
            kind = "omp"
        foreground = (process or {}).get("foreground") or {}
        return Pane(
            pane=block["id"], location=location, cwd=foreground.get("cwd") or block.get("cwd") or "",
            kind=kind, pid=foreground.get("pid"), argv=list(foreground.get("argv") or []),
            name=foreground.get("name") or "", omp_version=version,
        )

    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(inspect_process, panes))


# --- report -------------------------------------------------------------------------


def short_path(path):
    home = str(Path.home())
    return "~" + path[len(home):] if path == home or path.startswith(home + "/") else path


def plan_line(pane, installed_omp):
    if pane.kind == "shell":
        return "shell", "fresh login shell"
    if pane.kind == "omp":
        what = f"omp {pane.omp_version}" if pane.omp_version else "omp"
        if installed_omp and pane.omp_version and pane.omp_version != installed_omp:
            return what, f"Tern restores session (outdated vs installed omp {installed_omp})"
        return what, "Tern restores session"
    if pane.kind in AGENTS:
        if not pane.session_id:
            return pane.kind, "starts NEW session (no id found)"
        if wrapper_args(pane.kind, pane.argv[1:], pane.session_id) is None:
            return pane.kind, f"Tern reruns its command line as is; not resumed by tern-refresh ({pane.session_id})"
        return pane.kind, f"resume {pane.session_id} (source: {pane.source})"
    what = os.path.basename(pane.argv[0]) if pane.argv else (pane.name or "?")
    if pane.kind == "rerun":
        return what, "Tern reruns its command line (editor/monitor/pager)"
    if pane.kind == "unknown":
        return "?", "unknown foreground process; fresh login shell"
    return what, "stopped, not restarted"


def print_plan(panes, header, installed_omp, out=sys.stdout):
    print(header, file=out)
    location = None
    for pane in panes:
        if pane.location != location:
            location = pane.location
            print(f"\n{location}", file=out)
        what, plan = plan_line(pane, installed_omp)
        print(f"  {pane.pane:<15} {short_path(pane.cwd):<42} {what:<10} → {plan}", file=out)
    counts = {}
    for pane in panes:
        counts[pane.kind] = counts.get(pane.kind, 0) + 1
    resumed = sum(1 for pane in panes if pane.kind in AGENTS and pane.session_id)
    print(
        f"\n{len(panes)} panes: {counts.get('shell', 0)} shells, {counts.get('omp', 0)} omp, "
        f"{resumed}/{sum(counts.get(agent, 0) for agent in AGENTS)} claude/codex resumable, "
        f"{counts.get('other', 0)} stopped",
        file=out,
    )


# --- restart ------------------------------------------------------------------------


def log(message):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), message, flush=True)


def restart_daemon(tern, old_pids):
    log(f"stopping Tern daemon (pids {', '.join(map(str, old_pids)) or 'none'})")
    try:
        result = subprocess.run([tern, "daemon", "stop"], timeout=30)
        log(f"tern daemon stop exited {result.returncode}")
    except (OSError, subprocess.TimeoutExpired) as error:
        log(f"tern daemon stop failed: {error}")
    deadline = time.monotonic() + STOP_TIMEOUT
    while any(alive(pid) for pid in old_pids) and time.monotonic() < deadline:
        time.sleep(0.25)
    stopped = not any(alive(pid) for pid in old_pids)
    log("daemon stopped" if stopped else f"daemon still running after {STOP_TIMEOUT} s")
    subprocess.run(["open", "-a", "Tern"], timeout=30)
    log("opened Tern")
    deadline = time.monotonic() + START_TIMEOUT
    while time.monotonic() < deadline:
        new = [pid for pid in daemon_pids() if pid not in old_pids]
        if new:
            log(f"new daemon running (pid {new[0]})")
            return 0 if stopped else 1
        time.sleep(0.5)
    log(f"no new daemon after {START_TIMEOUT} s; starting it with `tern daemon --login`")
    subprocess.Popen([tern, "daemon", "--login"], start_new_session=True)
    return 1


def detach(log_path, tern, old_pids):
    """Run the restart in a grandchild that outlives this pane."""
    sys.stdout.flush()
    sys.stderr.flush()
    if os.fork():
        os.wait()
        return
    code = 1
    try:
        os.setsid()
        if os.fork():
            os._exit(0)
        signal.signal(signal.SIGHUP, signal.SIG_IGN)
        null = os.open(os.devnull, os.O_RDONLY)
        os.dup2(null, 0)
        output = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.dup2(output, 1)
        os.dup2(output, 2)
        code = restart_daemon(tern, old_pids)
    except BaseException:
        traceback.print_exc()
    finally:
        sys.stdout.flush()
        os._exit(code)


def confirm():
    try:
        return input("Restart the Tern daemon now? [y/N] ").strip().lower() in ("y", "yes")
    except EOFError:
        return False


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="tern-refresh",
        description="Preview (default) or restart the Tern daemon so every pane gets a fresh login shell.",
    )
    parser.add_argument("--apply", action="store_true", help="restart the daemon after confirmation")
    parser.add_argument("--yes", action="store_true", help="with --apply: do not ask for confirmation")
    options = parser.parse_args(argv)

    state = state_dir()
    pending, sessions = state / "pending", state / "sessions"
    now = time.time()
    prune(pending, PENDING_MAX_AGE, now)
    prune(sessions, RECORD_MAX_AGE, now)

    tern = tern_binary()
    old_pids = daemon_pids()
    if not old_pids:
        print("tern-refresh: Tern is not running (no `tern daemon` process).", file=sys.stderr)
        return 2
    try:
        panes = collect_panes(tern)
    except (RefreshError, ValueError) as error:
        print(f"tern-refresh: Tern is not reachable: {error}", file=sys.stderr)
        return 2

    starts = process_starts([pane.pid for pane in panes if pane.kind in AGENTS and pane.pid])
    for pane in panes:
        pane.start = starts.get(pane.pid)
    resolve_sessions(panes, load_records(sessions), default_transcript_finder(
        Path.home() / ".claude" / "projects", Path.home() / ".codex" / "sessions",
    ))

    version = run_text([tern, "--version"]) or "tern (version unknown)"
    omp = run_text(["omp", "--version"])
    installed_omp = omp.partition("/")[2] if omp and "/" in omp else None
    daemon_start = process_starts(old_pids).get(old_pids[0])
    header = f"{version} installed · daemon pid {', '.join(map(str, old_pids))}"
    if daemon_start:
        header += f" running since {time.strftime('%Y-%m-%d %H:%M', time.localtime(daemon_start))}"
    if installed_omp:
        header += f" · installed omp {installed_omp}"
    print_plan(panes, header, installed_omp)

    if not options.apply:
        print("\nPreview only. Run `tern-refresh --apply` to restart the Tern daemon.")
        return 0
    if not options.yes and not confirm():
        print("Cancelled; nothing changed.")
        return 1
    written = write_markers(pending, panes, now)
    state.mkdir(parents=True, exist_ok=True)
    log_path = state / "last.log"
    print(f"Wrote {written} resume marker(s). Restarting Tern in the background; log: {log_path}")
    detach(log_path, tern, old_pids)
    return 0


if __name__ == "__main__":
    sys.exit(main())
