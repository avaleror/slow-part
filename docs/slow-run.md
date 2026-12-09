# slow run

The board draws your tasks and writes a pack. `slow` runs that pack. Each task gets one writer in its own git worktree, and the writer keeps going until the sensor passes. Then your phone buzzes and you decide.

You touch each task twice. Once when you write TASK.md, once at the gate.

## Install

Python 3.9 or newer, git, and the `claude` CLI. Nothing else.

```bash
ln -s ~/GitHub/slow-part/cli/slow.py ~/bin/slow
claude setup-token     # once: a long-lived token for runs nobody is watching
echo "CLAUDE_CODE_OAUTH_TOKEN=..." > ~/.config/slow/claude.env && chmod 600 ~/.config/slow/claude.env
export SLOW_CLAUDE_ENV=~/.config/slow/claude.env
```

Without the token the writers start with your interactive login, and that login can expire mid-run.

## The loop

```bash
cd ~/GitHub/my-repo
unzip ~/Downloads/slow-pack.zip     # AGENTS.md, CONTROL.md, tasks/*/TASK.md
slow plan                           # what can start, what waits, what is blocked
slow run                            # start up to 2 writers
# ...leave. A Telegram message arrives per task.
slow show api-fix                   # outcome, sensor output, diff
slow accept api-fix --merge         # or --pr, or return it
slow run                            # the tasks that waited on api-fix start now
```

You can also write `tasks/<name>/TASK.md` by hand. The board is only one way to make the file.

## A repo an agent can work in

The pack is only as good as the commands and the sensor. Cursor's agent-readiness audit runs the install, the build and the tests from a clean checkout, then writes what failed. The scripts score the repo, and you still accept each task.

The copy you install is the pin in `skills/readiness/PIN`: cookbook commit `850a9f64bbfe7f03034781c04a5c436dfe731fa2`, version 0.3.0. It is a preview, so a later score can move. The agent follows `skills/readiness/SKILL.md`, and the vendored skill the installer copies.

### Install the audit

From a slow-part checkout, into some other git repo:

```bash
skills/readiness/install.sh /path/to/repo
```

That fills `.agents/skills/agent-readiness/`. If the folder is already there, the script stops. `--force` replaces it.

Leave the copied files alone. The seal hashes them.

The launcher is `.agents/skills/agent-readiness/scripts/readiness`. It needs Node 22.14 or newer on `PATH`. Run `node --version` before the first check.

### Look, then seal

A fast check reads the working tree. It awards no level, and it writes nothing under `.agent-readiness/`.

```bash
.agents/skills/agent-readiness/scripts/readiness check --layer 0
```

It stops a test command at 45 seconds (`Math.min(45, ...)` in the copied `scripts/lib/check.ts`). A timeout there is the cap. A sealed audit allows 600 seconds (`commandTimeoutSec` in the `2026-12-beta` and `2027-01` rubrics).

A sealed audit scores the last commit. Commit the fix first. A dirty tree is noted and left out of the score.

```bash
docker info
.agents/skills/agent-readiness/scripts/readiness audit --tier local-exec
```

This pin needs Docker. Podman is refused (`PODMAN_REFUSED` in the copied `scripts/lib/container.ts`). On a laptop, or a Linux box the audit does not recognize as disposable, `--allow-host` leaves Level 1 unproved.

If it asks whether the machine is disposable, you answer. The vendored skill describes the one case where a disposable machine can prove Level 1.

The report lands at `.agent-readiness/latest/report.md`. Level 1 means a clean checkout installs, builds and passes every test.

Commit `.agent-readiness/latest/` and `.agent-readiness/roadmap.json` when the next audit should compare against this one. `work/`, `history/` and `cli.log` stay untracked.

### Three tasks, then you

The board does not draw these tasks. Ask the agent for at most three TASK.md files, in the order the report lists the gaps.

Then `slow plan`. You say when to `slow run`.

