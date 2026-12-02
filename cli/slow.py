#!/usr/bin/env python3
"""slow: run the task pack the board writes.

One writer per task, each in its own git worktree, each held by its sensor.
You stay at the gate: show, accept, return.

Python 3.9+, standard library only. Needs git and the `claude` CLI.
"""
import argparse
import fcntl
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path

FIELDS = ["Outcome", "Owns", "Leave alone", "Sensor", "Lands", "Depends on", "Title", "Gate"]
GATES = {
    "me": "you look, then `slow accept`",
    "pr": "a passing task opens its own PR; you merge",
    "auto": "a passing task opens its PR and squash-merges once every CI check is green",
}
NONE = {"", "none", "no", "n/a", "-"}
IN_FLIGHT = {"running", "review", "failed"}
SELF = Path(__file__).resolve()
DEFAULT_ARGS = "--permission-mode auto"
DENY = [
    "Bash(git push:*)", "Bash(git merge:*)", "Bash(git rebase:*)", "Bash(git reset --hard:*)",
    "Bash(git commit:*)", "Bash(gh pr:*)", "Bash(gh release:*)", "Bash(rm -rf:*)",
]
STALL_MAX = int(os.environ.get("SLOW_STALL_MAX", "24"))  # stalls in a row before --watch gives up
REVIEW_SCHEMA = {
    "type": "object",
    "required": ["findings", "sensor_gap"],
    "properties": {"sensor_gap": {"type": "string"}, "findings": {"type": "array", "items": {
        "type": "object", "required": ["severity", "file", "problem", "fix"],
        "properties": {"severity": {"enum": ["must", "should", "nice"]}, "file": {"type": "string"},
                       "problem": {"type": "string"}, "fix": {"type": "string"}},
    }}},
}


# ---------- task files ----------

def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", str(name).lower()).strip("-") or "task"


def split_list(value):
    return [p.strip() for p in re.split(r"[\n,]", value or "") if p.strip()]


def norm_path(value):
    return str(value).replace("\\", "/").removeprefix("./").rstrip("/")


def paths_overlap(a, b):
    a, b = norm_path(a), norm_path(b)
    if not a or not b:
        return False
    return a == b or b.startswith(a + "/") or a.startswith(b + "/")


def shared_paths(left, right):
    return sorted({norm_path(l) for l in left for r in right if paths_overlap(l, r)})


def parse_task(text):
    """Field: value lines. A line that starts with no field continues the last one."""
    task = {f: "" for f in FIELDS}
    task["misses"] = []
    current = None
    for line in text.splitlines():
        head, sep, rest = line.partition(":")
        if sep and head.strip() in FIELDS:
            current = head.strip()
            task[current] = rest.strip()
        elif sep and head.strip() == "Miss":
            task["misses"].append(rest.strip())
            current = None
        elif not line.strip():
            current = None
        elif current:
            task[current] = (task[current] + "\n" + line.strip()).strip()
    return task


def deps_of(task):
    return [slug(d) for d in split_list(task["Depends on"]) if d.lower() not in NONE]


def gate_of(task):
    return (task.get("Gate") or "me").strip().lower() or "me"


def title_of(task, key):
    return task.get("Title", "").strip() or f"{key}: {task['Outcome'][:60]}"


def owns_of(task):
    return [norm_path(p) for p in split_list(task["Owns"]) if norm_path(p)]


# ---------- pack, state, git ----------

class Pack:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.tasks_dir = self.root / "tasks"
        if not self.tasks_dir.is_dir():
            sys.exit(f"slow: no tasks/ folder in {self.root}. Unzip the board pack here, or pass --pack.")
        self.dir = self.root / ".slow"
        self.dir.mkdir(exist_ok=True)
        self.state_file = self.dir / "state.json"
        out = git(self.root, "rev-parse", "--show-toplevel", check=False)
        if out.returncode != 0:
            sys.exit(f"slow: {self.root} is not inside a git repo.")
        self.repo = Path(out.stdout.strip()).resolve()
        self._exclude(".slow/")

    def _exclude(self, pattern):
        common = git(self.repo, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()
        exclude = Path(common) / "info" / "exclude"
        exclude.parent.mkdir(exist_ok=True)
        lines = exclude.read_text().splitlines() if exclude.exists() else []
        if pattern not in lines:
            with open(exclude, "a") as f:
                f.write(("\n" if lines and lines[-1] else "") + pattern + "\n")

    def tasks(self):
        found = {}
        for path in sorted(self.tasks_dir.glob("*/TASK.md")):
            task = parse_task(path.read_text())
            task["slug"] = path.parent.name
            task["path"] = path
            found[task["slug"]] = task
        return found

    def task(self, name):
        tasks = self.tasks()
        key = slug(name)
        if key not in tasks:
            sys.exit(f"slow: no task '{name}'. Known: {', '.join(tasks) or 'none'}.")
        return tasks[key]

    def task_dir(self, key):
        d = self.dir / key
        d.mkdir(exist_ok=True)
        return d

    def worktree(self, key):
        return self.repo.parent / f"{self.repo.name}.slow" / key

    @contextmanager
    def state(self):
        with open(self.dir / "state.lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            data = json.loads(self.state_file.read_text()) if self.state_file.exists() else {}
            yield data
            tmp = self.state_file.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, indent=2))
            tmp.replace(self.state_file)

    def read_state(self):
        return json.loads(self.state_file.read_text()) if self.state_file.exists() else {}

    def event(self, kind, key, note=""):
        line = json.dumps({"t": int(time.time()), "event": kind, "task": key, "note": note})
        with open(self.dir / "events.jsonl", "a") as f:
            f.write(line + "\n")


