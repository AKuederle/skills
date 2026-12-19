import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_sync import sync


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        self.enterContext(patch.dict(os.environ, HOME=tmp.name, GIT_CONFIG_NOSYSTEM="1"))
        self.enterContext(patch.object(sync, "ROOT", Path.cwd() / "client"))
        git = sync.git
        git("init", "-q", "-b", "main", "origin")
        git("-C", "origin", "config", "user.name", "Test")
        git("-C", "origin", "config", "user.email", "test@example.org")
        Path("origin/config.toml").write_text('[machines.dev]\nagents=["codex"]\n')
        directory = Path("origin/machines/dev")
        directory.mkdir(parents=True)
        (directory / sync.LOCK.name).write_text('{"skills":{},"version":3}')
        git("-C", "origin", "add", ".")
        git("-C", "origin", "commit", "-qm", "seed")
        git("clone", "-q", "origin", "client")
        os.chdir("client")
        sync.select("dev")

    def cli(self, *args):
        with patch.object(sync.sys, "argv", ["agent-sync", *args]):
            sync.main()

    def test_registration_is_not_activation(self):
        self.cli("profile", "register", "new", "--inherit", "dev")
        self.assertEqual(sync.active(), "dev")
        self.assertEqual(sync.selection(sync.profiles(), "new")[1]["skills"], {})
        self.assertNotIn(".local.toml", sync.git("status", "--porcelain"))
        with self.assertRaises(ValueError):
            self.cli("sync")

    def test_missing_and_invalid_profile(self):
        sync.LOCAL.unlink()
        with self.assertRaises(ValueError):
            self.cli("sync", "--no-pull")
        sync.select("unknown")
        with self.assertRaises(ValueError):
            self.cli("sync", "--no-pull")

    def test_busy_branch_and_outgoing_commit(self):
        with sync.exclusive(), self.assertRaises(ValueError):
            self.cli("sync")
        sync.git("switch", "-qc", "feature")
        with self.assertRaises(ValueError):
            self.cli("sync", "--no-pull")
        sync.git("switch", "-q", "main")
        sync.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "-qm", "local", "--allow-empty")
        with self.assertRaises(ValueError):
            self.cli("sync")

    def test_pull_precedes_profile_resolution(self):
        Path("../origin/config.toml").write_text('[machines.other]\nagents=["codex"]\n')
        sync.git("-C", "../origin", "commit", "-qam", "rename")
        self.cli("sync", "--no-pull")
        with self.assertRaisesRegex(ValueError, "Unknown profile"):
            self.cli("sync")

    def test_failed_pull_never_installs(self):
        sync.git("remote", "set-url", "origin", "../missing")
        with patch.object(sync, "inspect_profile") as inspect:
            with self.assertRaises(sync.subprocess.CalledProcessError):
                self.cli("sync")
            inspect.assert_not_called()

    def test_import_only_explicit_verified_metadata(self):
        import json
        from test_sync import ENTRY
        lock = Path.home() / sync.LOCK
        directory = lock.parent / "skills/demo"
        directory.mkdir(parents=True)
        (directory / "SKILL.md").touch()
        entry = dict(ENTRY, skillFolderHash="f" * 40, sourceUrl="untrusted")
        lock.write_text(json.dumps({"version": 3, "skills": {"demo": entry, "legacy": {}}}))
        path, before = sync.selection(sync.profiles(), "dev")
        self.cli("import")
        self.assertEqual(sync.read(path), before)
        self.cli("import", "--apply")
        imported = sync.read(path)["skills"]
        self.assertEqual(list(imported), ["demo"])
        self.assertEqual(imported["demo"]["sourceUrl"], "https://github.com/org/tools.git")