The sensor is a command a writer can run in a normal worktree. A path that exists only inside the audit, such as `.readiness-venv/bin/python`, fails in that worktree.

A component that installs nothing can fail the lockfile check on an empty requirements file. Leave the warning. Adding a package to clear it changes the project.

### What this repo already sealed

slow-part is Level 1 on commit `da8cb8f`, audit `aud-2026-12-09-da8cb8f-52c5`, 9 Dec 2026. The report in this tree is that seal. The board caught 15 of 30 planted faults and the CLI caught 16 of 30, both inconclusive, so Level 2 is still open.

The limits for this repo are in `AGENTS.md`.

## Two optional lines in TASK.md

```text
Title: fix: a failed terminate keeps the lab key (#281)
Gate: pr
```

`Title` is the commit subject and the PR title. Repos that squash-merge and cut releases from commit messages need it in their format. Without it, the title is the task name plus the outcome.

`Gate` says how much of the gate you hand over for this task:

| Gate | When the sensor passes |
|---|---|
| `me` (default) | Nothing moves until you run `slow accept`. |
| `pr` | `slow` pushes the branch and opens the PR. You merge. |
| `auto` | Same, then it waits for CI and squash-merges only when at least one check ran and every check passed. Red CI, or no CI at all, leaves the PR open for you. |

A failed sensor, a write outside Owns, or a reviewer finding still open always stops at your gate, whatever the Gate line says. Start with `me`. Move a kind of task up a level once `slow stats` shows it coming back clean.

## What each command does

| Command | What happens |
|---|---|
| `slow plan` | Reads every TASK.md. Lists Start now, In flight, Waiting and Blocked, each with the reason. |
| `slow run [task...]` | Creates `../<repo>.slow/<task>` on branch `slow/<task>` from your local HEAD and starts `claude` there in the background. `--max 3` for more writers, `--model sonnet` to pick one, `--dry-run` to look first. `--watch` stays: every 15 minutes it starts what can start and retries stalls, then stops once nothing runs. |
| `slow status` | One line per task: draft, running, review, failed, accepted. |
| `slow show <task>` | The three looks: the outcome line, the sensor output from the final run, the diff stat. `--full` prints the whole diff. |
| `slow accept <task>` | The gate. Removes the worktree and keeps the branch. `--merge` merges into your current branch, `--pr` pushes and opens a pull request against the branch the task started from. |
| `slow return <task> "miss"` | Writes `Miss: ...` into TASK.md and puts the task back to draft. The next `slow run` continues in the same worktree with the miss in front of the writer. |
| `slow reset <task>` | Throws away the worktree, the branch and the misses. Use it after you rewrote TASK.md. |
| `slow sync [--run]` | Asks GitHub about every open PR from `--pr` or a Gate. Merged unblocks the tasks that wait on it. Closed without a merge marks the task failed. It never pulls: when a merge is on GitHub but not in your checkout, it says so and you pull. `--run` then starts whatever can start. |
| `slow stats` | Started, accepted, returned, returned twice, sent back by the reviewer, stalled, over the last 7 days. |

## What holds the writer

Four checks, and the writer cannot edit any of them.

1. **Owns.** A hook refuses any edit to a file outside the Owns list, and any write into your main checkout. After the run, `slow` also lists every changed file outside Owns, so a file sneaked in through the shell still shows up at the gate.
2. **The sensor.** When the writer tries to stop, a hook runs the Sensor command. If it fails, the writer sees the output and keeps going, up to 4 tries. Then `slow` runs the sensor once more itself. That last run is the one `show` reports.
3. **The reviewer.** Once the sensor passes, `slow` commits and starts a second `claude` with a fresh context. It reads TASK.md and the diff, uses the ponytail-review skill when installed, and may not edit. Each finding carries a severity: must, should or nice. Must and should go back to the same writer session once, the sensor runs again, and the reviewer reads the result. What it still finds waits for you under `== Reviewer` in `slow show`. Only open must and should findings hold a `pr` or `auto` gate. A reviewer asked for problems always finds one, so nice findings are listed and never block. With a must finding the reviewer also proposes a sensor gap: one command that would have caught it. It lands in `review.md` for you to copy into TASK.md, because the sensor is yours and the writer never edits it. `SLOW_REVIEW=off` skips it.
4. **The deny list.** No `git push`, `git merge`, `git rebase`, `git commit`, `gh pr`, `gh release` or `rm -rf`. The writer runs in auto permission mode, so other risky commands still need a reason. `slow` commits the work for it, on the task branch only.

