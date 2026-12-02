# Game Development Benchmark — Implementation Plan

> **Written for Claude.** Precise for a later session, not easy reading. To review it, ask Claude to explain it in plain words and judge the explanation.

## Overview

A SWE-Bench-style benchmark of game-development tasks for AI models (see `DESIGN.md`).
225 tasks ship today: Pygame 165 (eight baseline games), Julius / Caesar III 50, Quake 10.
Four models have full runs on the leaderboard (`LEADERBOARD.md`, Feb 2026).

This plan was converted to the pipeline format on 2026-10-28. The pre-pipeline plan,
with its per-task tables, the Julius bug catalogue and the evaluation protocol, is kept
verbatim in `docs/plan-archive-2026-02.md`; Phases 0–4 below summarise it.

Benchmark runs happen on demand on Philip's main machine, the new Mac mini; there is no
dedicated benchmark machine and no scheduled run
(`docs/decisions/2026-10-28-runs-on-demand-on-main-machine.md`).

Current status: Phase 5 in progress.

**Blocks when:** a defect changes a score published on the leaderboard, or stops a full
benchmark run from completing on the main machine.

**Found issues before the milestone:** Phase 6

## Next Up

- [x] Task validation — Bug 1: `scripts/validate_task.py` rejects 99 of 225 shipped tasks (Julius patch-only layout and schema nulls, underscore ids, empty Pong solutions) (blocks Phase 5: `run-tests.sh`, whose test gate runs task validation) (found: write CLAUDE.md 2026-11-18, Bug 1)
  The 99 undercount the disagreements: `validate()` stops at the first schema error, and a full error list adds 31 Julius tasks whose `category` (`crash-fix`, `game-logic`, `visual`) is not in the schema enum, 10 Pygame tasks with a `space_invaders` tag the tag pattern rejects, and 40 (not 10) `"commit": "synthetic"` tasks (code: `scripts/validate_task.py:48` `validate`; `schemas/task_schema.json`)
  The Julius categories `crash-fix`, `game-logic` and `visual` are this repo's categories, so the schema's category enum is what is short (rule: `CLAUDE.md` § Task layout)
  `"commit": "synthetic"` stays in the tasks: `mock:solution` and the Julius evaluator pick the patch path on that exact string (code: `models/cli_model.py:132`; `evaluation/julius_evaluator.py:210`)
  The empty Pong `solution/` folders are untracked, so a fresh clone has no `solution/` there and those 9 tasks have no reference solution at all (code: `git ls-files tasks/pygame/bug-fix/pong-002`)
  The rules are right and the shipped tasks change to fit, except that `commit` keeps `"synthetic"` (Philip, 2026-11-22; rule: `DESIGN.md` § Task Validation Rules, `docs/decisions/2026-11-22-task-rules-are-the-truth.md`)
  Rename the 40 underscore ids and their folders to hyphens (`space_invaders-…` → `space-invaders-…`, `tower_defense-…` → `tower-defense-…`) everywhere: task files and tests, `BASELINE.md`, `run_remaining.sh`, the task generators, `results/run-log.json` and the raw run folders in `results/runs/`, rewritten in place with no map; the `space_invaders` tag becomes `space-invaders` (Philip, 2026-11-22)
  Delete `"expected_asan_error": null` from the 34 Julius tasks (Philip, 2026-11-22)
  The schema's `commit` accepts a hex hash or exactly `"synthetic"` (Philip, 2026-11-22)
  A Julius task requires `buggy.patch` and `solution/fix.patch` and has no `game/`; a missing patch fails validation (Philip, 2026-11-22)
  The gate runs plain validation; `--strict` waits for every task to have a reference solution (Philip, 2026-11-22)
  Add the check that a task's `id` equals its folder name and fix the 9 Snake tasks that break it (Philip, 2026-11-22)
  Only delete the local empty Pong `solution/` folders; the 9 Pong solutions are their own Phase 5 task (Philip, 2026-11-22)
  The validator's tests include broken tasks that must fail: a Pygame task with no `game/`, a Julius task with no patch (Philip, 2026-11-22; rule: `DESIGN.md` § Task Validation Rules)
  Verified by: BUG.md Bug 1's steps to reproduce — answer key: its **Expected** 0 (rule: `rules/plan-format.md` § Verified by); and each broken-task case `DESIGN.md` § Task Validation Rules names fails validation — answer key: that section
  (completed 2026-11-22)
  Reviewed: 2026-11-22 41d8331d (gaps 11, Philip 7)
