#!/usr/bin/env python3
"""Show what runs in every Tern pane, across all windows (read-only).

Prints windows/sessions → tabs → panes with each pane's id, directory and
foreground program, marking omp panes older than the installed omp as
`(outdated)`. It writes nothing and sends nothing to any pane.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

AGENTS = ("claude", "codex")
SHELLS = frozenset("zsh bash sh fish dash ksh tcsh nu".split())
VERSION = re.compile(r"\d+\.\d+\.\d+[0-9A-Za-z.+-]*")
DAEMON_COMMAND = re.compile(r"(?:\S*/)?tern daemon(?: --(?:socket|login)\b.*)?")
TERN_APP_BINARY = "/Applications/Tern.app/Contents/MacOS/tern"


class TernError(Exception):
    pass


@dataclass
class Pane:
    pane: int
    location: tuple[str, ...]  # (window?, session, tab)
    cwd: str
    kind: str  # shell | omp | claude | codex | other
    program: str = ""  # the basename shown for other programs
    omp_version: str | None = None


def classify(process):
    """(kind, omp version or None, program basename) of the pane's foreground process."""
    foreground = (process or {}).get("foreground") or {}
    if not foreground:
        return "other", None, "unknown"
    argv = foreground.get("argv") or []
    name = foreground.get("name") or ""
    exe = os.path.basename(argv[0]) if argv else name
    if exe == "omp" or (argv and "/omp/versions/" in argv[0]):
        version = name if VERSION.fullmatch(name) else exe if VERSION.fullmatch(exe) else None
        return "omp", version, "omp"
    for agent in AGENTS:
        if agent in (exe, name):
            return agent, None, agent
    if exe.lstrip("-") in SHELLS or name.lstrip("-") in SHELLS:
        return "shell", None, exe
    # The pane running this viewer is a shell waiting for it to finish.
    if any(os.path.basename(arg).startswith("tern-state") for arg in argv[:2]):
        return "shell", None, exe
    return "other", None, exe or "unknown"


def version_key(version):
    return tuple(int(part) for part in re.findall(r"\d+", VERSION.match(version).group(0).split("-")[0])[:3])


def outdated(version, installed):
    if not version or not installed or not VERSION.match(version) or not VERSION.match(installed):
        return False
    return version_key(version) < version_key(installed)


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
        raise TernError(f"tern {' '.join(args)}: {error}") from error
    if result.returncode != 0:
        raise TernError(f"tern {' '.join(args)}: {result.stderr.strip() or 'failed'}")
    return json.loads(result.stdout)


def daemon_pids():
    result = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=10)
    pids = []
    for line in result.stdout.splitlines():
        pid, _, command = line.strip().partition(" ")
        if pid.isdigit() and DAEMON_COMMAND.fullmatch(command.strip()):
            pids.append(int(pid))
    return pids


def process_start(pid):
    text = run_text(["ps", "-o", "lstart=", "-p", str(pid)]) if pid else None
    try:
        return time.mktime(time.strptime(text, "%a %b %d %H:%M:%S %Y")) if text else None
    except ValueError:
        return None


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
                location = tuple(part for part in (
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
        except (TernError, ValueError):
            process = None
        kind, version, program = classify(process)
        if not (process or {}).get("foreground") and omp_file:
            kind, program = "omp", "omp"
        foreground = (process or {}).get("foreground") or {}
        return Pane(pane=block["id"], location=location, cwd=foreground.get("cwd") or block.get("cwd") or "",
                    kind=kind, program=program, omp_version=version)

    with ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(inspect_process, panes))


# --- report -------------------------------------------------------------------------


def short_path(path):
    home = str(Path.home())
    return "~" + path[len(home):] if path == home or path.startswith(home + "/") else path


def describe(pane, installed_omp):
    if pane.kind == "omp":
        what = f"omp {pane.omp_version}" if pane.omp_version else "omp"
        return what + (" (outdated)" if outdated(pane.omp_version, installed_omp) else "")
    return pane.program if pane.kind == "other" else pane.kind


def summary(panes, installed_omp):
    count = {kind: sum(pane.kind == kind for pane in panes) for kind in ("shell", "omp", "claude", "codex", "other")}
    old = sum(pane.kind == "omp" and outdated(pane.omp_version, installed_omp) for pane in panes)
    return (f"{len(panes)} panes · {count['shell']} shells · {count['omp']} omp ({old} outdated) · "
            f"{count['claude']} claude · {count['codex']} codex · {count['other']} other")


def render(panes, installed_omp):
    """The tree lines below the header, then a blank line and the summary."""
    width = max((len(short_path(pane.cwd)) for pane in panes), default=0)
    id_width = max((len(str(pane.pane)) for pane in panes), default=0) + 2
    root = {"groups": {}, "panes": []}
    for pane in panes:
        node = root
        for part in pane.location:
            node = node["groups"].setdefault(part, {"groups": {}, "panes": []})
        node["panes"].append(
            f"{f'[{pane.pane}]':<{id_width}}  {short_path(pane.cwd):<{width}}  {describe(pane, installed_omp)}"
        )
    lines = []

    def walk(node, prefix):
        items = [*node["groups"].items(), *((line, None) for line in node["panes"])]
        for index, (label, child) in enumerate(items):
            last = index == len(items) - 1
            lines.append(f"{prefix}{'└── ' if last else '├── '}{label}")
            if child:
                walk(child, prefix + ("    " if last else "│   "))

    walk(root, "")
    return [*lines, "", summary(panes, installed_omp)]


def main(argv=None):
    argparse.ArgumentParser(
        prog="tern-state",
        description="Show every Tern pane's directory and foreground program, across all windows. Read-only.",
    ).parse_args(argv)
    tern = tern_binary()
    pids = daemon_pids()
    if not pids:
        print("tern-state: Tern is not running (no `tern daemon` process).", file=sys.stderr)
        return 2
    try:
        panes = collect_panes(tern)
    except (TernError, ValueError) as error:
        print(f"tern-state: Tern is not reachable: {error}", file=sys.stderr)
        return 2
    installed = run_text(["omp", "--version"])
    installed_omp = installed.partition("/")[2] if installed and "/" in installed else None
    header = f"{run_text([tern, '--version']) or 'tern (version unknown)'} · daemon pid {', '.join(map(str, pids))}"
    started = process_start(pids[0])
    if started:
        header += f" running since {time.strftime('%Y-%m-%d %H:%M', time.localtime(started))}"
    if installed_omp:
        header += f" · omp {installed_omp} installed"
    print(header, *render(panes, installed_omp), sep="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
