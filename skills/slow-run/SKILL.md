---
name: slow-run
description: Split work into TASK.md files and run them with `slow`, one writer per git worktree, each held by a sensor, with the person at the gate. Use when the user asks to run tasks in parallel, queue work for agents, "draw the tasks", "set up slow", "run the pack", asks what is waiting at the gate, or wants to accept or return a slow task. If this repo's test command has never passed in front of you, read the readiness skill before writing tasks.
---

# slow-run

`slow` runs task packs: `tasks/<name>/TASK.md` files in a git repo. Full reference: `docs/slow-run.md` in the slow-part repo.

## Your job

You prepare work and report on it. The person is the gate. Never run `slow accept`, `--merge`, `--pr` or `--force` unless the person said so for that task in this conversation.

## 1. Write the tasks

If you have never seen this repo's test command pass, stop and read `../readiness/SKILL.md` (`skills/readiness/SKILL.md` in slow-part). The sensor is the command the report names. Skip this when the person already gave you the sensor.

One folder per task, under `tasks/` at the repo root. The folder name is the task name (lowercase, hyphens).

```text
Outcome: what a person can see when this is done. One sentence.
Owns: the files or folders this writer may change, comma separated.
Leave alone: two limits. Public API, secrets, facts the text must not claim.
Sensor: one shell command that exits 0 only when the outcome is true.
Lands: branch slow/<name>
Depends on: none, or the names of tasks that must be accepted first.
Title: optional, the commit and PR title in the repo's format, for example `fix: ... (#123)`
Gate: optional, one of me, pr or auto (me when left out)
```

Gate decides what happens when the sensor passes. `pr` opens the PR, `auto` also merges on green CI. Write `pr` or `auto` only when the person chose it for that task or that kind of task. Never pick it yourself. Anything that spends money, deletes, or publishes under the person's name stays at `me`.

Rules that decide whether the pack is any good:

- **Sensor first.** If you cannot write a command that fails today and passes when the task is done, do not write the task. Ask the person what "done" means instead.
- The sensor must not live under Owns. A writer that can edit its own check will.
- Prefer an end-to-end check over a unit test. For prose, use the slop linter plus `grep` for facts that must appear.
- Two tasks that own the same path need Depends on between them, or `slow plan` blocks both.
- Keep tasks small: one branch a person can review in a few minutes.
- Do not put the current task in AGENTS.md or CLAUDE.md. Tasks live only under `tasks/`.

Then run `slow plan` and fix anything listed under Blocked before you hand over.

## 2. Start

```bash
slow plan
slow run            # or: slow run <task> ; --max N ; --model sonnet
```

Unattended runs need `SLOW_CLAUDE_ENV` pointing at a file with `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`). Tell the person if it is missing.

A stalled task (claude failed before any change) is back in draft with the reason in `slow status`. If the reason is a usage limit or login, tell the person. `slow run` retries it, and `slow run --watch` keeps retrying while the person is away. Never `slow return` a stall, because that would count a miss the writer did not make.

Do not watch the writers. Each one notifies the person when it reaches the gate.

## 3. Report at the gate

When asked what is waiting, run `slow status`, then `slow show <task>` for each task in `review` or `failed`. Report per task, in this order:

1. Outcome line, and whether the diff shows it.
2. Sensor: the command and pass or fail.
3. Anything under Outside Owns.
4. Reviewer: open findings from `== Reviewer`, or "did not run". Check each one yourself before you repeat it. If it proposes a sensor gap, offer the person that line for TASK.md.
5. Your one-line recommendation: accept, or return with this miss.

Keep it to what the person needs to decide. Skip the tool log.

## 4. After the decision

- Accept: `slow accept <task>` with the flag the person chose (`--merge` or `--pr`). Then `slow run` for what it unblocked.
- After the person merges a PR: `slow sync`. If it says a pull is pending, tell the person to pull (never pull a shared checkout yourself), then `slow sync --run`.
- Return: `slow return <task> "<the miss in one line>"`, then `slow run <task>`.
- After a second return: do not run it again. Rewrite TASK.md with the person, then `slow reset <task>`.
- If the same miss shows up on two tasks, propose a sensor or a line under `# Learned` in AGENTS.md.