def git(cwd, *args, check=True):
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and out.returncode != 0:
        sys.exit(f"slow: git {' '.join(args)} failed:\n{out.stderr.strip()}")
    return out


def status_of(state, key):
    return state.get(key, {}).get("status", "draft")


# ---------- planning (same rules as board/rules.js) ----------

def find_cycles(tasks):
    cyclic, seen, stack = set(), set(), []

    def walk(key):
        if key in stack:
            cyclic.update(stack[stack.index(key):])
            return
        if key in seen or key not in tasks:
            return
        stack.append(key)
        for dep in deps_of(tasks[key]):
            walk(dep)
        stack.pop()
        seen.add(key)

    for key in tasks:
        walk(key)
    return cyclic


def reaches(tasks, start, target):
    pile, seen = [start], set()
    while pile:
        key = pile.pop()
        if key in seen or key not in tasks:
            continue
        seen.add(key)
        for dep in deps_of(tasks[key]):
            if dep == target:
                return True
            pile.append(dep)
    return False


def plan(tasks, state, merged=lambda key: True):
    """Sort tasks into start, waiting, blocked, in flight and accepted.

    merged(key) says whether an accepted task's branch is already in HEAD.
    """
    out = {"start": [], "waiting": [], "blocked": [], "flight": [], "accepted": []}
    blocked = {}
    cyclic = find_cycles(tasks)

    def block(key, reason):
        blocked.setdefault(key, []).append(reason)

    for key, task in tasks.items():
        status = status_of(state, key)
        if status == "accepted":
            out["accepted"].append((key, ""))
            continue
        if status in IN_FLIGHT:
            out["flight"].append((key, status))
        if key in cyclic:
            block(key, "Depends on loops back. A task graph has to end.")
        for dep in deps_of(task):
            if dep not in tasks:
                block(key, f"Depends on a missing task: {dep}.")
        if not split_list(task["Sensor"]):
            block(key, "No sensor. This file is a spec until the check has a command.")
        if not owns_of(task):
            block(key, "Owns is empty. Name the files, or the draft.")
        if gate_of(task) not in GATES:
            block(key, f"Gate must be one of {', '.join(GATES)}.")
        if len(task["misses"]) >= 2 and status == "draft":
            block(key, "Returned twice. Rewrite TASK.md, then `slow reset " + key + "`.")

    keys = list(tasks)
    for i, left in enumerate(keys):
        for right in keys[i + 1:]:
            if "accepted" in (status_of(state, left), status_of(state, right)):
                continue
            shared = shared_paths(owns_of(tasks[left]), owns_of(tasks[right]))
            if not shared or reaches(tasks, left, right) or reaches(tasks, right, left):
                continue
            reason = f"Both {left} and {right} own {shared[0]}. Set Depends on so one waits."
            block(left, reason)
            block(right, reason)

    for key, reasons in blocked.items():
        out["blocked"].append((key, " ".join(dict.fromkeys(reasons))))

    for key, task in tasks.items():
        if status_of(state, key) != "draft" or key in blocked:
            continue
        unmet = [d for d in deps_of(task) if status_of(state, d) != "accepted"]
        if unmet:
            out["waiting"].append((key, "Waits until " + ", ".join(unmet) + " is accepted."))
            continue
        unmerged = [d for d in deps_of(task) if not merged(d)]
        if unmerged:
            out["waiting"].append((key, "Accepted but not in HEAD yet: " + ", ".join(unmerged)
                                   + ". Merge its PR, pull, then `slow sync --run`."))
            continue
        clash = next((o for o in tasks if o != key and status_of(state, o) in IN_FLIGHT
                      and shared_paths(owns_of(task), owns_of(tasks[o]))), None)
        if clash:
            out["waiting"].append((key, f"Waits. {clash} still holds a shared path."))
            continue
        out["start"].append((key, ""))
    return out


def merged_check(pack):
    """An accepted task counts as merged when its branch, or its PR's merge commit, is in HEAD.
    Squash and rebase merges never put the branch itself in HEAD."""
    def in_head(rev):
        return git(pack.repo, "merge-base", "--is-ancestor", rev, "HEAD", check=False).returncode == 0

    def merged(key):
        s = pack.read_state().get(key, {})
        if not s.get("branch"):
            return True
        if s.get("pr") and not s.get("merged"):
            return False  # PR still open: run `slow sync` after the merge
        if s.get("merge_commit") and in_head(s["merge_commit"]):
            return True
        return in_head(s["branch"])
    return merged


# ---------- sensor, owns, notify ----------

def run_sensor(task, cwd, timeout):
    cmd = task["Sensor"].strip()
    try:
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        out = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
        text, code = (out.stdout + out.stderr), out.returncode
    except subprocess.TimeoutExpired:
        text, code = f"Timed out after {timeout}s.", 124
    tail = "\n".join(text.rstrip().splitlines()[-40:])
    return code, f"$ {cmd}\n{tail}\n(exit {code})"


