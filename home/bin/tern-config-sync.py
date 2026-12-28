#!/usr/bin/env python3
"""Explicit three-way sync of portable Tern preferences on macOS."""

from __future__ import annotations

import argparse
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
import errno
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import secrets
import stat
import sys
import unicodedata


class SyncError(Exception):
    pass


MISSING = object()
UID = os.geteuid()
READ_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
HEX_DIGEST = re.compile(r"[0-9a-f]{64}")
IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9 _-]{0,63}")
BARE_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.+-]{0,63}")
ACTION_NAME = re.compile(r"[a-z][a-z0-9_]{0,63}")
CHORD_PREFIX = "/keybinds/"
MODIFIERS = frozenset("ctrl alt opt shift cmd super".split())
NAMED_KEYS = frozenset((
    "space tab enter return escape esc backspace delete del insert ins home end pgup pgdn "
    "pageup pagedown left right up down minus plus comma period slash backslash semicolon "
    "quote apostrophe backtick grave equal equals bracketleft bracketright"
).split())
ACTION_NAMESPACES = frozenset((
    "edit editor markdown git sqlite notebook board browser search terminal file_tree canvas".split()
))
MODAL_ACTIONS = frozenset((
    "layout appearance surface_headings chat prompt_part tabs pane_headers "
    "move_pane focus_pane resize_split pip_dock pip_corner".split()
))
VISIBLE_NAMES = frozenset((
    "monokai-chat", "Berkeley Mono", "block", "blaze", "ripple",
    "Always", "Reader", "Spine", "Console", "nvim", "vim", "new_session", "unbind",
    "new_tab", "new_window", "split_right", "split_down",
))
VISIBLE_WIDGETS = frozenset("agents cwd git run spacer network lines size status".split())


def bare_name(value):
    return isinstance(value, str) and BARE_NAME.fullmatch(value) is not None


def shortcut(chord):
    if not 0 < len(chord) <= 128 or not chord.isascii():
        return False
    sequence = chord.lower().split(">")
    if len(sequence) > 5:
        return False
    for step in sequence:
        if step in MODIFIERS and len(sequence) > 1:
            continue
        if step == "+":
            modifiers, key = [], "+"
        elif step.endswith("++"):
            modifiers, key = step[:-2].split("+"), "+"
        else:
            *modifiers, key = step.split("+")
        if not set(modifiers) <= MODIFIERS or len(set(modifiers)) != len(modifiers):
            return False
        if not (len(key) == 1 and "!" <= key <= "~" or key in NAMED_KEYS
                or re.fullmatch(r"f(?:[1-9]|1[0-9]|2[0-4])", key)):
            return False
    return True


def named_action(value):
    if not isinstance(value, str):
        return False
    if ACTION_NAME.fullmatch(value):
        return True
    if ":" in value:
        action, arg = value.split(":", 1)
        if action == "goto_tab":
            return re.fullmatch(r"[1-9][0-9]{0,3}", arg) is not None
        return action in MODAL_ACTIONS and ACTION_NAME.fullmatch(arg) is not None
    namespace, _, action = value.partition(".")
    return namespace in ACTION_NAMESPACES and ACTION_NAME.fullmatch(action) is not None


def allowed_binding(value):
    return named_action(value) or isinstance(value, list) and all(named_action(a) for a in value)


def chord_pointer(chord):
    return CHORD_PREFIX + chord.replace("~", "~0").replace("/", "~1")


def unescape(token):
    return token.replace("~1", "/").replace("~0", "~")


def is_chord_pointer(pointer):
    if not pointer.startswith(CHORD_PREFIX):
        return False
    chord = unescape(pointer[len(CHORD_PREFIX):])
    return chord_pointer(chord) == pointer and shortcut(chord)


def managed(pointer):
    return pointer in RULES or is_chord_pointer(pointer)


def label(value):
    # Human-readable theme/font names, not paths, URLs, or configuration payloads.
    return isinstance(value, str) and len(value) <= 256 and all(
        c.isalnum() or c in " _-,.()+'" for c in value
    )


def identifier(value):
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


def widget_list(value):
    return isinstance(value, list) and all(
        isinstance(widget, dict) and widget.keys() == {"id"} and bare_name(widget["id"])
        for widget in value
    )


def adjustment(value):
    return type(value) in (int, float) and -100 <= value <= 100


