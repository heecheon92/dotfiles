from contextlib import redirect_stderr
import fcntl
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "home/bin/tern-config-sync.py"
SPEC = importlib.util.spec_from_file_location("tern_config_sync", SCRIPT)
ENGINE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ENGINE
SPEC.loader.exec_module(ENGINE)


class TernConfigSyncTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.shared = self.root / "checkout" / "settings.json"
        self.local = self.root / "Tern" / "settings.json"
        self.state = self.root / "state" / "tern-config-sync" / "base.json"
        for path in (self.shared, self.local):
            path.parent.mkdir()
        self.save(self.shared, {})
        self.args = ["--shared", str(self.shared), "--local", str(self.local), "--state", str(self.state)]

    def save(self, path, value):
        path.write_text(json.dumps(value) + "\n", encoding="utf-8")

    def load(self, path):
        return json.loads(path.read_text(encoding="utf-8"))

    def sync(self, *args, status=0, paths=None):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *(self.args if paths is None else paths), *args],
            cwd=self.root, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result

    def records(self, *paths):
        return [(p.read_bytes(), p.lstat().st_ino, p.lstat().st_mtime_ns, p.lstat().st_mode) for p in paths]

    def test_first_divergence_and_preview_are_read_only(self):
        self.save(self.shared, {"copy_on_select": True, "theme_dark": "monokai-chat"})
        self.save(self.local, {"copy_on_select": False})
        before = self.records(self.shared, self.local)
        result = self.sync("--apply", "--prefer-local", "/copy_on_select", status=1)
        self.assertIn('Conflict /theme_dark: local <absent>; shared "monokai-chat"', result.stdout)
        self.assertEqual(self.records(self.shared, self.local), before)
        self.assertFalse(self.state.parent.parent.exists())

        preferences = ("--prefer-local", "/copy_on_select", "--prefer-shared", "/theme_dark")
        self.sync(*preferences)
        self.assertEqual(self.records(self.shared, self.local), before)
        self.assertFalse(self.state.parent.parent.exists())
        self.sync("--apply", *preferences)
        merged = {"copy_on_select": False, "theme_dark": "monokai-chat"}
        self.assertEqual(self.load(self.shared), merged)
        self.assertEqual(self.load(self.local), merged)
        self.assertEqual(stat.S_IMODE(self.state.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.local.stat().st_mode), 0o600)

    def test_initial_seed_leaves_shared_geometry_and_other_keys_local(self):
        self.local.parent.rmdir()
        self.save(self.shared, {
            "theme_dark": "monokai-chat", "prefs_width": 890, "file_tree": {"open": True, "width": 449},
            "runtime": {"token": "shared-only"}, "surface_tab_width": 4,
        })
        self.shared.chmod(0o640)
        original = self.records(self.shared)
        self.sync()
        self.assertFalse(self.local.parent.exists())
        self.assertFalse(self.state.parent.parent.exists())
        self.sync("--apply")
        self.assertEqual(self.load(self.local), {"theme_dark": "monokai-chat", "surface_tab_width": 4})
        self.assertEqual(self.records(self.shared), original)

        self.save(self.local, {**self.load(self.local), "surface_tab_width": 8})
        self.sync("--apply")
        self.assertEqual(stat.S_IMODE(self.shared.stat().st_mode), 0o640)
        self.assertEqual(self.load(self.shared)["file_tree"]["width"], 449)

    def test_disjoint_changes_merge_at_leaves_and_new_visual_fields_follow(self):
        self.save(self.shared, {"cursor": {"shape": "block", "programs": True, "shared_only": 7}, "prefs_width": 890})
        self.save(self.local, {"cursor": {"shape": "block", "programs": True}, "prefs_width": 500})
        self.sync("--apply")
        shared = self.load(self.shared)
        shared["cursor"]["shape"] = "beam"
        shared["file_tree"] = {"open": True, "width": 449}
        self.save(self.shared, shared)
        local = self.load(self.local)
        del local["cursor"]["programs"]
        visual = {
            "theme_light": "Cloud", "font_size": 14, "ui_font": "SF Pro",
            "layout": "Rail", "tab_slide": True, "composer_text": "Markdown", "surface_chat": "Spine",
        }
        local.update({**visual, "agents": {"auto_acp": True, "profile": "private"},
                      "file_tree": {"width": 725}, "auth": {"token": "local-only"}})
        self.save(self.local, local)
        result = self.sync("--apply")
        self.assertNotIn("local-only", result.stdout)
        self.assertEqual(self.load(self.shared), {
            **visual, "cursor": {"shape": "beam", "shared_only": 7}, "prefs_width": 890,
            "file_tree": {"open": True, "width": 449}, "agents": {"auto_acp": True},
        })
        self.assertEqual(self.load(self.local), {
            **visual, "cursor": {"shape": "beam"}, "prefs_width": 500, "file_tree": {"width": 725},
            "agents": {"auto_acp": True, "profile": "private"}, "auth": {"token": "local-only"},
        })
        local = self.load(self.local)
        del local["agents"]["auto_acp"]
        del local["theme_light"]
        self.save(self.local, local)
        self.sync("--apply")
        self.assertNotIn("auto_acp", self.load(self.shared)["agents"])
        self.assertNotIn("theme_light", self.load(self.shared))
        self.assertEqual(self.load(self.local)["agents"], {"profile": "private"})

    def test_baseline_tracking_a_retired_pointer_stays_valid_and_drops_it(self):
        # A baseline written while /file_tree/open was still synced (before Tern
        # 0.9.61 moved it to state.json) must not stop the tool with exit 2.
        settings = {"theme_dark": "monokai-chat", "file_tree": {"open": True}}
        self.save(self.shared, settings)
        self.save(self.local, settings)
        self.sync("--apply")
        base = self.load(self.state)
        base["tracked"] = sorted([*base["tracked"], "/file_tree/open"])
        base["digests"]["/file_tree/open"] = ENGINE.digest(True)
        self.save(self.state, base)
        self.save(self.local, {"theme_dark": "monokai-chat"})
        files = self.records(self.shared, self.local)

        result = self.sync()
        self.assertIn("baseline: record the agreed portable settings", result.stdout)
        self.assertNotIn("file_tree", result.stdout)
        self.sync("--apply")
        self.assertNotIn("/file_tree/open", self.load(self.state)["tracked"])
        self.assertNotIn("/file_tree/open", self.load(self.state)["digests"])
        self.assertEqual(self.records(self.shared, self.local), files)
        self.assertEqual(self.sync().stdout.strip(), "Already in sync.")

    def test_arrays_atomic_and_missing_distinct_from_null(self):
        self.save(self.shared, {"theme_dark": "monokai-chat", "widgets": [{"id": "cwd"}]})
        self.sync("--apply")
        self.save(self.shared, {"theme_dark": None, "widgets": [{"id": "cwd"}, {"id": "git"}]})
        self.save(self.local, {"widgets": [{"id": "cwd"}, {"id": "spacer"}]})
        result = self.sync("--apply", status=1)
        self.assertIn("Conflict /theme_dark: local <absent>; shared null", result.stdout)
        self.assertIn("Conflict /widgets:", result.stdout)
        self.sync("--apply", "--prefer-shared", "/theme_dark", "--prefer-local", "/widgets")
        self.assertEqual(self.load(self.local), self.load(self.shared))
        self.assertEqual(self.load(self.shared), {"theme_dark": None, "widgets": [{"id": "cwd"}, {"id": "spacer"}]})
        local = self.load(self.local)
        del local["theme_dark"]
        self.save(self.local, local)
        self.sync("--apply")
        self.assertNotIn("theme_dark", self.load(self.shared))

    def test_shortcuts_merge_per_chord_and_use_escaped_conflict_pointers(self):
        self.save(self.shared, {"keybinds": {"shift+cmd+n": "new_session", "cmd+x": "close_pane"}})
        self.sync("--apply")
        self.save(self.shared, {"keybinds": {
            "shift+cmd+n": "new_session", "cmd+x": "close_pane", "cmd+/": ["new_tab", "toggle_sidebar"],
        }})
        self.save(self.local, {"keybinds": {
            "shift+cmd+n": "new_window", "ctrl+a>c": "layout:rail", "cmd+q": "text:private-data",
        }})
        result = self.sync("--apply")
        self.assertNotIn("private-data", result.stdout + result.stderr)
        merged = {"shift+cmd+n": "new_window", "ctrl+a>c": "layout:rail",
                  "cmd+/": ["new_tab", "toggle_sidebar"]}
        self.assertEqual(self.load(self.shared)["keybinds"], merged)
        self.assertEqual(self.load(self.local)["keybinds"], {**merged, "cmd+q": "text:private-data"})
        state = self.load(self.state)
        self.assertIn("/keybinds/cmd+~1", state["digests"])
        self.assertNotIn("/keybinds/cmd+q", state["digests"])

        self.save(self.shared, {"keybinds": {**merged, "cmd+/": ["browser.back"]}})
        self.save(self.local, {"keybinds": {**merged, "cmd+/": []}})
        self.assertIn("Conflict /keybinds/cmd+~1:", self.sync("--apply", status=1).stdout)
        self.sync("--apply", "--prefer-local", "/keybinds/cmd+~1")
        self.assertEqual(self.load(self.shared)["keybinds"]["cmd+/"], [])

    def test_unsupported_custom_binding_does_not_overwrite_either_side(self):
        self.save(self.shared, {"keybinds": {"cmd+x": "close_pane"}})
        self.sync("--apply")
        self.save(self.shared, {"keybinds": {"cmd+x": "new_tab"}, "copy_on_select": True})
        self.save(self.local, {"keybinds": {"cmd+x": "plugin.private.command"}})
        self.sync("--apply")
        self.assertEqual(self.load(self.shared)["keybinds"], {"cmd+x": "new_tab"})
        self.assertEqual(self.load(self.local), {
            "keybinds": {"cmd+x": "plugin.private.command"}, "copy_on_select": True,
        })

    def test_custom_bare_editor_and_widget_identifiers_are_portable_but_redacted(self):
        self.sync("--apply")
        portable = {"git": {"external_editor": "example-editor-123"},
                    "widgets": [{"id": "example.widget-456"}]}
        self.save(self.local, portable)
        result = self.sync("--apply")
        self.assertEqual(self.load(self.shared), portable)
        self.assertNotIn("example-editor-123", result.stdout)
        self.assertNotIn("example.widget-456", result.stdout)

    def test_newly_enrolled_paths_have_no_prior_history(self):
        self.sync("--apply")
        prior = self.load(self.state)
        prior["tracked"].remove("/font_size")
        self.save(self.state, prior)
        self.save(self.shared, {"font_size": 14})
        before = self.records(self.shared, self.local, self.state)
        self.assertIn("Conflict /font_size:", self.sync("--apply", status=1).stdout)
        self.assertEqual(self.records(self.shared, self.local, self.state), before)
        self.sync("--apply", "--prefer-shared", "/font_size")
        self.assertIn("/font_size", self.load(self.state)["tracked"])
        self.assertEqual(self.load(self.local)["font_size"], 14)

    def test_legacy_symlink_detaches_without_changing_settings_or_checkout(self):
        self.shared.write_bytes(b'{ "theme_dark": "monokai-chat", "prefs_width": 890 }')
        indirect = self.root / "managed-settings.json"
        indirect.symlink_to(self.shared)
        self.local.symlink_to(Path("..") / indirect.name)
        before = self.records(self.shared)
        self.assertIn("replace legacy settings symlink", self.sync().stdout)
        self.assertTrue(self.local.is_symlink())
        self.assertFalse(self.state.exists())
        self.sync("--apply")
        self.assertFalse(self.local.is_symlink())
        self.assertEqual(self.local.read_bytes(), self.shared.read_bytes())
        self.assertEqual(self.records(self.shared), before)
        self.assertEqual(stat.S_IMODE(self.local.stat().st_mode), 0o600)

    def test_unchanged_settings_preserve_bytes_inodes_and_modes(self):
        self.shared.write_bytes(b'{"copy_on_select":true}')
        self.local.write_bytes(b'{\n  "copy_on_select": true, "unrelated": 1\n}\n')
        old_settings = self.records(self.shared, self.local)
        self.sync("--apply")
        self.assertEqual(self.records(self.shared, self.local), old_settings)
        before = self.records(self.shared, self.local, self.state)
        self.assertIn("Already in sync", self.sync("--apply").stdout)
        self.assertEqual(self.records(self.shared, self.local, self.state), before)

    def test_do_not_reuse_resolutions_or_allow_parent_pointer(self):
        self.save(self.local, {"cursor": {"shape": "block"}})
        self.sync("--apply", "--prefer-local", "/cursor", status=2)
        self.sync("--apply", "--prefer-local", "/cursor/shape", "--prefer-shared", "/cursor/shape", status=2)
        self.sync("--apply", "--prefer-local", "/cursor/shape")
        old = self.records(self.shared, self.local, self.state)
        self.sync("--apply", "--prefer-local", "/cursor/shape", status=2)
        self.assertEqual(self.records(self.shared, self.local, self.state), old)

    def test_preview_and_baseline_hide_free_form_values_and_unrelated_data(self):
        local_name = "private-theme-082"
        shared_name = "other-private-theme-734"
        self.save(self.local, {"theme_dark": local_name, "agents": {"server": "private-local-secret"}})
        self.save(self.shared, {"theme_dark": shared_name, "runtime": ["private-shared-secret"]})
        conflict = self.sync(status=1)
        applied = self.sync("--apply", "--prefer-local", "/theme_dark")
        state = self.state.read_text(encoding="utf-8")
        for text in (conflict.stdout, applied.stdout, state):
            for secret in (local_name, shared_name, "private-local-secret", "private-shared-secret", str(self.root)):
                self.assertNotIn(secret, text)
        self.assertIn("<custom value hidden>", conflict.stdout)
        self.assertEqual(self.load(self.shared)["theme_dark"], local_name)
        self.assertNotIn("agents", self.load(self.shared))
        self.assertEqual(set(self.load(self.state)["digests"]), {"/theme_dark"})

    def test_invalid_json_and_unsupported_shapes_never_get_rewritten(self):
        for raw in (
            b'{"private-key-value":', b'{"dup": 1, "dup": 2}', b'[]', b'{"number": NaN}',
            b'{"number": 1e400}', b'\xff', b'{"cursor": ["secret-payload"]}',
            b'{"font_size": true}', b'{"surface_tab_width": -1}',
            b'{"widgets": [{"id": "run", "command": "secret-payload"}]}',
            b'{"git": {"external_editor": "/private/secret-payload"}}',
        ):
            with self.subTest(raw=raw):
                self.local.write_bytes(raw)
                old = self.records(self.shared, self.local)
                error = self.sync("--apply", status=2)
                self.assertNotIn("secret-payload", error.stderr)
                self.assertNotIn("private-key-value", error.stderr)
                self.assertEqual(self.records(self.shared, self.local), old)
                self.assertFalse(self.state.parent.exists())

    def test_invalid_baseline_and_baseline_for_another_pair_are_refused(self):
        self.sync("--apply")
        baseline = self.load(self.state)
        alternate = self.root / "alternate.json"
        self.save(alternate, {})
        error = self.sync("--apply", paths=[*self.args, "--local", str(alternate)], status=2)
        self.assertIn("different shared/local file pair", error.stderr)
        for invalid in (
            {**baseline, "version": True}, {**baseline, "extra": "sensitive-state"},
            {**baseline, "digests": {"/token": "f" * 64}}, {**baseline, "digests": {"/theme_dark": "sensitive-state"}},
        ):
            with self.subTest(invalid=invalid):
                self.save(self.state, invalid)
                before = self.records(self.shared, self.local, self.state)
                error = self.sync("--apply", status=2)
                self.assertNotIn("sensitive-state", error.stderr)
                self.assertEqual(self.records(self.shared, self.local, self.state), before)
        self.save(self.state, baseline)
        self.state.chmod(0o644)
        self.assertIn("0600", self.sync("--apply", status=2).stderr)
        self.assertEqual(stat.S_IMODE(self.state.stat().st_mode), 0o644)

    def test_unknown_links_nonregular_files_and_path_aliases_are_refused(self):
        other = self.root / "private.json"
        self.save(other, {"theme_dark": "other"})
        snapshots = self.records(self.shared, other)
        for kind in ("symlink", "hardlink", "fifo"):
            with self.subTest(kind=kind):
                if kind == "symlink":
                    self.local.symlink_to(other)
                elif kind == "hardlink":
                    self.local.hardlink_to(other)
                else:
                    os.mkfifo(self.local)
                self.sync("--apply", status=2)
                self.local.unlink()
                self.assertEqual(self.records(self.shared, other), snapshots)
                self.assertFalse(self.state.exists())
        self.state.parent.mkdir(parents=True)
        self.state.symlink_to(self.shared)
        self.sync("--apply", status=2)
        self.assertTrue(self.state.is_symlink())
        self.sync("--apply", paths=[*self.args, "--state", str(self.shared)], status=2)

    def test_noncooperating_save_during_staging_is_not_overwritten(self):
        self.save(self.shared, {"copy_on_select": True})
        self.sync("--apply")
        self.save(self.shared, {"copy_on_select": False})
        shared_and_base = self.records(self.shared, self.state)
        real_fsync = os.fsync
        fired = False

        def save_during_stage(fd):
            nonlocal fired
            if not fired:
                self.save(self.local, {"copy_on_select": True, "runtime": "arrived during sync"})
                fired = True
            return real_fsync(fd)

        stderr = io.StringIO()
        with patch.object(ENGINE.os, "fsync", side_effect=save_during_stage), redirect_stderr(stderr):
            self.assertEqual(ENGINE.main([*self.args, "--apply"]), 2)
        self.assertIn("local: changed since planning", stderr.getvalue())
        self.assertTrue(fired)
        self.assertEqual(self.load(self.local), {"copy_on_select": True, "runtime": "arrived during sync"})
        self.assertEqual(self.records(self.shared, self.state), shared_and_base)
        for directory in (self.shared.parent, self.local.parent, self.state.parent):
            self.assertEqual(list(directory.glob(".tern-config-sync-*.tmp")), [])

    def test_change_between_replacements_keeps_baseline_unadvanced(self):
        self.save(self.shared, {"copy_on_select": True})
        self.sync("--apply")
        self.save(self.shared, {"copy_on_select": True, "theme_dark": "monokai-chat"})
        self.save(self.local, {"copy_on_select": False})
        baseline = self.records(self.state)
        real_replace = os.replace
        fresh_shared = {"copy_on_select": True, "theme_dark": "monokai-chat", "runtime": "fresh"}

        def change_shared_after_first_replace(*args, **kwargs):
            real_replace(*args, **kwargs)
            self.save(self.shared, fresh_shared)

        stderr = io.StringIO()
        with patch.object(ENGINE.os, "replace", side_effect=change_shared_after_first_replace) as replace:
            with redirect_stderr(stderr):
                self.assertEqual(ENGINE.main([*self.args, "--apply"]), 2)
        replace.assert_called_once()
        self.assertIn("stopped after replacing local: shared: changed since planning", stderr.getvalue())
        self.assertEqual(self.records(self.state), baseline)
        self.assertEqual(self.load(self.shared), fresh_shared)
        self.assertEqual(self.load(self.local), {"copy_on_select": False, "theme_dark": "monokai-chat"})
        self.sync("--apply")
        self.assertEqual(self.load(self.shared), {**fresh_shared, "copy_on_select": False})

    def test_concurrent_apply_cannot_take_same_directory_lock(self):
        self.save(self.shared, {"copy_on_select": True})
        self.sync("--apply")
        self.save(self.local, {"copy_on_select": False})
        before = self.records(self.shared, self.local, self.state)
        fd = os.open(self.shared.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.sync()  # Preview neither needs nor creates locks.
            self.assertIn("another sync", self.sync("--apply", status=2).stderr)
            self.assertEqual(self.records(self.shared, self.local, self.state), before)
        finally:
            os.close(fd)
        self.sync("--apply")
        self.assertEqual(self.load(self.shared), {"copy_on_select": False})

    def test_repo_default_shared_path_works_outside_checkout(self):
        result = self.sync(paths=["--local", str(self.local), "--state", str(self.state)])
        self.assertIn("seed missing settings", result.stdout)
        self.assertFalse(self.local.exists())
        self.assertFalse(self.state.exists())


if __name__ == "__main__":
    unittest.main()
