"""Installer for the pinned agent-readiness skill. No network: uses --from."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

INSTALL = Path(__file__).resolve().parents[1] / "skills" / "readiness" / "install.sh"
FROM = Path("/tmp/cookbook/software-factory/agent-readiness/skill/agent-readiness")


def run(args, **kwargs):
    return subprocess.run([str(INSTALL), *args], capture_output=True, text=True, **kwargs)


class Install(unittest.TestCase):
    def test_print_pin(self):
        got = run(["--print-pin"])
        self.assertEqual(got.returncode, 0, got.stderr)
        commit, version = got.stdout.split()
        self.assertEqual(len(commit), 40)
        self.assertEqual(version, "0.3.0")

    def test_missing_repo(self):
        got = run(["/tmp/slow-readiness-does-not-exist"])
        self.assertEqual(got.returncode, 2)

    @unittest.skipUnless(FROM.is_dir(), "pinned skill tree is not at /tmp/cookbook")
    def test_copy_and_refuse_twice(self):
        with tempfile.TemporaryDirectory() as raw:
            repo = Path(raw) / "repo"
            repo.mkdir()
            subprocess.check_call(["git", "init", "-q", str(repo)])
            first = run(["--from", str(FROM), str(repo)])
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertIn("0.3.0", first.stdout)
            skill = repo / ".agents" / "skills" / "agent-readiness" / "SKILL.md"
            self.assertTrue(skill.is_file())
            link = repo / ".claude" / "skills" / "agent-readiness"
            self.assertTrue(link.is_symlink())
            self.assertTrue((link.resolve() / "SKILL.md").is_file())
            self.assertTrue(os.access(repo / ".agents/skills/agent-readiness/scripts/readiness", os.X_OK))
            # A repo that is not slow-part does not get the bridge skill.
            self.assertFalse((repo / ".agents" / "skills" / "readiness").exists())
            bridge = repo / "skills" / "readiness"
            bridge.mkdir(parents=True)
            (bridge / "SKILL.md").write_text("---\nname: readiness\n---\n")
            linked = run(["--force", "--from", str(FROM), str(repo)])
            self.assertEqual(linked.returncode, 0, linked.stderr)
            self.assertEqual((repo / ".cursor" / "skills" / "readiness").resolve(), bridge.resolve())
            second = run(["--from", str(FROM), str(repo)])
            self.assertEqual(second.returncode, 3)
            forced = run(["--force", "--from", str(FROM), str(repo)])
            self.assertEqual(forced.returncode, 0, forced.stderr)