Merge, publish, spend and delete stay with you.

## Rules worth knowing

- Two tasks that own the same path never run at the same time. Set Depends on so one waits.
- A task whose dependency is accepted but not merged into your HEAD waits. With a PR, merge it, pull, then `slow sync --run`. Squash merges work: `sync` records the PR's merge commit, because the task branch itself never lands in HEAD.
- A run where `claude` fails before it changes anything (usage limit, expired login, API down) is a stall, not a miss. The task goes back to draft with the reason in `slow status`, you get a message, and `slow run` tries again. Your miss count stays honest. You get one message per streak of stalls, and `--watch` gives up after 24 in a row, about 6 hours.
- Two returns and the task blocks. A third try mostly feeds the model its two failed attempts again. Rewrite TASK.md, then `slow reset`.
- If the same miss comes back on another task, it belongs in AGENTS.md under `# Learned`, or better, in a sensor.

## Notifications

`slow` sends one message per finished task. It reads `TELEGRAM_TOKEN` and `TELEGRAM_CHAT_ID` from the environment, or from the file in `SLOW_NOTIFY_ENV`. Without them it falls back to `notify-send`, and without that it stays quiet.

## Settings

All optional, all environment variables.

| Variable | Default | |
|---|---|---|
| `SLOW_MAX` | 2 | writers at once |
| `SLOW_SENSOR_TRIES` | 4 | sensor failures before the writer may stop |
| `SLOW_SENSOR_TIMEOUT` | 900 | seconds per sensor run |
| `SLOW_CLAUDE_ARGS` | `--permission-mode auto` | extra flags for `claude` |
| `SLOW_CLAUDE_ENV` | none | file with `CLAUDE_CODE_OAUTH_TOKEN` |
| `SLOW_NOTIFY_ENV` | none | file with the Telegram variables |
| `SLOW_CI_TIMEOUT` | 3600 | seconds `Gate: auto` waits for CI |
| `SLOW_MERGE_METHOD` | squash | `squash`, `merge` or `rebase` for `Gate: auto` |
| `SLOW_REVIEW` | on | `off` skips the reviewer |
| `SLOW_REVIEW_MODEL` | the writer's | model for the reviewer |
| `SLOW_WATCH_INTERVAL` | 900 | seconds between `--watch` rounds |
| `SLOW_STALL_MAX` | 24 | stalls in a row before `--watch` stops retrying a task |
| `SLOW_PACK` | current dir | where `tasks/` lives |

## Where things live

| Path | What |
|---|---|
| `tasks/<task>/TASK.md` | The task, plus any `Miss:` lines |
| `.slow/state.json` | Status per task. `slow` adds `.slow/` to `.git/info/exclude`. |
| `.slow/<task>/` | `worker.log`, `sensor.txt`, `summary.md`, `review.md`, the hook settings |
| `.slow/events.jsonl` | One line per event. `stats` reads it. |
| `../<repo>.slow/<task>` | The worktree |

## When it goes wrong

- **A task sits in running forever.** Read `.slow/<task>/worker.log`. If the `claude` process is gone, `slow reset <task>`.
- **Build files under Outside Owns.** Anything your tests or build create must be in `.gitignore`, or it counts as a write outside Owns. Python bytecode is already switched off for the writer.
- **`failed`, but the sensor passes by hand.** The sensor runs in the worktree, not your checkout. Run it there.
- **`slow accept --force`** takes a failed task anyway. You are the gate, so the call is yours.
