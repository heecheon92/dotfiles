import importlib.util
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "home/bin/tern-state.py"
SPEC = importlib.util.spec_from_file_location("tern_state", SCRIPT)
ENGINE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ENGINE
SPEC.loader.exec_module(ENGINE)


def pane(number, kind, cwd="/work", location=("Home", "tab 1"), **fields):
    return ENGINE.Pane(pane=number, location=location, cwd=cwd, kind=kind, **fields)


class ClassifyTests(unittest.TestCase):
    def process(self, name, argv):
        return {"foreground": {"pid": 2, "name": name, "argv": argv}}

    def test_kinds(self):
        cases = [
            (("zsh", ["-zsh"]), ("shell", None, "-zsh")),
            (("19.1.1", ["omp", "--restore", "f"]), ("omp", "19.1.1", "omp")),
            (("19.3.0", ["/Users/u/Library/Application Support/Tern/omp/versions/19.3.0", "--yolo"]),
             ("omp", "19.3.0", "omp")),
            (("claude", ["claude", "--resume", "abc"]), ("claude", None, "claude")),
            (("codex", ["/opt/homebrew/bin/codex"]), ("codex", None, "codex")),
            (("nvim", ["/opt/homebrew/bin/nvim", "x"]), ("other", None, "nvim")),
            # The pane running the viewer counts as its shell.
            (("Python", ["/usr/bin/python3", "/Users/u/.local/bin/tern-state"]), ("shell", None, "python3")),
        ]
        for (name, argv), expected in cases:
            self.assertEqual(ENGINE.classify(self.process(name, argv)), expected, argv)
        self.assertEqual(ENGINE.classify(None), ("other", None, "unknown"))

    def test_outdated(self):
        self.assertTrue(ENGINE.outdated("19.1.1", "19.4.0"))
        self.assertTrue(ENGINE.outdated("9.9.9", "19.0.0"))  # numeric, not lexical
        self.assertFalse(ENGINE.outdated("19.4.0", "19.4.0"))
        self.assertFalse(ENGINE.outdated("19.5.0", "19.4.0"))
        self.assertFalse(ENGINE.outdated(None, "19.4.0"))
        self.assertFalse(ENGINE.outdated("19.1.1", None))


class RenderTests(unittest.TestCase):
    def test_tree_and_summary(self):
        home = str(Path.home())
        panes = [
            pane(9212704849945, "omp", cwd=home, omp_version="19.1.1"),
            pane(9212704849943, "shell", cwd=f"{home}/video-search-test"),
            pane(7, "omp", omp_version="19.4.0", location=("Home", 'tab 2 "agents"')),
            pane(8, "claude", location=("Home", 'tab 2 "agents"')),
            pane(9, "other", program="node", location=('window "w2"', "Work", "tab 1")),
            pane(10, "omp", location=('window "w2"', "Work", "tab 1")),
        ]
        self.assertEqual(ENGINE.render(panes, "19.4.0"), [
            "├── Home",
            "│   ├── tab 1",
            "│   │   ├── [9212704849945]  ~                    omp 19.1.1 (outdated)",
            "│   │   └── [9212704849943]  ~/video-search-test  shell",
            '│   └── tab 2 "agents"',
            "│       ├── [7]              /work                omp 19.4.0",
            "│       └── [8]              /work                claude",
            '└── window "w2"',
            "    └── Work",
            "        └── tab 1",
            "            ├── [9]              /work                node",
            "            └── [10]             /work                omp",
            "",
            "6 panes · 1 shells · 3 omp (1 outdated) · 1 claude · 0 codex · 1 other",
        ])


if __name__ == "__main__":
    unittest.main()
