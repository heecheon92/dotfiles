import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "home/bin/tern-refresh.py"
RECORDER = ROOT / "home/bin/agent-session-record.py"
WRAPPER = ROOT / "home/.config/zsh/agent-resume.zsh"
SPEC = importlib.util.spec_from_file_location("tern_refresh", SCRIPT)
ENGINE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ENGINE
SPEC.loader.exec_module(ENGINE)

ID = "11111111-2222-3333-4444-555555555555"
OLD = "99999999-8888-7777-6666-555555555555"
# (agent, args typed at the restored prompt, args the wrapper runs or None)
WRAPPER_CASES = [
    ("claude", [], ["--resume", ID]),
    ("claude", ["--permission-mode", "auto"], ["--permission-mode", "auto", "--resume", ID]),
    ("claude", ["--permission-mode", "auto", "--resume", OLD], ["--permission-mode", "auto", "--resume", ID]),
    ("claude", ["-r", OLD, "--model", "opus"], ["--model", "opus", "--resume", ID]),
    ("claude", ["-r", "--model", "opus"], ["--model", "opus", "--resume", ID]),
    ("claude", [f"--resume={OLD}"], ["--resume", ID]),
    ("claude", ["-c"], ["--resume", ID]),
    ("claude", ["--session-id", OLD], None),
    ("claude", ["--resume", OLD, "--fork-session"], None),
    ("claude", ["-p", "hi"], None),
    ("claude", ["fix the bug"], None),
    ("claude", ["mcp", "list"], None),
    ("claude", ["--version"], None),
    ("codex", [], ["resume", ID]),
    ("codex", ["--yolo"], ["--yolo", "resume", ID]),
    ("codex", ["-m", "o3", "--yolo"], ["-m", "o3", "--yolo", "resume", ID]),
    ("codex", ["-c", 'model="o3"', "resume", OLD], ["-c", 'model="o3"', "resume", ID]),
    ("codex", ["resume", "--last"], ["resume", ID]),
    ("codex", ["resume", OLD, "go on"], None),
    ("codex", ["resume", "-m", "o3"], None),
    ("codex", ["fix it"], None),
    ("codex", ["exec", "x"], None),
    ("codex", ["--help"], None),
]
FAKE_AGENT = """#!/bin/sh
{ printf '%s' "$(basename "$0")"; for arg in "$@"; do printf '\\037%s' "$arg"; done; printf '\\n'; } >> "$ARGV_LOG"
"""


def pane(number, kind, cwd="/work", start=1000.0, argv=None):
    return ENGINE.Pane(pane=number, location="tab", cwd=cwd, kind=kind, pid=number,
                       argv=argv or [kind], start=start)


