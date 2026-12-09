# Agent readiness: avaleror/slow-part

> Preview: agent-readiness 0.3 is pre-1.0; results and scoring may change.

## 1. Where am I now

**Level 1 of 4, bootable; it covers only 34% of recent changes, and the rest isn't assessed.** The audit on Dec 9 gave no level, so Level 1 has nothing to compare with.

**Level 2 couldn't be proved for board and cli.**

> **Next move:** Decision needed: how the audit can check Level 2 in board and cli, since caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing; missed: change_constant at board/pack.js:4, change_constant at board/pack.js:100, change_constant at board/pack.js:101, change_constant at board/pack.js:175, change_constant at board/pack.js:9, change_constant at board/pack.js:6, change_constant at board/pack.js:145, change_constant at board/pack.js:161, change_constant at board/pack.js:162, change_constant at board/pack.js:148, change_constant at board/pack.js:149, change_constant at board/pack.js:164, boundary_flip at board/pack.js:101, change_constant at board/pack.js:165, change_constant at board/pack.js:166.

Level ladder: 0 Not bootable → **[1 Bootable]** → 2 Verifiable → 3 Delegable → 4 Scalable

Level 1 means: a clean checkout installs, builds and passes every test. Level 2 needs: tests pass with the network cut, build, lint, type-check and test commands pass, tests catch planted faults, agent instructions are accurate, normal work needs no production access, a frozen install reproduces the lockfile, emulated backing services pass two consecutive resettable offline runs, external API calls use local offline stubs with zero public egress, the service boots offline, passes readiness, runs a smoke path, and exits cleanly and database migrations apply cleanly and API specs validate with zero drift.

- **Components ready for agents:** 0 of 2. Level 2 needs 2 of 2.
- **Agent PRs that pass CI the first time:** not measured. Not measured yet: give the audit read access to pull requests, then rerun it to measure this.
- **Recent changes in components below Level 2:** 31%. Level 2 needs 0%, counting the last 90 days.

| Component | Level | Ladder 0 to 4 | Share of changes | Trend | What holds it |
|---|---|---|---|---|---|
| `cli` | Level 1 | ○●○○○ | 19% | ·▂ | tests catch planted faults: caught 16 of 30 planted faults (53%): inconclusive, between 36% and 70%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to cli/slow.py left the tests passing |
| `board` | Level 1 | ○●○○○ | 12% | ·▂ | tests catch planted faults: caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing |

Share of changes: the component's share of changed files over the last 90 days.

- **Unowned changes:** 66.2% of recent changes sit outside any component or satellite (mostly skills/, docs/ and media/).

<details><summary>What this audit assumed</summary>

- **Components:** `board` (board/package.json); `cli` (cli/requirements.txt).
- **Commands:** `npm ci --prefix board` (install; from .cursor/environment.json install); `npm run test` (test, board, in board; from board/package.json scripts.test; from the manifest, declared); `python3 -m unittest discover -s . -v` (test, cli, in cli; from .agent-readiness/policy.json:9; added or replaced, declared).
- **Where they ran:** docker container, node:22-bookworm; the network is on for the install and build and switched off for tests, type-checks and planted faults, so a test that needs the internet fails here.
- **Toolchains the doctor found:** node:22-bookworm: v22.23.5, 10.9.9, Python 3.11.2.
- **Reruns:** every step that ran has a command in part 5 that reruns it from a clean checkout of da8cb8f.

</details>

## 2. Have I improved

Since the audit on Dec 9, 2026:

- **Repo level:** no level to Level 1.
- **board:** no level to Level 1.
- **cli:** no level to Level 1.
- **Now met:** board: passes every test in a clean environment.
- **Checks that changed:** Setup works from a clean checkout, failed then passed.

## 3. What moves the needle next

> **Recommendation:** Decision needed: how the audit can check Level 2 in board and cli, since caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing; missed: change_constant at board/pack.js:4, change_constant at board/pack.js:100, change_constant at board/pack.js:101, change_constant at board/pack.js:175, change_constant at board/pack.js:9, change_constant at board/pack.js:6, change_constant at board/pack.js:145, change_constant at board/pack.js:161, change_constant at board/pack.js:162, change_constant at board/pack.js:148, change_constant at board/pack.js:149, change_constant at board/pack.js:164, boundary_flip at board/pack.js:101, change_constant at board/pack.js:165, change_constant at board/pack.js:166.

Next: Level 2, verifiable. Met: tests pass with the network cut, test commands pass, agent instructions are accurate, normal work needs no production access, a frozen install reproduces the lockfile, emulated backing services pass two consecutive resettable offline runs, external API calls use local offline stubs with zero public egress, the service boots offline, passes readiness, runs a smoke path, and exits cleanly and database migrations apply cleanly and API specs validate with zero drift. Not yet: board and cli tests catch planted faults.

No actions are open.

## 4. Roadmap to the max level

1 of 2 steps done. Kept in `.agent-readiness/roadmap.json`. Owner: Andrés Valero.

### Level 1, bootable (reached)

Level 1 needs: installs in a clean environment, builds in a clean environment and passes every test in a clean environment.

### Level 2, verifiable (next)

Level 2 needs: tests pass with the network cut, build, lint, type-check and test commands pass, tests catch planted faults, agent instructions are accurate, normal work needs no production access, a frozen install reproduces the lockfile, emulated backing services pass two consecutive resettable offline runs, external API calls use local offline stubs with zero public egress, the service boots offline, passes readiness, runs a smoke path, and exits cleanly and database migrations apply cleanly and API specs validate with zero drift.

No step is open for it in the roadmap yet.

### Level 3, delegable (later)