def changed_files(cwd, base):
    out = git(cwd, "diff", "--name-only", base, check=False).stdout.split()
    out += git(cwd, "ls-files", "--others", "--exclude-standard", check=False).stdout.split()
    return sorted(set(out))


def outside_owns(task, files):
    owns = owns_of(task)
    return [f for f in files if not any(paths_overlap(o, f) and len(norm_path(f)) >= len(o) for o in owns)]


def load_env_file(path):
    env = {}
    if path and Path(path).expanduser().is_file():
        for line in Path(path).expanduser().read_text().splitlines():
            k, sep, v = line.strip().partition("=")
            if sep and not k.startswith("#"):
                env[k.removeprefix("export ").strip()] = v.strip().strip("'\"")
    return env


def notify(text):
    env = {**load_env_file(os.environ.get("SLOW_NOTIFY_ENV")), **os.environ}
    token, chat = env.get("TELEGRAM_TOKEN"), env.get("TELEGRAM_CHAT_ID")
    if token and chat:
        try:
            req = urllib.request.Request(
                f"https://api.telegram.org/bot{token}/sendMessage",
                data=json.dumps({"chat_id": chat, "text": text[:4000]}).encode(),
                headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=15)
            return
        except Exception as e:  # a lost ping must never lose the result
            print(f"slow: Telegram failed: {e}", file=sys.stderr)
    if shutil.which("notify-send"):
        subprocess.run(["notify-send", "slow", text[:300]], check=False, capture_output=True)


# ---------- commands ----------

def cmd_plan(pack, args):
    tasks, state = pack.tasks(), pack.read_state()
    result = plan(tasks, state, merged_check(pack))
    titles = [("start", "Start now"), ("flight", "In flight"), ("waiting", "Waiting"),
              ("blocked", "Blocked"), ("accepted", "Accepted")]
    for key, title in titles:
        print(f"{title}:")
        rows = result[key] or [("-", "")]
        for name, note in rows:
            print(f"  {name}" + (f"  {note}" if note else ""))
    return result


def cmd_status(pack, args):
    tasks, state = pack.tasks(), pack.read_state()
    if not tasks:
        print("No tasks.")
    for key in tasks:
        s = state.get(key, {})
        line = f"{key:28} {s.get('status', 'draft'):9}"
        if s.get("sensor_exit") is not None:
            line += f" sensor exit {s['sensor_exit']}"
        if s.get("outside_owns"):
            line += f"  outside Owns: {', '.join(s['outside_owns'])}"
        if s.get("open_findings"):
            line += f"  reviewer {s['open_findings']} open"
        if s.get("stalled"):
            line += f"  stalled: {s['stalled'][:60]}"
        if s.get("misses"):
            line += f"  returns {s['misses']}"
        if s.get("pr"):
            line += f"  {'merged' if s.get('merged') else 'PR'} {s['pr']}"
        print(line)


def cmd_run(pack, args):
    tasks, state = pack.tasks(), pack.read_state()
    result = plan(tasks, state, merged_check(pack))
    if args.task:
        wanted = [slug(t) for t in args.task]
        startable = [k for k, _ in result["start"]]
        for key in wanted:
            if key not in startable:
                sys.exit(f"slow: {key} cannot start now. Run `slow plan` to see why.")
        todo = wanted
    else:
        room = max(0, args.max - sum(1 for k in tasks if status_of(state, k) == "running"))
        todo = [k for k, _ in result["start"]
                if not getattr(args, "tick", False) or state.get(k, {}).get("stalls", 0) < STALL_MAX][:room]
    if not todo and not getattr(args, "watch", False) and not getattr(args, "tick", False):
        print("Nothing to start. Run `slow plan` to see why.")
    for key in todo:
        if args.dry_run:
            print(f"would start {key} in {pack.worktree(key)}")
            continue
        start_task(pack, tasks[key], args)
    if getattr(args, "watch", False) and not args.dry_run:
        watch(pack, args)


def watch(pack, args):
    """Keep the pack moving while you are away: start what can start, retry stalls, stop when idle."""
    interval = int(os.environ.get("SLOW_WATCH_INTERVAL", "900"))
    while True:
        state = pack.read_state()
        dead = [k for k, s in state.items() if s.get("status") == "running" and not alive(s.get("pid"))]
        if dead:
            print(f"slow: the worker for {', '.join(dead)} is gone. Read its worker.log, then `slow reset`.")
        busy = [k for k, s in state.items() if (s.get("status") == "running" and k not in dead)
                or (s.get("status") == "draft" and s.get("stalled") and s.get("stalls", 0) < STALL_MAX)]
        if not busy:
            print("slow: nothing running or stalled. Watch stops.")
            return
        print(f"[{time.ctime()}] waiting on {', '.join(busy)}", flush=True)
        time.sleep(interval)
        cmd_run(pack, argparse.Namespace(**{**vars(args), "watch": False, "tick": True}))


def alive(pid):
    if not pid:
        return True  # started before slow recorded pids
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    return True