RULES = {
    "/theme": lambda v: v in ("System", "Light", "Dark"),
    "/theme_dark": lambda v: v is None or label(v),
    "/theme_light": lambda v: v is None or label(v),
    "/copy_on_select": lambda v: type(v) is bool,
    **{f"/color_adjustments/{name}": adjustment for name in (
        "brightness", "luminance", "contrast", "gamma", "saturation", "vibrance", "warmth")},
    "/cursor/shape": identifier,
    "/cursor/programs": lambda v: type(v) is bool,
    "/cursor/smooth_blink": lambda v: type(v) is bool,
    "/cursor/trail": identifier,
    "/cursor/pulse": identifier,
    "/font_family": label,
    "/ui_font": label,
    "/font_size": lambda v: type(v) is int and 0 <= v <= 65535,
    "/pane_headers": identifier,
    "/pane_opacity": lambda v: type(v) is int and 0 <= v <= 100,
    "/pane_gap": lambda v: type(v) is int and 0 <= v <= 255,
    "/layout": identifier,
    "/tab_slide": lambda v: type(v) is bool,
    "/composer_text": identifier,
    "/surface_chat": identifier,
    "/widgets": widget_list,
    "/surface_tab_width": lambda v: type(v) is int and 0 <= v <= 255,
    "/git/external_editor": bare_name,
    "/git/path_tree": lambda v: type(v) is bool,
    "/agents/auto_acp": lambda v: type(v) is bool,
    "/agents/summon_needs_attention": lambda v: type(v) is bool,
    "/hibernate/enabled": lambda v: type(v) is bool,
    # Minutes; 0 means never, and Tern caps both at a week.
    "/hibernate/idle_minutes": lambda v: type(v) is int and 0 <= v <= 10080,
    "/hibernate/visible_idle_minutes": lambda v: type(v) is int and 0 <= v <= 10080,
    "/agent_inspector": lambda v: type(v) is bool,
    "/command_blocks": lambda v: type(v) is bool,
    "/tabs_resizable": lambda v: type(v) is bool,
}
# Formerly synced pointers that Tern now keeps as view state in state.json
# (0.9.61). A baseline written before their removal may still track them; it
# stays valid and is rewritten without them at the next apply.
RETIRED = frozenset({"/file_tree/open"})


def portable(document, name):
    values = {}
    for pointer, valid in RULES.items():
        parts = pointer[1:].split("/")
        value = document
        for i, part in enumerate(parts):
            if not isinstance(value, dict):
                section = "/" + "/".join(parts[:i])
                raise SyncError(f"{name}: {section} must be an object")
            value = value.get(part, MISSING)
            if value is MISSING:
                break
        if value is not MISSING:
            if not valid(value):
                raise SyncError(f"{name}: unsupported portable value at {pointer}")
            values[pointer] = value
    bindings = document.get("keybinds", {})
    if not isinstance(bindings, dict):
        raise SyncError(f"{name}: /keybinds must be an object")
    blocked = set()
    for chord, value in bindings.items():
        if not shortcut(chord):
            continue
        pointer = chord_pointer(chord)
        if allowed_binding(value):
            values[pointer] = value
        else:
            blocked.add(pointer)
    return values, blocked


def update(document, before, after):
    for pointer in sorted(before.keys() | after.keys()):
        previous = before.get(pointer, MISSING)
        value = after.get(pointer, MISSING)
        if value == previous:
            continue
        *parents, leaf = map(unescape, pointer[1:].split("/"))
        section = document
        for part in parents:
            section = section.setdefault(part, {})
        if value is MISSING:
            del section[leaf]
        else:
            section[leaf] = value