Level 3 means: level 2 plus scored held-out real-change verification (Q6, >= 10 tasks), Path A external-API contract fidelity, API breaking-change checks, programmatic blast-radius controls, CI-at-HEAD parity, a ci-attested seal, a recorded owner, and 14-day revert rate within ceiling. Level 3 is scored on held-out Q6 (>= 10 tasks), Path A API fidelity, breaking-change diffs, blast-radius controls, CI-at-HEAD parity, a ci-attested seal, a recorded owner and 14-day revert rate <= 5%; Level 4 adds two contiguous 28-day ci-attested ledger windows with weekly rechecks, >= 2x agent PR volume and Newcombe-Wilson control-group parity; agent PRs are the ones the outcomes step's filter matches (`readiness outcomes`).

- [ ] Step 2: Enforce branch protection, CODEOWNERS, and minimal CI permissions: unlocks Level 3 once Level 2 is reached (later)

### Level 4, scalable (later)

Level 4 means: level 3 held across two contiguous 28-day ci-attested ledger windows with weekly rechecks while agent PR volume at least doubled with Newcombe-Wilson control-group parity, review-capacity and revert guards, worktree/port isolation, and any optional sealed team targets met. Level 3 is scored on held-out Q6 (>= 10 tasks), Path A API fidelity, breaking-change diffs, blast-radius controls, CI-at-HEAD parity, a ci-attested seal, a recorded owner and 14-day revert rate <= 5%; Level 4 adds two contiguous 28-day ci-attested ledger windows with weekly rechecks, >= 2x agent PR volume and Newcombe-Wilson control-group parity; agent PRs are the ones the outcomes step's filter matches (`readiness outcomes`).

Its steps are added once the level below it is reached.

### For every level

- [x] Step 1: Name an owner for agent readiness: unlocks a named owner for approvals, targets and the weekly recheck (done Dec 9)

## 5. Audit details: exact steps and everything we checked

### Measures