def start_task(pack, task, args):
    key = task["slug"]
    wt = pack.worktree(key)
    branch = f"slow/{key}"
    prior = pack.read_state().get(key, {})
    if wt.exists():
        base = prior.get("base") or git(wt, "rev-parse", "HEAD").stdout.strip()
    else:
        base = git(pack.repo, "rev-parse", "HEAD").stdout.strip()
        wt.parent.mkdir(parents=True, exist_ok=True)
        exists = git(pack.repo, "rev-parse", "--verify", "--quiet", branch, check=False).returncode == 0
        if exists:
            git(pack.repo, "worktree", "add", str(wt), branch)
        else:
            git(pack.repo, "worktree", "add", "-b", branch, str(wt), base)
    with pack.state() as state:
        s = state.setdefault(key, {})
        base_branch = git(pack.repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        s.update(status="running", branch=branch, worktree=str(wt), base=base,
                 base_branch=s.get("base_branch") or base_branch,
                 started=int(time.time()), sensor_tries=0, sensor_exit=None, outside_owns=[], stalled=None)
    pack.event("start", key)
    log = open(pack.task_dir(key) / "worker.log", "a")
    cmd = [sys.executable, str(SELF), "--pack", str(pack.root), "_worker", key]
    if args.model:
        cmd += ["--model", args.model]
    proc = subprocess.Popen(cmd, cwd=wt, stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True)
    with pack.state() as state:
        state[key]["pid"] = proc.pid
    print(f"started {key}  branch {branch}  worktree {wt}")


def prompt_for(task):
    lines = [
        f"Your task file is {task['path']}. Read it first, then do the task in this directory.",
        "Change only the paths under Owns. Respect Leave alone.",
        "When you believe the task is done, stop. A hook runs the sensor; if it fails you will see the output and keep going.",
        "Do not commit, push, merge, publish, spend money or delete anything outside your worktree. The runner commits for you.",
        "End with three lines: Outcome (one sentence on what a person can now see), Sensor (the command and its result), Doubts (anything the reviewer should check, or none).",
    ]
    if task["misses"]:
        lines.append("This task came back from review. Fix these first: " + " | ".join(task["misses"]))
    return "\n".join(lines)


def review_prompt(task, base):
    return "\n".join([
        f"You review a change another agent made in this directory. Its task file is {task['path']}.",
        f"Read the task file, then `git diff {base} HEAD`, then the code the change connects to.",
        "If the ponytail-review skill is available, use it.",
        "Report only what a senior reviewer would send back: the Outcome not met, wrong logic, an edge case that breaks it,"
        " unsafe behaviour, slow under real load, a Leave alone line broken, or code the task did not need.",
        "Check each finding before you report it: run the code, read the callers. No style notes, no praise.",
        "Severity: must for a bug, unsafe code or the Outcome not met; should for risky code with no test or"
        " code the task did not need; nice for a rare edge case or a small gain. Only must and should go back to the writer.",
        "Do not edit files. If nothing qualifies, return an empty list.",
        "sensor_gap: when you report a must finding, one shell command, exit 0 only when it is fixed, that the"
        " Sensor line could add so this class of miss is caught next time. Otherwise an empty string.",
    ])


def fix_prompt(findings):
    lines = ["A reviewer read your change and sent it back. Fix each finding that is real.",
             "If you judge one wrong, leave the code and say why under Doubts.",
             "Where a test under Owns can catch a finding, add one that fails without your fix.",
             "Stay inside Owns. Then stop: the sensor runs again.",
             "End with the same three lines as before: Outcome, Sensor, Doubts.", "", "Findings:"]
    lines += [f"- {f['file']}: {f['problem']} Fix: {f['fix']}" for f in findings]
    return "\n".join(lines)


def claude(prompt, cwd, model, extra=()):
    """One `claude -p` call. Returns (ok, parsed JSON output, stderr)."""
    cmd = ["claude", "-p", prompt, "--output-format", "json", *extra]
    cmd += shlex.split(os.environ.get("SLOW_CLAUDE_ARGS", DEFAULT_ARGS))
    if model:
        cmd += ["--model", model]
    # Unattended runs need a long-lived token (`claude setup-token`), not the interactive login.
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **load_env_file(os.environ.get("SLOW_CLAUDE_ENV"))}
    print(f"[{time.ctime()}] claude start{' (review)' if '--json-schema' in extra else ''}", flush=True)
    out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    print(f"[{time.ctime()}] claude exit {out.returncode}\n{out.stderr[-2000:]}", flush=True)
    try:
        data = json.loads(out.stdout)
        data = data if isinstance(data, dict) else {"result": out.stdout.strip()}
    except json.JSONDecodeError:
        data = {"result": out.stdout.strip()}
    return out.returncode == 0 and not data.get("is_error"), data, out.stderr


def commit(wt, task, key):
    if git(wt, "status", "--porcelain").stdout.strip():
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", f"{title_of(task, key)}\n\nslow task {key}.", check=False)


def review(task, wt, base, model):
    """A fresh, read-only reader of the committed change. Returns (findings or None if it did not run, cost)."""
    if git(wt, "status", "--porcelain").stdout.strip():
        return None, "", 0  # the commit failed (a pre-commit hook?): the cleanup below would delete the work
    ok, data, err = claude(review_prompt(task, base), wt, model,
                           ["--json-schema", json.dumps(REVIEW_SCHEMA), "--settings", json.dumps({"permissions": {"deny": DENY}}),
                            "--disallowedTools", "Edit", "Write", "MultiEdit", "NotebookEdit"])
    # Read-only by prompt and tool list; the shell could still write, so drop anything it left.
    git(wt, "checkout", "-q", "--", ".", check=False)
    git(wt, "clean", "-qfd", check=False)
    out = (data.get("structured_output") or {}) if ok else {}
    return out.get("findings"), out.get("sensor_gap", "").strip(), data.get("total_cost_usd") or 0