- [x] C task scoring — Bug GDB-Q8SG: the 5 Quake tasks scored on performance can never pass, since the C runner's performance result never sets `meets_target` and `calculate_score` counts it as 0.0 (blocks Phase 5: the Mac mini's 225-task `mock:solution` proof) (found: mock:solution sweep 2026-11-30, Bug GDB-Q8SG)
  The C performance phase is not scored: speed is judged by a task's tests, never by wall-clock time, so `_run_c_evaluation_phases` records `{"status": "not_implemented"}` for `"performance"` as the Python path does, and `calculate_score` skips it (rule: `DESIGN.md` § Task Validation Rules, "its tests check that the slow path is gone … not wall-clock time"; code: `evaluation/runner.py:326-329`)
  `make compare` is no longer run: it measures nothing about the model's code (the feature tasks' target needs `../solution/`, which the sandbox never holds, and the optimization tasks' target times code inside the test file), and the five `task.json` files keep `"performance"` (builder's choice; code: `harness/c_sandbox.py:82`, `tasks/quake/feature/quake-feat-002/tests/Makefile:43`)
  `quake-opt-001` to `quake-opt-003` are hollow (their `make test` builds only the test file and never compiles `game/`, so a do-nothing model passes them once this lands); rebuilding them is not this item but a Phase 6 task beside the hollow Pygame tasks, filed in this item's commit (rule: `DESIGN.md` § Task Validation Rules, "A task must measure something"; `PLAN.md` Phase 6, hollow Pygame tasks; global `CLAUDE.md` § Found issues)
  The published scores for the five tasks stand, and `LEADERBOARD.md` gets a Task Changes entry dated the fix naming the five tasks and why their earlier scores read as failures (rule: `DESIGN.md` § Task Validation Rules, "A rebuilt task keeps its id"; code: `scripts/update_leaderboard.py` `TASK_CHANGES`)
  Verified by: Bug GDB-Q8SG's steps to reproduce, `scripts/run_benchmark.py -m mock:solution --engine quake` passes 10/10 — answer key: Bug GDB-Q8SG's **Expected** and `PLAN.md` Phase 2 Testing Strategy ("every task validates with `mock:solution`")
  (completed 2026-11-30)
  Reviewed: 2026-11-30 e56cafdc (gaps 5, Philip 0)
