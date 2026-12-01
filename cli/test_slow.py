"""Tests for slow. Run: python3 -m unittest discover -s cli"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import slow  # noqa: E402

SLOW = str(Path(__file__).parent / "slow.py")


def task(owns, depends="none", sensor="true", misses=()):
    text = (f"Outcome: A person can see the change.\nOwns: {owns}\nLeave alone: the API.\n"
            f"Sensor: {sensor}\nLands: branch\nDepends on: {depends}\n")
    t = slow.parse_task(text + "".join(f"Miss: {m}\n" for m in misses))
    return t


class Rules(unittest.TestCase):
    """Same cases as board/rules.test.js, so the board and the CLI agree."""

    def test_overlap(self):
        self.assertTrue(slow.paths_overlap("src/api", "src/api/routes.py"))
        self.assertFalse(slow.paths_overlap("src/api", "src/api2"))
        self.assertFalse(slow.paths_overlap("src/api", "posts/note.md"))

    def sample(self):
        return {"api-fix": task("src/api"), "post-draft": task("posts/note.md"),
                "api-follow-up": task("src/api", "Api fix")}

    def test_start_and_wait(self):
        r = slow.plan(self.sample(), {})
        self.assertEqual([k for k, _ in r["start"]], ["api-fix", "post-draft"])
        self.assertEqual(r["waiting"][0][0], "api-follow-up")
        self.assertEqual(r["blocked"], [])

    def test_accept_unblocks(self):
        r = slow.plan(self.sample(), {"api-fix": {"status": "accepted"}})
        self.assertEqual([k for k, _ in r["start"]], ["post-draft", "api-follow-up"])

    def test_accepted_but_not_merged_waits(self):
        r = slow.plan(self.sample(), {"api-fix": {"status": "accepted"}}, merged=lambda k: False)
        self.assertIn("not in HEAD", dict(r["waiting"])["api-follow-up"])

    def test_shared_path_blocks_both(self):
        r = slow.plan({"api-fix": task("src/api"), "other-api": task("src/api/routes.py")},
                      {"api-fix": {"status": "running"}})
        self.assertEqual(len(r["blocked"]), 2)
        self.assertEqual(r["start"], [])

    def test_cycle(self):
        r = slow.plan({"api-fix": task("src/api", "Loop"), "loop": task("docs", "Api fix")}, {})
        self.assertTrue(any("loops" in why for _, why in r["blocked"]))

    def test_no_sensor(self):
        r = slow.plan({"spec": task("src/api", sensor="")}, {})
        self.assertEqual(r["start"], [])
        self.assertIn("sensor", r["blocked"][0][1])

    def test_two_misses_block(self):
        r = slow.plan({"a": task("src", misses=["one", "two"])}, {})
        self.assertIn("Returned twice", r["blocked"][0][1])

    def test_parse_multiline_owns(self):
        t = slow.parse_task("Outcome: x\nOwns: src/a\n  src/b\nSensor: make test\n")
        self.assertEqual(slow.owns_of(t), ["src/a", "src/b"])

    def test_outside_owns(self):
        t = task("src/api, README.md")
        self.assertEqual(slow.outside_owns(t, ["src/api/x.py", "README.md", "src/other.py"]), ["src/other.py"])


def sh(cmd, cwd, env=None):
    out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    if out.returncode != 0:
        raise AssertionError(f"{cmd} failed:\n{out.stdout}\n{out.stderr}")
    return out.stdout


class EndToEnd(unittest.TestCase):
    """A fake `claude` on PATH writes a file and stops. Exercises run, worker, sensor, show, return, accept."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="slow-test-"))
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        sh(["git", "init", "-q", "-b", "main"], self.repo)
        sh(["git", "config", "user.email", "t@example.com"], self.repo)
        sh(["git", "config", "user.name", "t"], self.repo)
        (self.repo / "README.md").write_text("hello\n")
        d = self.repo / "tasks" / "greet"
        d.mkdir(parents=True)
        (d / "TASK.md").write_text(
            "Outcome: src/greet.txt says hi.\nOwns: src/greet.txt\nLeave alone: README.md\n"
            "Sensor: grep -q hi src/greet.txt\nLands: branch slow/greet\nDepends on: none\n")
        d2 = self.repo / "tasks" / "after"
        d2.mkdir()
        (d2 / "TASK.md").write_text(
            "Outcome: done.\nOwns: src/after.txt\nLeave alone: none\nSensor: true\nLands: branch\nDepends on: greet\n")
        sh(["git", "add", "-A"], self.repo)
        sh(["git", "commit", "-q", "-m", "init"], self.repo)
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        fake = bin_dir / "claude"
        fake.write_text("#!/bin/sh\nmkdir -p src && echo \"${FAKE_TEXT:-hi}\" > src/greet.txt\n"
                        "echo '{\"result\": \"Outcome: wrote it\", \"total_cost_usd\": 0.01}'\n")
        fake.chmod(0o755)
        self.env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}",
                    "TELEGRAM_TOKEN": "", "SLOW_NOTIFY_ENV": ""}

    def slow(self, *args, env=None):
        return sh([sys.executable, SLOW, "--pack", str(self.repo), *args], self.repo, env or self.env)

    def wait_for(self, key, statuses=("review", "failed")):
        for _ in range(100):
            state = json.loads((self.repo / ".slow" / "state.json").read_text())
            if state[key]["status"] in statuses:
                return state[key]
            time.sleep(0.1)
        raise AssertionError((self.repo / ".slow" / key / "worker.log").read_text())

    def test_full_loop(self):
        self.assertIn("greet", self.slow("plan").split("Waiting")[0])
        self.slow("run")
        s = self.wait_for("greet")
        self.assertEqual(s["status"], "review", (self.repo / ".slow/greet/worker.log").read_text())
        self.assertIn("src/greet.txt", self.slow("show", "greet"))
        self.assertIn(".slow/", (self.repo / ".git/info/exclude").read_text())

        self.slow("return", "greet", "Say hello too.")
        self.assertIn("Miss: Say hello too.", (self.repo / "tasks/greet/TASK.md").read_text())
        self.slow("run", "greet")
        self.wait_for("greet")

        out = self.slow("accept", "greet", "--merge")
        self.assertIn("after", out)
        self.assertEqual((self.repo / "src/greet.txt").read_text().strip(), "hi")
        self.assertIn("1 accepted", self.slow("stats"))

    def test_failed_sensor(self):
        env = {**self.env, "FAKE_TEXT": "nope", "SLOW_SENSOR_TRIES": "1"}
        self.slow("run", env=env)
        s = self.wait_for("greet")
        self.assertEqual(s["status"], "failed")
        with self.assertRaises(AssertionError):
            self.slow("accept", "greet")


if __name__ == "__main__":
    unittest.main()