def listing(findings):
    return "\n".join(f"- [{f.get('severity', 'must')}] {f['file']}: {f['problem']} Fix: {f['fix']}" for f in findings)


def blocking(findings):
    return [f for f in findings or [] if f.get("severity") != "nice"]


def cmd_worker(pack, args):
    key = args.key
    task = pack.tasks()[key]
    s = pack.read_state()[key]
    wt, base = Path(s["worktree"]), s["base"]
    d = pack.task_dir(key)
    hook = f"{shlex.quote(sys.executable)} {shlex.quote(str(SELF))} --pack {shlex.quote(str(pack.root))} _hook"
    settings = {
        "permissions": {"deny": DENY},
        "hooks": {
            "PreToolUse": [{"matcher": "Edit|Write|MultiEdit|NotebookEdit",
                            "hooks": [{"type": "command", "command": f"{hook} pre {key}"}]}],
            "Stop": [{"hooks": [{"type": "command", "command": f"{hook} stop {key}", "timeout": 1800}]}],
        },
    }
    (d / "settings.json").write_text(json.dumps(settings, indent=2))
    writer = ["--settings", str(d / "settings.json"), "--add-dir", str(task["path"].parent)]
    head = git(wt, "rev-parse", "HEAD").stdout.strip()
    ok, data, err = claude(prompt_for(task), wt, args.model, writer)
    cost = data.get("total_cost_usd") or 0

    if not ok and not git(wt, "status", "--porcelain").stdout.strip() and \
            git(wt, "rev-parse", "HEAD").stdout.strip() == head:
        # Usage limit, expired login, API down: nothing the writer did, so no miss and no failed sensor.
        reason = (str(data.get("result") or "") or err).strip()[-300:] or "claude exited without output."
        with pack.state() as state:
            stalls = state[key].get("stalls", 0) + 1
            state[key].update(status="draft", stalled=reason, stalls=stalls, finished=int(time.time()))
        pack.event("stalled", key, reason)
        if stalls == 1:  # one message per streak: `--watch` retries a usage limit every few minutes
            notify(f"slow: {key} stalled before any change. Not counted as a miss.\n\n{reason}\n\n"
                   f"`slow run {key}` retries, or `slow run --watch` keeps retrying.")
        return
    (d / "summary.md").write_text(str(data.get("result") or "") or "(no summary)")

    # Writer, sensor, reviewer. One fix round, then whatever the reviewer still finds waits at the gate.
    reviewing = os.environ.get("SLOW_REVIEW", "on") != "off"
    findings, fixed, gap, sent_back = [], False, "", []
    (d / "review.md").unlink(missing_ok=True)
    while True:
        commit(wt, task, key)
        # The final sensor run is the one that counts, whatever the agent said.
        code, sensor = run_sensor(task, wt, args.timeout)
        if code != 0 or not ok or not reviewing:
            break
        findings, new_gap, spent = review(task, wt, base, os.environ.get("SLOW_REVIEW_MODEL") or args.model)
        gap, cost = gap or new_gap, cost + spent  # keep the first: after the fix the reviewer may see no gap
        if not blocking(findings) or fixed:
            break
        fixed, sent_back = True, blocking(findings)
        pack.event("review-fix", key, f"{len(blocking(findings))} finding(s)")
        with pack.state() as state:
            state[key]["sensor_tries"] = 0
        ok, data, err = claude(fix_prompt(blocking(findings)), wt, args.model,
                               writer + (["--resume", data["session_id"]] if data.get("session_id") else []))
        cost += data.get("total_cost_usd") or 0
        if data.get("result"):
            (d / "summary.md").write_text(str(data["result"]))
    if reviewing and ok and code == 0:
        (d / "review.md").write_text(
            "Review did not run. Read the diff yourself.\n" if findings is None else
            listing(findings) or "No open findings.\n")
    notes = ("\n\nSent back to the writer once (check the fix):\n" + listing(sent_back) if sent_back else "") + \
        (f"\n\nSensor gap (the reviewer's proposal, yours to add to TASK.md):\n{gap}\n" if gap else "")
    if notes:
        with open(d / "review.md", "a") as f:
            f.write(notes)
    (d / "sensor.txt").write_text(sensor)
    stray = outside_owns(task, changed_files(wt, base))
    open_findings = None if findings is None else len(blocking(findings))
    ok = code == 0 and not stray and ok
    with pack.state() as state:
        state[key].update(status="review" if ok else "failed", sensor_exit=code, outside_owns=stray,
                          finished=int(time.time()), cost_usd=cost, open_findings=open_findings, stalled=None, stalls=0)
    pack.event("review" if ok else "failed", key, f"sensor {code}")
    verdict = "ready for the gate" if ok else "FAILED"
    gate = gate_of(task)
    after = ""
    clean_review = not reviewing or open_findings == 0
    if ok and gate in ("pr", "auto") and clean_review:
        after = pass_gate(pack, task, gate)
        verdict = after.splitlines()[0]
    elif ok and gate in ("pr", "auto"):
        verdict += f" (Gate {gate} held: the reviewer " + \
            ("did not run)" if open_findings is None else f"left {open_findings} finding(s))")
    msg = f"slow: {key} {verdict}\n\n{task['Outcome']}\n\n{sensor[-1500:]}"
    if stray:
        msg += "\n\nOutside Owns: " + ", ".join(stray)
    if (d / "review.md").exists():
        msg += "\n\nReviewer:\n" + (d / "review.md").read_text()[:1200]
    msg += "\n\n" + ("\n".join(after.splitlines()[1:]) if after else f"slow show {key}")
    notify(msg)


