# slow-part

A guide (index.html, GUIDE.md), a board that writes task packs (board/), and `slow`, the CLI that runs them (cli/).

# Commands

- CLI tests: `python3 -m unittest discover -s cli`
- Board tests: `PATH="$HOME/.local/share/mise/installs/node/22/bin:$PATH" node board/rules.test.js` (Node 22.14 or newer. `node` is missing from PATH on this NUC.)
- Readiness, static only, awards no level: `PATH="$HOME/.local/share/mise/installs/node/22/bin:$PATH" .agents/skills/agent-readiness/scripts/readiness check --layer 0`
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

The audit scripts are `.agents/skills/agent-readiness/`. Do not edit them. The procedure for any repo is `skills/readiness/SKILL.md`. This section is the slow-part wiring.

The seal in `.agent-readiness/latest/report.md` is Level 1 on `da8cb8f` (audit `aud-2026-12-09-da8cb8f-52c5`, 9 Dec 2026). The report's next move is Level 2 planted faults. Leave that alone unless the person asks.

The seal ran `npm ci --prefix board` from `.cursor/environment.json`, `npm test` in `board/` (`node rules.test.js`), and `python3 -m unittest discover -s . -v` in `cli/` from `.agent-readiness/policy.json`.

`cli/requirements.txt` is a comment. `slow` stays the standard library. A check that says cli has no lockfile is expected. There is nothing to pin. Do not add a package, a pyproject, or a lockfile to clear it.

`.cursor/environment.json` keeps the CLI on the Node image with the board. That image has git. The Python image has no git, so stay on the Node image.

The report's doctor line shows Python 3.11.2 on that image. CI and `cli/.python-version` say 3.12. The tests passed on 3.11.2, so do not switch images to chase the patch version.

Do not put `apt-get` on the install command. The reason is in `skills/readiness/SKILL.md`.

Four host runs of the CLI suite on this NUC, 9 Dec 2026, took 57.642 to 61.733 seconds. That is past the fast-check cap in `skills/readiness/SKILL.md`, so `readiness check` times out here.

Do not cut the tests. The sealed audit passed the suite, and the report is the record.

If `docker info` fails and `id` lists the group `docker`, the shell started before the group applied. Run the audit with `sg docker -c '<command>'`.
