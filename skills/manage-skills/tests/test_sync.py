import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from argparse import Namespace
from unittest.mock import patch

script = Path(__file__).resolve().parents[1] / "scripts/agent-sync.py"
spec = importlib.util.spec_from_file_location("sync", script)
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)
ENTRY = dict(skillFolderHash="abc", source="org/tools", sourceType="github", commit="a" * 40,
             skillPath="skills/demo/SKILL.md")


class SyncTests(unittest.TestCase):
    def test_pins(self):
        self.assertEqual(sync.pinned("demo", ENTRY),
                         f"https://github.com/org/tools/tree/{'a' * 40}/skills/demo")
        for field, value in [("source", "https://other/repo"), ("commit", "main"),
                             ("skillPath", "../SKILL.md")]:
            with self.assertRaises(ValueError):
                sync.pinned("demo", {**ENTRY, field: value})

    def test_hidden_source_directory(self):
        entry = dict(ENTRY, skillPath=".agents/skills/demo/SKILL.md")
        self.assertTrue(sync.pinned("demo", entry).endswith("/.agents/skills/demo"))
        for path in ("./demo/SKILL.md", ".agents/../SKILL.md", "a//SKILL.md"):
            with self.assertRaises(ValueError):
                sync.pinned("demo", dict(entry, skillPath=path))

    def test_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp) / machine / sync.LOCK.name for machine in ("a", "b")]
            locks = {p: sync.read(p) for p in paths}
            args = Namespace(command="add", repo="org/tools", skill="demo")
            with patch.object(sync, "resolve", return_value=ENTRY) as resolve:
                sync.change(args, locks)
                resolve.assert_called_once()
            self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())
            args.command = "update"
            with patch.object(sync, "resolve", return_value={**ENTRY, "commit": "b" * 40}):
                sync.change(args, locks)
            self.assertEqual(sync.read(paths[0])["skills"]["demo"], ENTRY)
            args.command = "remove"
            sync.change(args, {paths[0]: locks[paths[0]]})
            self.assertEqual(sync.read(paths[0])["skills"], {})
            self.assertEqual(sync.read(paths[1])["skills"]["demo"], ENTRY)

    def test_existing_untracked_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            (home / ".agents/skills/demo").mkdir(parents=True)
            self.assertEqual(sync.state(home, "demo", ENTRY, ["codex"]), "conflict")

    def test_provider_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            folder = home / ".agents/skills/demo"
            folder.mkdir(parents=True)
            (folder / "SKILL.md").touch()
            (home / sync.LOCK).write_text(json.dumps({"version": 3, "skills": {"demo": ENTRY}}))
            for agent in ("antigravity", "claude-code"):
                target = home / sync.PROVIDERS[agent] / "demo"
                target.parent.mkdir(parents=True)
                self.assertEqual(sync.state(home, "demo", ENTRY, [agent]), "missing")
                target.symlink_to(folder)
                self.assertEqual(sync.state(home, "demo", ENTRY, [agent]), "current")
                target.unlink()
                target.mkdir()
                (target / "SKILL.md").touch()
                self.assertEqual(sync.state(home, "demo", ENTRY, [agent]), "conflict")

    def test_upstream_compares_only_skill_subtree(self):
        def snapshot(sha):
            return {"skills/demo": sha, "skills/demo/SKILL.md": "file"}

        for head, expected in [(None, "unknown"), ({}, "missing upstream"),
                               (snapshot("old"), "current"), (snapshot("new"), "changed")]:
            with patch.object(sync, "tree", side_effect=[head, snapshot("old")]):
                self.assertEqual(sync.upstream(ENTRY), expected)
