# When you are the slow part

A how-to for the days a row of agents is waiting on you: draw each task, put a small harness under it, and stay at the gate.

The page is the guide: https://avaleror.github.io/slow-part/

The board writes a folder you can hand to Claude Code or Codex: https://avaleror.github.io/slow-part/board/

`slow` runs that folder. One writer per task, each in its own git worktree, each held by its sensor, and a message on your phone when it reaches the gate. How to use it: [docs/slow-run.md](docs/slow-run.md).

```bash
slow plan       # what can start
slow run        # start the writers, then leave
slow show api-fix
slow accept api-fix --merge
```

[GUIDE.md](GUIDE.md) is the same text as the page.

For agents: [AGENTS.md](AGENTS.md) for this repo, and [skills/slow-run/SKILL.md](skills/slow-run/SKILL.md), a Claude Code skill that writes TASK.md files and drives `slow`. [skills/readiness/SKILL.md](skills/readiness/SKILL.md) turns an [agent-readiness](https://github.com/cursor/cookbook/tree/main/software-factory/agent-readiness) report into that pack.

The steps for a person, including [skills/readiness/install.sh](skills/readiness/install.sh), are in [A repo an agent can work in](docs/slow-run.md#a-repo-an-agent-can-work-in). This checkout's seal is [.agent-readiness/latest/report.md](.agent-readiness/latest/report.md).

Andrés Valero, November 2026. https://andresvalero.tech