def no_duplicates(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError
        result[name] = value
    return result


def finite_number(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError
    return value


def read_json(snapshot, name):
    if snapshot.raw is None:
        return {}
    try:
        document = json.loads(snapshot.raw.decode("utf-8"), object_pairs_hook=no_duplicates,
                              parse_float=finite_number, parse_constant=finite_number)
    except json.JSONDecodeError as exc:
        raise SyncError(f"{name}: invalid JSON at line {exc.lineno}, column {exc.colno}") from None
    except (ValueError, RecursionError):
        raise SyncError(f"{name}: invalid JSON (encoding, duplicate key, number, or nesting)") from None
    if not isinstance(document, dict):
        raise SyncError(f"{name}: expected a JSON object")
    return document


def encode(document):
    return (json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode(
        "utf-8", errors="backslashreplace"
    )


def digest(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


def read_base(snapshot, pair):
    if snapshot.raw is None:
        return None
    state = read_json(snapshot, "baseline")
    if (state.keys() != {"version", "pair", "tracked", "digests"} or type(state["version"]) is not int
            or state["version"] != 1 or not isinstance(state["pair"], str)
            or not HEX_DIGEST.fullmatch(state["pair"]) or not isinstance(state["tracked"], list)
            or not all(isinstance(p, str) and (p in RULES or p in RETIRED) for p in state["tracked"])
            or len(state["tracked"]) != len(set(state["tracked"]))
            or not isinstance(state["digests"], dict)
            or not all(p in state["tracked"] or is_chord_pointer(p) for p in state["digests"])
            or not all(isinstance(d, str) and HEX_DIGEST.fullmatch(d) for d in state["digests"].values())):
        raise SyncError("baseline: unrecognized schema or invalid portable-setting digests")
    if state["pair"] != pair:
        raise SyncError("baseline: belongs to a different shared/local file pair; use a different --state path")
    return state


def merge(shared, local, base, preferences):
    merged, unresolved, used = {}, [], set()
    tracked = set(base["tracked"]) if base is not None else set()
    digests = base["digests"] if base is not None else {}
    for pointer in sorted(shared.keys() | local.keys()):
        left = shared.get(pointer, MISSING)
        right = local.get(pointer, MISSING)
        if left == right:
            chosen = left
        else:
            old = digests.get(pointer, MISSING)
            has_history = base is not None and (pointer in tracked or is_chord_pointer(pointer))
            if has_history and (digest(left) if left is not MISSING else MISSING) == old:
                chosen = right
            elif has_history and (digest(right) if right is not MISSING else MISSING) == old:
                chosen = left
            elif pointer in preferences:
                used.add(pointer)
                chosen = right if preferences[pointer] == "local" else left
            else:
                unresolved.append(pointer)
                continue
        if chosen is not MISSING:
            merged[pointer] = chosen
    unused = preferences.keys() - used
    if unused:
        raise SyncError("preferences supplied for settings that are not in conflict: " + ", ".join(sorted(unused)))
    return merged, unresolved


def display(value):
    if value is MISSING:
        return "<absent>"
    if isinstance(value, str) and value not in VISIBLE_NAMES:
        return "<custom value hidden>"
    if isinstance(value, list):
        return "[" + ", ".join(display(item) for item in value) + "]"
    if isinstance(value, dict):
        if value["id"] not in VISIBLE_WIDGETS:
            return '{"id": <custom value hidden>}'
    return json.dumps(value, separators=(",", ":"))


@dataclass(frozen=True)
class Target:
    name: str
    path: Path


@dataclass(frozen=True)
class Snapshot:
    stamp: tuple | None = None
    mode: int = 0
    raw: bytes | None = None
    link: str | None = None
    group: int | None = None


def stamp(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
            info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def owner_file(info, name):
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != UID or info.st_nlink != 1
            or stat.S_IMODE(info.st_mode) & 0o7022):
        raise SyncError(f"{name}: expected a user-owned regular file without hard links or unsafe permissions")
    if name == "baseline" and stat.S_IMODE(info.st_mode) != 0o600:
        raise SyncError("baseline: expected file permissions 0600")


def snapshot(target, shared, directory=None):
    name, path = target.name, target.path
    file = path if directory is None else path.name
    try:
        info = os.stat(file, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return Snapshot()
    if stat.S_ISLNK(info.st_mode):
        if name != "local" or info.st_uid != UID:
            raise SyncError(f"{name}: refusing an unexpected symbolic link")
        try:
            link = os.readlink(file, dir_fd=directory)
            resolved = (path.parent / link).resolve(strict=True)
        except (OSError, RuntimeError):
            raise SyncError("local: refusing an unexpected or broken symbolic link") from None
        if resolved != shared.path:
            raise SyncError("local: refusing a symbolic link not pointing to the shared settings")
        return Snapshot(stamp(info), link=link)
    owner_file(info, name)
    with os.fdopen(os.open(file, READ_FLAGS, dir_fd=directory), "rb") as stream:
        current = os.fstat(stream.fileno())
        if stamp(current) != stamp(info):
            raise SyncError(f"{name}: file changed during read; preview again")
        data = stream.read()
        if stamp(os.fstat(stream.fileno())) != stamp(info):
            raise SyncError(f"{name}: file changed during read; preview again")
    return Snapshot(stamp(info), stat.S_IMODE(info.st_mode), data, group=info.st_gid)


def target_path(value):
    path = Path(value).expanduser()
    if not path.name or path.name == "..":
        raise SyncError("expected paths to named files")
    return path.parent.resolve() / path.name


def check_directory(path, info):
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != UID
            or stat.S_IMODE(info.st_mode) & 0o022):
        raise SyncError(f"unsafe settings or baseline parent directory: {path}")


def prepare_directories(targets, writes):
    for path in sorted({target.path.parent for target in targets}):
        if path.resolve() != path:
            raise SyncError(f"settings or baseline parent directory changed: {path}")
        try:
            info = path.lstat()
        except FileNotFoundError:
            if not any(target.path.parent == path for target in writes):
                raise SyncError(f"settings or baseline parent directory disappeared: {path}") from None
            continue
        check_directory(path, info)
    for path in sorted({target.path.parent for target in writes}):
        path.mkdir(mode=0o700, parents=True, exist_ok=True)


@contextmanager
def locked_directories(targets):
    # Lock directories, not replaceable file inodes. Shared directories also
    # serialize invocations that use different explicit baseline paths.
    with ExitStack() as stack:
        descriptors, locks = {}, {}
        for path in sorted({target.path.parent for target in targets}):
            fd = os.open(path, READ_FLAGS | os.O_DIRECTORY)
            stack.callback(os.close, fd)
            info = os.fstat(fd)
            check_directory(path, info)
            descriptors[path] = fd
            locks[info.st_dev, info.st_ino] = fd
        for key in sorted(locks):
            try:
                fcntl.flock(locks[key], fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise SyncError("another sync holds a settings or baseline lock; preview again") from None
        yield descriptors


def remove_temp(name, directory):
    try:
        os.unlink(name, dir_fd=directory)
    except FileNotFoundError:
        pass


def sync_directory(directory):
    try:
        os.fsync(directory)
    except OSError as exc:
        if exc.errno not in (errno.EINVAL, errno.ENOTSUP, errno.EBADF):
            raise


def apply(shared, expected, writes):
    if not writes:
        return
    for target in writes:
        before = expected[target]
        if before.raw is not None and not before.mode & stat.S_IWUSR:
            raise SyncError(f"{target.name}: refusing to replace a read-only file")
    prepare_directories(expected, writes)
    with locked_directories(expected) as directories, ExitStack() as cleanup:
        def recheck(destination=None):
            for path, directory in directories.items():
                on_disk = path.lstat()
                opened = os.fstat(directory)
                if (path.resolve() != path or on_disk.st_dev != opened.st_dev
                        or on_disk.st_ino != opened.st_ino):
                    raise SyncError(f"settings or baseline parent directory changed: {path}")
                check_directory(path, on_disk)
            targets = [target for target in expected if target != destination]
            if destination is not None:
                targets.append(destination)
            for target in targets:
                if snapshot(target, shared, directories[target.path.parent]) != expected[target]:
                    raise SyncError(f"{target.name}: changed since planning; preview again")

        recheck()
        staged = {}
        for target, data in writes.items():
            directory = directories[target.path.parent]
            temporary = f".tern-config-sync-{secrets.token_hex(12)}.tmp"
            fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=directory)
            cleanup.callback(remove_temp, temporary, directory)
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
                stream.flush()
                if target == shared and os.fstat(fd).st_gid != expected[target].group:
                    os.fchown(fd, -1, expected[target].group)
                mode = expected[target].mode if target == shared else 0o600
                os.fchmod(fd, mode)
                os.fsync(fd)
                staged[target] = temporary, stamp(os.fstat(fd))

        replaced = []
        try:
            for target, (temporary, staged_stamp) in staged.items():
                directory = directories[target.path.parent]
                if stamp(os.stat(temporary, dir_fd=directory, follow_symlinks=False)) != staged_stamp:
                    raise SyncError(f"{target.name}: staged file changed before replacement")
                # Check the destination last, directly before rename, to
                # narrow the race with Tern/Git (neither uses our locks).
                recheck(target)
                os.replace(temporary, target.path.name, src_dir_fd=directory, dst_dir_fd=directory)
                replaced.append(target.name)
                current = snapshot(target, shared, directory)
                if (current.stamp is None or current.stamp[:2] != staged_stamp[:2]
                        or current.raw != writes[target]):
                    raise SyncError(f"{target.name}: file was replaced again; preview the current settings")
                expected[target] = current
                sync_directory(directory)
        except (OSError, SyncError) as exc:
            if not replaced:
                raise
            raise SyncError(f"apply stopped after replacing {', '.join(replaced)}: {exc}") from None


def run(args):
    shared = Target("shared", target_path(args.shared))
    local = Target("local", target_path(args.local))
    state = Target("baseline", target_path(args.state))
    normalized = {unicodedata.normalize("NFC", str(target.path)).casefold()
                  for target in (shared, local, state)}
    if len(normalized) != 3:
        raise SyncError("shared, local, and baseline paths must be distinct")
    preferences = {}
    for source, pointers in (("local", args.prefer_local), ("shared", args.prefer_shared)):
        for pointer in pointers:
            if not managed(pointer):
                raise SyncError("preference requires an exact portable setting JSON pointer")
            if pointer in preferences and preferences[pointer] != source:
                raise SyncError(f"conflicting preferences for {pointer}")
            preferences[pointer] = source

    before = {target: snapshot(target, shared) for target in (shared, local, state)}
    file_ids = [item.stamp[:2] for item in before.values() if item.raw is not None]
    if len(file_ids) != len(set(file_ids)):
        raise SyncError("shared, local, and baseline must not refer to the same file")
    if before[shared].raw is None:
        raise SyncError("shared: settings file is missing")
    shared_doc = read_json(before[shared], "shared")
    if before[local].link is not None:
        # Do not read through the link. The canonical shared snapshot supplies
        # the legacy local contents, including pre-existing machine-only fields.
        local_doc = read_json(before[shared], "shared")
    else:
        local_doc = read_json(before[local], "local")
    shared_values, shared_blocked = portable(shared_doc, "shared")
    local_values, local_blocked = portable(local_doc, "local")
    blocked = shared_blocked | local_blocked
    for pointer in blocked:
        shared_values.pop(pointer, None)
        local_values.pop(pointer, None)
    pair = digest([str(shared.path), str(local.path)])
    base = read_base(before[state], pair)
    if before[local].stamp is None:
        if preferences:
            raise SyncError("no conflict preferences are needed to seed a missing local settings file")
        merged, conflicts = shared_values, []
    else:
        merged, conflicts = merge(shared_values, local_values, base, preferences)
    if conflicts:
        for pointer in conflicts:
            print(f"Conflict {pointer}: local {display(local_values.get(pointer, MISSING))}; "
                  f"shared {display(shared_values.get(pointer, MISSING))}")
        print("Nothing written. Choose --prefer-local or --prefer-shared for each listed pointer.")
        return 1

    writes, notes = {}, []
    for target, document, values in ((local, local_doc, local_values), (shared, shared_doc, shared_values)):
        if target == local and before[local].link is not None:
            # A legacy link read the entire shared file on this Mac. Detach
            # without rewriting or losing any of those existing local values.
            writes[local] = before[shared].raw
            notes.append("local: replace legacy settings symlink with a regular file")
        elif target == local and before[local].stamp is None:
            update(document, values, merged)
            writes[local] = encode(document)
            notes.append("local: seed missing settings from shared portable preferences")
        elif values != merged:
            update(document, values, merged)
            writes[target] = encode(document)
        for pointer in sorted(values.keys() | merged.keys()):
            old, new = values.get(pointer, MISSING), merged.get(pointer, MISSING)
            if old != new:
                notes.append(f"{target.name} {pointer}: {display(old)} -> {display(new)}")
    new_digests = {pointer: digest(value) for pointer, value in merged.items()}
    if base is not None:
        new_digests.update({p: base["digests"][p] for p in blocked & base["digests"].keys()})
    new_base = {"version": 1, "pair": pair, "tracked": sorted(RULES), "digests": new_digests}
    if new_base != base:
        writes[state] = encode(new_base)
        notes.append("baseline: record the agreed portable settings")

    if not writes:
        print("Already in sync.")
    elif args.apply:
        apply(shared, before, writes)
        print("Applied Tern settings sync:")
        print(*notes, sep="\n")
    else:
        print("Preview (no files written):")
        print(*notes, sep="\n")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="write the plan; the default is read-only")
    parser.add_argument("--prefer-local", action="append", default=[], metavar="POINTER")
    parser.add_argument("--prefer-shared", action="append", default=[], metavar="POINTER")
    parser.add_argument("--shared", type=Path, default=Path(__file__).resolve().parents[1] / ".config/tern/settings.json")
    parser.add_argument("--local", type=Path, default=Path.home() / "Library/Application Support/Tern/settings.json")
    state_dir = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    parser.add_argument("--state", type=Path, default=state_dir / "tern-config-sync/base.json")
    try:
        return run(parser.parse_args(argv))
    except (SyncError, OSError, ValueError, RecursionError, RuntimeError) as exc:
        print(f"tern-config-sync: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
