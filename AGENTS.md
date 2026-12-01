# slow-part

A guide (index.html, GUIDE.md), a board that writes task packs (board/), and `slow`, the CLI that runs them (cli/).

# Commands

- CLI tests: `python3 -m unittest discover -s cli`
- Board tests: `node board/rules.test.js` (needs Node 20 or newer, which the NUC lacks)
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
