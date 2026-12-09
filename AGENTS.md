# slow-part

A guide (index.html, GUIDE.md), a board that writes task packs (board/), and `slow`, the CLI that runs them (cli/).

# Commands

- CLI tests: `python3 -m unittest discover -s cli`
- Board tests: `PATH="$HOME/.local/share/mise/installs/node/22/bin:$PATH" node board/rules.test.js` (Node 20 or newer. `node` is not on PATH on this NUC.)
- Readiness, static only: `PATH="$HOME/.local/share/mise/installs/node/22/bin:$PATH" .agents/skills/agent-readiness/scripts/readiness check --layer 0`
- Lint any prose you change: `python3 ~/.claude/skills/anti-ai-writing/scripts/slop-lint.py <file>`

# Landmine

`cli/slow.py` copies the planning rules from `board/rules.js`. Change one and you change both, and the `Rules` tests in `cli/test_slow.py` must mirror `board/rules.test.js`.

# Decision

`slow` is one file, Python standard library only. No packaging, no dependencies.
Merge, publish, spend and delete stay with the person. Never give the writer a way around that.

# Prose

Everything here is published under Andrés Valero's name. No em dashes. Short sentences. Name the source of every number.

# Driving slow

To use `slow` on another repo, read `skills/slow-run/SKILL.md`.

# Readiness

The audit scripts are `.agents/skills/agent-readiness/`. Do not edit them. To turn a report into tasks, read `skills/readiness/SKILL.md`.

`npm test` in `board/` runs `node rules.test.js`. That is the board command the audit runs.

`cli/requirements.txt` is empty. `slow` stays the standard library. The workflow runs the CLI tests in `cli/`, so the audit runs them for that folder. A check that says cli has no lockfile is expected. There is nothing to pin. Do not add a package, a pyproject, or a lockfile to clear it.

`.cursor/environment.json` makes the audit run the CLI in the Node image, with the board. That image has git. The Python image does not, and the audit runs install as the user, so it cannot apt-get git. `.agent-readiness/policy.json` runs the CLI tests with `python3 -m unittest discover -s . -v` in `cli/`. Do not point the CLI at the Python image.

`readiness check` stops that suite at 45 seconds. On this NUC it takes about one minute, so the fast check times out. A sealed audit allows 10 minutes. Do not cut the tests to beat the fast check.