def open_pr(pack, task, s):
    """Push the task branch and open a PR against the branch the task started from. Returns its URL."""
    key = task["slug"]
    git(pack.repo, "push", "-q", "-u", "origin", s["branch"])
    base = s.get("base_branch") or git(pack.repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    sensor = (pack.dir / key / "sensor.txt").read_text() if (pack.dir / key / "sensor.txt").exists() else ""
    body = (f"{task['Outcome']}\n\nSensor, final run by slow:\n```\n{sensor}\n```\n\n"
            f"Owns: {task['Owns']}\nLeave alone: {task['Leave alone']}\n")
    out = subprocess.run(["gh", "pr", "create", "--head", s["branch"], "--base", base,
                          "--title", title_of(task, key), "--body", body],
                         cwd=pack.repo, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh pr create failed: {out.stderr.strip()}")
    return out.stdout.strip().splitlines()[-1]


def wait_for_checks(pack, url):
    """True only when at least one check ran and all passed. No checks means no auto-merge."""
    deadline = time.time() + int(os.environ.get("SLOW_CI_TIMEOUT", "3600"))
    while time.time() < deadline:
        out = subprocess.run(["gh", "pr", "checks", url, "--watch", "--fail-fast", "--interval", "30"],
                             cwd=pack.repo, capture_output=True, text=True)
        if "no checks reported" in (out.stdout + out.stderr).lower():
            time.sleep(30)  # CI may not have registered yet
            continue
        return out.returncode == 0
    return False


def pass_gate(pack, task, gate):
    """Gate pr or auto for a task whose sensor passed. Returns a verdict line plus details."""
    key = task["slug"]
    s = pack.read_state()[key]
    try:
        url = open_pr(pack, task, s)
    except Exception as e:  # leave it at the human gate
        return f"ready for the gate (PR not opened)\n{e}\nslow accept {key} --pr"
    if Path(s["worktree"]).exists():
        git(pack.repo, "worktree", "remove", "--force", s["worktree"], check=False)
    with pack.state() as state:
        state[key].update(status="accepted", accepted=int(time.time()), pr=url, gate=gate)
    pack.event("accept", key, f"gate {gate} {url}")
    if gate == "pr":
        return f"PR open, the merge is yours\n{url}"
    if not wait_for_checks(pack, url):
        pack.event("ci-failed", key, url)
        return f"PR open, CI did not pass, not merged\n{url}"
    method = "--" + os.environ.get("SLOW_MERGE_METHOD", "squash")
    out = subprocess.run(["gh", "pr", "merge", url, method], cwd=pack.repo, capture_output=True, text=True)
    if out.returncode != 0:
        return f"PR open, CI green, merge refused\n{url}\n{out.stderr.strip()[-500:]}"
    with pack.state() as state:
        state[key].update(merged=int(time.time()), merge_commit=pr_merge_commit(pack, url))
    pack.event("merged", key, url)
    return f"merged after green CI\n{url}\nPull, then `slow run` starts what waited on it."


def cmd_hook(pack, args):
    """Claude Code hook. Exit 2 blocks the action and shows stderr to the agent."""
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        data = {}
    task = pack.tasks()[args.key]
    if args.kind == "pre":
        ti = data.get("tool_input", {})
        target = ti.get("file_path") or ti.get("notebook_path")
        if not target:
            return
        wt = Path(pack.read_state()[args.key]["worktree"]).resolve()
        path = Path(target).resolve()
        if not path.is_relative_to(wt):
            if path.is_relative_to(pack.repo):
                print(f"{target} is in the main checkout. Write only inside your worktree {wt}.", file=sys.stderr)
                sys.exit(2)
            return  # scratch files outside the repo are fine
        rel = path.relative_to(wt)
        if outside_owns(task, [str(rel)]):
            print(f"{rel} is not under Owns ({task['Owns']}). Leave it alone, or stop and say why you need it.",
                  file=sys.stderr)
            sys.exit(2)
        return
    # stop
    tries_max = int(os.environ.get("SLOW_SENSOR_TRIES", "4"))
    with pack.state() as state:
        s = state[args.key]
        s["sensor_tries"] = s.get("sensor_tries", 0) + 1
        tries = s["sensor_tries"]
    if tries > tries_max:
        return  # let it stop; the worker records the failure
    code, sensor = run_sensor(task, Path(pack.read_state()[args.key]["worktree"]), args.timeout)
    if code != 0:
        print(f"The sensor failed (try {tries} of {tries_max}). Fix the cause, not the sensor.\n{sensor}",
              file=sys.stderr)
        sys.exit(2)


def cmd_show(pack, args):
    task = pack.task(args.task)
    key = task["slug"]
    s = pack.read_state().get(key)
    if not s:
        sys.exit(f"slow: {key} has not run yet.")
    d = pack.dir / key
    print(f"== {key}  [{s['status']}]  branch {s['branch']}\n")
    print("== Outcome (what you should be able to see)\n" + task["Outcome"] + "\n")
    print("== Sensor (final run, by the runner)\n" + (d / "sensor.txt").read_text() if (d / "sensor.txt").exists() else "== Sensor\n(not run yet)")
    if s.get("outside_owns"):
        print("\n== Outside Owns\n" + "\n".join(s["outside_owns"]))
    if (d / "review.md").exists():
        print("\n== Reviewer (open findings)\n" + (d / "review.md").read_text().rstrip())
    print("\n== Agent summary\n" + ((d / "summary.md").read_text() if (d / "summary.md").exists() else "(none yet)"))
    print("\n== Diff")
    diff = git(pack.repo, "diff", "--stat", s["base"], s["branch"]).stdout
    print(diff or "(no changes)")
    if args.full:
        print(git(pack.repo, "diff", s["base"], s["branch"]).stdout)
    else:
        print(f"Full diff: slow show {key} --full")


def cmd_accept(pack, args):
    task = pack.task(args.task)
    key = task["slug"]
    s = pack.read_state().get(key, {})
    if s.get("status") not in ("review", "failed"):
        sys.exit(f"slow: {key} is {s.get('status', 'draft')}. Only a finished task can be accepted.")
    if s["status"] == "failed" and not args.force:
        sys.exit(f"slow: {key} failed its sensor or wrote outside Owns. Return it, or pass --force.")
    if args.merge:
        git(pack.repo, "merge", "--no-ff", "-m", f"Merge {s['branch']}: {key}", s["branch"])
    if args.pr:
        try:
            s["pr"] = open_pr(pack, task, s)
        except RuntimeError as e:
            sys.exit(f"slow: {e}")
        print(s["pr"])
    if Path(s["worktree"]).exists():
        git(pack.repo, "worktree", "remove", "--force", s["worktree"], check=False)
    with pack.state() as state:
        state[key]["status"] = "accepted"
        state[key]["accepted"] = int(time.time())
        if s.get("pr"):
            state[key]["pr"] = s["pr"]
    pack.event("accept", key)
    print(f"accepted {key}.")
    nxt = [k for k, _ in plan(pack.tasks(), pack.read_state(), merged_check(pack))["start"]]
    if nxt:
        print("Can start now: " + ", ".join(nxt) + ". Run `slow run`.")


def pr_merge_commit(pack, url):
    out = subprocess.run(["gh", "pr", "view", url, "--json", "mergeCommit"],
                         cwd=pack.repo, capture_output=True, text=True)
    try:
        return (json.loads(out.stdout).get("mergeCommit") or {}).get("oid")
    except (json.JSONDecodeError, AttributeError):
        return None


def cmd_sync(pack, args):
    """Settle tasks whose PR is open: merged on GitHub stays accepted and unblocks its
    dependents, closed without a merge becomes failed. Never touches your checkout."""
    for key, s in pack.read_state().items():
        if not s.get("pr") or s.get("merged") or s.get("status") != "accepted":
            continue
        out = subprocess.run(["gh", "pr", "view", s["pr"], "--json", "state,mergeCommit"],
                             cwd=pack.repo, capture_output=True, text=True)
        try:
            pr = json.loads(out.stdout) if out.returncode == 0 else {}
        except json.JSONDecodeError:
            pr = {}
        if not pr:
            print(f"{key}: could not read {s['pr']}: {out.stderr.strip()[-200:]}")
        elif pr.get("state") == "MERGED":
            with pack.state() as state:
                state[key].update(merged=int(time.time()),
                                  merge_commit=(pr.get("mergeCommit") or {}).get("oid"))
            pack.event("merged", key, s["pr"])
            print(f"{key}: merged.")
        elif pr.get("state") == "CLOSED":
            with pack.state() as state:
                state[key].update(status="failed", note="PR closed without a merge.")
            pack.event("closed", key, s["pr"])
            print(f"{key}: PR closed without a merge. Marked failed: return or reset it.")
            notify(f"slow: {key} PR closed without a merge.\n{s['pr']}\n\nslow show {key}")
        else:
            print(f"{key}: PR still open. {s['pr']}")
    state = pack.read_state()
    merged = merged_check(pack)
    tasks = pack.tasks()
    behind = sorted({k for k, t in tasks.items() if status_of(state, k) == "draft"
                     for d in deps_of(t) if state.get(d, {}).get("merged") and not merged(d)})
    if behind:
        branch = git(pack.repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        print(f"Waiting on a pull: {', '.join(behind)}. Run `git pull` on {branch} yourself, then `slow sync --run`.")
    if args.run:
        cmd_run(pack, argparse.Namespace(task=[], max=args.max, model=args.model, dry_run=False))


def cmd_return(pack, args):
    task = pack.task(args.task)
    key = task["slug"]
    s = pack.read_state().get(key, {})
    if s.get("status") not in ("review", "failed"):
        sys.exit(f"slow: {key} is {s.get('status', 'draft')}. Return a task after it finishes.")
    with open(task["path"], "a") as f:
        f.write(f"\nMiss: {args.miss.strip()}\n")
    with pack.state() as state:
        state[key]["status"] = "draft"
        state[key]["misses"] = state[key].get("misses", 0) + 1
        misses = state[key]["misses"]
    pack.event("return", key, args.miss)
    if misses >= 2:
        print(f"Second return for {key}. Do not run it a third time: rewrite TASK.md, then `slow reset {key}`.")
        print("If this miss will come back on other tasks, add it to AGENTS.md under # Learned, or make it a sensor.")
    else:
        print(f"returned {key} with the miss written into TASK.md. `slow run {key}` continues in the same worktree.")


def cmd_reset(pack, args):
    task = pack.task(args.task)
    key = task["slug"]
    s = pack.read_state().get(key, {})
    if s.get("status") == "running":
        sys.exit(f"slow: {key} is running. Wait for it, or stop its claude process first.")
    if s.get("worktree") and Path(s["worktree"]).exists():
        git(pack.repo, "worktree", "remove", "--force", s["worktree"], check=False)
    if s.get("branch"):
        git(pack.repo, "branch", "-D", s["branch"], check=False)
    text = task["path"].read_text()
    task["path"].write_text(re.sub(r"\n?Miss:.*\n?", "\n", text).rstrip() + "\n")
    with pack.state() as state:
        state.pop(key, None)
    pack.event("reset", key)
    print(f"reset {key}: worktree, branch and misses removed. It starts clean on the next `slow run`.")


def cmd_stats(pack, args):
    since = time.time() - args.days * 86400
    rows = []
    p = pack.dir / "events.jsonl"
    if p.exists():
        rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    rows = [r for r in rows if r["t"] >= since]
    count = lambda kind: sum(1 for r in rows if r["event"] == kind)
    returns = {}
    for r in rows:
        if r["event"] == "return":
            returns[r["task"]] = returns.get(r["task"], 0) + 1
    twice = sum(1 for v in returns.values() if v >= 2)
    cost = sum(v.get("cost_usd") or 0 for v in pack.read_state().values())
    print(f"Last {args.days} day(s): {count('start')} started, {count('accept')} accepted, "
          f"{count('return')} returned, {twice} returned twice, {count('failed')} failed sensor.")
    if count("review-fix") or count("stalled"):
        print(f"Loop: {count('review-fix')} sent back by the reviewer before you saw them, "
              f"{count('stalled')} stalled on claude itself (not misses).")
    if count("merged") or count("ci-failed"):
        print(f"Gate auto: {count('merged')} merged on green CI, {count('ci-failed')} stopped by CI.")
    print(f"Spend recorded for tasks in state: ${cost:.2f}")
    print("If 'returned twice' does not fall week to week, the harness is still waiting on you.")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="slow", description="Run the board's task pack: one writer per task, held by its sensor.")
    ap.add_argument("--pack", default=os.environ.get("SLOW_PACK", "."), help="folder with tasks/ (default: current dir)")
    sub = ap.add_subparsers(dest="cmd", required=True,
                            metavar="{plan,status,run,show,accept,return,reset,sync,stats}")
    sub.add_parser("plan", help="what can start, what waits, what is blocked")
    sub.add_parser("status", help="every task and its state")
    p = sub.add_parser("run", help="start every task that can start")
    p.add_argument("task", nargs="*", help="start only these tasks")
    p.add_argument("--max", type=int, default=int(os.environ.get("SLOW_MAX", "2")), help="writers at once (default 2)")
    p.add_argument("--model")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--watch", action="store_true",
                   help="stay: start what can start and retry stalls every SLOW_WATCH_INTERVAL s until idle")
    p = sub.add_parser("show", help="the three looks: outcome, sensor, diff")
    p.add_argument("task")
    p.add_argument("--full", action="store_true", help="print the whole diff")
    p = sub.add_parser("accept", help="accept a finished task (the gate)")
    p.add_argument("task")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--merge", action="store_true", help="merge the branch into your current branch")
    g.add_argument("--pr", action="store_true", help="push the branch and open a pull request")
    p.add_argument("--force", action="store_true", help="accept a task that failed its sensor")
    p = sub.add_parser("return", help="send a task back with the miss written into TASK.md")
    p.add_argument("task")
    p.add_argument("miss", help="what was wrong, in one line")
    p = sub.add_parser("reset", help="throw away a task's worktree, branch and misses")
    p.add_argument("task")
    p = sub.add_parser("sync", help="check open PRs: merged unblocks dependents, closed fails the task")
    p.add_argument("--run", action="store_true", help="then start every task that can start")
    p.add_argument("--max", type=int, default=int(os.environ.get("SLOW_MAX", "2")))
    p.add_argument("--model")
    p = sub.add_parser("stats", help="accepts and repeated returns")
    p.add_argument("--days", type=int, default=7)
    p = sub.add_parser("_worker")
    p.add_argument("key")
    p.add_argument("--model")
    p = sub.add_parser("_hook")
    p.add_argument("kind", choices=["pre", "stop"])
    p.add_argument("key")
    for name in ("_worker", "_hook"):
        sub.choices[name].add_argument("--timeout", type=int, default=int(os.environ.get("SLOW_SENSOR_TIMEOUT", "900")))
    args = ap.parse_args(argv)
    if getattr(args, "watch", False) and args.task:
        ap.error("--watch runs the whole pack. Leave out the task names.")
    pack = Pack(args.pack)
    handlers = {"plan": cmd_plan, "status": cmd_status, "run": cmd_run, "show": cmd_show,
                "accept": cmd_accept, "return": cmd_return, "reset": cmd_reset, "sync": cmd_sync, "stats": cmd_stats,
                "_worker": cmd_worker, "_hook": cmd_hook}
    handlers[args.cmd](pack, args)


if __name__ == "__main__":
    main()