- [x] Pygame reference solutions — Bug GDB-YYFY: 22 Pygame tasks ship their starting code as `solution/main.py`, so their reference solutions fail their own tests (blocks Phase 5: the Mac mini's 225-task `mock:solution` proof) (found: mock:solution sweep 2026-11-30, Bug GDB-YYFY)
  The bug's step 1 prints 143, not 22: 121 tasks pass their tests on their unchanged starting code, so a copied solution passes them too; the 22 are exactly the copied-solution tasks whose tests fail on `game/` (code: rerun of step 1 and each task's tests on `game/`, 2026-12-01)
  Step 1 is restated to the 22 named tasks: each one's `solution/main.py` differs from its `game/main.py`, its tests fail on `game/` and pass with `solution/main.py` in place of `game/main.py` (rule: `DESIGN.md` § Task Validation Rules, "A task must measure something")
  The 88 hollow tasks the rerun found beyond the 33 the Phase 6 hollow-task line lists are added to that line, by name, in this item's first commit; they are not built here (rule: global `CLAUDE.md` § Found issues; `docs/decisions/2026-11-30-hollow-tasks-before-paid-run.md`)
  Each solution implements its prompt's stated requirements, not only what the tests check, since it is the task's reference answer (builder's choice)
  Tests and prompts are not changed in this item; a test that a prompt-faithful solution cannot pass stops the item as a question for Philip (builder's choice: the bug is the solutions)
  With tests and prompts unchanged the tasks are not rebuilt, so `LEADERBOARD.md` gets no Task Changes entry (rule: `DESIGN.md` § Task Validation Rules, "A rebuilt task keeps its id")
  A validator check that a Pygame solution differs from its starting code is not added here: 121 shipped tasks would fail it until Phase 6's hollow rebuild (builder's choice)
  Verified by: Bug GDB-YYFY's step 2, `mock:solution` over the Pygame tasks passes 165/165, and the restated step 1 on the 22 — answer key: Bug GDB-YYFY's **Expected** for step 2 and `PLAN.md` Phase 1 Testing Strategy ("reference solution passes, broken code fails")
  Reviewed: 2026-12-01 36cc3b04 (gaps 6, Philip 0)
  Departed: three task tests no correct answer could pass (`snake-optimization-001`, `space-invaders-003`, `space-invaders-feature-001`) are fixed as little as possible in this item, with a dated `LEADERBOARD.md` Task Changes entry; their old scores stand (Philip, 2026-12-01)
  (completed 2026-12-01: all 22 pass `tests/tasks/test_pygame_reference_solutions.py`; step 2's `mock:solution` sweep was not run in this tree)

---

## Phase 0: Core Infrastructure ✅
**Status:** Complete (2026-01)

**Goal:** A harness that loads a task, asks a model for a fix, applies it in a sandbox and scores it.
**Estimated Effort:** 3 weeks (done)

### Deliverables
- Task format and JSON schema (`schemas/`), `scripts/create_task.py`, `scripts/validate_task.py`
- Model interface: API (OpenAI, Anthropic) and CLI (Claude Code, Ollama, llama.cpp) in `models/`
- Evaluation harness: `evaluation/runner.py`, `evaluation/test_runner.py`, `harness/sandbox.py`
- Headless Pygame support and gameplay bots (`harness/pygame_headless.py`, `evaluation/gameplay_bot.py`)

### Tasks
- [x] Project setup, task schema, model interface, evaluation harness, headless Pygame (completed 2026-01)
- [x] Gameplay bot framework: RandomBot, ScriptedBot, PongBot (completed 2026-01)

### Testing Strategy
`pytest tests/` passes; a task runs end to end with `mock:solution`.

---

## Phase 1: Pygame Track ✅
**Status:** Complete (2026-01-25)

**Goal:** 165 Pygame tasks across bug-fix, feature, optimization and mini-game, on eight baseline games.
**Estimated Effort:** 4 weeks (done)

### Deliverables
- Baselines in `baselines/pygame/`: Pong, Snake, Breakout, Space Invaders, Asteroids, Tetris, Platformer, Tower Defense
- 165 tasks in `tasks/pygame/`

### Tasks
- [x] M1: 50 tasks on Pong, Snake, Breakout, Space Invaders (completed 2026-01)
- [x] M2: four more baselines and 115 more tasks (completed 2026-01-25)

### Testing Strategy
Every task validates with `mock:solution` (reference solution passes, broken code fails).

---

## Phase 2: Quake Track ✅
**Status:** Complete (2026-01)

**Goal:** 10 expert (tier 4–5) C tasks on the GPL Quake 1 engine.
**Estimated Effort:** 1 week (done)

### Deliverables
- 10 tasks in `tasks/quake/` (4 bug-fix, 3 feature, 3 optimization)

### Tasks
- [x] Quake bug-fix, feature and optimization tasks with mocked-subsystem test harnesses (completed 2026-01)

### Testing Strategy
Every task validates with `mock:solution`.

---

## Phase 3: Julius Track MJ1–MJ2 ✅
**Status:** Complete (2026-01)

**Goal:** 50 C tasks on Julius (open-source Caesar III), from real historical fixes and synthetic bugs, all runnable without game files.
**Estimated Effort:** 2 weeks (done)

### Deliverables
- `harness/julius_sandbox.py`, `harness/patch_utils.py`, `evaluation/julius_test_runner.py`, `evaluation/asan_parser.py`, `evaluation/julius_evaluator.py`
- 50 tasks in `tasks/julius/` (memory-safety 19, crash-fix 10, game-logic 14, visual 7)

### Tasks
- [x] MJ1: build harness, ASan evaluation, 10 tasks (completed 2026-01)
- [x] MJ2: 50 tasks, synthetic evaluation without game files (completed 2026-01)

### Testing Strategy
Every task validates with `mock:solution`; no task needs Caesar III files.

---

## Phase 4: First Model Runs and Leaderboard ✅
**Status:** Complete (2026-02-14)

**Goal:** Full 225-task runs for the first models, with versions, cost and a generated leaderboard.
**Estimated Effort:** 1 week (done)

### Deliverables
- `scripts/log_run.py` and `results/run-log.json` (persistent run log with model and benchmark versions)
- `scripts/update_leaderboard.py`, `results/leaderboard.json`, `LEADERBOARD.md`
- Runs: Claude Haiku 4.5, Claude Sonnet 4.5, GPT-5 mini, GPT-4.1 nano

### Tasks
- [x] Run logging, model versioning, cost tracking, leaderboard generation (completed 2026-02-14)
- [x] Four full model runs (completed 2026-02-14)

### Testing Strategy
`LEADERBOARD.md` regenerates from `results/run-log.json`.

---

## Phase 5: Pipeline Setup and New Machine

**Goal:** The repo works under the pipeline (CLAUDE.md, gate wrappers, ledgers) and a full benchmark run works on the new Mac mini.
**Estimated Effort:** 2–3 days, once the new Mac mini is in service (due early November 2026)

### Deliverables
- `CLAUDE.md` at the repo root
- `.airtower.json`, `run-tests.sh`, `run-build.sh` (gate wrappers, per `~/.claude/docs/airtower.md`)
- The new Mac mini can run every engine's tasks: Python venv, API keys, C toolchain for Julius and Quake (CMake, SDL2, ASan)

### Tasks
- [x] Convert the planning docs to the pipeline format: this PLAN.md, `DEBT.md`, old plan archived to `docs/plan-archive-2026-02.md` (completed 2026-10-28)
- [x] Rework the plan for the old Mac mini's retirement: drop the dedicated benchmark machine and scheduled runs; runs happen on demand on the new main Mac mini (completed 2026-10-28)
- [x] Write `CLAUDE.md`: build and test commands, task layout, how a model run is started, the public-repo rule (nothing private in commits or decision records)
  It describes the repo as it is when written: raw commands now, and the next task (wrappers) adds the AirTower "use the wrappers" section (rule: `~/.claude/docs/airtower.md` § Claude Code Integration; PLAN.md order)
  Build is the Python install, `pip install -r requirements.txt` then `pip install -e .` in `venv/`; there is no compile step, and Julius and Quake C code is built per task inside the sandbox (code: `README.md` Quick Start; `harness/julius_sandbox.py`)
  Tests are `pytest tests/` (code: `pyproject.toml` `testpaths`); task validation is `scripts/validate_task.py <task dir>`, one folder per call, looped over `tasks/*/*/*/` (225 folders; the README's `tasks/*/*/*/*/` is one level too deep) (code: `scripts/validate_task.py` `main`)
  Task layout is `tasks/<engine>/<category>/<task-id>/` with `task.json`, `prompt.md`, `game/`, `solution/`, `tests/` (code: `tasks/`); baselines in `baselines/pygame/` (code)
  A run is `python scripts/run_benchmark.py -m <provider:model>` with its `--engine`/`--category`/`--tier` filters, then `scripts/log_run.py <run dir>` and `scripts/update_leaderboard.py` (code: those scripts' `main`); keys come from `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` in the environment, and no key file path is named (code: `models/api_model.py`; rule: public repo below)
  Paid model runs start only when Philip asks for one; a session's own runs use `mock:*` providers (`mock:solution`, `mock:pass`) (rule: `docs/decisions/2026-10-28-runs-on-demand-on-main-machine.md`, runs started by hand, unattended spend rejected)
  The public-repo rule covers every committed file and decision record: nothing private (money, health, other people, client terms), no local secret paths, and the Caesar III game files are never committed (rule: `~/.claude/rules/decision-format.md` § Public repos; `gh repo view` reads PUBLIC; Phase 7 deliverables); push and CI rules are left to the global `CLAUDE.md` and Debt 2 (rule: global `CLAUDE.md` § Commits and pushes)
  Verified by: each command in `CLAUDE.md` run as written succeeds (`pytest tests/` collects, a `validate_task.py` loop finds 225 folders, `run_benchmark.py --help` lists the flags named) — answer key: `pyproject.toml`, the scripts' click options and `decision-format.md` § Public repos, none written by this task
  (completed 2026-11-18)
  Reviewed: 2026-11-18 0920e97a (gaps 8, Philip 0)
- [x] Add `.airtower.json` and the `run-tests.sh` / `run-build.sh` wrappers; the test gate runs `pytest tests/` plus task validation, so it needs no API key
  The task validation is the pytest suite's own sweep, which runs plain `validate_task.py` on every shipped task, so `run-tests.sh` runs `pytest tests/` once and no separate loop; one suite, one results file (code: `tests/scripts/test_validate_task.py:175` `test_every_shipped_task_validates`; rule: `DESIGN.md` § Task Validation Rules, plain validation)
  `run-build.sh` is a read-only health check, never the venv setup: it byte-compiles the packaged code, imports the packages and runs `pip check`; setup stays the one-time `CLAUDE.md` § Build commands (rule: `CLAUDE.md` § Build, "Set up the virtual environment once")
  A build warning is a Python warning raised while compiling or importing; a compile, import or `pip check` failure is an error (rule: `~/.claude/docs/airtower.md` § Build Status Integration, `errors`/`warnings`)
  Both wrappers run the venv's Python; with no `venv/` they fail with a message naming the `CLAUDE.md` § Build setup commands and write a red results file (rule: `CLAUDE.md` § Build and § Tests run from `venv/`)
  `.test-results.json` counts `passed` and `failed` from pytest's own report, `total` is their sum, skipped tests are in neither, and a run that collects no test or ends with a pytest error is red (rule: `~/.claude/docs/airtower.md` § Test Status Integration, the results fields) (builder's choice: no test run reads red)
  `run-tests.sh --filter <pattern>` passes the pattern to pytest's `-k` and never writes `.test-results.json` (rule: `~/.claude/docs/airtower.md` § `--filter`; `/continue-plan` 4b, single-test filter)
  The wrapper unsets `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` for the test run, so no test can reach a paid API (builder's choice)
  `.test-results.json` and `.build-results.json` go in `.gitignore` (builder's choice)
  `CLAUDE.md` § Build and § Tests say to use the wrappers, per the AirTower example entry (rule: `~/.claude/docs/airtower.md` § Claude Code Integration; this phase's CLAUDE.md task)
  Verified by: `./run-tests.sh` exits 0 and writes `.test-results.json` with the four fields, its `passed`/`failed` equal to pytest's own summary line for the same run, and a broken shipped task makes it exit non-zero with `failed` > 0; `./run-build.sh` exits 0 and writes `.build-results.json` with the four fields and `success: true` — answer key: `~/.claude/docs/airtower.md` § Test Status Integration and § Build Status Integration, and pytest's summary line
  (completed 2026-11-22)
  Reviewed: 2026-11-22 7279eeab (gaps 10, Philip 0)
- [x] Rebuild the 9 hollow Pong tasks (`pong-002` to `pong-010`) so each measures something: plant the bug or remove the feature in `game/`, write tests that fail on it, then write the reference solution that passes; due before the Phase 5 `mock:solution` proof (decided 2026-11-22, `docs/decisions/2026-11-22-task-rules-are-the-truth.md`; rebuilt, not answer files: `docs/decisions/2026-11-29-rebuild-hollow-pong-tasks.md`)
  Each task's `game/main.py` gets its bug planted or its feature removed first, then its solution is written; a solution that copies `game/` is not one (Philip, 2026-11-29)
  Each task gets real tests that fail on `game/` and pass on the solution, in place of the two load-and-menu checks (Philip, 2026-11-29)
  Teaching `mock:solution` to answer Pygame and Quake tasks is not this item: it is its own Phase 5 task, due before the Mac mini's 225-task proof (Philip, 2026-11-29)
  The task ids stay and the old published scores stand; `LEADERBOARD.md` notes that these 9 tasks changed on the rebuild date (Philip, 2026-11-29)
  `pong-009` gets planted slow code in `game/`, and its tests check the slow path is gone by counting work (calls), not by timing (Philip, 2026-11-29)
  Where a prompt gives a range (`pong-007`'s 5-10%), the tests accept any value in it; keys and counts are one fixed value, and the prompt is edited to name it (Philip, 2026-11-29)
  A task's score counts its unit tests only: the gameplay and performance phases return `not_implemented` and `calculate_score` skips them, so a solution is correct when it passes the task's unit tests (code: `evaluation/runner.py:320-330`, `:353-363`)
  Once the 9 solutions land every task has a reference solution, so this item adds `--strict` to the gate's validation sweep (rule: `DESIGN.md` § Task Validation Rules, Strictness; `docs/decisions/2026-11-22-task-rules-are-the-truth.md` § What it does not settle)
  Each solution is a full-file `solution/main.py`, as `pong-001` ships, matching the Pygame runner's full-file reply format (builder's choice; code: `tasks/pygame/bug-fix/pong-001/solution/main.py`, `evaluation/runner.py:171-180`)
  Verified by: each rebuilt task's tests fail on `game/` and pass on `solution/` — answer key: `PLAN.md` Phase 1 Testing Strategy ("reference solution passes, broken code fails"); and plain and `--strict` validation pass on the 9 folders — answer key: `DESIGN.md` § Task Validation Rules
  (completed 2026-11-29)
  Reviewed: 2026-11-29 30b5f01d (gaps 10, Philip 6)
- [x] Teach `mock:solution` to answer Pygame and Quake tasks: the runner passes the task folder to the model, and `mock:solution` answers with the task's `solution/` source files (today it reads only Julius patch files and errors on every other task); due before the Mac mini's 225-task `mock:solution` proof (Philip, 2026-11-29, `docs/decisions/2026-11-29-rebuild-hollow-pong-tasks.md`)
  `mock:solution` answers as a model does: one fenced full-file block per solution file (`python main.py`, `c r_bsp.c`), read by the runner's own parsers, as the Julius mock's fenced `diff` reply is read by its parser (code: `models/cli_model.py:145-151`; `evaluation/runner.py:448`, `:529`)
  A Pygame or Quake task whose `solution/` is missing or holds no source file makes the mock raise `ModelError` naming the folder, as the Julius branch does for a missing patch (code: `models/cli_model.py:134-136`)
  This item makes the mock answer; the full 225-task sweep is the next task's proof on the Mac mini, and a reference solution found failing here goes to its home by the four-homes rule (rule: `PLAN.md` Phase 5 Testing Strategy; global `CLAUDE.md` § Found issues)
  Checking that broken code fails (`mock:pass`) and the 33 hollow Pygame tasks are not this item (rule: `PLAN.md` Phase 6, hollow Pygame tasks)
  The mock tells the engines apart by `task.json`'s `engine` field; `julius` keeps today's patch path unchanged (builder's choice)
  Source files are the top-level `*.py` of `solution/` for Pygame and `*.c` / `*.h` for Quake, sorted by name; subfolders such as `__pycache__` are skipped (builder's choice; code: `scripts/validate_task.py:209-213`)
  The Pygame and Quake runners add `task_dir` to the model context; no real model reads it, since prompts are built only from `system`, `messages` and `files` (builder's choice; code: `models/cli_model.py:221-250`, `models/api_model.py:95-147`)
  Verified by: `scripts/run_benchmark.py -m mock:solution` passes `pong-002` to `pong-010` and the Julius tasks still pass, and on a machine whose compiler builds the Quake tests, the Quake tasks pass — answer key: the rebuilt Pong tasks' own tests passing on `solution/` (`tests/tasks/test_rebuilt_pong_tasks.py`, PR 11) and `PLAN.md` Phase 1 and Phase 2 Testing Strategy ("every task validates with `mock:solution`")
  Swept 2026-11-30: Julius 50/50, Pygame 143/165 with `pong-001` to `pong-010` all passing (the 22 failures are Bug GDB-YYFY), Quake 5/10 (the 5 failures pass every unit test and are Bug GDB-Q8SG's scoring)
  (completed 2026-11-30)
  Reviewed: 2026-11-30 b814e8a9 (gaps 9, Philip 0)
- [ ] Set up the new Mac mini for benchmark runs: venv from `requirements.txt`, API keys for Anthropic and OpenAI, Julius and Quake build dependencies; prove it with one `mock:solution` pass over all 225 tasks
  waits: WAITING.md

### Testing Strategy
`run-tests.sh` exits green on the new Mac mini; `scripts/run_benchmark.py -m mock:solution` passes all 225 tasks there.

---

## Phase 6: Leaderboard Credibility

**Goal:** Every score on the leaderboard can be trusted, and the leaderboard includes current strong models.
**Estimated Effort:** 1–2 weeks (API spend per full run: a few dollars for small models, more for large ones)

### Deliverables
- A written finding on why Haiku 4.5 outscores Sonnet 4.5 and why Pygame pass rates are low (8–11%), with any harness defect filed and fixed
- Cost shown for every model row, including OpenAI
- Full runs for current flagship and small models from Anthropic and OpenAI
- Regenerated `LEADERBOARD.md`

### Tasks
- [ ] Audit the Feb runs for harness-caused failures: sample failed Pygame tasks for Sonnet 4.5 and Haiku 4.5 and classify each failure (model wrong, output not parsed, patch not applied, timeout, test flake); file each harness defect in `BUG.md`
- [ ] Report a model timeout as its own outcome, not a plain failure: today `ModelTimeoutError` (`models/cli_model.py:213`, `models/api_model.py:244`) falls into the runner's catch-all (`evaluation/runner.py:396`, `evaluation/julius_evaluator.py:318`) and is scored `success=False` with only its error text, and no prompt states the model's time budget; record a timed-out flag in the result and the run log, and show timeouts apart from failures in the audit (found: Misc mail `framing-and-time-budget-experiment` 2026-11-30)
- [ ] Find why the two OpenAI rows show no cost when GPT-5 mini pricing exists, and fix the cost path in `scripts/update_leaderboard.py` or the run log
- [ ] Hollow Pygame tasks — rebuild every shipped task whose tests pass on its unchanged starting code, by `DESIGN.md` § Task Validation Rules ("A task must measure something"): `pong-001` (its `game/main.py` is the working baseline, and all 11 of its tests pass on it) and the 32 tasks whose tests are the generator's placeholder (`TODO: Add specific tests`: `asteroids-feature-002`–`004`, `asteroids-mini-001`, `asteroids-optimization-001`, `breakout-feature-008`, `-009`, `breakout-mini-002`, `platformer-feature-001`–`004`, `platformer-mini-001`, `pong-feature-011`, `-012`, `pong-mini-002`, `snake-feature-008`, `-009`, `snake-mini-002`, `space-invaders-feature-005`, `-006`, `space-invaders-mini-002`, `space-invaders-optimization-002`, `tetris-bug-001`, `tetris-feature-001`–`003`, `tower-defense-feature-001`–`004`, `tower-defense-optimization-001`); a do-nothing model passes them, so their published scores measure nothing (found: rebuilding `pong-002`–`pong-010` 2026-11-29); due before any paid model run (Philip, 2026-11-30, `docs/decisions/2026-11-30-hollow-tasks-before-paid-run.md`)
  88 more tasks are hollow the same way, each with `solution/main.py` a copy of `game/main.py` and tests that pass on it (an import check, or real tests with no bug planted): `asteroids-bug-001`, `-002`, `asteroids-feature-005`–`011`, `asteroids-mini-002`, `asteroids-optimization-002`, `breakout-003`–`006`, `breakout-bug-007`, `breakout-feature-010`–`014`, `breakout-mini-003`, `breakout-optimization-001`, `-002`, `platformer-bug-001`, `-002`, `platformer-feature-005`–`012`, `platformer-mini-002`, `platformer-optimization-001`, `pong-bug-006`, `pong-feature-013`–`017`, `pong-mini-003`, `-004`, `pong-optimization-001`, `snake-bug-007`, `snake-feature-002`, `snake-feature-010`–`014`, `snake-mini-003`, `-004`, `snake-optimization-002`, `space-invaders-bug-005`, `space-invaders-feature-007`–`012`, `space-invaders-mini-003`, `space-invaders-optimization-003`, `tetris-bug-002`, `-003`, `tetris-feature-004`–`010`, `tetris-mini-001`, `-002`, `tetris-optimization-001`, `tower-defense-bug-001`, `-002`, `tower-defense-feature-005`–`012`, `tower-defense-mini-001`, `-002` (found: Bug GDB-YYFY plan review 2026-12-01, rerunning each copied-solution task's tests on `game/`)
- [ ] Hollow Quake optimization tasks — rebuild `quake-opt-001` to `quake-opt-003` by `DESIGN.md` § Task Validation Rules ("A task must measure something"): each one's `make test` builds only its self-contained test file (`test_pvs.c`, `test_spatial_hash.c`, `test_lightmap.c`, which hold both the slow and the fast code) and never compiles `game/`, so a do-nothing model passes them now that Bug GDB-Q8SG's fix scores them on their tests alone (found: Bug GDB-Q8SG plan review 2026-11-30); due before any paid model run (Philip, 2026-11-30, `docs/decisions/2026-11-30-hollow-tasks-before-paid-run.md`)
- [ ] Re-run GPT-5 mini and GPT-4.1 nano if the audit or the 2026-02-14 GPT-5 parameter fix shows their Feb scores are not valid
- [ ] Choose the current models to add (Anthropic and OpenAI, flagship and small), run each on all 225 tasks, and regenerate `LEADERBOARD.md`
- [ ] Pong gameplay bot that can win against the built-in AI (left open from the original Phase 1.2.2)
- [ ] Leaderboard source — Bug GDB-79TY: `scripts/update_leaderboard.py` builds the board from the raw, untracked run folders in `results/runs/`, so regenerating it on a machine holding other runs replaces every published row (found: Bug GDB-Q8SG fix 2026-11-30)

### Testing Strategy
Each harness defect found has a regression test; every leaderboard row has a version and a cost; the audit's sample shows no unexplained harness failures.

---

## Phase 7: Julius MJ3 — Full Coverage

**Goal:** 100+ Julius tasks, including visual bugs that need the real game files, run on the new Mac mini.
**Estimated Effort:** 3–4 weeks

### Deliverables
- Caesar III game files installed on the new Mac mini (never committed)
- Screenshot comparison pipeline for visual (J4) tasks
- 50+ more Julius tasks, including the game-file tasks listed in `docs/plan-archive-2026-02.md` § Bug Categories
- Julius results compared with the main track and shown on the leaderboard

### Tasks
- [ ] Install Caesar III game files on the new Mac mini and document the expected path in `CLAUDE.md`; tasks that need them skip cleanly when the files are absent
- [ ] Screenshot comparison pipeline
- [ ] Reach 100+ Julius tasks, including visual (J4) tasks
- [ ] Cross-reference Julius results with the main track metrics
- [ ] Julius breakdown on the public leaderboard

### Testing Strategy
Every new task validates with `mock:solution` on the new Mac mini; game-file tasks skip, not fail, on a machine without the files.

---

## Phase 8: On-Demand Runs and Leaderboard Hosting

**Goal:** One command runs the benchmark on the main machine and publishes the result to a hosted leaderboard.
**Estimated Effort:** 1 week

### Deliverables
- A runner script that takes a model list, runs the full benchmark, logs the run and regenerates the leaderboard
- Results archived under `results/` with the run log
- `leaderboard/index.html` built from `results/leaderboard.json` and hosted on GitHub Pages

### Tasks
- [ ] On-demand runner script that replaces the one-off `run_remaining.sh` / `run_sonnet45.sh` (see `DEBT.md`)
- [ ] Results collection and archival under `results/`
- [ ] Task validation on commit (pre-push hook)
- [ ] `leaderboard/index.html`: static results page (placeholder exists)
- [ ] Host the leaderboard on GitHub Pages

### Testing Strategy
A run started with one command on the new Mac mini ends with an updated `results/run-log.json`, `LEADERBOARD.md` and hosted page.

---

## Phase 9: Hardening & Debt

**Goal:** Clear every deferred bug and every open debt entry.
**Estimated Effort:** depends on the ledgers

### Deliverables
- `BUG.md` with no entry marked Deferred
- `DEBT.md` with no open entry

### Tasks
- [ ] Fix every `BUG.md` entry marked Deferred
- [ ] Pay every open `DEBT.md` entry

### Testing Strategy
Both ledgers have no open entries; `run-tests.sh` is green.

---

## Risk Register

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| Benchmark runs slow down Philip's main machine | Medium | High | Runs are on demand, started when the machine is free |
| Harness defects make published scores wrong | High | Medium | Phase 6 audit before any new model is added |
| API cost of full runs on flagship models | Medium | Medium | Price a run from `results/run-log.json` before starting it |
| Caesar III files unavailable or not redistributable | Medium | Low | Game-file tasks skip cleanly; files never committed |
| Older C toolchain needs (Quake, Julius) break on the new macOS | Medium | Medium | Phase 5 proves all 225 tasks with `mock:solution` first |

## Timeline

Phase 5 → Phase 6 → Phase 7 and Phase 8 (either order) → Phase 9.
Phase 5's machine tasks wait for the new Mac mini.
Beyond this plan, the README Roadmap names Godot and Unity/Unreal tracks; neither is planned yet.
