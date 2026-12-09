---
name: readiness
description: >
  Turn a Cursor agent-readiness report into a slow pack so a writer fixes
  what blocks agents. Use when the user asks for an agent readiness audit,
  to make a repo ready for agents, to draw tasks from a readiness report,
  or before writing a slow pack in a repo whose test command has never
  passed in front of you. Audit rules live in the vendored agent-readiness skill.
---

# Readiness into a slow pack

Cursor agent-readiness 0.3 runs the install, the build and the tests, then writes what failed. It is a preview. Scores can change. The rules, the commands and the levels live in the vendored `SKILL.md`. Read that file and follow it. Do not invent a level, a pass, or a sentence the scripts did not write.

In the repo you are auditing:

- Skill: `.agents/skills/agent-readiness/SKILL.md`
- The same folder, linked: `.claude/skills/agent-readiness` and `.cursor/skills/agent-readiness`
- Launcher: `.agents/skills/agent-readiness/scripts/readiness`

Type the launcher out in full each time. It needs Node 22.14 or newer, on PATH, and no packages. If `node` is missing, put a Node 22.14+ bin directory on PATH for that command. Do not alias the launcher. A machine-specific path belongs in that repo's `AGENTS.md`.

## Install

From a slow-part checkout, when the launcher is missing:

```bash
skills/readiness/install.sh <repo>
```

That copies the commit in `skills/readiness/PIN`. It leaves a copy that is already there, unless you pass `--force`. Do not edit the copied folder. The seal hashes those files.

`--from <dir>` copies a tree you already have, and checks that its `RELEASE.json` version matches the pin. Use that in tests. A normal install clones the pin.

## Run

Follow the vendored skill. Extra limits:

- Run `docker info` before a sealed audit. This pin refuses Podman (`PODMAN_REFUSED` in `scripts/lib/container.ts`). If `docker info` fails, a container cannot prove Level 1. Ask the person before `--allow-host`. Do not answer the disposable-machine question yourself, and do not record a yes they did not say. On a laptop or an unrecognized Linux box, host mode leaves Level 1 unproved. The vendored skill describes the disposable-machine exception.
- A sealed audit scores the last commit. Commit first. It ignores a dirty tree, `.agent-readiness/` drafts, and the installed skill copies.
- `readiness check --layer 0` reads the working tree. It awards no level and writes nothing under `.agent-readiness/`. Say that when you report it.
- That fast check stops a test command at 45 seconds (`Math.min(45, ...)` in `scripts/lib/check.ts`). A timeout there is the cap. A sealed audit allows 600 seconds (`commandTimeoutSec` in `rubric/2026-12-beta.json` and `rubric/2027-01.json`). Do not shorten the tests to beat the fast check.
- The audit runs an install command as the host user, with capabilities dropped. `apt-get` cannot lock `/var/lib/apt/lists` from there. Do not put `apt-get` in an install command. Use an image that already has the tools.
- A component that installs nothing can still fail the lockfile check when its requirements file is empty or comments only. Leave that warning. Do not add a package, a pyproject, or a lockfile to clear it.
- A wrong scanned command is fixed in a committed `.agent-readiness/policy.json` before the audit. The vendored skill forbids writing that file during the audit. Ask the person.

The report is `.agent-readiness/latest/report.md`.

## Pack

When the person asks you to fix what the report found, write at most three tasks. One gap each, in the order the report puts them. A repo that does not boot, or whose instructions name a command that does not exist, comes before a feature.

```text
Outcome: one sentence a person can check, from the report's done line.
Owns: the files the fix touches. Never the vendored skill, .agent-readiness/, or tasks/.
Leave alone: the audit scripts. Do not delete a test or add a skip to make a check pass.
Sensor: one command that fails now and passes when the fix is in.
Lands: branch slow/<name>
Depends on: none, or the task that has to land first.
Gate: me
```

For pins, secrets and stale instructions, the sensor is the launcher plus `check --layer 0`. For code, the sensor is the test command the report names. That command has to run in a normal worktree. Skip a path the audit creates and then throws away, such as `.readiness-venv/bin/python`. The sensor must not be a file under Owns.

Do not run the repo's install, build or tests in your shell to preview that command. `slow` runs the sensor.

Then run `slow plan` and fix anything it lists under Blocked. Do not run `slow run`, `slow accept`, or open a PR unless the person says so in this conversation.

If there is no report and no check output, do not invent the three tasks. Ask whether to run a fast check or a sealed audit.

## Map

When the report names an install, build or test command that `AGENTS.md` does not, that is its own task. Owns is `AGENTS.md` only. Put one landmine from the report under Landmine. Do not paste the task list into `AGENTS.md`.