class Temp(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()


class WrapperArgsTests(unittest.TestCase):
    def test_python_rules(self):
        for agent, args, expected in WRAPPER_CASES:
            with self.subTest(agent=agent, args=args):
                self.assertEqual(ENGINE.wrapper_args(agent, args, ID), expected)

    def test_zsh_rules_match_python(self):
        script = (
            'source "$1"; agent=$2; shift 2\n'
            'if _agent_resume_${agent}_args "$@"; then print -rn -- "${(pj:\\037:)reply}"; '
            'else print -rn -- PASSTHROUGH; fi\n'
        )
        for agent, args, expected in WRAPPER_CASES:
            with self.subTest(agent=agent, args=args):
                result = subprocess.run(
                    ["zsh", "-f", "-c", script, "zsh", str(WRAPPER), agent, ID, *args],
                    capture_output=True, text=True, check=True,
                )
                actual = None if result.stdout == "PASSTHROUGH" else result.stdout.split("\x1f")
                self.assertEqual(actual, expected)


class ArgvSessionTests(unittest.TestCase):
    def test_claude(self):
        self.assertEqual(ENGINE.argv_session_id("claude", ["claude", "--permission-mode", "auto", "--resume", ID]), ID)
        self.assertEqual(ENGINE.argv_session_id("claude", ["claude", "-r", ID]), ID)
        self.assertEqual(ENGINE.argv_session_id("claude", ["claude", f"--session-id={ID}"]), ID)
        self.assertIsNone(ENGINE.argv_session_id("claude", ["claude", "--resume", ID, "--fork-session"]))
        self.assertIsNone(ENGINE.argv_session_id("claude", ["claude", "--resume", "--model"]))
        self.assertIsNone(ENGINE.argv_session_id("claude", ["claude"]))

    def test_codex(self):
        self.assertEqual(ENGINE.argv_session_id("codex", ["codex", "-m", "resume", "resume", ID]), ID)
        self.assertEqual(ENGINE.argv_session_id("codex", ["codex", "--yolo", "resume", "-c", "x=1", ID]), ID)
        self.assertIsNone(ENGINE.argv_session_id("codex", ["codex", "resume", "--last"]))
        self.assertIsNone(ENGINE.argv_session_id("codex", ["codex", "exec", "resume", ID]))


class ClassifyTests(unittest.TestCase):
    def process(self, name, argv, pid=2, child=1):
        return {"child": {"pid": child}, "foreground": {"pid": pid, "name": name, "argv": argv}}

    def test_kinds(self):
        self.assertEqual(ENGINE.classify(self.process("zsh", ["/bin/zsh", "-l"], pid=1)), ("shell", None))
        self.assertEqual(ENGINE.classify(self.process("19.1.1", ["omp", "--restore", "f"])), ("omp", "19.1.1"))
        self.assertEqual(ENGINE.classify(self.process(
            "19.3.0", ["/Users/u/Library/Application Support/Tern/omp/versions/19.3.0", "--yolo"],
        )), ("omp", "19.3.0"))
        self.assertEqual(ENGINE.classify(self.process("claude", ["claude", "--resume", ID])), ("claude", None))
        self.assertEqual(ENGINE.classify(self.process("codex", ["/opt/homebrew/bin/codex"])), ("codex", None))
        self.assertEqual(ENGINE.classify(self.process("nvim", ["nvim", "x"])), ("rerun", None))
        self.assertEqual(ENGINE.classify(self.process("node", ["node", "server.js"])), ("other", None))
        self.assertEqual(ENGINE.classify(None), ("unknown", None))

    def test_lstart(self):
        expected = time.mktime((2026, 12, 1, 8, 1, 15, 0, 0, -1))
        self.assertEqual(ENGINE.parse_lstart("Tue Dec  1 08:01:15 2026"), expected)
        self.assertIsNone(ENGINE.parse_lstart("garbage"))


class ResolveTests(Temp):
    def none(self, *_):
        return None

    def test_order_hook_then_argv(self):
        fresh = pane(1, "claude", argv=["claude", "--resume", OLD])
        stale = pane(2, "claude", argv=["claude", "--resume", OLD])
        wrong_agent = pane(3, "codex", argv=["codex", "resume", OLD])
        records = {
            1: {"agent": "claude", "session_id": ID, "cwd": "/work", "recorded_at": 1001.0},
            2: {"agent": "claude", "session_id": ID, "cwd": "/work", "recorded_at": 999.0},
            3: {"agent": "claude", "session_id": ID, "cwd": "/work", "recorded_at": 1001.0},
        }
        ENGINE.resolve_sessions([fresh, stale, wrong_agent], records, self.none)
        self.assertEqual((fresh.session_id, fresh.source), (ID, "hook record"))
        self.assertEqual((stale.session_id, stale.source), (OLD, "--resume arg"))
        self.assertEqual((wrong_agent.session_id, wrong_agent.source), (OLD, "resume arg"))

    def test_record_without_start_time_matches_cwd(self):
        same, other = pane(1, "claude", start=None), pane(2, "claude", cwd="/elsewhere", start=None)
        record = {"agent": "claude", "session_id": ID, "cwd": "/work", "recorded_at": 5.0}
        ENGINE.resolve_sessions([same, other], {1: record, 2: record}, self.none)
        self.assertEqual(same.session_id, ID)
        self.assertIsNone(other.session_id)

    def touch(self, path, mtime, first_line=""):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(first_line + "\n", encoding="utf-8")
        os.utime(path, (mtime, mtime))

    def test_claude_transcript_heuristic(self):
        projects = self.root / "claude"
        directory = projects / "-work-my-app"
        self.touch(directory / f"{OLD}.jsonl", 900)
        self.touch(directory / f"{ID}.jsonl", 1500)
        self.assertEqual(ENGINE.newest_claude_transcript(projects, "/work/my.app", 1000, set()), ID)
        self.assertIsNone(ENGINE.newest_claude_transcript(projects, "/work/my.app", 1000, {ID}))
        self.assertIsNone(ENGINE.newest_claude_transcript(projects, "/work/my.app", 2000, set()))

    def test_codex_transcript_heuristic(self):
        sessions = self.root / "codex"
        meta = lambda session, cwd: json.dumps({"type": "session_meta", "payload": {"id": session, "cwd": cwd}})
        self.touch(sessions / "2026/11/01/rollout-a.jsonl", 1500, meta(OLD, "/work"))
        self.touch(sessions / "2026/12/01/rollout-b.jsonl", 1400, meta(ID, "/other"))
        self.assertEqual(ENGINE.newest_codex_transcript(sessions, "/work", 1000, set()), OLD)
        self.assertEqual(ENGINE.newest_codex_transcript(sessions, "/other", 1000, set()), ID)
        self.assertIsNone(ENGINE.newest_codex_transcript(sessions, "/work", 1000, {OLD}))

    def test_heuristic_only_for_single_unresolved_pane(self):
        calls = []

        def finder(agent, cwd, since, exclude):
            calls.append((agent, cwd, since, set(exclude)))
            return ID

        resolved = pane(1, "claude", argv=["claude", "--resume", OLD])
        lone = pane(2, "claude")
        twin_a, twin_b = pane(3, "codex", cwd="/shared"), pane(4, "codex", cwd="/shared")
        no_start = pane(5, "codex", start=None)
        ENGINE.resolve_sessions([resolved, lone, twin_a, twin_b, no_start], {}, finder)
        self.assertEqual((lone.session_id, lone.source), (ID, "transcript heuristic"))
        self.assertEqual(calls, [("claude", "/work", 1000.0, {OLD})])
        self.assertIsNone(twin_a.session_id)
        self.assertIsNone(twin_b.session_id)
        self.assertIsNone(no_start.session_id)


class StateTests(Temp):
    def test_markers_and_prune(self):
        pending = self.root / "pending"
        pending.mkdir()
        (pending / "77.json").write_text("{}", encoding="utf-8")
        resumable = pane(1, "claude", argv=["claude", "--permission-mode", "auto"])
        resumable.session_id = ID
        own_session = pane(2, "claude", argv=["claude", "-p", "hi"])
        own_session.session_id = ID
        unknown = pane(3, "codex")
        shell = pane(4, "shell")
        written = ENGINE.write_markers(pending, [resumable, own_session, unknown, shell], 5000.0)
        self.assertEqual(written, 1)
        self.assertEqual(sorted(path.name for path in pending.iterdir()), ["1.json"])
        self.assertEqual(json.loads((pending / "1.json").read_text(encoding="utf-8")), {
            "agent": "claude", "session_id": ID, "cwd": "/work", "pane": 1, "created_at": 5000,
        })
        os.utime(pending / "1.json", (100, 100))
        ENGINE.prune(pending, ENGINE.PENDING_MAX_AGE, 100 + ENGINE.PENDING_MAX_AGE - 1)
        self.assertTrue((pending / "1.json").exists())
        ENGINE.prune(pending, ENGINE.PENDING_MAX_AGE, 100 + ENGINE.PENDING_MAX_AGE + 1)
        self.assertFalse((pending / "1.json").exists())


class RecorderTests(Temp):
    def run_recorder(self, agent, stdin, pane="42"):
        env = {**os.environ, "XDG_STATE_HOME": str(self.root)}
        env.pop("TERN_PANE", None)
        if pane:
            env["TERN_PANE"] = pane
        return subprocess.run([sys.executable, str(RECORDER), agent], input=stdin,
                              capture_output=True, text=True, env=env)

    def test_records_session(self):
        hook = {"session_id": ID, "cwd": "/work", "transcript_path": "/t.jsonl", "source": "resume",
                "hook_event_name": "SessionStart"}
        result = self.run_recorder("codex", json.dumps(hook))
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
        record = json.loads((self.root / "tern-refresh/sessions/42.json").read_text(encoding="utf-8"))
        self.assertEqual({key: record[key] for key in ("agent", "session_id", "cwd", "transcript_path", "source")},
                         {"agent": "codex", "session_id": ID, "cwd": "/work", "transcript_path": "/t.jsonl",
                          "source": "resume"})
        self.assertAlmostEqual(record["recorded_at"], time.time(), delta=60)

    def test_silent_noops(self):
        for agent, stdin, pane_id in (
            ("claude", json.dumps({"session_id": ID}), None),
            ("claude", "not json", "42"),
            ("claude", json.dumps({"cwd": "/work"}), "42"),
            ("claude", json.dumps({"session_id": "../x"}), "42"),
            ("other", json.dumps({"session_id": ID}), "42"),
        ):
            with self.subTest(agent=agent, stdin=stdin, pane=pane_id):
                result = self.run_recorder(agent, stdin, pane_id)
                self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
                self.assertFalse((self.root / "tern-refresh/sessions").exists())


class ZshWrapperTests(Temp):
    def setUp(self):
        super().setUp()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        for agent in ("claude", "codex"):
            path = self.bin / agent
            path.write_text(FAKE_AGENT, encoding="utf-8")
            path.chmod(0o755)
        self.pending = self.root / "state/tern-refresh/pending"
        self.pending.mkdir(parents=True)
        self.work = self.root / "work"
        self.work.mkdir()
        self.log = self.root / "argv.log"

    def marker(self, pane_id, agent="claude", session=ID, cwd=None, age=0):
        path = self.pending / f"{pane_id}.json"
        ENGINE.write_json(path, {"agent": agent, "session_id": session, "cwd": str(cwd or self.work),
                                 "pane": pane_id, "created_at": int(time.time() - age)})
        return path

    def run_zsh(self, *argv, pane="7"):
        env = {"HOME": str(self.root), "PATH": f"{self.bin}:/usr/bin:/bin",
               "XDG_STATE_HOME": str(self.root / "state"), "ARGV_LOG": str(self.log)}
        if pane:
            env["TERN_PANE"] = pane
        return subprocess.run(
            ["zsh", "-f", "-c", 'source "$1"; shift; cd "$1"; shift; "$@"', "zsh", str(WRAPPER), str(self.work), *argv],
            capture_output=True, text=True, env=env, check=True,
        )

    def calls(self):
        if not self.log.exists():
            return []
        return [line.split("\x1f") for line in self.log.read_text(encoding="utf-8").splitlines()]

    def test_pane_marker_consumed_once(self):
        marker = self.marker(7)
        first = self.run_zsh("claude", "--permission-mode", "auto")
        self.assertEqual(first.stderr, f"Resuming claude session {ID} (tern-refresh)\n")
        self.assertFalse(marker.exists())
        second = self.run_zsh("claude", "--permission-mode", "auto")
        self.assertEqual(second.stderr, "")
        self.assertEqual(self.calls(), [
            ["claude", "--permission-mode", "auto", "--resume", ID],
            ["claude", "--permission-mode", "auto"],
        ])

    def test_codex_resume(self):
        self.marker(7, agent="codex")
        self.run_zsh("codex", "--yolo")
        self.assertEqual(self.calls(), [["codex", "--yolo", "resume", ID]])

    def test_passthrough_without_usable_marker(self):
        self.run_zsh("claude", "plain")  # no marker at all
        old = self.marker(7, age=6 * 3600 + 60)
        self.run_zsh("claude")
        old.unlink()
        other_agent = self.marker(7, agent="codex")
        self.run_zsh("claude")
        self.run_zsh("codex", pane=None)
        self.assertTrue(other_agent.exists())
        self.assertEqual(self.calls(), [["claude", "plain"], ["claude"], ["claude"], ["codex"]])

    def test_own_session_args_consume_marker(self):
        marker = self.marker(7)
        result = self.run_zsh("claude", "--session-id", OLD)
        self.assertEqual(result.stderr, "")
        self.assertFalse(marker.exists())
        self.assertEqual(self.calls(), [["claude", "--session-id", OLD]])

    def test_cwd_fallback_needs_exactly_one_marker(self):
        elsewhere = self.marker(50, cwd="/elsewhere")
        first = self.marker(51, session=OLD)
        self.run_zsh("claude")
        self.assertFalse(first.exists())
        self.assertTrue(elsewhere.exists())
        a, b = self.marker(52), self.marker(53)
        self.run_zsh("claude")
        self.assertTrue(a.exists() and b.exists())
        self.assertEqual(self.calls(), [["claude", "--resume", OLD], ["claude"]])


if __name__ == "__main__":
    unittest.main()