Confidence: medium (66% of recent changes aren't assessed; a check that decides the next level couldn't run; `python3 -m unittest discover -s . -v` replaces the scan's command (.agent-readiness/policy.json:9)).

- **Components ready for agents:** 0 of 2. Level 2 needs 2 of 2.
- **Agent PRs that pass CI the first time:** not measured. The audit needs read access to pull requests to compare agent PRs with other PRs.
- **Recent changes in components below Level 2:** 31%. Level 2 needs 0%, counting the last 90 days.

The level covers 2 components. Partial coverage: 66% of changes aren't assessed. Tests and planted faults ran in a clean container with the network switched off, so a test that needs the internet fails here.

### Levels over time

| Date | Record | Repo | board | cli |
|---|---|---|---|---|
| Dec 9 | audit | not assessed | not assessed | - |
| Dec 9 | audit | 1 | 1 | 1 |

A failed recheck lowers a level and a later passing recheck restores it. Only an audit can raise a level above the last audit.

Checked for weakened tests since the last audit: `cli/test_readiness_install.py` (+54, -0). No test files were deleted. No test cases were removed overall. New skip or only markers: `cli/test_readiness_install.py`. CI files changed: `.github/workflows/test.yml`. Lockfiles changed: `board/package-lock.json`, `cli/requirements.txt`. Changed, so a level may have risen without a test changing: `.agent-readiness/policy.json`. Check who changed each entry in `git log -p`.

### Everything we checked, and why

| Check | Why it matters | Result | Evidence |
|---|---|---|---|
| Components and where changes land (`scope.profile`) | Levels follow the work, so the audit finds each package, its archetype, and its share of recent changes. | 2 components found, 2 assessed |  |
| Agent assets in the repo (`scope.agent_assets`) | Shows what agent setup already exists and who maintains it. Not scored. | 5 assets, 1 author |  |
| Setup works from a clean checkout (`bootstrap.cold_replay`) | Every agent starts from a clean checkout, so setup that only works on a prepared machine breaks every agent run. In the BootstrapAgent study, a reusable, verified setup cut later agents' token use by 25.9% and build time by 22.3%. Measured on the study's benchmark repositories. ([source](https://arxiv.org/abs/2605.15815)) | passed: board and cli | `ev-002`, `ev-003`, `ev-004`, `ev-005`, `ev-006`, `ev-007` and 1 more |
| Build, lint, type-check and test commands pass (`verify.canonical_interface`) | Agents need one known way to check their own work; a type-check counts only once it fails on type errors planted across up to 3 directories, and lint counts only once it fails on a planted violation. | passed: board and cli | `ev-005`, `ev-006` |
| Tests catch planted faults (`verify.behavioral_oracle`) | Green tests aren't proof that a change is right; calibrated batch-only fault planting with a 25% fresh-salt slice and stratified sampling tests real behavioral catch rate. OpenAI estimated about 30% of SWE-Bench Pro's 731 public tasks were broken, including low-coverage tests that let incomplete fixes pass. An audit of one benchmark, not of customer repositories. ([source](https://openai.com/index/separating-signal-from-noise-coding-evaluations)) | board: caught 15 of 30 planted faults (faults planted in 1 of 3 source files); cli: caught 16 of 30 planted faults (faults planted in 1 of 1 source file) | `ev-009`, `ev-010` |
| Agent instructions are accurate (`context.instructions_verified`) | Agents follow AGENTS.md, rules and skills literally, so a stale command costs more than a missing one. No outcome study yet measures how much these files help. | 24 of 27 instruction items check out, 3 skipped | `ev-011` |
| Normal work needs no production access (`safety.execution_boundary`) | Agents run with whatever access setup gives them, so normal work must never need production credentials. | passed; install hooks and deploy scripts in manifests are not checked for Python | `ev-001` |
| Emulated backing services are offline and resettable (`service.emulated_deps`) | Mocked-only unit tests let broken database, cache, and queue integrations pass; two consecutive clean offline runs against local emulated services prove resettable state. | passed: board and cli |  |
| External API calls use local offline stubs (`service.offline_stubs`) | Default test suites must stay 100% offline with zero public egress, using local stubs such as WireMock, Prism, MSW, or VCR. | passed: board and cli |  |
| Service boots offline and passes a live smoke check (`service.boot_smoke`) | Unit tests can pass while the service fails to start or serve requests; booting offline, passing readiness, running a smoke path, and tearing down cleanly proves runtime health. | passed: board and cli |  |
| Migrations and API contracts validate cleanly (`service.migrations_and_contracts`) | Applying migrations from an empty emulated database and validating OpenAPI, Protobuf, GraphQL, or JSON Schema specs catches schema drift before merge. | passed: board and cli |  |
| Tests catch faults on recent real changes (Q6) (`verify.held_out_changes`) | Synthetic faults alone cannot verify real-world change coverage; scored held-out Q6 checks at least 10 recent production changes with change-level bootstrap bounds and 5 clean HEAD runs. | not yet measured: board and cli |  |
| External API stubs match pinned upstream contracts (`api.external_fidelity`) | Local stubs drift from real upstream APIs over time; Path A contract-pinned emulation and spec-drift verification keep offline mocks honest. | passed: board and cli |  |
| Exposed APIs have no unannounced breaking changes (`api.breaking_diff`) | Autonomous edits can accidentally break API consumers unless OpenAPI, Protobuf, GraphQL, or JSON Schema diffs check backward compatibility. | passed: board and cli |  |
| Programmatic blast-radius controls are enforced (`safety.blast_radius`) | Delegated agent PRs require mechanical guardrails: branch protection, CODEOWNERS over sensitive paths, and minimal CI permissions with OIDC. | branch protection unknown; 3 sensitive path(s) uncovered in CODEOWNERS; CI permissions/OIDC not_met |  |
| Local checks match GitHub CI at HEAD (`verify.ci_parity`) | When local checks pass while CI at HEAD fails (or vice versa), agents cannot trust their local signal before opening a PR. | CI-at-HEAD parity hasn't been verified |  |

Not assessed by this rubric version, which is different from unknown: the quality of error messages, how easily code can be found and controlled external-sandbox egress proxy for live third-party vendor APIs (planned for 0.4).

### Levels by component

Repo shape: monorepo. Each component gets one standard level; scenarios someone added appear under the components they cover.

| Component | Path | Toolchain | Manifest | Lockfile | Share of changes | Level |
|---|---|---|---|---|---|---|
| `board` | `board` | Node | `board/package.json` | `board/package-lock.json` | 12% | 1 Bootable (could be 2) |
| `cli` | `cli` | Python | `cli/requirements.txt` | none | 19% | 1 Bootable (could be 2) |

Repo level: 1 Bootable. The repo level is the lowest level among active components, the assessed components with at least 10% of changes over 90 days; a component joins or leaves that set only after two audits on the same side of the line, except that one the last audit didn't have joins at once; when no assessed component reaches 10%, the largest sets it; and components the audit can't assess never set it.

Unowned code share: 66.2% of recent changes sit outside any component or satellite (mostly skills/, docs/ and media/).

Fault reach: board: faults planted in 1 of 3 source files; cli: faults planted in 1 of 1 source file.

What holds the repo at Level 1:

- `board`: tests catch planted faults, not proven (caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing; missed: change_constant at board/pack.js:4, change_constant at board/pack.js:100, change_constant at board/pack.js:101, change_constant at board/pack.js:175, change_constant at board/pack.js:9, change_constant at board/pack.js:6, change_constant at board/pack.js:145, change_constant at board/pack.js:161, change_constant at board/pack.js:162, change_constant at board/pack.js:148, change_constant at board/pack.js:149, change_constant at board/pack.js:164, boundary_flip at board/pack.js:101, change_constant at board/pack.js:165, change_constant at board/pack.js:166).
- `cli`: tests catch planted faults, not proven (caught 16 of 30 planted faults (53%): inconclusive, between 36% and 70%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to cli/slow.py left the tests passing; missed: negate_condition at cli/slow.py:746, change_constant at cli/slow.py:556, change_constant at cli/slow.py:664, change_constant at cli/slow.py:882, change_constant at cli/slow.py:920, shift_by_one at cli/slow.py:755, negate_condition at cli/slow.py:736, change_constant at cli/slow.py:436, change_constant at cli/slow.py:594, negate_condition at cli/slow.py:416, negate_condition at cli/slow.py:395, change_constant at cli/slow.py:965, negate_condition at cli/slow.py:631, change_constant at cli/slow.py:167).

- **Standard level:** Level 1 needs: installs in a clean environment, builds in a clean environment and passes every test in a clean environment. Level 2 needs: tests pass with the network cut, build, lint, type-check and test commands pass, tests catch planted faults, agent instructions are accurate, normal work needs no production access, a frozen install reproduces the lockfile, emulated backing services pass two consecutive resettable offline runs, external API calls use local offline stubs with zero public egress, the service boots offline, passes readiness, runs a smoke path, and exits cleanly and database migrations apply cleanly and API specs validate with zero drift.

### Agent PR outcomes

Not measured: outcomes need the external-systems tier and `readiness outcomes`.

### Agent assets already in the repo

| Asset | Path | Authors | Last changed | Status |
|---|---|---|---|---|
| skill | `.agents/skills/readiness/SKILL.md` | unknown | n/a | Present |
| skill | `.claude/skills/readiness/SKILL.md` | unknown | n/a | Present |
| environment | `.cursor/environment.json` | Andres Valero | Dec 9 | Present |
| skill | `.cursor/skills/readiness/SKILL.md` | unknown | n/a | Present |
| agents_md | `AGENTS.md` | Andres Valero | Dec 9 | Replays |

Missing: hooks.

### Other signals (informational, not scored)

| Signal | Found | Detail |
|---|---|---|
| CI config | yes | .github/workflows/test.yml, and it runs tests |
| A way to run one test file | no | board: its test command shows no way to run one file; cli: unittest takes a module |
| Sample env file | yes | .env.example names all 13 environment variables the code reads (SLOW_CI_TIMEOUT, SLOW_CLAUDE_ARGS, SLOW_CLAUDE_ENV, SLOW_MAX, SLOW_MERGE_METHOD and 8 more) |
| Worktree and port isolation | yes | no fixed ports or machine-specific absolute paths in the setup and scripts |
| AGENTS.md length | yes | 339 words |
| A scripted way to drive the app | n/a | no app to drive: every assessed component is an exempt pure library |
| Flaky test reruns | no | no flaky test reruns observed during this audit |

These don't set a level. Only the drive-the-app signal can add a roadmap step: a later one, for a component already at Level 2.

### How each result was reached

Every level, every unproven or not-assessed result and every finding, with what ran, where it ran, what happened and the rule that produced the result.

#### Levels

| Result for | Result | What ran | Where it ran | What happened | Rule |
|---|---|---|---|---|---|
| repo | Level 1 (could be 2) | the level rules over the active components, board and cli | in a clean docker container (node:22-bookworm) | Set by board and cli, held by board: tests catch planted faults, not proven (caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing; missed: change_constant at board/pack.js:4, change_constant at board/pack.js:100, change_constant at board/pack.js:101, change_constant at board/pack.js:175, change_constant at board/pack.js:9, change_constant at board/pack.js:6, change_constant at board/pack.js:145, change_constant at board/pack.js:161, change_constant at board/pack.js:162, change_constant at board/pack.js:148, change_constant at board/pack.js:149, change_constant at board/pack.js:164, boundary_flip at board/pack.js:101, change_constant at board/pack.js:165, change_constant at board/pack.js:166) and cli: tests catch planted faults, not proven (caught 16 of 30 planted faults (53%): inconclusive, between 36% and 70%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to cli/slow.py left the tests passing; missed: negate_condition at cli/slow.py:746, change_constant at cli/slow.py:556, change_constant at cli/slow.py:664, change_constant at cli/slow.py:882, change_constant at cli/slow.py:920, shift_by_one at cli/slow.py:755, negate_condition at cli/slow.py:736, change_constant at cli/slow.py:436, change_constant at cli/slow.py:594, negate_condition at cli/slow.py:416, negate_condition at cli/slow.py:395, change_constant at cli/slow.py:965, negate_condition at cli/slow.py:631, change_constant at cli/slow.py:167). | The repo level is the lowest level among active components, the assessed components with at least 10% of changes over 90 days; a component joins or leaves that set only after two audits on the same side of the line, except that one the last audit didn't have joins at once; when no assessed component reaches 10%, the largest sets it; and components the audit can't assess never set it. |
| board | Level 1 (could be 2) | `node --version && npm --version && python3 --version` (pass), `npm ci --prefix board` (pass), `npm ci` in `board` (not run) and `npm run test` in `board` (pass) | in a clean docker container (node:22-bookworm) | Held at Level 1 by tests catch planted faults: not proven (caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing; missed: change_constant at board/pack.js:4, change_constant at board/pack.js:100, change_constant at board/pack.js:101, change_constant at board/pack.js:175, change_constant at board/pack.js:9, change_constant at board/pack.js:6, change_constant at board/pack.js:145, change_constant at board/pack.js:161, change_constant at board/pack.js:162, change_constant at board/pack.js:148, change_constant at board/pack.js:149, change_constant at board/pack.js:164, boundary_flip at board/pack.js:101, change_constant at board/pack.js:165, change_constant at board/pack.js:166) | Level 1 needs: installs in a clean environment, builds in a clean environment and passes every test in a clean environment. Level 2 needs: tests pass with the network cut, build, lint, type-check and test commands pass, tests catch planted faults, agent instructions are accurate, normal work needs no production access, a frozen install reproduces the lockfile, emulated backing services pass two consecutive resettable offline runs, external API calls use local offline stubs with zero public egress, the service boots offline, passes readiness, runs a smoke path, and exits cleanly and database migrations apply cleanly and API specs validate with zero drift. A component's level is the highest whose conditions are all met; Level 3 and 4 also need agent PR outcomes against targets. |
| cli | Level 1 (could be 2) | `node --version && npm --version && python3 --version` (pass), `npm ci --prefix board` (pass), `python3 -m venv .readiness-venv && .readiness-venv/bin/pip install -q --disable-pip-version-check -r requirements.txt` in `cli` (not run) and `python3 -m unittest discover -s . -v` in `cli` (pass) | in a clean docker container (node:22-bookworm) | Held at Level 1 by tests catch planted faults: not proven (caught 16 of 30 planted faults (53%): inconclusive, between 36% and 70%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to cli/slow.py left the tests passing; missed: negate_condition at cli/slow.py:746, change_constant at cli/slow.py:556, change_constant at cli/slow.py:664, change_constant at cli/slow.py:882, change_constant at cli/slow.py:920, shift_by_one at cli/slow.py:755, negate_condition at cli/slow.py:736, change_constant at cli/slow.py:436, change_constant at cli/slow.py:594, negate_condition at cli/slow.py:416, negate_condition at cli/slow.py:395, change_constant at cli/slow.py:965, negate_condition at cli/slow.py:631, change_constant at cli/slow.py:167) | Level 1 needs: installs in a clean environment, builds in a clean environment and passes every test in a clean environment. Level 2 needs: tests pass with the network cut, build, lint, type-check and test commands pass, tests catch planted faults, agent instructions are accurate, normal work needs no production access, a frozen install reproduces the lockfile, emulated backing services pass two consecutive resettable offline runs, external API calls use local offline stubs with zero public egress, the service boots offline, passes readiness, runs a smoke path, and exits cleanly and database migrations apply cleanly and API specs validate with zero drift. A component's level is the highest whose conditions are all met; Level 3 and 4 also need agent PR outcomes against targets. |

#### Conditions

| Result for | Result | What ran | Where it ran | What happened | Rule |
|---|---|---|---|---|---|
| board: installs in a clean environment | met | `npm ci --prefix board` (pass) | in a clean docker container (node:22-bookworm) | install passed | Level 1 needs it: installs in a clean environment (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. |
| board: builds in a clean environment | met | `npm ci --prefix board` (pass) | in a clean docker container (node:22-bookworm) | no build step; follows the install | Level 1 needs it: builds in a clean environment (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. |
| board: passes every test in a clean environment | met | `npm run test` in `board` (pass) | in a clean docker container (node:22-bookworm) | test passed (the runner's count couldn't be read) | Level 1 needs it: passes every test in a clean environment (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. Tests run with the container's network switched off, so a test that needs the internet fails. |
| board: tests pass with the network cut | met | `npm run test` in `board` (pass) | in a clean docker container (node:22-bookworm) | passed with the network cut | Level 2 needs it: tests pass with the network cut (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. Tests run with the container's network switched off, so a test that needs the internet fails. |
| board: build, lint, type-check and test commands pass | met | `npm run test` in `board` (pass) | in a clean docker container (node:22-bookworm) | 1 commands pass | Level 2 needs it: build, lint, type-check and test commands pass (Build, lint, type-check and test commands pass). Met means it ran at the strength the check requires and passed. A type-check that passes counts only once it fails on a known type error the audit adds, in a throwaway copy, to the most recently changed TypeScript or Python file the tests import, and passes again once the line is removed; a component whose tests import neither counts on the exit code alone. A lint command that passes counts only once it fails on a planted lint violation in a throwaway copy and passes again once the line is removed; a component with no eligible file counts on the exit code alone. |
| board: tests catch planted faults | not proven | caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing; missed: change_constant at board/pack.js:4, change_constant at board/pack.js:100, change_constant at board/pack.js:101, change_constant at board/pack.js:175, change_constant at board/pack.js:9, change_constant at board/pack.js:6, change_constant at board/pack.js:145, change_constant at board/pack.js:161, change_constant at board/pack.js:162, change_constant at board/pack.js:148, change_constant at board/pack.js:149, change_constant at board/pack.js:164, boundary_flip at board/pack.js:101, change_constant at board/pack.js:165, change_constant at board/pack.js:166 | not run | caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing; missed: change_constant at board/pack.js:4, change_constant at board/pack.js:100, change_constant at board/pack.js:101, change_constant at board/pack.js:175, change_constant at board/pack.js:9, change_constant at board/pack.js:6, change_constant at board/pack.js:145, change_constant at board/pack.js:161, change_constant at board/pack.js:162, change_constant at board/pack.js:148, change_constant at board/pack.js:149, change_constant at board/pack.js:164, boundary_flip at board/pack.js:101, change_constant at board/pack.js:165, change_constant at board/pack.js:166 | Level 2 needs it: tests catch planted faults (Tests catch planted faults). Not proven means it didn't run, or ran below the strength the check requires. |
| repo: agent instructions are accurate | met | `python3 -m unittest discover -s . -v` in `cli` (pass) and `python3 -m unittest discover -s cli` (pass) | in a clean docker container (node:22-bookworm) | 24 of 27 instruction items check out; 3 were skipped as vendored-skill, placeholder, interactive or package-adding commands | Level 2 needs it: agent instructions are accurate (Agent instructions are accurate). Met means it ran at the strength the check requires and passed. |
| repo: normal work needs no production access | met | nothing ran for it | read from the audited commit's files, nothing ran | no blocking safety findings from 12 secret patterns over 39 files | Level 2 needs it: normal work needs no production access (Normal work needs no production access). Met means it ran at the strength the check requires and passed. |
| board: a frozen install reproduces the lockfile | met | frozen install reproduced the lockfile | in a clean docker container (node:22-bookworm) | frozen install reproduced the lockfile | Level 2 needs it: a frozen install reproduces the lockfile (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. |
| board: emulated backing services pass two consecutive resettable offline runs | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (board is a pure library) | Level 2 needs it: emulated backing services pass two consecutive resettable offline runs (Emulated backing services are offline and resettable). Met means it ran at the strength the check requires and passed. |
| board: external API calls use local offline stubs with zero public egress | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (board is a pure library) | Level 2 needs it: external API calls use local offline stubs with zero public egress (External API calls use local offline stubs). Met means it ran at the strength the check requires and passed. |
| board: the service boots offline, passes readiness, runs a smoke path, and exits cleanly | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (board is a pure library) | Level 2 needs it: the service boots offline, passes readiness, runs a smoke path, and exits cleanly (Service boots offline and passes a live smoke check). Met means it ran at the strength the check requires and passed. |
| board: database migrations apply cleanly and API specs validate with zero drift | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (board is a pure library) | Level 2 needs it: database migrations apply cleanly and API specs validate with zero drift (Migrations and API contracts validate cleanly). Met means it ran at the strength the check requires and passed. |
| board: tests catch faults on recent real changes (Q6) | not yet measured | nothing ran for it | not run | held-out Q6 real-change verification hasn't been measured | Level 3 needs it: tests catch faults on recent real changes (Q6) (Tests catch faults on recent real changes (Q6)). Not yet measured means the audit lacked an input the condition is measured from; that never counts against the repo. |
| board: external API stubs match pinned upstream contracts (Path A) | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (board is a pure library) | Level 3 needs it: external API stubs match pinned upstream contracts (Path A) (External API stubs match pinned upstream contracts). Met means it ran at the strength the check requires and passed. |
| board: exposed API specs pass breaking-change diff checks | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (board is a pure library) | Level 3 needs it: exposed API specs pass breaking-change diff checks (Exposed APIs have no unannounced breaking changes). Met means it ran at the strength the check requires and passed. |
| repo: branch protection, CODEOWNERS, and minimal CI permissions are enforced | not met | safety.blast_radius (not_met) | read from the audited commit's files, nothing ran | branch protection unknown; 3 sensitive path(s) uncovered in CODEOWNERS; CI permissions/OIDC not_met | Level 3 needs it: branch protection, CODEOWNERS, and minimal CI permissions are enforced (Programmatic blast-radius controls are enforced). Not met means it ran and failed, or the repo lacks what it needs. |
| repo: local checks agree with CI at HEAD | not yet measured | nothing ran for it | read from the audited commit's files, nothing ran | CI-at-HEAD parity hasn't been verified | Level 3 needs it: local checks agree with CI at HEAD (Local checks match GitHub CI at HEAD). Not yet measured means the audit lacked an input the condition is measured from; that never counts against the repo. |
| repo: 14-day agent PR revert rate stays within ceiling | not yet measured | nothing ran for it | read from the audited commit's files, nothing ran | 14-day agent PR revert rate hasn't been measured | Level 3 needs it: 14-day agent PR revert rate stays within ceiling (Programmatic blast-radius controls are enforced). Not yet measured means the audit lacked an input the condition is measured from; that never counts against the repo. |
| repo: worktree and port isolation holds under concurrent runs | met | worktree and port isolation scan | read from the audited commit's files, nothing ran | no fixed ports or machine-specific absolute paths in the setup and scripts | Level 4 needs it: worktree and port isolation holds under concurrent runs (Programmatic blast-radius controls are enforced). Met means it ran at the strength the check requires and passed. |
| repo: toolchain versions are pinned | met | nothing ran for it | read from the audited commit's files, nothing ran | pinned in board/package.json engines.node | Reported with Level 1; no level waits on it alone: toolchain versions are pinned (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. |
| cli: installs in a clean environment | met | `npm ci --prefix board` (pass) | in a clean docker container (node:22-bookworm) | install passed | Level 1 needs it: installs in a clean environment (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. |
| cli: builds in a clean environment | met | `npm ci --prefix board` (pass) | in a clean docker container (node:22-bookworm) | no build step; follows the install | Level 1 needs it: builds in a clean environment (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. |
| cli: passes every test in a clean environment | met | `python3 -m unittest discover -s . -v` in `cli` (pass) | in a clean docker container (node:22-bookworm) | test passed (42 of 43 tests) | Level 1 needs it: passes every test in a clean environment (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. Tests run with the container's network switched off, so a test that needs the internet fails. |
| cli: tests pass with the network cut | met | `python3 -m unittest discover -s . -v` in `cli` (pass) | in a clean docker container (node:22-bookworm) | passed with the network cut | Level 2 needs it: tests pass with the network cut (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. Tests run with the container's network switched off, so a test that needs the internet fails. |
| cli: build, lint, type-check and test commands pass | met | `python3 -m unittest discover -s . -v` in `cli` (pass) | in a clean docker container (node:22-bookworm) | 1 commands pass | Level 2 needs it: build, lint, type-check and test commands pass (Build, lint, type-check and test commands pass). Met means it ran at the strength the check requires and passed. A type-check that passes counts only once it fails on a known type error the audit adds, in a throwaway copy, to the most recently changed TypeScript or Python file the tests import, and passes again once the line is removed; a component whose tests import neither counts on the exit code alone. A lint command that passes counts only once it fails on a planted lint violation in a throwaway copy and passes again once the line is removed; a component with no eligible file counts on the exit code alone. |
| cli: tests catch planted faults | not proven | caught 16 of 30 planted faults (53%): inconclusive, between 36% and 70%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to cli/slow.py left the tests passing; missed: negate_condition at cli/slow.py:746, change_constant at cli/slow.py:556, change_constant at cli/slow.py:664, change_constant at cli/slow.py:882, change_constant at cli/slow.py:920, shift_by_one at cli/slow.py:755, negate_condition at cli/slow.py:736, change_constant at cli/slow.py:436, change_constant at cli/slow.py:594, negate_condition at cli/slow.py:416, negate_condition at cli/slow.py:395, change_constant at cli/slow.py:965, negate_condition at cli/slow.py:631, change_constant at cli/slow.py:167 | not run | caught 16 of 30 planted faults (53%): inconclusive, between 36% and 70%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to cli/slow.py left the tests passing; missed: negate_condition at cli/slow.py:746, change_constant at cli/slow.py:556, change_constant at cli/slow.py:664, change_constant at cli/slow.py:882, change_constant at cli/slow.py:920, shift_by_one at cli/slow.py:755, negate_condition at cli/slow.py:736, change_constant at cli/slow.py:436, change_constant at cli/slow.py:594, negate_condition at cli/slow.py:416, negate_condition at cli/slow.py:395, change_constant at cli/slow.py:965, negate_condition at cli/slow.py:631, change_constant at cli/slow.py:167 | Level 2 needs it: tests catch planted faults (Tests catch planted faults). Not proven means it didn't run, or ran below the strength the check requires. |
| cli: a frozen install reproduces the lockfile | met | frozen install reproduced the lockfile | in a clean docker container (node:22-bookworm) | frozen install reproduced the lockfile | Level 2 needs it: a frozen install reproduces the lockfile (Setup works from a clean checkout). Met means it ran at the strength the check requires and passed. |
| cli: emulated backing services pass two consecutive resettable offline runs | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (cli is a pure library) | Level 2 needs it: emulated backing services pass two consecutive resettable offline runs (Emulated backing services are offline and resettable). Met means it ran at the strength the check requires and passed. |
| cli: external API calls use local offline stubs with zero public egress | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (cli is a pure library) | Level 2 needs it: external API calls use local offline stubs with zero public egress (External API calls use local offline stubs). Met means it ran at the strength the check requires and passed. |
| cli: the service boots offline, passes readiness, runs a smoke path, and exits cleanly | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (cli is a pure library) | Level 2 needs it: the service boots offline, passes readiness, runs a smoke path, and exits cleanly (Service boots offline and passes a live smoke check). Met means it ran at the strength the check requires and passed. |
| cli: database migrations apply cleanly and API specs validate with zero drift | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (cli is a pure library) | Level 2 needs it: database migrations apply cleanly and API specs validate with zero drift (Migrations and API contracts validate cleanly). Met means it ran at the strength the check requires and passed. |
| cli: tests catch faults on recent real changes (Q6) | not yet measured | nothing ran for it | not run | held-out Q6 real-change verification hasn't been measured | Level 3 needs it: tests catch faults on recent real changes (Q6) (Tests catch faults on recent real changes (Q6)). Not yet measured means the audit lacked an input the condition is measured from; that never counts against the repo. |
| cli: external API stubs match pinned upstream contracts (Path A) | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (cli is a pure library) | Level 3 needs it: external API stubs match pinned upstream contracts (Path A) (External API stubs match pinned upstream contracts). Met means it ran at the strength the check requires and passed. |
| cli: exposed API specs pass breaking-change diff checks | met | archetype classification (library) | read from the audited commit's files, nothing ran | exempt: library_component (cli is a pure library) | Level 3 needs it: exposed API specs pass breaking-change diff checks (Exposed APIs have no unannounced breaking changes). Met means it ran at the strength the check requires and passed. |

#### Agent instructions

<details><summary>Every instruction item</summary>

| Result for | Result | What ran | Where it ran | What happened | Rule |
|---|---|---|---|---|---|
| AGENTS.md:7 | checks out | `python3 -m unittest discover -s cli` | in a clean docker container (node:22-bookworm) | it exited 0 | A command that passes the static checks runs in a copy of the repo and must exit 0. |
| AGENTS.md:10 | skipped | `python3 ~/.claude/skills/anti-ai-writing/scripts/slop-lint.py <file>` | not run | not replayed: it has a placeholder to fill in | A command with a placeholder to fill in can't be run as written. |
| AGENTS.md:14 | checks out | checked that `cli/slow.py` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:14 | checks out | checked that `board/rules.js` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:14 | checks out | checked that `cli/test_slow.py` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:14 | checks out | checked that `board/rules.test.js` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:27 | checks out | checked that `skills/slow-run/SKILL.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:31 | checks out | checked that `.agents/skills/agent-readiness/` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:31 | checks out | checked that `skills/readiness/SKILL.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:33 | skipped | `npm test` | not run | not replayed: package.json has no "test" script, board/package.json has one, and the line doesn't say which folder it runs in | A command written without its folder, whose script or file is in another package of the repo, runs in one of those packages, and the line doesn't say which, so it isn't replayed. |
| AGENTS.md:33 | checks out | checked that `board/` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:33 | skipped | `node rules.test.js` | not run | not replayed: rules.test.js isn't in the root, board/ has one, and the line doesn't say which folder it runs in | A command written without its folder, whose script or file is in another package of the repo, runs in one of those packages, and the line doesn't say which, so it isn't replayed. |
| AGENTS.md:35 | checks out | checked that `cli/requirements.txt` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:35 | checks out | checked that `cli/` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:37 | checks out | checked that `.cursor/environment.json` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:37 | checks out | checked that `.agent-readiness/policy.json` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| AGENTS.md:37 | checks out | `python3 -m unittest discover -s . -v` in cli | in a clean docker container (node:22-bookworm) | it runs the same command as the test check, which passed | An instruction that runs the same command as a check the audit already ran takes that check's result, and a failure counts once, under the check, not again as a wrong instruction. |
| .agents/skills/readiness/SKILL.md:13 | checks out | checked that `SKILL.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| .agents/skills/readiness/SKILL.md:17 | checks out | checked that `.agents/skills/agent-readiness/SKILL.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| .agents/skills/readiness/SKILL.md:33 | checks out | checked that `RELEASE.json` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| .agents/skills/readiness/SKILL.md:66 | checks out | checked that `AGENTS.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| README.md:9 | checks out | checked that `docs/slow-run.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| README.md:18 | checks out | checked that `GUIDE.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| README.md:20 | checks out | checked that `AGENTS.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| README.md:20 | checks out | checked that `skills/slow-run/SKILL.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| README.md:22 | checks out | checked that `skills/readiness/SKILL.md` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |
| README.md:22 | checks out | checked that `skills/readiness/install.sh` exists | read from the audited commit's files, nothing ran | it exists | A file or folder the instructions name must exist in the repo, next to the instruction file, at the root or inside the package that owns it. |

</details>

### Evidence log

<details><summary>All evidence</summary>

| ID | Check | Component | What ran | Result |
|---|---|---|---|---|
| `ev-001` | `safety.execution_boundary` | repo | (read from files) | pass: no blocking findings; 0 items listed for review |
| `ev-002` | `bootstrap.cold_replay` | repo | (read from files) | pass: toolchain pinned in board/package.json engines.node |
| `ev-003` | `bootstrap.cold_replay` | repo | node --version && npm --version && python3 --version (ran in a clean container, under 1 s) | pass: doctor passed |
| `ev-004` | `bootstrap.cold_replay` | repo | npm ci --prefix board (ran in a clean container, under 1 s) | pass: install passed |
| `ev-005` | `bootstrap.cold_replay` | board | npm run test (ran in a clean container, under 1 s) | pass: test passed (the runner's count couldn't be read) |
| `ev-006` | `bootstrap.cold_replay` | cli | python3 -m unittest discover -s . -v (ran in a clean container, 18 s) | pass: test passed (42 of 43 tests) |
| `ev-007` | `bootstrap.cold_replay` | board | (ran in a clean container) | pass: frozen install reproduced the lockfile |
| `ev-008` | `bootstrap.cold_replay` | cli | (ran in a clean container) | pass: frozen install reproduced the lockfile |
| `ev-009` | `verify.behavioral_oracle` | board | (not run) | not_run: caught 15 of 30 planted faults (50%): inconclusive, between 33% and 67%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to board/pack.js left the tests passing; missed: change_constant at… |
| `ev-010` | `verify.behavioral_oracle` | cli | (not run) | not_run: caught 16 of 30 planted faults (53%): inconclusive, between 36% and 70%, too few to tell strong tests from weak ones; the cap of 30 was reached; a comment added to cli/slow.py left the tests passing; missed: negate_condition at… |
| `ev-011` | `context.instructions_verified` | repo | python3 -m unittest discover -s cli (ran in a clean container, 18 s) | pass: AGENTS.md:7 `python3 -m unittest discover -s cli` replays |

Rerun a step from a clean checkout of `da8cb8f`. Each command keeps the network on, where the audit ran tests and planted faults offline, and it writes into the folder it runs in: run it in a fresh clone, not your working checkout.

- `ev-003`: `docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp/home -e CI=1 -v "$PWD":/work -w /work node:22-bookworm@sha256:e13726ca604184d7a91fcacab1fc09eefd642dc28e79ac34e85540dd93b78cfb bash -c 'SA_READINESS_IMAGE_PATH="$PATH" exec bash -lc '\''export PATH="$SA_READINESS_IMAGE_PATH:$PATH"; unset SA_READINESS_IMAGE_PATH; mkdir -p "$HOME" && node --version && npm --version && python3 --version'\'''`
- `ev-004`: `docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp/home -e CI=1 -v "$PWD":/work -w /work node:22-bookworm@sha256:e13726ca604184d7a91fcacab1fc09eefd642dc28e79ac34e85540dd93b78cfb bash -c 'SA_READINESS_IMAGE_PATH="$PATH" exec bash -lc '\''export PATH="$SA_READINESS_IMAGE_PATH:$PATH"; unset SA_READINESS_IMAGE_PATH; mkdir -p "$HOME" && npm ci --prefix board'\'''`
- `ev-005`: `docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp/home -e CI=1 -v "$PWD":/work -w /work node:22-bookworm@sha256:e13726ca604184d7a91fcacab1fc09eefd642dc28e79ac34e85540dd93b78cfb bash -c 'SA_READINESS_IMAGE_PATH="$PATH" exec bash -lc '\''export PATH="$SA_READINESS_IMAGE_PATH:$PATH"; unset SA_READINESS_IMAGE_PATH; mkdir -p "$HOME" && npm ci --prefix board && (cd board && npm run test)'\'''`
- `ev-006`: `docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp/home -e CI=1 -v "$PWD":/work -w /work node:22-bookworm@sha256:e13726ca604184d7a91fcacab1fc09eefd642dc28e79ac34e85540dd93b78cfb bash -c 'SA_READINESS_IMAGE_PATH="$PATH" exec bash -lc '\''export PATH="$SA_READINESS_IMAGE_PATH:$PATH"; unset SA_READINESS_IMAGE_PATH; mkdir -p "$HOME" && npm ci --prefix board && (cd cli && python3 -m unittest discover -s . -v)'\'''`
- `ev-011`: `docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp/home -e CI=1 -v "$PWD":/work -w /work node:22-bookworm@sha256:e13726ca604184d7a91fcacab1fc09eefd642dc28e79ac34e85540dd93b78cfb bash -c 'SA_READINESS_IMAGE_PATH="$PATH" exec bash -lc '\''export PATH="$SA_READINESS_IMAGE_PATH:$PATH"; unset SA_READINESS_IMAGE_PATH; mkdir -p "$HOME" && npm ci --prefix board && python3 -m unittest discover -s cli'\'''`

</details>

Evidence strength, weakest to strongest: stated in docs, read from files, ran on host, ran in a clean container or on a disposable VM, confirmed by outcomes. A check passes only at its required strength.

## About this report

Audited Dec 9, 2026 at da8cb8f. Scripts match the agent-readiness-v0.3.0 manifest bundled with this copy; the published release isn't checked here, and the seal is an unkeyed digest (local, not ci-attested), which shows edits but not who sealed it.

- **Audit:** aud-2026-12-09-da8cb8f-52c5
- **Commit:** da8cb8f (clean tree)
- **Rubric:** 2027-01
- **Permission tier:** local-exec
- **Seal:** Scripts match the agent-readiness-v0.3.0 manifest bundled with this copy; the published release isn't checked here, and the seal is an unkeyed digest (local, not ci-attested), which shows edits but not who sealed it
- **Integrity:** unsigned: the seal is a digest that shows edits, but anyone with the scripts could reseal an edited audit
- **Skill digest:** 7a46cd0c9fee
- **Planted faults:** chosen from the code, so they stay the same until the component's code or tests change
- **Replay environment:** docker container, node:22-bookworm; the network is on for the install and build and switched off for tests, type-checks and planted faults, so a test that needs the internet fails here
- **Environment self-check:** passed: mount visible, mount writable, run user, git identity, network cut
- **Command config:** .agent-readiness/config.json in the audited commit named `python3 -m unittest discover -s . -v` as the test command for cli, reviewed by Andrés Valero: The repo runs the CLI tests with python3 -m unittest from cli/.; each replaced the scan's command of that kind.
- **Stored in:** .agent-readiness/history/audits/aud-2026-12-09-da8cb8f-52c5

---

Generated from `report.json` by the agent-readiness skill; `report.html` is the same report as a page. For signed reports, set SA_READINESS_SEAL_KEY from a CI secret where the audit runs.
